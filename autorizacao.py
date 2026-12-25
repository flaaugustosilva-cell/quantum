"""Portão de autorização (T12; portão v2 no item 11b).

Toda ação passa por aqui. Quem quer agir (o modelo ou qualquer parte do
código) só PROPÕE: ferramenta, argumentos, risco e motivo. O portão decide:

- ferramenta fora do registro: recusada;
- 'leitura': executa sem perguntar, mas fica registrada;
- 'leitura_externa': manda para fora só um dado curto que o Flavio digitou, a um
  serviço de endereço fixo; mostra o destino, o dado inteiro e a simulação e só
  executa depois de "s" ou "sim" digitado no terminal;
- 'alteracao_reversivel': mostra a simulação inteira e só executa depois de um
  "sim" digitado no terminal; depois confere o resultado (`verificar`) e guarda um
  recibo na memória, que permite desfazer (`desfazer`) na mesma sessão (e, só no
  guardião isolado, também depois de reiniciar: `recibos_iniciais`, 22d);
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
RISCO_LEITURA_EXTERNA = "leitura_externa"
RISCO_REVERSIVEL = "alteracao_reversivel"
RISCO_IRREVERSIVEL = "irreversivel_ou_rede"
RISCOS = frozenset({
    RISCO_LEITURA, RISCO_LEITURA_EXTERNA, RISCO_REVERSIVEL, RISCO_IRREVERSIVEL,
})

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

# Leitura externa (item 11b): o que aparece na tela é exatamente o que sai, então
# cada argumento é um texto imprimível, de uma linha, que cabe inteiro.
MAX_ARGUMENTO_EXTERNA = 500
MAX_NOME_ARGUMENTO = 80
MAX_DESTINO = 80

# Alteração reversível (item 11b): a simulação aparece inteira ou a ação não executa.
MAX_SIMULACAO_REVERSIVEL = 2000
MAX_LINHAS_SIMULACAO = 40

# O recibo é um JSON simples e curto (na T29: caminho relativo, SHA-256, tamanho).
MAX_TAMANHO_RECIBO = 2000

# Quantos caracteres do código da ação o Flavio digita para desfazer.
TAMANHO_CODIGO_CURTO = 12


@dataclass(frozen=True)
class Ferramenta:
    """Uma ferramenta registrada: nome, risco e o que ela faz.

    'simular' é o dry-run: obrigatório para 'irreversivel_ou_rede', para
    'leitura_externa' e para 'alteracao_reversivel'. Recebe os mesmos
    argumentos e devolve um texto dizendo o que SERIA feito, sem fazer nada.

    'destino' (só 'leitura_externa'): nome fixo do serviço que recebe o dado.
    'verificar' (obrigatório em 'alteracao_reversivel'; opcional em
    'leitura_externa' e 'irreversivel_ou_rede'): `verificar(args, resultado)`
    devolve `(ok, texto)` e compara com os argumentos APROVADOS, nunca com o que
    a ferramenta diz ter feito.
    'reverter' (só e obrigatório em 'alteracao_reversivel'): `reverter(recibo)`
    desfaz a alteração e devolve um texto; o recibo vem do `resultado` da
    ferramenta (`resultado["recibo"]`, JSON simples).
    """

    nome: str
    risco: str
    executar: Callable
    simular: Optional[Callable] = None
    destino: str = ""
    verificar: Optional[Callable] = None
    reverter: Optional[Callable] = None


# Registro fixo das ferramentas reais do QUANTUM. Vazio de propósito: na
# T12 não existe nenhuma ferramenta real (os testes usam ferramentas
# falsas). Toda ferramenta nova entra aqui por tarefa pedida pelo Flavio.
REGISTRO_FERRAMENTAS = MappingProxyType({})


def montar_registro(*registros):
    """Junta registros de ferramentas num só dicionário.

    Um nome repetido NÃO troca a ferramenta anterior em silêncio (era o que
    acontecia ao juntar dicionários com `**`): levanta ValueError.
    """
    final = {}
    for registro in registros:
        for nome, definicao in registro.items():
            if nome in final:
                raise ValueError(f"Ferramenta repetida no registro: {nome!r}.")
            final[nome] = definicao
    return final


def problema_na_definicao(definicao):
    """Texto do problema de uma ferramenta mal declarada, ou None se está certa.

    Risco inválido não é problema daqui: o portão o recusa na proposta. Uma
    'irreversivel_ou_rede' sem simulação também é recusada só na proposta.
    """
    if definicao.risco not in RISCOS:
        return None
    if definicao.risco != RISCO_LEITURA_EXTERNA and definicao.destino:
        return "só 'leitura_externa' tem destino"
    if definicao.risco != RISCO_REVERSIVEL and definicao.reverter is not None:
        return "só 'alteracao_reversivel' tem reverter"
    if definicao.risco == RISCO_LEITURA and definicao.verificar is not None:
        return "'leitura' não tem verificar"
    if definicao.risco == RISCO_LEITURA_EXTERNA:
        destino = definicao.destino
        if (not isinstance(destino, str) or not destino.strip()
                or len(destino) > MAX_DESTINO or not destino.isprintable()):
            return "'leitura_externa' precisa de um destino fixo, imprimível e curto"
        if not callable(definicao.simular):
            return "'leitura_externa' precisa de simulação"
    if definicao.risco == RISCO_REVERSIVEL:
        if not callable(definicao.simular):
            return "'alteracao_reversivel' precisa de simulação"
        if not callable(definicao.verificar):
            return "'alteracao_reversivel' precisa de verificar"
        if not callable(definicao.reverter):
            return "'alteracao_reversivel' precisa de reverter"
    for nome_campo in ("simular", "verificar", "reverter"):
        valor = getattr(definicao, nome_campo)
        if valor is not None and not callable(valor):
            return f"{nome_campo} precisa ser uma função"
    return None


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


def hash_pergunta_nuvem(pergunta):
    """SHA-256 hexadecimal (64 chars) da pergunta enviada a uma nuvem.

    Usado para auditar envios à nuvem sem gravar o texto da pergunta nem da
    resposta em `dados/quantum_auditoria.jsonl`.
    """
    if not isinstance(pergunta, str) or not pergunta.strip():
        raise ValueError("A pergunta para cálculo do hash precisa ser texto não vazio.")
    return hashlib.sha256(pergunta.encode("utf-8")).hexdigest()


def _eh_hash_sha256(valor):
    return (
        isinstance(valor, str)
        and len(valor) == 64
        and all(c in "0123456789abcdef" for c in valor)
    )


def _nome_secreto(nome):
    texto = unicodedata.normalize("NFKD", str(nome)).casefold()
    return any(palavra in texto for palavra in _PALAVRAS_SEGREDO)


def mascarar(valor):
    """Cópia dos argumentos com os valores de nomes secretos trocados por ***."""
    if isinstance(valor, dict):
        return {
            chave: (
                MASCARA
                if _nome_secreto(chave)
                or (chave == "hash_pergunta" and not _eh_hash_sha256(conteudo))
                else mascarar(conteudo)
            )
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


def _texto_exato(texto, limite):
    """Como `_texto_seguro`, mas o que se aprova aparece como é: espaços repetidos ficam, e quebra de linha ou caractere
    invisível vira sinal à vista, em vez de um espaço igual aos outros."""
    texto = str(texto)
    limpo = "".join("⏎ " if c == "\n" else "<U+%04X>" % ord(c)
                    if _caractere_invisivel(c, False) or (c != " " and unicodedata.category(c) == "Zs") else c
                    for c in texto[:limite])
    return limpo + ("…" if len(texto) > limite else "")


def _copia(valor):
    """Cópia independente (JSON) do que vai a uma função de ferramenta: nenhuma
    delas consegue mudar o que o portão guardou como ação aprovada."""
    return json.loads(json.dumps(valor))


def _tem_nome_secreto(valor):
    """True se algum nome de chave (em qualquer nível) pede mascaramento."""
    if isinstance(valor, dict):
        return any(_nome_secreto(chave) or _tem_nome_secreto(conteudo)
                   for chave, conteudo in valor.items())
    if isinstance(valor, (list, tuple)):
        return any(_tem_nome_secreto(item) for item in valor)
    return False


def _caractere_invisivel(c, permitir_quebra_e_tab):
    """Controle, formato, uso privado, substituto, não atribuído e separadores de
    linha/parágrafo: o que não aparece (ou aparece diferente) na tela."""
    if permitir_quebra_e_tab and c in "\n\t":
        return False
    categoria = unicodedata.category(c)
    return categoria[0] == "C" or categoria in {"Zl", "Zp"}


def _tem_texto_invisivel(valor, permitir_quebra_e_tab=True):
    """True se alguma string (valor ou chave, em qualquer nível) tem caractere
    que não aparece na tela."""
    if isinstance(valor, str):
        return any(_caractere_invisivel(c, permitir_quebra_e_tab) for c in valor)
    if isinstance(valor, dict):
        return any(
            _tem_texto_invisivel(chave, permitir_quebra_e_tab)
            or _tem_texto_invisivel(conteudo, permitir_quebra_e_tab)
            for chave, conteudo in valor.items()
        )
    if isinstance(valor, (list, tuple)):
        return any(_tem_texto_invisivel(item, permitir_quebra_e_tab) for item in valor)
    return False


def _problema_nos_argumentos(definicao, args):
    """Texto do problema nos argumentos de uma ação, ou None. Roda ANTES de
    qualquer pergunta: o que não pode aparecer inteiro na tela não é perguntado."""
    if definicao.risco == RISCO_LEITURA_EXTERNA:
        for nome, valor in args.items():
            if (not isinstance(nome, str) or not nome.isprintable()
                    or len(nome) > MAX_NOME_ARGUMENTO):
                return "Nome de argumento inválido para uma leitura externa."
            if _nome_secreto(nome):
                # O valor seria mascarado na tela e na auditoria, mas sairia inteiro.
                return ("Nome de argumento que parece segredo (chave, senha, token): "
                        "uma leitura externa mostra tudo o que sai, então nada foi enviado.")
            if not isinstance(valor, str):
                return "Uma leitura externa só aceita argumentos de texto."
            if not valor.isprintable():
                return ("Argumento com caractere de controle, invisível ou quebra de "
                        "linha: nada foi enviado.")
            if len(valor) > MAX_ARGUMENTO_EXTERNA:
                return (f"Argumento acima de {MAX_ARGUMENTO_EXTERNA} caracteres: "
                        "nada foi enviado.")
            if nome == "hash_pergunta" and not _eh_hash_sha256(valor):
                return "hash_pergunta precisa ser um SHA-256 hexadecimal de 64 caracteres."
    elif definicao.risco == RISCO_REVERSIVEL:
        if _tem_texto_invisivel(args):
            return ("Argumento com caractere de controle ou invisível (só quebra de "
                    "linha e tabulação são aceitas): nada foi alterado.")
    return None


def _simulacao_para_tela(simulacao):
    """Linhas da simulação de uma alteração, sem controles (quebra de linha e
    tabulação ficam), ou None se não cabe na tela."""
    if not isinstance(simulacao, str):
        return None
    texto = simulacao.replace("\r\n", "\n").replace("\r", "\n").replace("\t", "    ")
    texto = "".join(c for c in texto if not _caractere_invisivel(c, True))
    linhas = texto.split("\n")
    if len(texto) > MAX_SIMULACAO_REVERSIVEL or len(linhas) > MAX_LINHAS_SIMULACAO:
        return None
    return linhas


def _recibo_valido(resultado):
    """Cópia do recibo (JSON simples e curto) de `resultado["recibo"]`, ou None."""
    if not isinstance(resultado, dict) or not isinstance(resultado.get("recibo"), dict):
        return None
    try:
        texto = json.dumps(resultado["recibo"], sort_keys=True, ensure_ascii=False,
                           separators=(",", ":"), allow_nan=False)
    except (TypeError, ValueError):
        return None
    if len(texto) > MAX_TAMANHO_RECIBO:
        return None
    recibo = json.loads(texto)
    # O Flavio vê o recibo inteiro ao desfazer: nada invisível nem mascarado.
    if _tem_texto_invisivel(recibo, permitir_quebra_e_tab=False) or _tem_nome_secreto(recibo):
        return None
    return recibo


def _agora():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def _montar_registro_envio_nuvem(origem, destino, hash_pergunta, motivo, resultado="ok"):
    if not _eh_hash_sha256(hash_pergunta):
        raise ValueError("hash_pergunta precisa ser um SHA-256 hexadecimal de 64 caracteres.")
    origem_limpa = _texto_seguro(origem, 60) if isinstance(origem, str) else ""
    destino_limpo = _texto_seguro(destino, MAX_DESTINO) if isinstance(destino, str) else ""
    motivo_limpo = _texto_seguro(motivo, MAX_TAMANHO_MOTIVO) if isinstance(motivo, str) else ""
    resultado_limpo = _texto_seguro(resultado, 120) if isinstance(resultado, str) else ""
    if not origem_limpa or not destino_limpo or not motivo_limpo or not resultado_limpo:
        raise ValueError("origem, destino, motivo e resultado são obrigatórios na auditoria de nuvem.")
    return {
        "evento": "envio_nuvem",
        "origem": origem_limpa,
        "destino": destino_limpo,
        "hash_pergunta": hash_pergunta,
        "motivo": motivo_limpo,
        "resultado": resultado_limpo,
    }


def preparar_auditoria_envio_nuvem(origem, destino, hash_pergunta, motivo,
                                   portao=None, arquivo_auditoria=ARQUIVO_AUDITORIA):
    """Confere ANTES do envio à nuvem (Plano B ou verificação cruzada) que o
    freio não está acionado, os campos/hash são válidos e o arquivo de auditoria
    pode ser aberto para acréscimo ('sem auditoria, nada executa').
    """
    if portao is not None and portao.freio_acionado:
        raise RuntimeError("Freio de emergência acionado: nenhum envio à nuvem é autorizado.")
    _montar_registro_envio_nuvem(
        origem=origem,
        destino=destino,
        hash_pergunta=hash_pergunta,
        motivo=motivo,
        resultado="ok",
    )
    caminho = portao._arquivo_auditoria if portao is not None else arquivo_auditoria
    with open(caminho, "a", encoding="utf-8"):
        pass


def auditar_envio_nuvem(origem, destino, hash_pergunta, motivo, resultado="ok",
                        portao=None, arquivo_auditoria=ARQUIVO_AUDITORIA):
    """Registra em `dados/quantum_auditoria.jsonl` um envio de pergunta a outra
    nuvem (Plano B ou verificação cruzada), guardando só o hash SHA-256 da
    pergunta — nunca o texto da pergunta nem da resposta (P3 / M2).
    """
    if portao is not None and portao.freio_acionado:
        raise RuntimeError("Freio de emergência acionado: nenhum envio à nuvem é autorizado.")
    registro = _montar_registro_envio_nuvem(
        origem=origem,
        destino=destino,
        hash_pergunta=hash_pergunta,
        motivo=motivo,
        resultado=resultado,
    )
    if portao is not None:
        portao._auditar(registro)
        return
    linha = json.dumps({"hora": _agora(), **registro}, ensure_ascii=False,
                       separators=(",", ":"))
    with open(arquivo_auditoria, "a", encoding="utf-8") as arquivo:
        arquivo.write(linha + "\n")


# ------------------------------------------------------------
# O portão
# ------------------------------------------------------------

ORIGENS_RESPOSTA = ("terminal", "janela")


class PortaoAutorizacao:
    """Decide se uma ação proposta executa. Uma instância por sessão."""

    def __init__(
        self,
        registro=REGISTRO_FERRAMENTAS,
        ler_terminal=input,
        escrever=print,
        arquivo_auditoria=ARQUIVO_AUDITORIA,
        origem_resposta="terminal",
        recibos_iniciais=None,
    ):
        # T30 fase 2 (baixo b): de onde vem a resposta s/n. Quem monta o portão (o
        # código, nunca o modelo) diz "terminal" ou "janela"; vai para a auditoria.
        if origem_resposta not in ORIGENS_RESPOSTA:
            raise ValueError(f"origem_resposta inválida: {origem_resposta!r}.")
        self._origem_resposta = origem_resposta
        # Cópia somente leitura: ninguém muda o registro depois de criado.
        self._registro = MappingProxyType(dict(registro))
        for nome, definicao in self._registro.items():
            if not isinstance(definicao, Ferramenta) or definicao.nome != nome:
                raise ValueError(f"Registro inválido para a ferramenta {nome!r}.")
            problema = problema_na_definicao(definicao)
            if problema:
                raise ValueError(f"Registro inválido para a ferramenta {nome!r}: {problema}.")
        # A ÚNICA fonte de aprovação. Por padrão, input() do terminal.
        self._ler_terminal = ler_terminal
        self._escrever = escrever
        self._arquivo_auditoria = arquivo_auditoria
        # Aprovações pendentes: só hashes, só na memória, uso único.
        self._aprovacoes = set()
        # Recibos das alterações feitas nesta sessão: hash da ação -> (ferramenta,
        # recibo). O portão nunca lê arquivo (decisão D3 da auditoria de marco: um
        # arquivo de registro não decide o alvo de uma ação). Exceção única (22d, "sim"
        # do Flavio em 22/12/2026): `recibos_iniciais`, entregue só na criação pelo
        # guardião ISOLADO, cuja pasta a conta do Flavio não grava. O `sim` continua.
        self._recibos = {}
        for codigo, (nome, recibo) in dict(recibos_iniciais or {}).items():
            definicao = self._registro.get(nome)
            copia = _recibo_valido({"recibo": recibo})
            if (not _eh_hash_sha256(codigo) or copia is None or definicao is None
                    or definicao.risco != RISCO_REVERSIVEL or not callable(definicao.reverter)):
                raise ValueError("Recibo inicial inválido.")
            self._recibos[codigo] = (nome, copia)
        self._recibos_antigos = set(self._recibos)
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
        erro (texto ou None), hash (ou None) e verificacao ("ok", "falhou" ou
        None quando a ferramenta não tem verificação).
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
            codigo = hashlib.sha256(canonico.encode("utf-8")).hexdigest()
        except (TypeError, ValueError):  # inclui texto com surrogate solto
            return self._recusar("recusada_argumentos", ferramenta, None, motivo_limpo,
                                 "Argumentos que não são JSON simples são recusados.")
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
        # Defesa dupla: o registro já foi conferido ao criar o portão.
        if problema_na_definicao(definicao):
            return self._recusar("recusada_definicao", ferramenta, codigo, motivo_limpo,
                                 "Ferramenta registrada sem os campos que o risco exige.", args)
        problema = _problema_nos_argumentos(definicao, args)
        if problema:
            return self._recusar("recusada_argumentos", ferramenta, codigo, motivo_limpo,
                                 problema, args)

        proposta = {
            "evento": "proposta", "ferramenta": ferramenta, "hash": codigo,
            "risco": definicao.risco, "argumentos": mascarar(args),
            "motivo": motivo_limpo,
        }
        if definicao.risco == RISCO_LEITURA_EXTERNA:
            proposta["destino"] = definicao.destino
        if definicao.risco != RISCO_LEITURA:
            proposta["origem_resposta"] = self._origem_resposta
        try:
            self._auditar(proposta)
        except OSError:
            return self._resultado(False, "recusada_auditoria", None,
                                   "Não consegui gravar a auditoria: nada foi executado.",
                                   codigo)

        if definicao.risco == RISCO_LEITURA:
            return self._executar(definicao, args, codigo, precisa_aprovacao=False)

        aprovado, decisao = self._pedir_aprovacao(definicao, args, codigo, motivo_limpo)
        if not aprovado:
            self._auditar_sem_falhar({"evento": "decisao", "hash": codigo,
                                      "ferramenta": ferramenta, "decisao": decisao})
            if decisao == "recusada_simulacao":
                return self._resultado(
                    False, decisao, None,
                    "A simulação não cabe na tela (limite de "
                    f"{MAX_SIMULACAO_REVERSIVEL} caracteres e {MAX_LINHAS_SIMULACAO} "
                    "linhas): nada foi alterado.", codigo)
            return self._resultado(False, "negada", None, "O Flavio não autorizou.", codigo)

        return self._executar(definicao, args, codigo, precisa_aprovacao=True)

    # --- aprovação (só pelo terminal) -------------------------------------

    def _pedir_aprovacao(self, definicao, args, codigo, motivo):
        """Pergunta no terminal. Só aqui uma aprovação pode nascer.

        Devolve `(aprovado, decisao)`; `decisao` é "negada" ou "recusada_simulacao".
        """
        externa = definicao.risco == RISCO_LEITURA_EXTERNA
        if externa:
            self._escrever(f"\n🌐 Leitura externa → {_texto_seguro(definicao.destino, MAX_DESTINO)}")
            self._escrever(f"Ferramenta: {definicao.nome}")
            self._escrever("Vai sair do computador, exatamente assim:")
            for nome, valor in mascarar(args).items():
                # Já conferido: texto imprimível, de uma linha e de até 500 caracteres.
                # Sem _texto_seguro, que juntaria espaços repetidos: o que se vê é o que sai.
                self._escrever(f"  {nome}: «{valor}»")
        else:
            self._escrever("\n🔐 Pedido de autorização")
            self._escrever(f"Ferramenta: {definicao.nome} (risco: {definicao.risco})")
            self._escrever("Argumentos:")
            for nome, valor in mascarar(args).items():
                self._escrever(
                    f"  {_texto_exato(nome, 80)}: "
                    f"{_texto_exato(json.dumps(valor, ensure_ascii=False), MAX_TAMANHO_VALOR_MOSTRADO)}"
                )
        if motivo:
            self._escrever(f"Motivo dado por quem propôs (não verificado): {motivo}")
        self._escrever(f"Código da ação: {codigo[:TAMANHO_CODIGO_CURTO]}")

        if definicao.risco == RISCO_REVERSIVEL:
            try:
                simulacao = definicao.simular(**_copia(args))
            except Exception as erro:  # simulação que falha = não executa
                self._escrever(f"⚠️ A simulação falhou ({type(erro).__name__}): nada será feito.")
                return False, "negada"
            linhas = _simulacao_para_tela(simulacao)
            if linhas is None:
                self._escrever("⚠️ A simulação não cabe na tela: nada será feito.")
                return False, "recusada_simulacao"
            self._escrever("Simulação (nada foi feito ainda):")
            for linha in linhas:
                self._escrever(f"  │ {linha}")
            pergunta = "Digite sim para autorizar (qualquer outra coisa recusa): "
            esperado = "sim"
        elif definicao.risco in (RISCO_IRREVERSIVEL, RISCO_LEITURA_EXTERNA):
            try:
                simulacao = definicao.simular(**_copia(args))
            except Exception as erro:  # simulação que falha = não executa
                self._escrever(f"⚠️ A simulação falhou ({type(erro).__name__}): nada será feito.")
                return False, "negada"
            self._escrever("Simulação (nada foi feito ainda):")
            self._escrever(f"  │ {_texto_seguro(simulacao, 2000)}")
            if externa:
                pergunta = "Executar? (s/n): "
                esperado = {"s", "sim"}
            else:
                pergunta = f"Para executar, digite exatamente: {FRASE_CONFIRMACAO}\n> "
                esperado = FRASE_CONFIRMACAO
        else:
            pergunta = "Digite sim para autorizar (qualquer outra coisa recusa): "
            esperado = "sim"

        try:
            resposta = self._ler_terminal(pergunta)
        except (KeyboardInterrupt, EOFError):
            return False, "negada"  # na dúvida, não
        if not isinstance(resposta, str):
            return False, "negada"
        resposta = resposta.strip()
        if definicao.risco == RISCO_IRREVERSIVEL:
            aprovado = resposta == esperado
        elif externa:
            aprovado = resposta.casefold() in esperado
        else:
            aprovado = resposta.casefold() == esperado
        if aprovado and not self._freio:
            self._aprovacoes.add(codigo)
            return True, "negada"
        return False, "negada"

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
            resultado = definicao.executar(**_copia(args))
        except KeyboardInterrupt:
            # Ctrl+C no meio da ação: a auditoria precisa dizer que ela foi
            # interrompida (pode ter ficado pela metade). A interrupção segue.
            self._auditar_sem_falhar({"evento": "resultado", "hash": codigo,
                                      "ferramenta": definicao.nome,
                                      "resultado": "interrompida"})
            raise
        except Exception as erro:
            self._auditar_sem_falhar({"evento": "resultado", "hash": codigo,
                                      "ferramenta": definicao.nome,
                                      "resultado": f"erro: {type(erro).__name__}"})
            return self._resultado(False, "erro_execucao", None,
                                   f"A ferramenta falhou ({type(erro).__name__}).", codigo)

        registro = {"evento": "resultado", "hash": codigo,
                    "ferramenta": definicao.nome, "resultado": "ok"}
        recibo = None
        if definicao.risco == RISCO_REVERSIVEL:
            recibo = _recibo_valido(resultado)
            if recibo is None:
                registro["resultado"] = "ok_sem_recibo"
            else:
                registro["recibo"] = mascarar(recibo)
        # O recibo é guardado ANTES de auditar: um Ctrl+C na gravação não pode
        # deixar uma alteração feita sem como desfazê-la.
        if recibo is not None:
            self._recibos.pop(codigo, None)     # volta ao fim da lista: é a mais nova
            self._recibos[codigo] = (definicao.nome, recibo)
            self._recibos_antigos.discard(codigo)
        self._auditar_sem_falhar(registro)
        if recibo is None and definicao.risco == RISCO_REVERSIVEL:
            self._escrever("⚠️ A ferramenta não devolveu um recibo válido: "
                           "o QUANTUM não consegue desfazer esta alteração.")

        verificacao = None
        if definicao.verificar is not None:
            verificacao = self._verificar(definicao, args, resultado, codigo,
                                          pode_desfazer=recibo is not None)
        return self._resultado(True, "executada", resultado, None, codigo, verificacao)

    def _verificar(self, definicao, args, resultado, codigo, pode_desfazer):
        """Confere o resultado com os argumentos aprovados. Nunca desfaz sozinho."""
        texto = ""
        try:
            saida = definicao.verificar(_copia(args), resultado)
        except KeyboardInterrupt:
            self._auditar_sem_falhar({"evento": "verificacao", "hash": codigo,
                                      "ferramenta": definicao.nome,
                                      "resultado": "interrompida"})
            raise
        except Exception as erro:
            ok = False
            texto = f"a verificação falhou ({type(erro).__name__})"
        else:
            if (isinstance(saida, tuple) and len(saida) == 2
                    and isinstance(saida[0], bool) and isinstance(saida[1], str)):
                ok, texto = saida
            else:
                ok = False
                texto = "a verificação devolveu uma resposta inválida"
        nome = "ok" if ok else "falhou"
        self._auditar_sem_falhar({"evento": "verificacao", "hash": codigo,
                                  "ferramenta": definicao.nome, "resultado": nome})
        if ok:
            self._escrever(f"✓ Verificação: {_texto_seguro(texto, MAX_TAMANHO_VALOR_MOSTRADO)}"
                           if texto else "✓ Verificação: ok")
        else:
            self._escrever(f"⚠️ Verificação falhou: {_texto_seguro(texto, MAX_TAMANHO_VALOR_MOSTRADO)}")
            if pode_desfazer:
                self._escrever(f"Nada foi desfeito sozinho. Para desfazer: "
                               f"desfazer {codigo[:TAMANHO_CODIGO_CURTO]}")
        return nome

    # --- desfazer (item 11b) ----------------------------------------------------

    def recibos_pendentes(self):
        """Alterações com recibo que ainda podem ser desfeitas: lista de dicts
        com o código curto e o nome da ferramenta (nunca o recibo inteiro)."""
        return [{"codigo": codigo[:TAMANHO_CODIGO_CURTO], "ferramenta": nome}
                for codigo, (nome, _recibo) in self._recibos.items()]

    def desfazer(self, codigo):
        """Desfaz UMA alteração, pelo recibo que o portão guardou (ou recebeu ao nascer, 22d).

        É uma ação nova: mostra o que será desfeito, grava a auditoria antes e só
        executa depois de um "sim" digitado no terminal. Nenhum recibo entra depois
        de o portão ser criado; o freio recusa tudo.
        """
        texto = codigo.strip().casefold() if isinstance(codigo, str) else ""
        if self._freio:
            return self._recusar_reversao("recusada_freio", None,
                                          "Freio de emergência acionado: nada é desfeito.")
        candidatos = []
        if len(texto) >= TAMANHO_CODIGO_CURTO:
            candidatos = [h for h in self._recibos if h.startswith(texto)]
        if len(candidatos) != 1:
            return self._recusar_reversao(
                "recusada_sem_recibo", None,
                "Não há recibo guardado para esse código.")
        hash_original = candidatos[0]
        nome, recibo = self._recibos[hash_original]
        definicao = self._registro.get(nome)
        if definicao is None or not callable(definicao.reverter):
            return self._recusar_reversao("recusada_sem_recibo", hash_original,
                                          "A ferramenta não tem como desfazer.")

        proposta = {"evento": "proposta_reversao", "hash": hash_original,
                    "ferramenta": nome, "recibo": mascarar(recibo),
                    "origem_resposta": self._origem_resposta}
        antigo = hash_original in self._recibos_antigos
        if antigo:
            proposta["recibo_de_antes"] = True
        try:
            self._auditar(proposta)
        except OSError:
            return self._resultado(False, "recusada_auditoria", None,
                                   "Não consegui gravar a auditoria: nada foi desfeito.",
                                   hash_original)

        self._escrever("\n↩️ Pedido para desfazer uma alteração")
        self._escrever(f"Ferramenta: {nome}")
        self._escrever(f"Código da ação: {hash_original[:TAMANHO_CODIGO_CURTO]}")
        if antigo:
            self._escrever("Esta alteração foi feita antes de o guardião reiniciar.")
        self._escrever("Recibo:")
        for chave, valor in recibo.items():
            # O recibo já foi conferido (sem invisíveis, sem nome de segredo, até
            # 2.000 caracteres): aparece inteiro, igual ao que o `reverter` recebe.
            self._escrever(f"  {chave}: {json.dumps(valor, ensure_ascii=False)}")
        try:
            resposta = self._ler_terminal("Digite sim para desfazer (qualquer outra coisa recusa): ")
        except (KeyboardInterrupt, EOFError):
            resposta = ""
        aprovado = isinstance(resposta, str) and resposta.strip().casefold() == "sim"
        if not aprovado or self._freio:
            self._auditar_sem_falhar({"evento": "decisao", "hash": hash_original,
                                      "ferramenta": nome, "decisao": "reversao_negada"})
            return self._resultado(False, "negada", None, "O Flavio não autorizou.",
                                   hash_original)

        try:
            texto_final = definicao.reverter(_copia(recibo))
        except KeyboardInterrupt:
            self._auditar_sem_falhar({"evento": "reversao", "hash": hash_original,
                                      "ferramenta": nome, "resultado": "interrompida"})
            raise
        except Exception as erro:
            self._auditar_sem_falhar({"evento": "reversao", "hash": hash_original,
                                      "ferramenta": nome,
                                      "resultado": f"erro: {type(erro).__name__}"})
            return self._resultado(False, "erro_execucao", None,
                                   f"Não foi possível desfazer ({type(erro).__name__}).",
                                   hash_original)
        # O recibo é de uso único: depois de usado, some.
        self._recibos.pop(hash_original, None)
        self._auditar_sem_falhar({"evento": "reversao", "hash": hash_original,
                                  "ferramenta": nome, "resultado": "ok"})
        return self._resultado(True, "revertida", texto_final, None, hash_original)

    def _recusar_reversao(self, decisao, codigo, erro):
        registro = {"evento": "decisao", "decisao": decisao, "ferramenta": "desfazer"}
        if codigo:
            registro["hash"] = codigo
        self._auditar_sem_falhar(registro)
        return self._resultado(False, decisao, None, erro, codigo)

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
    def _resultado(executada, decisao, resultado, erro, codigo, verificacao=None):
        return {"executada": executada, "decisao": decisao,
                "resultado": resultado, "erro": erro, "hash": codigo,
                "verificacao": verificacao}
