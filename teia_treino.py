"""Treino da TEIA com as frases do Flavio, só no PC (escolha dele em 26/12/2026: "Sim, e treina sozinha").

O que ela aprendeu nunca vai para um arquivo de pesos: o arquivo de frases ganha só uma linha dizendo até onde o
treino leu, e o QUANTUM refaz a mesma TEIA ao abrir (menos de um segundo). Por isso, apagar as frases apaga também o
que ela aprendeu, e voltar à versão anterior é só acrescentar outra linha. Nenhum arquivo do código muda.

- `licoes(registros)`: tira lições das frases: o pedido que virou comando sem reclamação, o que ela não
  entendeu e ele corrigiu em seguida, e o que ele repetiu de outro jeito.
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
from teia_sugestao import TREINO, Sugestor

MINIMO_LICOES = 200     # começa a treinar com esta quantidade
MINIMO_NOVAS = 20       # e depois só com pelo menos estas novas
DIAS = 7                # no máximo um treino por semana
SEM_COMANDO = "conversa"
COM_ARGUMENTO = "outro"  # pedidos com assunto ("pesquisa sobre..."): ficam com a TEIA de sempre
CERTEZA_MINIMA = 0.3
ERROS_NO_AJUSTE = 0.005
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

    def __init__(self, estudadas, base=None, treino=TREINO, conversa=None, pausa=None):
        self.base = base or Sugestor()
        conversa = teia_conversa.ESTUDO if conversa is None else conversa
        meio = len(conversa) * 2 // 3
        nomes = {c for _, c in estudadas}
        sinteticas = [(f, c if c in nomes or c == SEM_COMANDO or c in COMANDOS else COM_ARGUMENTO) for f, c in treino]
        pares = sinteticas + list(estudadas)
        frases = [(f, SEM_COMANDO) for f in conversa[:meio]]
        # O limite de certeza sai de uma conferência interna: um ajuste sem um quinto dos pedidos, medido neles e em
        # frases de conversa que nunca são estudadas. A folga existe porque uma lição pode ter o comando trocado.
        ensaio = Modelo([p for k, p in enumerate(pares) if k % 5] + frases, pausa)
        fora = pares[::5] + [(f, SEM_COMANDO) for f in conversa[meio:]]
        erradas = sorted((c for (y, c), certo in ((ensaio.decidir(f), certo) for f, certo in fora)
                          if y not in (None, SEM_COMANDO, COM_ARGUMENTO, certo)), reverse=True)
        pode = int(ERROS_NO_AJUSTE * len(fora))
        self.limite = max(CERTEZA_MINIMA, erradas[pode] if len(erradas) > pode else 0.0)
        self.modelo = Modelo(pares + frases, pausa)

    def sugerir(self, frase):
        if not isinstance(frase, str) or not frase.strip() or len(frase) > 300:
            return None
        comando, certeza = self.modelo.decidir(frase)
        if comando is not None and certeza > self.limite:
            if comando == SEM_COMANDO:
                return None
            if comando != COM_ARGUMENTO:
                return comando
        return self.base.sugerir(frase)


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


def licoes(registros, permitidos):
    """([(frase, comando)], [frase de conversa]) na ordem do arquivo. `permitidos`: nomes de comando sem assunto."""
    itens = [r for r in registros if isinstance(r.get("texto"), str) or isinstance(r.get("comando"), str)]
    pares, conversa = [], []

    def reclama(r):
        return "texto" in r and _RECLAMACAO.match(sem_acentos_minusculo(r["texto"])) is not None

    def alvo(r):
        nome = r.get("entendido") if "texto" in r else r.get("comando")
        return nome if nome in permitidos else None

    for k, r in enumerate(itens):
        if "texto" not in r or reclama(r):
            continue
        j = k + 1
        while j < len(itens) and reclama(itens[j]) and _perto(r, itens[j], 3):
            j += 1
        reclamou, seguinte = j > k + 1, itens[j] if j < len(itens) and _perto(r, itens[j], 3) else None
        certo = alvo(seguinte) if seguinte else None
        if reclamou:
            if certo and certo != r.get("entendido"):
                pares.append((r["texto"], certo))
        elif alvo(r):
            pares.append((r["texto"], alvo(r)))
        elif not r.get("entendido"):
            if certo and "texto" in seguinte and _parecidas(r["texto"], seguinte["texto"]):
                pares.append((r["texto"], certo))  # ele pediu de novo, de outro jeito
            elif not certo:
                conversa.append(r["texto"])
    return pares, conversa


def _placar(teia, pedidos, conversa):
    """(comandos certos, sugestões erradas)."""
    certos = errados = 0
    for frase, comando in pedidos:
        dito = teia.sugerir(frase)
        certos += dito == comando
        errados += dito not in (None, comando)
    return certos, errados + sum(teia.sugerir(f) is not None for f in conversa)


def separar(pares):
    """(para estudar, para a prova): as mais novas, um quinto, nunca são estudadas nesta versão. Frase repetida não conta
    na prova, porque já teria sido estudada."""
    corte = len(pares) - len(pares) // 5
    vistas = {" ".join(tracos(f)) for f, _ in pares[:corte]}
    return pares[:corte], [p for p in pares[corte:] if " ".join(tracos(p[0])) not in vistas]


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
        if r.get("treino") == "entrou" and isinstance(r.get("ate"), int):
            pilha.append(r)
        elif r.get("treino") == "voltou" and pilha:
            pilha.pop()
    return pilha


def em_uso(registros, permitidos, base=None, pausa=None):
    """Refaz a versão em uso, ou devolve a TEIA de sempre (também se as frases do arquivo mudaram)."""
    base = base or Sugestor()
    pilha = versoes(registros)
    if not pilha:
        return base
    lidos = registros[:pilha[-1]["ate"]]
    if marca(lidos) != pilha[-1].get("marca"):
        return base
    return Treinada(separar(licoes(lidos, permitidos)[0])[0], base, pausa=pausa)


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
        cedo = quando is not None and (agora - quando).total_seconds() < DIAS * 86400
    except TypeError:
        cedo = False
    velhas = len(licoes(registros[:registros.index(ultimo)], permitidos)[0])
    return not cedo and total - velhas >= MINIMO_NOVAS


def pausa_leve():
    time.sleep(0.002)
