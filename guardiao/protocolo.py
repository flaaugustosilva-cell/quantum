"""Protocolo entre o agente e o guardião independente (Etapa 02.2, pacote 02.2a).

Só formato e validação: este módulo não abre conexão, não lê nem grava arquivo, não executa nada e
importa só a biblioteca padrão. O servidor (02.2c) e o cliente PortaGuardiao (02.2d) usam estas
funções dos dois lados do pipe local.

Regras (docs/etapa02_2_guardiao.md, seções 3.3 a 3.5):
- Só bytes JSON em UTF-8 (nada de pickle): `codificar` e `decodificar`. NaN, Infinity, chave
  repetida, texto que não é UTF-8 e mensagem maior que MAX_MENSAGEM são recusados.
- Cada tipo de mensagem tem uma lista FECHADA de campos, com tipo e tamanho. Campo a mais, campo
  faltando ou tipo errado: `MensagemInvalida`, e nada é executado.
- Toda mensagem leva a sessão (aleatória por conexão) e um contador estritamente crescente:
  `Sequencia` recusa repetição, mensagem fora de ordem e mensagem de outra sessão.
"""

import hashlib
import json
import re
import secrets
import unicodedata

VERSAO = "qg/3"                    # qg/2 (02.2e): `aprovar` e `resposta`; qg/3 (22i): `celular`, `do_celular` e `mostrar`
MAX_MENSAGEM = 256 * 1024          # bytes; acima disso a conexão é encerrada e auditada
MAX_TEXTO = 8000                   # caracteres de um texto livre (motivo, argumento)
MAX_NOME = 64                      # nome de ferramenta, chave de argumento, código
MAX_ARGUMENTOS = 32
MAX_CONTADOR = 2 ** 53 - 1         # inteiro exato em qualquer leitor de JSON

MAX_ELEMENTOS = 200                # itens num resultado estruturado (objeto ou lista)
MAX_PROFUNDIDADE = 3

_ID = re.compile(r"^[0-9a-f]{32}$")
_NOME = re.compile(r"^[a-z][a-z0-9_]{0,63}$")
_HASH = re.compile(r"^[0-9a-f]{64}$")
# Código de recibo do portão: SHA-256 em hexadecimal, inteiro (64) ou curto (12, TAMANHO_CODIGO_CURTO).
_CODIGO = re.compile(r"^[0-9a-f]{12,64}$")
_ASSINATURA = re.compile(r"^[A-Za-z0-9_-]{86}$")      # r + s (64 bytes) em base64url

# Pedidos do agente ao guardião.
PEDIDOS = ("ola", "propor", "desfazer", "consultar", "recibos", "freio", "aprovar", "do_celular", "mostrar")
# Respostas do guardião ao agente.
RESPOSTAS = ("pronto", "resultado", "lista_recibos", "erro", "resposta", "celular")
MAX_CELULAR = 64 * 1024            # caracteres do pedido que vai ao celular (celular.MAX_CORPO é menor)
MAX_RESPOSTA = 200                 # caracteres do que o Flavio digita no terminal do guardião

# Estados de execução do contrato 2 da porta (porta_acao.py).
ESTADOS = ("nao_iniciada", "concluida", "parcial", "indeterminada")
# Decisões que o portão (autorizacao.py) e a porta (porta_acao.py) devolvem: lista fechada.
DECISOES = ("executada", "revertida", "negada", "erro_execucao", "interrompida", "reversao_negada",
            "resultado_indeterminado", "recusada_falha_porta", "recusada_argumentos", "recusada_auditoria",
            "recusada_definicao", "recusada_desconhecida", "recusada_freio", "recusada_risco",
            "recusada_sem_aprovacao", "recusada_sem_dry_run", "recusada_sem_recibo", "recusada_simulacao")
VERIFICACOES = ("ok", "falhou")
# Riscos do registro de ferramentas (autorizacao.RISCOS); None = vale o risco do registro.
RISCOS = ("leitura", "leitura_externa", "alteracao_reversivel", "irreversivel_ou_rede")
# Erros que o guardião pode devolver (lista fechada; o texto para a tela é montado do lado do agente).
ERROS = ("mensagem_invalida", "sessao_errada", "fora_de_ordem", "ferramenta_desconhecida",
         "freio_acionado", "desconhecido_id", "versao_incompativel", "ocupado")
# Efeitos que uma proposta declara: o guardião decide sobre cada um (leitura, processamento, transmissão).
PROCESSA = ("nenhum", "local", "nuvem")


class MensagemInvalida(ValueError):
    """Mensagem que não segue o protocolo. O texto nunca contém o conteúdo recebido."""


def hash_texto(texto):
    """SHA-256 (hexadecimal) do texto em UTF-8: prende a resposta do guardião à pergunta que ele mostrou."""
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def nova_sessao():
    """Identificador aleatório de uma conexão (128 bits em hexadecimal)."""
    return secrets.token_hex(16)


def novo_id():
    """Identificador aleatório de um pedido; o resultado fica guardado por ele (sem repetir a ação)."""
    return secrets.token_hex(16)


# ---------------------------------------------------------------- bytes <-> objeto

def _recusar_constante(nome):
    raise MensagemInvalida("número especial (%s) não é aceito" % ("NaN/Infinity" if nome else "?"))


def _sem_chave_repetida(pares):
    vistas = {}
    for chave, valor in pares:
        if chave in vistas:
            raise MensagemInvalida("chave repetida")
        vistas[chave] = valor
    return vistas


def codificar(mensagem):
    """Objeto validado -> bytes JSON (UTF-8, ordem fixa). Valida antes de enviar."""
    validar(mensagem)
    dados = json.dumps(mensagem, ensure_ascii=False, allow_nan=False, sort_keys=True,
                       separators=(",", ":")).encode("utf-8")
    if len(dados) > MAX_MENSAGEM:
        raise MensagemInvalida("mensagem grande demais")
    return dados


def decodificar(dados):
    """Bytes recebidos -> mensagem validada. Qualquer desvio levanta MensagemInvalida."""
    if not isinstance(dados, (bytes, bytearray)):
        raise MensagemInvalida("a mensagem precisa ser bytes")
    if len(dados) > MAX_MENSAGEM:
        raise MensagemInvalida("mensagem grande demais")
    try:
        texto = bytes(dados).decode("utf-8")
    except UnicodeDecodeError:
        raise MensagemInvalida("a mensagem não é UTF-8") from None
    try:
        mensagem = json.loads(texto, parse_constant=_recusar_constante,
                              object_pairs_hook=_sem_chave_repetida)
    except MensagemInvalida:
        raise
    except (ValueError, RecursionError):
        raise MensagemInvalida("a mensagem não é JSON válido") from None
    validar(mensagem)
    return mensagem


# ---------------------------------------------------------------- validação por tipo

def _invisivel(c, quebra_e_tab):
    """Controle (inclui ESC/ANSI e \\r), formato (bidi), uso privado, substituto solto, não atribuído e
    separadores de linha: o que não aparece, ou aparece diferente, no terminal de aprovação. Mesmo
    critério de autorizacao._caractere_invisivel."""
    if quebra_e_tab and c in "\n\t":
        return False
    categoria = unicodedata.category(c)
    return categoria[0] == "C" or categoria in ("Zl", "Zp")


def _texto(valor, nome, maximo=MAX_TEXTO, vazio=False, quebra_e_tab=False):
    if not isinstance(valor, str):
        raise MensagemInvalida("%s deveria ser texto" % nome)
    if len(valor) > maximo or (not vazio and not valor):
        raise MensagemInvalida("%s com tamanho fora do limite" % nome)
    if any(_invisivel(c, quebra_e_tab) for c in valor):
        raise MensagemInvalida("%s contém caractere invisível ou de controle" % nome)


def _padrao(valor, nome, regex):
    if not isinstance(valor, str) or not regex.match(valor):
        raise MensagemInvalida("%s fora do formato" % nome)


def _inteiro(valor, nome, minimo=0, maximo=MAX_CONTADOR):
    # bool é subclasse de int em Python: precisa ser recusado à parte.
    if isinstance(valor, bool) or not isinstance(valor, int) or not minimo <= valor <= maximo:
        raise MensagemInvalida("%s deveria ser um inteiro entre %d e %d" % (nome, minimo, maximo))


def _escalar(valor, nome):
    """Valor de argumento: texto curto, inteiro, booleano ou nulo (sem listas nem objetos)."""
    if valor is None or isinstance(valor, bool):
        return
    if isinstance(valor, int):
        _inteiro(valor, nome, -MAX_CONTADOR, MAX_CONTADOR)
        return
    _texto(valor, nome, vazio=True, quebra_e_tab=True)


def _argumentos(valor):
    if not isinstance(valor, dict):
        raise MensagemInvalida("argumentos deveria ser um objeto")
    if len(valor) > MAX_ARGUMENTOS:
        raise MensagemInvalida("argumentos demais")
    for chave, item in valor.items():
        _padrao(chave, "nome de argumento", _NOME)
        _escalar(item, "argumento")


def _efeitos(valor):
    _campos(valor, {"le": bool, "processa": str, "transmite": (str, type(None))}, "efeitos")
    if valor["processa"] not in PROCESSA:
        raise MensagemInvalida("efeitos.processa fora da lista")
    if valor["transmite"] is not None:
        _texto(valor["transmite"], "efeitos.transmite", maximo=200)


def _valor_resultado(valor, nivel, contagem):
    """Resultado do executor: texto, número, booleano, nulo, ou objeto/lista pequenos (o criar_nota
    devolve {"caminho", "recibo": {...}}). Chaves no formato de nome; profundidade e tamanho limitados."""
    contagem[0] += 1
    if contagem[0] > MAX_ELEMENTOS:
        raise MensagemInvalida("dados.resultado grande demais")
    if isinstance(valor, dict):
        if nivel >= MAX_PROFUNDIDADE:
            raise MensagemInvalida("dados.resultado fundo demais")
        for chave, item in valor.items():
            _padrao(chave, "chave de dados.resultado", _NOME)
            _valor_resultado(item, nivel + 1, contagem)
    elif isinstance(valor, list):
        if nivel >= MAX_PROFUNDIDADE:
            raise MensagemInvalida("dados.resultado fundo demais")
        for item in valor:
            _valor_resultado(item, nivel + 1, contagem)
    elif isinstance(valor, str):
        _texto(valor, "dados.resultado", maximo=64 * 1024, vazio=True, quebra_e_tab=True)
    elif valor is None or isinstance(valor, bool):
        return
    elif isinstance(valor, int):
        _inteiro(valor, "dados.resultado", -MAX_CONTADOR, MAX_CONTADOR)
    else:
        raise MensagemInvalida("dados.resultado com tipo errado")


def _resultado(valor):
    """Os mesmos campos do contrato 2 da porta (porta_acao.PortaDeAcao.propor)."""
    campos = {"executada": bool, "decisao": str, "estado_execucao": str, "erro": (str, type(None)),
              "resultado": (str, bool, int, dict, list, type(None)), "hash": (str, type(None)),
              "verificacao": (str, type(None))}
    _campos(valor, campos, "dados")
    if valor["decisao"] not in DECISOES:
        raise MensagemInvalida("dados.decisao fora da lista")
    if valor["estado_execucao"] not in ESTADOS:
        raise MensagemInvalida("dados.estado_execucao fora da lista")
    if valor["executada"] and valor["estado_execucao"] == "nao_iniciada":
        raise MensagemInvalida("executada com estado nao_iniciada")
    if valor["verificacao"] is not None and valor["verificacao"] not in VERIFICACOES:
        raise MensagemInvalida("dados.verificacao fora da lista")
    if valor["erro"] is not None:
        _texto(valor["erro"], "dados.erro", maximo=8000, vazio=True, quebra_e_tab=True)
    _valor_resultado(valor["resultado"], 0, [0])
    if valor["hash"] is not None:
        _padrao(valor["hash"], "dados.hash", _HASH)


def _pendente(valor):
    """Item de recibos_pendentes (contrato 2): só o código curto e a ferramenta. O recibo inteiro
    (caminho, tamanho, SHA-256, D9) fica gravado na pasta do guardião e nunca volta ao agente."""
    _campos(valor, {"codigo": str, "ferramenta": str}, "recibo")
    _padrao(valor["codigo"], "recibo.codigo", _CODIGO)
    _padrao(valor["ferramenta"], "recibo.ferramenta", _NOME)


def _campos(valor, esperado, nome):
    """Lista fechada: exatamente os campos esperados, cada um do tipo certo."""
    if not isinstance(valor, dict):
        raise MensagemInvalida("%s deveria ser um objeto" % nome)
    if set(valor) != set(esperado):
        raise MensagemInvalida("%s com campos diferentes dos previstos" % nome)
    for campo, tipo in esperado.items():
        item = valor[campo]
        tipos = tipo if isinstance(tipo, tuple) else (tipo,)
        if isinstance(item, bool) and bool not in tipos:
            raise MensagemInvalida("%s.%s com tipo errado" % (nome, campo))
        if not isinstance(item, tipos):
            raise MensagemInvalida("%s.%s com tipo errado" % (nome, campo))


_COMUNS = {"v": str, "tipo": str, "sessao": str, "contador": int}
_POR_TIPO = {
    "ola": {"origem": str},
    "propor": {"id": str, "ferramenta": str, "argumentos": dict, "motivo": str, "efeitos": dict,
               "risco": (str, type(None))},
    "desfazer": {"id": str, "codigo": str},
    "consultar": {"id": str},
    "recibos": {},
    "freio": {},
    "aprovar": {"id": str, "ferramenta": str, "pergunta": str},
    "do_celular": {"id": str, "numero": str, "assinatura": (str, type(None))},     # None = recusado no celular
    "mostrar": {"id": str},                                                         # só faz a janela do guardião aparecer
    "celular": {"id": str, "corpo": (str, type(None))},                             # None = pedido retirado
    "pronto": {"guardiao": str},
    "resultado": {"id": str, "dados": dict},
    "lista_recibos": {"recibos": list},
    "erro": {"id": (str, type(None)), "erro": str},
    "resposta": {"id": str, "texto": str, "hash": str},
}


def validar(mensagem):
    """Confere uma mensagem já em objeto. Devolve o tipo; levanta MensagemInvalida se algo falhar."""
    if not isinstance(mensagem, dict):
        raise MensagemInvalida("a mensagem deveria ser um objeto")
    tipo = mensagem.get("tipo")
    if not isinstance(tipo, str) or tipo not in _POR_TIPO:
        raise MensagemInvalida("tipo de mensagem desconhecido")
    _campos(mensagem, dict(_COMUNS, **_POR_TIPO[tipo]), "mensagem")
    if mensagem["v"] != VERSAO:
        raise MensagemInvalida("versão do protocolo diferente")
    _padrao(mensagem["sessao"], "sessao", _ID)
    _inteiro(mensagem["contador"], "contador", 1)
    if "id" in mensagem and mensagem["id"] is not None:
        _padrao(mensagem["id"], "id", _ID)
    if tipo == "ola":
        _padrao(mensagem["origem"], "origem", _NOME)
    elif tipo == "propor":
        _padrao(mensagem["ferramenta"], "ferramenta", _NOME)
        _argumentos(mensagem["argumentos"])
        _texto(mensagem["motivo"], "motivo", vazio=True, quebra_e_tab=True)
        _efeitos(mensagem["efeitos"])
        if mensagem["risco"] is not None and mensagem["risco"] not in RISCOS:
            raise MensagemInvalida("risco fora da lista")
    elif tipo == "desfazer":
        _padrao(mensagem["codigo"], "codigo", _CODIGO)
    elif tipo == "aprovar":
        _padrao(mensagem["ferramenta"], "ferramenta", _NOME)
        _texto(mensagem["pergunta"], "pergunta", quebra_e_tab=True)
    elif tipo == "resposta":
        _texto(mensagem["texto"], "texto", maximo=MAX_RESPOSTA, vazio=True)
        _padrao(mensagem["hash"], "hash", _HASH)
    elif tipo == "do_celular":
        _padrao(mensagem["numero"], "numero", _ID)
        if mensagem["assinatura"] is not None:
            _padrao(mensagem["assinatura"], "assinatura", _ASSINATURA)
    elif tipo == "celular":
        if mensagem["corpo"] is not None:
            _texto(mensagem["corpo"], "corpo", maximo=MAX_CELULAR, quebra_e_tab=True)
    elif tipo == "pronto":
        _texto(mensagem["guardiao"], "guardiao", maximo=MAX_NOME)
    elif tipo == "resultado":
        _resultado(mensagem["dados"])
    elif tipo == "lista_recibos":
        if len(mensagem["recibos"]) > 1000:
            raise MensagemInvalida("recibos demais")
        for recibo in mensagem["recibos"]:
            _pendente(recibo)
    elif tipo == "erro":
        if mensagem["erro"] not in ERROS:
            raise MensagemInvalida("código de erro desconhecido")
    return tipo


def montar(tipo, sessao, contador, **campos):
    """Monta e valida uma mensagem (atalho para os dois lados)."""
    mensagem = dict(campos, v=VERSAO, tipo=tipo, sessao=sessao, contador=contador)
    validar(mensagem)
    return mensagem


# ---------------------------------------------------------------- sessão e contador

class Sequencia:
    """Confere sessão e contador de quem ENVIA: cada mensagem precisa ser da sessão certa e ter
    contador estritamente maior que o anterior. Repetição e mensagem fora de ordem são recusadas."""

    def __init__(self, sessao):
        _padrao(sessao, "sessao", _ID)
        self.sessao = sessao
        self.ultimo = 0

    def conferir(self, mensagem):
        """Devolve None se a mensagem pode seguir, ou o código de erro do protocolo."""
        if mensagem.get("sessao") != self.sessao:
            return "sessao_errada"
        contador = mensagem.get("contador")
        if isinstance(contador, bool) or not isinstance(contador, int) or contador <= self.ultimo:
            return "fora_de_ordem"
        self.ultimo = contador
        return None


class Contador:
    """Gera os contadores de quem envia (1, 2, 3...)."""

    def __init__(self):
        self.valor = 0

    def proximo(self):
        self.valor += 1
        if self.valor > MAX_CONTADOR:
            raise MensagemInvalida("contador esgotado: abra uma sessão nova")
        return self.valor
