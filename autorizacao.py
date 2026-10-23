"""Portão de autorização (T12).

Toda ação passa por aqui. Quem quer agir (o modelo ou qualquer parte do
código) só PROPÕE: ferramenta, argumentos, risco e motivo. O portão decide:

- ferramenta fora do registro: recusada;
- 'leitura': executa sem perguntar, mas fica registrada;
- 'alteracao_reversivel': só executa depois de um "sim" digitado no terminal;
- 'irreversivel_ou_rede': mostra antes uma simulação (dry-run) e só executa
  se o Flavio digitar a frase fixa de confirmação.

A aprovação vale para a ação EXATA (hash SHA-256 da ferramenta e dos
argumentos), uma única vez, e fica só na memória do programa. Ela só pode
vir da função que lê o terminal: nenhum texto do modelo, de página, de log
ou de resultado de ferramenta vira "sim".

Este arquivo governa o sistema (ver PROJETO.md): ele não importa nada dos
modelos nem das ferramentas que vigia, para não depender do que controla.
"""

import datetime
import hashlib
import json
import unicodedata
from dataclasses import dataclass
from types import MappingProxyType
from typing import Callable, Optional

# ------------------------------------------------------------
# Níveis de risco
# ------------------------------------------------------------

RISCO_LEITURA = "leitura"
RISCO_REVERSIVEL = "alteracao_reversivel"
RISCO_IRREVERSIVEL = "irreversivel_ou_rede"
RISCOS = frozenset({RISCO_LEITURA, RISCO_REVERSIVEL, RISCO_IRREVERSIVEL})

# Confirmação reforçada das ações irreversíveis ou que usam a rede. Sem
# acentos, para digitar igual em qualquer teclado.
FRASE_CONFIRMACAO = "CONFIRMO A ACAO IRREVERSIVEL"

# Fica fora do Git (.gitignore): pode citar caminhos e nomes pessoais. Desde a
# T24b fica na pasta dados/; quem cria o portão (o main.py) passa o caminho já
# resolvido, que pode ser o arquivo antigo da raiz enquanto ele for o único.
ARQUIVO_AUDITORIA = "dados/quantum_auditoria.jsonl"

# Argumentos cujo NOME contém uma destas palavras têm o valor mascarado na
# tela e na auditoria.
_PALAVRAS_SEGREDO = ("key", "token", "senha", "password", "secret", "chave")
MASCARA = "***"

# Limites do que é mostrado e gravado (o motivo vem de quem propõe e pode
# ser enorme ou trazer códigos de terminal).
MAX_TAMANHO_MOTIVO = 500
MAX_TAMANHO_VALOR_MOSTRADO = 300


@dataclass(frozen=True)
class Ferramenta:
    """Uma ferramenta registrada: nome, risco e o que ela faz.

    'simular' é o dry-run: obrigatório para 'irreversivel_ou_rede'. Recebe
    os mesmos argumentos e devolve um texto dizendo o que SERIA feito, sem
    fazer nada.
    """

    nome: str
    risco: str
    executar: Callable
    simular: Optional[Callable] = None


# Registro fixo das ferramentas reais do QUANTUM. Vazio de propósito: na
# T12 não existe nenhuma ferramenta real (os testes usam ferramentas
# falsas). Toda ferramenta nova entra aqui por tarefa pedida pelo Flavio.
REGISTRO_FERRAMENTAS = MappingProxyType({})


# ------------------------------------------------------------
# Funções auxiliares (sem estado)
# ------------------------------------------------------------

def json_canonico(ferramenta, argumentos):
    """Texto JSON canônico: chaves ordenadas, UTF-8, sem espaços extras.

    Levanta TypeError/ValueError se os argumentos não forem JSON simples.
    """
    return json.dumps(
        {"ferramenta": ferramenta, "argumentos": argumentos},
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
        allow_nan=False,
    )


def hash_acao(ferramenta, argumentos):
    """SHA-256 da ação. Mesma ação (em qualquer ordem de chaves) = mesmo hash."""
    return hashlib.sha256(
        json_canonico(ferramenta, argumentos).encode("utf-8")
    ).hexdigest()


def _nome_secreto(nome):
    texto = unicodedata.normalize("NFKD", str(nome)).casefold()
    return any(palavra in texto for palavra in _PALAVRAS_SEGREDO)


def mascarar(valor):
    """Cópia dos argumentos com os valores de nomes secretos trocados por ***."""
    if isinstance(valor, dict):
        return {
            chave: MASCARA if _nome_secreto(chave) else mascarar(conteudo)
            for chave, conteudo in valor.items()
        }
    if isinstance(valor, list):
        return [mascarar(item) for item in valor]
    return valor


def _texto_seguro(texto, limite):
    """Tira códigos de controle/invisíveis (escapes do terminal) e corta."""
    texto = str(texto)[: limite * 2]
    limpo = "".join(
        " " if unicodedata.category(c) in {"Cc", "Cf"} else c for c in texto
    )
    limpo = " ".join(limpo.split())
    if len(limpo) > limite:
        limpo = limpo[:limite] + "…"
    return limpo


def _agora():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


# ------------------------------------------------------------
# O portão
# ------------------------------------------------------------

class PortaoAutorizacao:
    """Decide se uma ação proposta executa. Uma instância por sessão."""

    def __init__(
        self,
        registro=REGISTRO_FERRAMENTAS,
        ler_terminal=input,
        escrever=print,
        arquivo_auditoria=ARQUIVO_AUDITORIA,
    ):
        # Cópia somente leitura: ninguém muda o registro depois de criado.
        self._registro = MappingProxyType(dict(registro))
        for nome, definicao in self._registro.items():
            if not isinstance(definicao, Ferramenta) or definicao.nome != nome:
                raise ValueError(f"Registro inválido para a ferramenta {nome!r}.")
        # A ÚNICA fonte de aprovação. Por padrão, input() do terminal.
        self._ler_terminal = ler_terminal
        self._escrever = escrever
        self._arquivo_auditoria = arquivo_auditoria
        # Aprovações pendentes: só hashes, só na memória, uso único.
        self._aprovacoes = set()
        self._freio = False

    # --- freio de emergência ---------------------------------------------

    @property
    def freio_acionado(self):
        return self._freio

    def acionar_freio(self):
        """Depois disto, o portão recusa tudo até o programa reiniciar."""
        self._freio = True
        self._aprovacoes.clear()
        try:
            self._auditar({"evento": "freio"})
        except OSError:
            pass  # o freio vale mesmo que o registro falhe

    # --- entrada principal -------------------------------------------------

    def propor(self, ferramenta, argumentos=None, motivo="", risco=None):
        """Recebe uma proposta de ação e devolve o que aconteceu.

        Devolve um dict: executada (bool), decisao (texto), resultado,
        erro (texto ou None) e hash (ou None).
        """
        argumentos = {} if argumentos is None else argumentos
        motivo_limpo = _texto_seguro(motivo or "", MAX_TAMANHO_MOTIVO)

        if self._freio:
            return self._recusar("recusada_freio", ferramenta, None, motivo_limpo,
                                 "Freio de emergência acionado: nada é executado até reiniciar.")

        definicao = self._registro.get(ferramenta) if isinstance(ferramenta, str) else None
        if definicao is None:
            return self._recusar("recusada_desconhecida", ferramenta, None, motivo_limpo,
                                 "Ferramenta fora do registro.")

        if not isinstance(argumentos, dict):
            return self._recusar("recusada_argumentos", ferramenta, None, motivo_limpo,
                                 "Os argumentos precisam ser um dicionário.")
        try:
            canonico = json_canonico(ferramenta, argumentos)
        except (TypeError, ValueError):
            return self._recusar("recusada_argumentos", ferramenta, None, motivo_limpo,
                                 "Argumentos que não são JSON simples são recusados.")
        codigo = hashlib.sha256(canonico.encode("utf-8")).hexdigest()
        # Daqui em diante só vale esta cópia: mudar o dict original depois
        # não muda a ação aprovada.
        args = json.loads(canonico)["argumentos"]

        if definicao.risco not in RISCOS:
            return self._recusar("recusada_risco", ferramenta, codigo, motivo_limpo,
                                 "Ferramenta registrada com risco inválido.", args)
        if risco is not None and risco != definicao.risco:
            # O risco que vale é o do registro. Declarar outro (por exemplo,
            # dizer que uma alteração é "leitura") é recusado.
            return self._recusar("recusada_risco", ferramenta, codigo, motivo_limpo,
                                 f"Risco declarado ({_texto_seguro(risco, 40)}) não confere "
                                 f"com o registro ({definicao.risco}).", args)
        if definicao.risco == RISCO_IRREVERSIVEL and definicao.simular is None:
            return self._recusar("recusada_sem_dry_run", ferramenta, codigo, motivo_limpo,
                                 "Ação irreversível sem simulação (dry-run) não executa.", args)

        try:
            self._auditar({
                "evento": "proposta", "ferramenta": ferramenta, "hash": codigo,
                "risco": definicao.risco, "argumentos": mascarar(args),
                "motivo": motivo_limpo,
            })
        except OSError:
            return self._resultado(False, "recusada_auditoria", None,
                                   "Não consegui gravar a auditoria: nada foi executado.",
                                   codigo)

        if definicao.risco == RISCO_LEITURA:
            return self._executar(definicao, args, codigo, precisa_aprovacao=False)

        if not self._pedir_aprovacao(definicao, args, codigo, motivo_limpo):
            self._auditar_sem_falhar({"evento": "decisao", "hash": codigo,
                                      "ferramenta": ferramenta, "decisao": "negada"})
            return self._resultado(False, "negada", None, "O Flavio não autorizou.", codigo)

        return self._executar(definicao, args, codigo, precisa_aprovacao=True)

    # --- aprovação (só pelo terminal) -------------------------------------

    def _pedir_aprovacao(self, definicao, args, codigo, motivo):
        """Pergunta no terminal. Só aqui uma aprovação pode nascer."""
        self._escrever("\n🔐 Pedido de autorização")
        self._escrever(f"Ferramenta: {definicao.nome} (risco: {definicao.risco})")
        self._escrever("Argumentos:")
        for nome, valor in mascarar(args).items():
            self._escrever(
                f"  {_texto_seguro(nome, 80)}: "
                f"{_texto_seguro(json.dumps(valor, ensure_ascii=False), MAX_TAMANHO_VALOR_MOSTRADO)}"
            )
        if motivo:
            self._escrever(f"Motivo dado por quem propôs (não verificado): {motivo}")
        self._escrever(f"Código da ação: {codigo[:12]}")

        if definicao.risco == RISCO_IRREVERSIVEL:
            try:
                simulacao = definicao.simular(**args)
            except Exception as erro:  # simulação que falha = não executa
                self._escrever(f"⚠️ A simulação falhou ({type(erro).__name__}): nada será feito.")
                return False
            self._escrever("Simulação (nada foi feito ainda):")
            self._escrever(f"  │ {_texto_seguro(simulacao, 2000)}")
            pergunta = f"Para executar, digite exatamente: {FRASE_CONFIRMACAO}\n> "
            esperado = FRASE_CONFIRMACAO
        else:
            pergunta = "Digite sim para autorizar (qualquer outra coisa recusa): "
            esperado = "sim"

        try:
            resposta = self._ler_terminal(pergunta)
        except (KeyboardInterrupt, EOFError):
            return False  # na dúvida, não
        if not isinstance(resposta, str):
            return False
        resposta = resposta.strip()
        aprovado = (
            resposta == esperado
            if definicao.risco == RISCO_IRREVERSIVEL
            else resposta.casefold() == esperado
        )
        if aprovado and not self._freio:
            self._aprovacoes.add(codigo)
            return True
        return False

    # --- execução -----------------------------------------------------------

    def _executar(self, definicao, args, codigo, precisa_aprovacao):
        if self._freio:
            return self._resultado(False, "recusada_freio", None,
                                   "Freio de emergência acionado.", codigo)
        if precisa_aprovacao:
            # O hash da ação que vai executar precisa ter sido aprovado. A
            # aprovação é consumida aqui: não pode ser usada de novo.
            if codigo != hash_acao(definicao.nome, args) or codigo not in self._aprovacoes:
                return self._resultado(False, "recusada_sem_aprovacao", None,
                                       "Esta ação exata não foi aprovada.", codigo)
            self._aprovacoes.discard(codigo)
        try:
            resultado = definicao.executar(**args)
        except Exception as erro:
            self._auditar_sem_falhar({"evento": "resultado", "hash": codigo,
                                      "ferramenta": definicao.nome,
                                      "resultado": f"erro: {type(erro).__name__}"})
            return self._resultado(False, "erro_execucao", None,
                                   f"A ferramenta falhou ({type(erro).__name__}).", codigo)
        self._auditar_sem_falhar({"evento": "resultado", "hash": codigo,
                                  "ferramenta": definicao.nome, "resultado": "ok"})
        return self._resultado(True, "executada", resultado, None, codigo)

    # --- auditoria -------------------------------------------------------------

    def _auditar(self, registro):
        """Uma linha JSON por evento, sempre em modo de acréscimo ('a')."""
        linha = json.dumps({"hora": _agora(), **registro}, ensure_ascii=False,
                           separators=(",", ":"))
        with open(self._arquivo_auditoria, "a", encoding="utf-8") as arquivo:
            arquivo.write(linha + "\n")

    def _auditar_sem_falhar(self, registro):
        try:
            self._auditar(registro)
        except OSError:
            self._escrever("⚠️ Não consegui gravar a auditoria deste evento.")

    def _recusar(self, decisao, ferramenta, codigo, motivo, erro, args=None):
        registro = {"evento": "decisao", "decisao": decisao,
                    "ferramenta": _texto_seguro(ferramenta, 100), "motivo": motivo}
        if codigo:
            registro["hash"] = codigo
        if args is not None:
            registro["argumentos"] = mascarar(args)
        self._auditar_sem_falhar(registro)
        return self._resultado(False, decisao, None, erro, codigo)

    @staticmethod
    def _resultado(executada, decisao, resultado, erro, codigo):
        return {"executada": executada, "decisao": decisao,
                "resultado": resultado, "erro": erro, "hash": codigo}
