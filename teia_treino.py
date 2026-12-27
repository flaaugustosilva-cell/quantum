"""Treino da TEIA com as frases do Flavio, só no PC (escolha dele em 26/12/2026: "Sim, e treina sozinha").

O que ela aprendeu nunca vai para um arquivo de pesos: o arquivo de frases ganha só uma linha dizendo até onde o
treino leu, e o QUANTUM refaz a mesma TEIA ao abrir (menos de um segundo). Por isso, apagar as frases apaga também o
que ela aprendeu, e voltar à versão anterior é só acrescentar outra linha. Nenhum arquivo do código muda.

- `licoes(registros)`: tira lições das frases: o pedido que virou comando sem reclamação, o que ela não
  entendeu e ele corrigiu em seguida, o que ele repetiu de outro jeito e a frase seguida do comando que tem a ver com ela.
- `treinar(...)`: treina com as mais antigas e compara com a versão em uso nas mais novas (nunca estudadas) e numa
  prova pública fixa. Só entra se acertar mais e não sugerir mais comandos errados em nenhuma das duas.
- `Treinada`: a TEIA de sempre (`teia_sugestao.py`) mais o que foi aprendido. Só sugere; nunca executa.

O aprendizado é o da v116 e v118 da TEIA (`teia/teia1160.py`), copiado: peso por traço da frase, corrigido quando erra.
Este módulo não lê nem grava arquivo, não usa rede nem outro modelo; quem grava é o `registro_pedidos.py`.
"""
import datetime
import hashlib
import json
import math
import random
import re
import time
from collections import defaultdict

from privacidade import sem_acentos_minusculo
import teia_conversa
import teia_palavras
from teia_sugestao import TREINO, Sugestor

MINIMO_LICOES = 200     # começa a treinar com esta quantidade
MINIMO_NOVAS = 20       # e depois só com pelo menos estas novas
DIAS = 7                # no máximo um treino por semana
SEM_COMANDO = "conversa"
AULA = "aula"            # a TEIA respondeu com um trecho de aula
COM_ARGUMENTO = "outro"  # pedidos com assunto ("pesquisa sobre..."): ficam com a TEIA de sempre
CERTEZA_MINIMA = 0.3
VOLTAS = 6
MAX_CONVERSA = 300
_RECLAMACAO = re.compile(r"\W*(?:nao,? )?(?:nao (?:e|era|foi) (?:bem )?isso|(?:(?:isso|a resposta) )?(?:esta|ta) errad[oa]|"
                         r"(?:voce )?(?:errou|entendeu errado|nao entendeu))\b")


def tracos(frase):
    """Palavras e começos de palavra (5 letras), em ordem fixa."""
    ps = re.sub(r'[.,;:!?"]+(?=\s|$)', "", frase.lower()).split()
    return sorted({"w" + p for p in ps} | {"p" + p[:5] for p in ps})


class Modelo:
    """`decidir(frase)` devolve (comando, certeza). `pausa` cede a vez, para não pesar no uso do PC."""

    def __init__(self, pares, pausa=None):
        exemplos = [(tracos(f), y) for f, y in pares]
        pesos, soma, passo = {}, {}, 1
        ordem, sorteio = list(range(len(exemplos))), random.Random(0)
        for _ in range(VOLTAS):
            sorteio.shuffle(ordem)
            for i in ordem:
                x, y = exemplos[i]
                if x:
                    escala = 1 / math.sqrt(len(x))
                    notas = self._notas(x, pesos)
                    certa = notas.pop(y, 0.0)
                    rival = max(notas, key=lambda c: (notas[c], c), default=None)
                    if (certa - notas.get(rival, 0.0)) * escala < 1.0:
                        for classe, d in ((y, escala), (rival, -escala)):
                            if classe is not None:
                                for g in x:
                                    p, s = pesos.setdefault(g, {}), soma.setdefault(g, {})
                                    p[classe] = p.get(classe, 0.0) + d
                                    s[classe] = s.get(classe, 0.0) + passo * d
                passo += 1
                if pausa and passo % 25 == 0:
                    pausa()
        self.pesos = {g: {c: v - soma[g][c] / passo for c, v in p.items()} for g, p in pesos.items()}

    @staticmethod
    def _notas(x, pesos):
        notas = defaultdict(float)
        for g in x:
            for c, v in pesos.get(g, {}).items():
                notas[c] += v
        return notas

    def decidir(self, frase):
        x = tracos(frase)
        topo = sorted(self._notas(x, self.pesos).items(), key=lambda k: (-k[1], k[0]))[:2]
        if not topo:
            return None, 0.0
        return topo[0][0], (topo[0][1] - (topo[1][1] if len(topo) > 1 else 0.0)) / math.sqrt(len(x))


class Treinada:
    """A TEIA de sempre mais o que foi aprendido. Sem certeza, vale a resposta de sempre."""

    def __init__(self, estudadas, base=None, treino=TREINO, estudo=None, pausa=None):
        self.base = base or Sugestor()
        conversa = teia_conversa.ESTUDO if estudo is None else estudo
        meio = len(conversa) * 2 // 3
        nomes = {c for _, c in estudadas}
        self.comandos = nomes | COMANDOS
        sinteticas = [(f, c if c in nomes or c == SEM_COMANDO or c in COMANDOS else COM_ARGUMENTO) for f, c in treino]
        # Uma vez cada frase: repetida nos dois lados, ela deixaria o limite otimista.
        pares = list({" ".join(tracos(f)): (f, c) for f, c in sinteticas + list(estudadas)}.values())
        frases = [(f, SEM_COMANDO) for f in conversa[:meio]]
        # O limite de certeza sai de uma conferência interna: um ajuste sem um quinto dos pedidos, medido neles e em
        # frases de conversa que nunca são estudadas: acima do erro mais certo de si, ela pode falar.
        ensaio = Modelo([p for k, p in enumerate(pares) if k % 5] + frases, pausa)
        fora = pares[::5] + [(f, SEM_COMANDO) for f in conversa[meio:]]
        erradas = [c for (y, c), certo in ((ensaio.decidir(f), certo) for f, certo in fora)
                          if y not in (None, SEM_COMANDO, COM_ARGUMENTO, certo)]
        self.limite = max([CERTEZA_MINIMA] + erradas)
        self.modelo = Modelo(pares + frases, pausa)

    def sugerir(self, frase):
        if not isinstance(frase, str) or not frase.strip() or len(frase) > 300:
            return None
        antes = self.base.sugerir(frase)
        if antes is not None and antes not in self.comandos:
            return antes  # pedido com assunto ("criar nota compras"): o treino não ensina isso, então não mexe
        comando, certeza = self.modelo.decidir(frase)
        if comando in (None, COM_ARGUMENTO) or certeza <= self.limite:
            return antes
        return None if comando == SEM_COMANDO else comando


# Comandos sem assunto que a TEIA de sempre já conhece (os outros vêm das lições).
COMANDOS = frozenset({"sistema", "status", "versao", "ajuda", "seguranca", "auditar codigo", "propor melhorias", "fatos",
                      "provedores", "audio"})


def _hora(registro):
    try:
        return datetime.datetime.fromisoformat(registro.get("quando"))
    except (TypeError, ValueError):
        return None


def _perto(antes, depois, minutos):
    a, b = _hora(antes), _hora(depois)
    try:
        return a is not None and b is not None and 0 <= (b - a).total_seconds() <= 60 * minutos
    except TypeError:  # uma hora com fuso e outra sem
        return False


def _parecidas(a, b):
    a, b = ({p[:5] for p in re.findall(r"\w{4,}", sem_acentos_minusculo(t))} for t in (a, b))
    return bool(a and b) and 2 * len(a & b) >= min(len(a), len(b))


def _raizes(texto):
    return {p[:5] for p in re.findall(r"\w{4,}", sem_acentos_minusculo(texto))}


def _proprias():
    """{comando: começos de palavra que, no treino de sempre, aparecem quase só nele e são raros no português comum}."""
    por, donos, comum = defaultdict(set), defaultdict(set), teia_palavras.contagens()
    for frase, comando in TREINO:
        for r in _raizes(frase):
            por[comando].add(r)
            donos[r].add(comando.split(" ")[0])
    return {c: {r for r in rs if len(donos[r]) <= 2 and comum.get(r, 0) * 2000 < teia_palavras.TOTAL} for c, rs in por.items()}


_PROPRIAS = _proprias()


def _itens(registros):
    """Junta à frase o que a TEIA mostrou depois dela; linha malformada fica de fora."""
    itens = []
    for r in registros:
        chave = next((c for c in ("texto", "comando", "mostrou", "fora") if c in r), None)
        if chave is None or (chave != "fora" and not isinstance(r[chave], str)):
            continue
        if chave == "mostrou":
            if itens and "texto" in itens[-1]:
                itens[-1]["mostrou"] = r["mostrou"]
            continue
        entendido = r.get("entendido")
        itens.append({"quando": r.get("quando"), chave: r[chave], "entendido": entendido if isinstance(entendido, str) else ""})
    return itens


def licoes(registros, permitidos):
    """([(frase, comando)], [frase de conversa]) na ordem do arquivo. `permitidos`: nomes de comando sem assunto.

    Frase repetida conta uma vez, com a última resposta."""
    itens, pares, conversa = _itens(registros), {}, []

    def reclama(r):
        return "texto" in r and _RECLAMACAO.match(sem_acentos_minusculo(r["texto"])) is not None

    def alvo(r):
        nome = r.get("entendido") if "texto" in r else r.get("comando")
        return nome if nome in permitidos else None

    def ensinar(frase, comando):
        chave = " ".join(tracos(frase))
        pares.pop(chave, None)
        pares[chave] = (frase, comando)

    for k, r in enumerate(itens):
        if "texto" not in r or reclama(r):
            continue
        if r.get("mostrou") == AULA:  # era pergunta de aula: o que vem depois não corrige um comando
            conversa.append(r["texto"])
            continue
        j = k + 1
        while j < len(itens) and reclama(itens[j]) and _perto(r, itens[j], 3):
            j += 1
        reclamou, seguinte = j > k + 1, itens[j] if j < len(itens) and _perto(r, itens[j], 3) else None
        certo = alvo(seguinte) if seguinte else None
        if certo and "texto" in seguinte and not _parecidas(r["texto"], seguinte["texto"]):
            certo = None  # outra frase, outro assunto
        if reclamou:
            if certo and certo != r["entendido"]:
                ensinar(r["texto"], certo)
        elif alvo(r):
            ensinar(r["texto"], alvo(r))
        elif not r["entendido"]:
            # Sem reclamar, ele pediu de novo de outro jeito, usou o comando sugerido ou um que tem a ver com a frase.
            if certo and ("texto" in seguinte or r.get("mostrou") == certo or _raizes(r["texto"]) & _PROPRIAS.get(certo, set())):
                ensinar(r["texto"], certo)
            elif not certo:
                conversa.append(r["texto"])
    return list(pares.values()), conversa


def _placar(teia, pedidos, conversa):
    """(comandos certos, sugestões erradas)."""
    certos = errados = 0
    for frase, comando in pedidos:
        dito = teia.sugerir(frase)
        certos += dito == comando
        errados += dito not in (None, comando)
    return certos, errados + sum(teia.sugerir(f) is not None for f in conversa)


def separar(pares):
    """(para estudar, para a prova): as mais novas, um quinto, nunca são estudadas nesta versão."""
    corte = len(pares) - len(pares) // 5
    return pares[:corte], pares[corte:]


def treinar(pares, conversa, atual, base=None, pausa=None, publica=None, **opcoes):
    """Devolve um dicionário: `entra`, `teia`, `estudadas` e os placares (certos, errados) de antes e depois."""
    estudar, prova = separar(pares)
    nova = Treinada(estudar, base, pausa=pausa, **opcoes)
    publica = publica or (teia_conversa.PEDIDOS, teia_conversa.PROVA)
    dele = (prova, conversa[-MAX_CONVERSA:])
    antes, depois = ([_placar(t, *p) for p in (dele, publica)] for t in (atual, nova))
    entra = (depois[0][0] > antes[0][0] and depois[1][0] >= antes[1][0]
             and all(d[1] <= a[1] for a, d in zip(antes, depois)))
    return {"entra": entra, "teia": nova, "estudadas": len(estudar), "prova": len(prova), "antes": antes, "depois": depois}


def marca(registros):
    """Confere que as frases lidas ao abrir são as mesmas do treino."""
    return hashlib.sha256(json.dumps(registros, sort_keys=True, ensure_ascii=False).encode("utf-8", "replace")).hexdigest()[:16]


def versoes(registros):
    """As versões que entraram e ainda valem, da mais velha para a mais nova; a última é a que está em uso."""
    pilha = []
    for r in registros:
        if r.get("treino") == "entrou" and isinstance(r.get("ate"), int) and isinstance(r.get("quando"), str):
            pilha.append(r)
        elif r.get("treino") == "voltou" and pilha:
            pilha.pop()
    return pilha


def versao_em_uso(registros):
    """(até onde leu, marca, quando) da versão que vale, ou None: também se ele mexeu nas frases que ela estudou."""
    pilha = versoes(registros)
    if not pilha or marca(registros[:pilha[-1]["ate"]]) != pilha[-1].get("marca"):
        return None
    return pilha[-1]["ate"], pilha[-1]["marca"], pilha[-1]["quando"]


def em_uso(registros, permitidos, base=None, pausa=None):
    """Refaz a versão em uso, ou devolve a TEIA de sempre (também se as frases do arquivo mudaram)."""
    base = base or Sugestor()
    versao = versao_em_uso(registros)
    if versao is None:
        return base
    return Treinada(separar(licoes(registros[:versao[0]], permitidos)[0])[0], base, pausa=pausa)


def comparar(registros, permitidos, atual=None):
    """[(frase, antes, agora)] em que a versão em uso responde diferente da anterior, nas frases guardadas mais novas.

    None se não há versão em uso. Só mostra: não julga qual está certa."""
    if versao_em_uso(registros) is None:
        return None
    base, pilha = Sugestor(), versoes(registros)
    atual = atual or em_uso(registros, permitidos, base)
    anterior = base
    if len(pilha) > 1:
        lidos = registros[:pilha[-2]["ate"]]
        if marca(lidos) == pilha[-2].get("marca"):
            anterior = Treinada(separar(licoes(lidos, permitidos)[0])[0], base)
    frases = list(dict.fromkeys(r["texto"] for r in reversed(registros) if isinstance(r.get("texto"), str)))[:MAX_CONVERSA]
    pares = ((f, anterior.sugerir(f), atual.sugerir(f)) for f in frases)
    return [p for p in pares if p[1] != p[2]]


def hora_de_treinar(registros, permitidos, agora):
    """Há lições bastantes, há novas e passou uma semana do último treino (que entrou, não entrou ou foi desfeito)?"""
    total = len(licoes(registros, permitidos)[0])
    if total < MINIMO_LICOES:
        return False
    ultimo = next((r for r in reversed(registros) if r.get("treino")), None)
    if ultimo is None:
        return True
    quando = _hora(ultimo)
    try:
        cedo = quando is not None and 0 <= (agora - quando).total_seconds() < DIAS * 86400
    except TypeError:
        cedo = False
    velhas = len(licoes(registros[:registros.index(ultimo)], permitidos)[0])
    return not cedo and total - velhas >= MINIMO_NOVAS


def pausa_leve():
    time.sleep(0.002)
