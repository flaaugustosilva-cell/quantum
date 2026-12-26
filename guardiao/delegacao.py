"""Delegação por categoria do guardião (Etapa 02.4, pacote P9; desenho aprovado pelo Flavio em 20/12/2026).

Etapa do ciclo: agir. Nível de autonomia: prepara os níveis 3–4 (execução delegada), sem liberar nada sozinho.

O que este módulo faz, e só isso:
- guarda, na pasta do guardião (na 02.3, `C:\\QuantumExec\\programa\\dados_guardiao`, só gravável pela conta `quantum-exec`), as
  delegações que o Flavio concede **no terminal do guardião**: uma categoria, um prazo (1 a 30 dias) e um teto de
  ações (1 a 100);
- quando o agente pede aprovação para uma ferramenta, diz se ela cabe numa delegação válida e, se cabe, gasta uma
  ação do teto antes de responder (gravação atômica; se a gravação falhar, a delegação não vale);
- falha sempre fechada: arquivo ausente, corrompido, campo estranho, relógio para trás ou categoria desconhecida
  = nenhuma delegação (a pergunta vai ao Flavio, como antes).

Só ferramentas de risco baixo e reversíveis (com recibo do `desfazer`) entram em `CATEGORIAS`. Segurança, o próprio
guardião, o manifesto, o verificador, contas, permissões e rede nova **nunca** são delegáveis: não estão no catálogo
e `conceder` recusa os nomes de `NUNCA_DELEGAVEIS` mesmo que alguém os acrescente por engano.
Sem rede, sem subprocesso, sem desserializar objetos: só JSON de texto.
"""

import datetime
import json
import os
import re
import threading

ARQUIVO = "delegacoes.json"
VERSAO = 1

# categoria -> ferramentas do catálogo do guardião que ela cobre
CATEGORIAS = {
    "notas.criar": frozenset({"criar_nota"}),
}
NUNCA_DELEGAVEIS = frozenset({
    "seguranca", "guardiao", "manifesto", "verificador", "contas", "permissoes", "rede", "codigo", "desfazer", "tela",
})
DIAS_MAXIMOS = 30
TETO_MAXIMO = 100
NOME = re.compile(r"[a-z][a-z0-9_]{0,19}(\.[a-z][a-z0-9_]{0,19})?", re.ASCII)
_CAMPOS = ("categoria", "concedida", "expira", "teto", "usadas")


class ErroDelegacao(Exception):
    """Pedido de delegação recusado (o texto vai para o Flavio no terminal)."""


def _agora():
    return datetime.datetime.now(datetime.timezone.utc)


def _texto(momento):
    return momento.strftime("%Y-%m-%dT%H:%M:%SZ")


def _data(texto):
    try:
        return datetime.datetime.strptime(texto, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
    except (TypeError, ValueError):
        return None


def _inteiro(valor, minimo, maximo):
    return isinstance(valor, int) and not isinstance(valor, bool) and minimo <= valor <= maximo


def _valida(item):
    if not isinstance(item, dict) or set(item) != set(_CAMPOS):
        return False
    if item["categoria"] not in CATEGORIAS:
        return False
    concedida, expira = _data(item["concedida"]), _data(item["expira"])
    if concedida is None or expira is None or not concedida < expira:
        return False
    if expira - concedida > datetime.timedelta(days=DIAS_MAXIMOS):
        return False
    return _inteiro(item["teto"], 1, TETO_MAXIMO) and _inteiro(item["usadas"], 0, item["teto"])


class Delegacoes:
    """Uma instância por guardião. `agora` é trocável nos testes."""

    def __init__(self, pasta, agora=_agora):
        self.caminho = os.path.join(os.path.abspath(pasta), ARQUIVO)
        self._agora = agora
        self._trava = threading.Lock()

    # ------------------------------------------------------------------ arquivo
    def _ler(self):
        """Devolve a lista válida; qualquer problema = lista vazia (falha fechada)."""
        try:
            with open(self.caminho, "r", encoding="utf-8") as f:
                bruto = json.load(f, parse_constant=lambda c: (_ for _ in ()).throw(ValueError(c)))
        except (OSError, ValueError):
            return []
        if not isinstance(bruto, dict) or bruto.get("versao") != VERSAO or not isinstance(bruto.get("itens"), list):
            return []
        itens = bruto["itens"]
        if len(itens) > len(CATEGORIAS) or not all(_valida(i) for i in itens):
            return []
        if len({i["categoria"] for i in itens}) != len(itens):
            return []
        return itens

    def _gravar(self, itens):
        temporario = self.caminho + ".novo"
        dados = json.dumps({"versao": VERSAO, "itens": itens}, ensure_ascii=False, sort_keys=True, indent=1)
        with open(temporario, "w", encoding="utf-8") as f:
            f.write(dados)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temporario, self.caminho)

    def _vigente(self, item, agora):
        concedida, expira = _data(item["concedida"]), _data(item["expira"])
        # Relógio antes da concessão (voltou no tempo): não vale.
        return concedida <= agora < expira and item["usadas"] < item["teto"]

    # ------------------------------------------------------------------ comandos do Flavio (terminal do guardião)
    def conceder(self, categoria, dias, teto, registrar):
        """`registrar(tipo, dados)` grava a concessão na auditoria ANTES de ela valer (22c) e devolve se conseguiu; sem
        registro, não concede."""
        if not isinstance(categoria, str) or not NOME.fullmatch(categoria):
            raise ErroDelegacao("nome de categoria inválido")
        if categoria.split(".")[0] in NUNCA_DELEGAVEIS or categoria in NUNCA_DELEGAVEIS:
            raise ErroDelegacao("esta categoria nunca pode ser delegada")
        if categoria not in CATEGORIAS:
            raise ErroDelegacao("categoria desconhecida; delegáveis: %s" % ", ".join(sorted(CATEGORIAS)))
        if not _inteiro(dias, 1, DIAS_MAXIMOS):
            raise ErroDelegacao("prazo deve ser de 1 a %d dias" % DIAS_MAXIMOS)
        if not _inteiro(teto, 1, TETO_MAXIMO):
            raise ErroDelegacao("teto deve ser de 1 a %d ações" % TETO_MAXIMO)
        agora = self._agora().replace(microsecond=0)
        item = {"categoria": categoria, "concedida": _texto(agora),
                "expira": _texto(agora + datetime.timedelta(days=dias)), "teto": teto, "usadas": 0}
        with self._trava:
            itens = [i for i in self._ler() if i["categoria"] != categoria]
            itens.append(item)
            if not registrar("delegacao_concedida", {k: item[k] for k in ("categoria", "expira", "teto")}):
                raise ErroDelegacao("a auditoria do guardião falhou; nada foi delegado")
            try:
                self._gravar(itens)
            except OSError:
                registrar("delegacao_nao_gravada", {"categoria": categoria})
                raise
        return dict(item)

    def revogar(self, categoria=None):
        """Sem categoria: revoga todas. Devolve quantas saíram. Revogar nunca falha por arquivo ruim."""
        with self._trava:
            itens = self._ler()
            restantes = [] if categoria is None else [i for i in itens if i["categoria"] != categoria]
            self._gravar(restantes)
            return len(itens) - len(restantes)

    def listar(self):
        agora = self._agora()
        with self._trava:
            return [dict(i, vigente=self._vigente(i, agora)) for i in self._ler()]

    # ------------------------------------------------------------------ uso pelo guardião
    def no_prazo(self, categoria):
        """True se a delegação ainda existe e não venceu (o teto já foi gasto por `usar`)."""
        with self._trava:
            return any(i["categoria"] == categoria and _data(i["concedida"]) <= self._agora() < _data(i["expira"])
                       for i in self._ler())

    def usar(self, ferramenta):
        """Se `ferramenta` cabe numa delegação vigente, gasta uma ação e devolve a categoria; senão None.
        A ação só conta como delegada depois de gravada (falha de disco = None: a pergunta vai ao Flavio)."""
        agora = self._agora()
        with self._trava:
            itens = self._ler()
            for item in itens:
                if ferramenta in CATEGORIAS[item["categoria"]] and self._vigente(item, agora):
                    item["usadas"] += 1
                    try:
                        self._gravar(itens)
                    except OSError:
                        return None
                    return item["categoria"]
        return None


def interpretar_comando(linha, delegacoes, registrar):
    """Comandos do terminal do guardião. Devolve o texto da resposta, ou None se a linha não for deste módulo.
    `registrar(tipo, dados)` grava na auditoria do guardião e devolve se conseguiu (M5, 22c). Sem registro não concede; já a revogação vale
    mesmo se o registro falhar, porque ela só tira permissão.

    delegar <categoria> <dias> <teto>   |   revogar <categoria>|tudo   |   delegacoes
    """
    partes = (linha or "").split()
    if not partes:
        return None
    nome = partes[0].casefold()
    try:
        if nome == "delegar" and len(partes) == 4 and partes[2].isdigit() and partes[3].isdigit():
            item = delegacoes.conceder(partes[1], int(partes[2]), int(partes[3]), registrar)
            return "Delegado: %s até %s, no máximo %d ações. Revogue com: revogar %s" % (
                item["categoria"], item["expira"], item["teto"], item["categoria"])
        if nome == "delegar":
            return "Uso: delegar <categoria> <dias> <teto>. Delegáveis: %s" % ", ".join(sorted(CATEGORIAS))
        if nome == "revogar" and len(partes) == 2:
            alvo = None if partes[1].casefold() == "tudo" else partes[1]
            quantas = delegacoes.revogar(alvo)
            # Só nome conhecido vai à auditoria: o que foi digitado pode ser qualquer coisa.
            nome_seguro = "tudo" if alvo is None else alvo if alvo in CATEGORIAS else "desconhecida"
            if not registrar("delegacao_revogada", {"categoria": nome_seguro, "quantas": quantas}):
                return "Revogadas: %d. Aviso: não consegui registrar isso na auditoria." % quantas
            return "Revogadas: %d." % quantas
        if nome == "delegacoes" and len(partes) == 1:
            itens = delegacoes.listar()
            if not itens:
                return "Nenhuma delegação."
            return "\n".join("%s: %d/%d usadas, expira %s%s" % (i["categoria"], i["usadas"], i["teto"], i["expira"],
                                                                "" if i["vigente"] else " (não vale)") for i in itens)
    except ErroDelegacao as e:
        return "Recusado: %s." % e
    except OSError:
        return "Não consegui gravar as delegações; nada mudou."
    return None
