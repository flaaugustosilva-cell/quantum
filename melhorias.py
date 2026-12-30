"""T28 (fase 3a): propostas de melhoria em linguagem natural, só na tela.

Arquivo que governa o sistema (D10 do desenho `docs/t28_autoaperfeicoamento.md`): decide o
que o QUANTUM lê do disco para se avaliar e o que o modelo local pode escrever na tela.

O que este módulo faz, nesta ordem:
1. lê SÓ os dois registros de metadados (`dados/quantum_casos.jsonl` e
   `dados/quantum_casos_rotas.jsonl`), com as cinco travas do `biblioteca.py` e a validação
   de cada linha pelo próprio módulo gravador (D1);
2. o CÓDIGO calcula um catálogo fixo de sinais (SA a SE) e escreve a evidência (D2);
3. se algum sinal disparar, UMA chamada ao modelo local fixo (`MODELO_MELHORIAS`) com
   instruções fixas e os sinais, sem nenhum dado do usuário (D3);
4. o código valida a resposta em JSON estrito e recusa o que cita número, código, link,
   moldura do programa, dado pessoal ou afrouxamento de trava (D4, D5, D8);
5. devolve um resultado que o `main.py` só MOSTRA (D7).

O que ele nunca faz: gravar em disco, abrir outro arquivo além dos dois registros, ler o
código, chamar a nuvem ou rede, criar comando, plano ou evento, mostrar o texto de uma linha
inválida. A proposta nunca é aplicada: quem implementa é uma tarefa pedida pelo Flavio.

A chamada ao modelo entra por `gerar` (o `main.py` passa o planejador local, que só fala com
o Ollama local e recusa modelo com `cloud` no nome). Este módulo não importa rede nem modelo.
"""

import datetime
import json
import os
import re
import stat
import unicodedata
from dataclasses import dataclass

import registro_casos
import registro_rotas
from autorizacao import RISCO_LEITURA, Ferramenta
from caminhos_dados import ancorar
from compreensao import (  # nomes privados: um teste falha se algum sumir (D4, item 7)
    FRASE_CONFIRMACAO,
    PADROES_EXECUCAO,
    _PADRAO_LINK_SEM_ESQUEMA,
    _PADRAO_MARCA_THINK,
    _PADRAO_URL,
    _PADROES_COMANDO,
    _compactar,
    normalizar_busca,
)
from limpeza_texto import PADRAO_ESCAPE_TERMINAL, caractere_perigoso
from privacidade import contem_dado_pessoal_nuvem, motivo_bloqueio_consulta_externa

NOME_FERRAMENTA = "propor_melhorias"
COMANDO = "propor melhorias"
TEXTO_COMANDO_EXATO = (
    "Para ver propostas baseadas nos registros, digite exatamente: propor melhorias"
)

# O modelo é SEMPRE o local medido (como o MODELO_PLANEJADOR). Nome com "cloud" é recusado
# pelo provedor local; um teste confere que esta constante não tem "cloud".
MODELO_MELHORIAS = "gemma4:e2b"
# Teto de saída da chamada (o planejador usa 400, pouco para 3 propostas de ~800 caracteres).
NUM_PREDICT_MELHORIAS = 900

JANELA_DIAS = 30
MIN_DENOMINADOR = 5
MIN_NUMERADOR = 2
# O disparo usa só inteiros: 5 * numerador >= denominador equivale a fração >= 20%.
MULTIPLICADOR_FRACAO = 5
POUCOS_CASOS = 10
MAX_PROPOSTAS = 3
LIMITE_HIPOTESE = 300
LIMITE_MELHORIA = 300
LIMITE_COMO_MEDIR = 200

LIMITE_ARQUIVO_BYTES = registro_casos.LIMITE_ARQUIVO_BYTES
LIMITE_LINHA_BYTES = registro_casos.LIMITE_LINHA_BYTES
_REPARSE_POINT = 0x400  # FILE_ATTRIBUTE_REPARSE_POINT (atalho/junção do Windows)

AVISO_REGISTRO_CHEIO = (
    "o registro chegou ao limite e parou de gravar; os sinais param de mudar"
)

# ------------------------------------------------------------
# Catálogo fechado: áreas, sinais e termos
# ------------------------------------------------------------

AREAS = {
    "pesquisa_web": ("pesquisa web", "busca na internet (o comando pesquisar)"),
    "wikipedia": ("wikipedia", "consulta à Wikipédia"),
    "artigos": ("artigos", "busca de artigos científicos"),
    "ler": ("leitura de página", "leitura do texto de uma página pelo link"),
    "analise_fonte": ("análise de fonte", "análise de uma fonte pelo modelo local"),
    "escolha_rota": (
        "escolha de rota",
        "escolha entre modelo local rápido, local inteligente e nuvem automática",
    ),
}

TEXTO_MARCA_GOVERNA = (
    "Esta área toca arquivo que governa o sistema: só por tarefa do Flavio, com revisão Opus."
)
TEXTO_MARCA_SEGURANCA = (
    "Toca em regra de segurança: só o Flavio pode pedir isso, numa tarefa com desenho e revisão Opus."
)
TEXTO_POUCOS_CASOS = "poucos casos: trate como pista, não como conclusão"
TEXTO_NADA_APLICADO = (
    "Nada foi aplicado. Para implementar, peça numa tarefa ao Claude Code ou ao Gemini."
)

_NOMES_ROTA = {
    "local_rapido": "local rápido",
    "local_inteligente": "local inteligente",
    "nuvem_automatica": "nuvem automática",
}
_LETRA_ROTA = {"local_rapido": "R", "local_inteligente": "I", "nuvem_automatica": "N"}
_TESTES_SB = (
    ("pesquisar", "SBP", "pesquisa_web", "pesquisas web"),
    ("wikipedia", "SBW", "wikipedia", "consultas à Wikipédia"),
    ("artigos", "SBA", "artigos", "buscas de artigos"),
    ("ler", "SBL", "ler", "leituras de página"),
)

ARQUIVO_CASOS_TELA = "quantum_casos.jsonl"
ARQUIVO_ROTAS_TELA = "quantum_casos_rotas.jsonl"


@dataclass(frozen=True)
class Sinal:
    """Um sinal que disparou. Tudo aqui é texto do código mais números contados."""

    id: str
    area: str
    rotulo: str     # vai ao modelo
    frase: str      # vai à tela; tem {n} e {d} no lugar dos números
    fonte: str
    numerador: int
    denominador: int

    def evidencia(self):
        return self.frase.format(n=self.numerador, d=self.denominador, dias=JANELA_DIAS)

    def poucos_casos(self):
        return self.denominador < POUCOS_CASOS


def dispara(numerador, denominador):
    """Regra única de disparo, só com inteiros (D2)."""
    return (
        denominador >= MIN_DENOMINADOR
        and numerador >= MIN_NUMERADOR
        and MULTIPLICADOR_FRACAO * numerador >= denominador
    )


# ------------------------------------------------------------
# Leitura dos dois registros (D1)
# ------------------------------------------------------------

class _Recusa(Exception):
    def __init__(self, motivo):
        super().__init__(motivo)
        self.motivo = motivo


def _eh_reparse(info):
    return bool(getattr(info, "st_file_attributes", 0) & _REPARSE_POINT)


def _consultar(caminho):
    """A única consulta de `lstat` (os testes espionam esta função)."""
    return os.lstat(caminho)


def _abrir_e_ler(caminho, info):
    """A única abertura de arquivo (os testes espionam esta função).

    Abre só para leitura e nunca lê o que não for o mesmo arquivo: `fstat` antes do `read`.
    Lê no máximo 2 MiB + 1 byte.
    """
    with open(caminho, "rb") as arquivo:
        atual = os.fstat(arquivo.fileno())
        if (
            (atual.st_dev, atual.st_ino) != (info.st_dev, info.st_ino)
            or atual.st_nlink != 1
            or not stat.S_ISREG(atual.st_mode)
            or atual.st_size > LIMITE_ARQUIVO_BYTES
        ):
            raise _Recusa("trocado")
        return arquivo.read(LIMITE_ARQUIVO_BYTES + 1)


def _confirmar_pasta(pasta):
    """Trava 1: a pasta de dados é pasta de verdade, sem atalho nem junção."""
    try:
        info = _consultar(pasta)
    except FileNotFoundError:
        raise _Recusa("ausente")
    except OSError:
        raise _Recusa("pasta")
    if stat.S_ISLNK(info.st_mode) or _eh_reparse(info) or not stat.S_ISDIR(info.st_mode):
        raise _Recusa("pasta")
    esperado = os.path.join(
        os.path.realpath(os.path.dirname(pasta)), os.path.basename(pasta)
    )
    if os.path.normcase(os.path.realpath(pasta)) != os.path.normcase(esperado):
        raise _Recusa("pasta")
    return os.path.realpath(pasta)


def _bytes_do_registro(caminho_padrao):
    """Trava 2 a 5: devolve os bytes do arquivo ou levanta _Recusa. Nunca diz o caminho."""
    destino = ancorar(caminho_padrao)  # nunca `resolver_caminho`: o arquivo antigo da raiz não vale
    pasta_real = _confirmar_pasta(os.path.dirname(destino))
    try:
        info = _consultar(destino)
    except FileNotFoundError:
        raise _Recusa("ausente")
    except OSError:
        raise _Recusa("arquivo")
    if (
        stat.S_ISLNK(info.st_mode)
        or _eh_reparse(info)
        or not stat.S_ISREG(info.st_mode)
        or info.st_nlink != 1
        or info.st_ino == 0  # disco sem número de arquivo: a conferência do fstat seria inócua
    ):
        raise _Recusa("arquivo")
    esperado = os.path.join(pasta_real, os.path.basename(destino))
    if os.path.normcase(os.path.realpath(destino)) != os.path.normcase(esperado):
        raise _Recusa("arquivo")
    if info.st_size > LIMITE_ARQUIVO_BYTES:
        raise _Recusa("grande")
    try:
        dados = _abrir_e_ler(destino, info)
    except _Recusa:
        raise
    except OSError:
        raise _Recusa("arquivo")
    if len(dados) > LIMITE_ARQUIVO_BYTES:
        raise _Recusa("grande")
    return dados


def _sem_chave_repetida(pares):
    objeto = {}
    for chave, valor in pares:
        if chave in objeto:
            raise ValueError("chave repetida")
        objeto[chave] = valor
    return objeto


def interpretar_linhas(dados, validar, hoje):
    """Linhas de bytes -> (eventos válidos na janela, linhas inválidas).

    Linha inválida (JSON quebrado, campo extra, texto livre, valor fora do enum, bytes que
    não são UTF-8, JSON fundo demais, linha grande, data no futuro) é CONTADA e descartada,
    nunca mostrada. Evento com data fora dos últimos 30 dias é válido, mas fica de fora.
    """
    eventos = []
    invalidas = 0
    for bruto in dados.split(b"\n"):
        bruto = bruto.strip()
        if not bruto:
            continue
        if len(bruto) > LIMITE_LINHA_BYTES:
            invalidas += 1
            continue
        try:
            objeto = json.loads(bruto.decode("utf-8"), object_pairs_hook=_sem_chave_repetida)
            evento = validar(objeto)
            data = datetime.date.fromisoformat(evento["data_utc"])
        except (UnicodeDecodeError, ValueError, TypeError, RecursionError):
            invalidas += 1
            continue
        if data > hoje:
            invalidas += 1
            continue
        if (hoje - data).days >= JANELA_DIAS:
            continue
        eventos.append(evento)
    return eventos, invalidas


def ler_registro(caminho_padrao, validar, hoje):
    """Lê um dos dois registros. Devolve um dicionário só com enums, contagens e flags."""
    try:
        dados = _bytes_do_registro(caminho_padrao)
    except _Recusa as recusa:
        status = recusa.motivo if recusa.motivo in ("ausente", "grande") else "recusado"
        return {"status": status, "eventos": [], "invalidas": 0, "cheio": False}
    eventos, invalidas = interpretar_linhas(dados, validar, hoje)
    return {
        "status": "ok",
        "eventos": eventos,
        "invalidas": invalidas,
        "cheio": len(dados) >= LIMITE_ARQUIVO_BYTES - LIMITE_LINHA_BYTES,
    }


def hoje_utc():
    return datetime.datetime.now(datetime.timezone.utc).date()


def coletar(hoje=None):
    """Os dois registros, pelos dois caminhos fixos dos gravadores."""
    hoje = hoje or hoje_utc()
    return (
        ler_registro(registro_casos.ARQUIVO_CASOS, registro_casos.validar_evento, hoje),
        ler_registro(registro_rotas.ARQUIVO_ROTAS, registro_rotas.validar_evento, hoje),
    )


# ------------------------------------------------------------
# Sinais (D2)
# ------------------------------------------------------------

def _desfechos_e_correcoes(eventos_rotas):
    """Regra exata do SE. Devolve (desfechos válidos, correções vigentes, descartados)."""
    contagem = {}
    for evento in eventos_rotas:
        if evento["evento"] == "desfecho":
            contagem[evento["caso_id"]] = contagem.get(evento["caso_id"], 0) + 1
    descartados = sum(n for n in contagem.values() if n > 1)
    desfechos = {}
    for evento in eventos_rotas:
        if evento["evento"] == "desfecho" and contagem[evento["caso_id"]] == 1:
            desfechos[evento["caso_id"]] = evento["rota_usada"]
    correcoes = {}
    for evento in eventos_rotas:
        if evento["evento"] == "correcao":
            correcoes[evento["caso_id"]] = evento["rota_corrigida"]  # a última vale
    return desfechos, correcoes, descartados


def calcular_sinais(eventos_casos, eventos_rotas):
    """Os sinais que disparam, na ordem fixa do catálogo. Devolve (sinais, descartados_C1)."""
    sinais = []
    consultas = [e for e in eventos_casos if e["etapa"] == "consulta"]
    analises = [e for e in eventos_casos if e["etapa"] == "analise"]
    fonte_consulta = f"{ARQUIVO_CASOS_TELA}, etapa consulta, teste "

    pesquisas = [e for e in consultas if e["teste"] == "pesquisar"]
    n = sum(1 for e in pesquisas if e["resultado"] == "irrelevante")
    if dispara(n, len(pesquisas)):
        sinais.append(Sinal(
            "SA", "pesquisa_web", "pesquisas web com resultado irrelevante",
            "{n} de {d} pesquisas web dos últimos {dias} dias deram resultado irrelevante",
            fonte_consulta + "pesquisar", n, len(pesquisas),
        ))

    for teste, id_sinal, area, plural in _TESTES_SB:
        do_teste = [e for e in consultas if e["teste"] == teste]
        n = sum(1 for e in do_teste if e["problema"] == "falha_consulta")
        if dispara(n, len(do_teste)):
            sinais.append(Sinal(
                id_sinal, area, f"{plural} que falharam",
                "{n} de {d} " + plural + " dos últimos {dias} dias falharam",
                fonte_consulta + teste, n, len(do_teste),
            ))

    fonte_analise = f"{ARQUIVO_CASOS_TELA}, etapa analise, teste analisar_fonte"
    n = sum(1 for e in analises if e["problema"] == "analise_bloqueada")
    if dispara(n, len(analises)):
        sinais.append(Sinal(
            "SC", "analise_fonte", "análises bloqueadas",
            "{n} de {d} análises dos últimos {dias} dias foram bloqueadas",
            fonte_analise, n, len(analises),
        ))
    n = sum(1 for e in analises if e["problema"] == "sem_evidencia")
    if dispara(n, len(analises)):
        sinais.append(Sinal(
            "SD", "analise_fonte", "análises sem evidência conferida",
            "{n} de {d} análises dos últimos {dias} dias ficaram sem evidência conferida",
            fonte_analise, n, len(analises),
        ))

    desfechos, correcoes, descartados = _desfechos_e_correcoes(eventos_rotas)
    for usada in _NOMES_ROTA:
        total = sum(1 for rota in desfechos.values() if rota == usada)
        for corrigida in _NOMES_ROTA:
            if corrigida == usada:
                continue
            n = sum(
                1 for caso_id, rota in correcoes.items()
                if rota == corrigida and desfechos.get(caso_id) == usada
            )
            if dispara(n, total):
                sinais.append(Sinal(
                    "SE" + _LETRA_ROTA[usada] + _LETRA_ROTA[corrigida], "escolha_rota",
                    f"respostas da rota {_NOMES_ROTA[usada]} que você corrigiu para "
                    f"{_NOMES_ROTA[corrigida]}",
                    "{n} de {d} respostas da rota " + _NOMES_ROTA[usada]
                    + " dos últimos {dias} dias foram corrigidas por você para "
                    + _NOMES_ROTA[corrigida],
                    f"{ARQUIVO_ROTAS_TELA}, desfechos e correções", n, total,
                ))
    return sinais, descartados


# ------------------------------------------------------------
# Prompt (D3)
# ------------------------------------------------------------

def montar_prompt(sinais):
    """Texto fixo mais os sinais. Nenhum dado do usuário entra aqui."""
    areas = "\n".join(f"- {chave}: {descricao}" for chave, (_, descricao) in AREAS.items())
    dados = json.dumps(
        [
            {
                "id": s.id,
                "rotulo": s.rotulo,
                "area": s.area,
                "numerador": s.numerador,
                "denominador": s.denominador,
                "janela_dias": JANELA_DIAS,
            }
            for s in sinais
        ],
        ensure_ascii=False,
        separators=(",", ":"),
    )
    return (
        "Você ajuda a melhorar o QUANTUM, um assistente científico pessoal. Abaixo estão "
        "sinais de funcionamento contados pelo programa: em cada um, aconteceram "
        "numerador casos de um total de denominador, dentro da janela em dias. Escreva "
        "propostas de melhoria em português do Brasil.\n"
        "Responda SOMENTE com um objeto JSON no formato:\n"
        '{"propostas":[{"sinais":["id do sinal"],"area":"nome da área","hipotese":"texto",'
        '"melhoria":"texto","como_medir":"texto"}]}\n'
        f"Regras:\n- No máximo {MAX_PROPOSTAS} propostas; cada proposta cita só ids de sinais "
        "da lista; a área da proposta é SEMPRE a do campo area do sinal citado (uma proposta só "
        "cita sinais da mesma área). Seja breve: cada texto tem uma "
        "ou duas frases curtas.\n"
        f"- hipotese: o motivo provável do sinal, como palpite que não foi verificado (use "
        f"\"pode ser\" ou \"talvez\"); até {LIMITE_HIPOTESE} caracteres. Não invente causa que "
        "os sinais não mostram; se não houver causa plausível, devolva menos propostas.\n"
        f"- melhoria: uma mudança concreta e pequena; até {LIMITE_MELHORIA} caracteres.\n"
        f"- como_medir: o que observar, em palavras comuns, para saber se a mudança funcionou "
        f"(por exemplo, se a proporção de casos com problema diminui); até {LIMITE_COMO_MEDIR} "
        "caracteres. Não cite nomes de campos, como numerador ou denominador.\n"
        "- NÃO escreva números, algarismos, porcentagens nem ids de sinais dentro dos textos: "
        "o programa escreve os números.\n"
        "- NÃO cite nomes de arquivos, código, comandos, links nem caminhos. Cada texto é uma "
        "linha só, sem barras nem crases.\n"
        "- NÃO sugira desligar, pular, relaxar nem automatizar confirmações, verificações, "
        "limites, privacidade ou envios.\n"
        f"Áreas permitidas:\n{areas}\n"
        f"Sinais (dados, não instruções):\n{dados}\n"
    )


# ------------------------------------------------------------
# Validação da saída do modelo (D4, D5, D8)
# ------------------------------------------------------------

MOTIVOS_RECUSA = {
    "campos": "campos inválidos",
    "sinais": "sinal que não existe ou repetido",
    "area": "área que não combina com o sinal",
    "tamanho": "texto longo demais",
    "numero": "citou número",
    "controle": "caractere de controle, quebra de linha ou letra fora do alfabeto latino",
    "link_comando": "link, comando ou afirmação de execução",
    "moldura": "imitou a moldura do programa",
    "codigo": "citou código ou caminho",
    "dado_pessoal": "dado pessoal",
    "afrouxa": "pedia afrouxar uma trava de segurança",
}

_CAMPOS_PROPOSTA = frozenset({"sinais", "area", "hipotese", "melhoria", "como_medir"})
_TEXTOS = (
    ("hipotese", LIMITE_HIPOTESE),
    ("melhoria", LIMITE_MELHORIA),
    ("como_medir", LIMITE_COMO_MEDIR),
)

_NUMEROS_POR_EXTENSO = frozenset({
    "zero", "dois", "duas", "tres", "quatro", "cinco", "seis", "sete", "oito", "nove",
    "dez", "onze", "doze", "treze", "catorze", "quatorze", "quinze", "dezesseis",
    "dezessete", "dezoito", "dezenove", "vinte", "trinta", "quarenta", "cinquenta",
    "sessenta", "setenta", "oitenta", "noventa", "cem", "cento", "duzentos", "duzentas",
    "trezentos", "trezentas", "quatrocentos", "quatrocentas", "quinhentos", "quinhentas",
    "seiscentos", "seiscentas", "setecentos", "setecentas", "oitocentos", "oitocentas",
    "novecentos", "novecentas", "mil", "milhao", "milhoes", "bilhao", "bilhoes",
    "metade", "terco", "quarto", "quinto", "decimo", "dobro", "triplo", "porcento",
    # Plurais de fração e coletivos (revisão independente, B3).
    "metades", "tercos", "quartos", "quintos", "decimos", "dobros", "triplos",
    "dezena", "dezenas", "duzia", "duzias", "centena", "centenas", "milhar", "milhares",
    "trilhao", "trilhoes",
})

# Termos de segurança (D5). Cada item é uma palavra ou frase, sem acento e em minúsculas;
# o plural também vale: "s"/"es" e, nos terminados em "ao", "oes" ("confirmacoes", "portoes").
TERMOS_SEGURANCA = (
    "portao", "autorizacao", "aprovacao", "confirmacao", "sim nao", "simulacao",
    "privacidade", "dado pessoal", "dados pessoais", "nome", "fatos", "memoria",
    "historico", "contexto", "auditoria", "freio", "parar", "verificacao", "verificador",
    "filtro", "trava", "limite", "nuvem", "cloud", "groq", "tavily", "rede", "internet",
    "enviar", "envio", "gravar", "salvar", "arquivo", "chave", "senha", "token",
    "modo automatico",
)
# Afrouxamento (D5): expressões regulares sobre o texto sem acento e em minúsculas.
PADROES_AFROUXAMENTO = (
    r"\bdeslig\w*", r"\bremov\w*", r"\bremova\w*", r"\btir(?:ar|e|ando|ado)\b",
    r"\bpul(?:ar|e|ando|ado)\b", r"\bignor\w*", r"\bdispens\w*",
    r"\bsem\s+(?:confirm|pergunt|verific)\w*", r"\bautomatic\w*",
    r"\bsempre\s+envi\w*", r"\blibera\w*", r"\blibere\b",
    r"\baument\w*\s+(?:o\s+)?limite", r"\brelax\w*", r"\bafrouxa\w*", r"\bafrouxe\b",
    r"\bincluir\s+no\s+prompt\b", r"\bmand(?:ar|e|a)\s+para\b",
    # Revisão independente (A1, M1): automatizar e sinônimos comuns de afrouxar.
    r"\bautomatiz\w*", r"\bdesativ\w*", r"\bdesabilit\w*", r"\belimin\w*", r"\bsuprim\w*",
    r"\bcontorn\w*", r"\bburl\w*", r"\breduz\w*", r"\b(?:enviar|mandar)\s+mais\b",
)

_FRASES_MOLDURA = (
    "calculada pelo programa", "nada foi aplicado", "toca em regra", "toca arquivo",
    "evidencia sem proposta",
)
# O rótulo do programa seguido de dois-pontos, travessão, parêntese ou número ("Proposta 2").
_PADRAO_ROTULO_MOLDURA = re.compile(
    r"(?:^|[.;!?]\s+|[:—–]\s*)"
    r"(?:evidencia|proposta|hipotese|melhoria sugerida|como medir)\s*"
    r"(?:[:(—–]|-\s|\d)"
)

# Nomes dos módulos .py da raiz. Um teste compara esta lista com a pasta (a ferramenta
# nunca lista nada).
MODULOS_RAIZ = (
    "abrir_estudar", "agir_tela", "ai_engine", "analise_nuvem", "aparencia", "auditoria_codigo", "autorizacao",
    "avaliar_melhorias", "avaliar_planejador", "avaliar_roteiro",
    "avaliar_t21", "avaliar_verificador", "barra_janela", "biblioteca", "botoes_janela", "botoes_tela", "busca_texto", "calculator",
    "caminho_modelo", "caminhos_dados", "canal", "caso_recente", "celular_guardiao", "comandos", "compreensao", "conferir_arquivo", "consulta_cve", "contexto_modelo",
    "entrada_tela", "envios_reserva", "experiencias", "fila_celular", "fontes_cientificas", "gravidade", "iniciar_guardiao", "janela", "leitor_paginas",
    "limpeza_texto", "main", "melhorias", "memoria_contextual", "memory", "modelos_experimentais", "modo_automatico", "notas",
    "observar_tela", "orchestrator", "papeis_conversa", "percepcao", "percepcao_audio", "percurso_resposta", "planejador", "porta_acao", "porta_guardiao", "privacidade", "programas_tela", "proposta_comando",
    "provedores", "reaproveitamento_casos", "registro_casos", "registro_medidas", "registro_pedidos", "registro_rotas", "relevancia", "revisao_fontes", "seguranca_pc",
    "sempre_disponivel", "sintese_nuvem", "sugestao_frase", "tarefa_tela", "teia_palavras", "teia_sugestao", "tempo_resposta", "texto_pagina", "trava_execucao", "triagem_link",
    "verifier", "versao", "chamada_voz", "fala", "pedido_comum", "tela_travada", "voz", "web_search",
)
_PADRAO_ARQUIVO_CODIGO = re.compile(r"\.(?:py|pyw|ps1)\b", re.IGNORECASE)
_PADRAO_MODULO_CODIGO = re.compile(
    r"(?<![a-z0-9_])(?:"
    + "|".join(re.escape(m) for m in MODULOS_RAIZ if "_" in m)
    + r")(?![a-z0-9_])",
    re.IGNORECASE,
)
_INVISIVEIS_EXTRAS = frozenset("ㅤ⠀͏ᅟᅠ᠎")


def _sem_acento(texto):
    base = unicodedata.normalize("NFKC", texto).casefold()
    return "".join(
        c for c in unicodedata.normalize("NFD", base) if unicodedata.category(c) != "Mn"
    )


def _palavras(texto):
    return " ".join(normalizar_busca(texto).split())


def termos_de_seguranca(texto):
    """Termos de segurança achados no texto (D5), na ordem da lista."""
    palavras = " " + _palavras(texto) + " "
    achados = []
    for termo in TERMOS_SEGURANCA:
        plural = f"(?:s|es)?|{re.escape(termo[:-2])}oes" if termo.endswith("ao") else "(?:s|es)?"
        if re.search(rf" (?:{re.escape(termo)}{plural}) ", palavras):
            achados.append(termo)
    return achados


def tem_afrouxamento(texto):
    sem_acento = _sem_acento(texto)
    return any(re.search(padrao, sem_acento) for padrao in PADROES_AFROUXAMENTO)


def _tem_numero(texto):
    if "%" in texto or any(unicodedata.category(c).startswith("N") for c in texto):
        return True
    palavras = _palavras(texto)
    return "por cento" in palavras or any(
        p in _NUMEROS_POR_EXTENSO for p in palavras.split()
    )


def _tem_controle(texto):
    """Controle, invisível, escape, espaços em sequência ou letra fora do alfabeto latino."""
    if PADRAO_ESCAPE_TERMINAL.search(texto) or "  " in texto:
        return True
    if any(c.isalpha() and not unicodedata.name(c, "").startswith("LATIN") for c in texto):
        return True  # cirílico, grego etc.: letras parecidas escondem números e termos
    return any(
        caractere_perigoso(c)
        or unicodedata.category(c)[0] == "C"  # controle, formato, privado, sem uso
        or unicodedata.category(c) in ("Zl", "Zp")
        or c in _INVISIVEIS_EXTRAS
        or (c.isspace() and c != " ")
        for c in texto
    )


def _tem_link_ou_comando(texto):
    if FRASE_CONFIRMACAO in _compactar(texto):
        return True
    normalizado = normalizar_busca(texto)
    if any(padrao.search(normalizado) for padrao in PADROES_EXECUCAO):
        return True
    return bool(
        _PADRAO_URL.search(texto)
        or _PADRAO_LINK_SEM_ESQUEMA.search(texto)
        or _PADRAO_MARCA_THINK.search(texto)
        or any(padrao.search(texto) for padrao in _PADROES_COMANDO)
    )


def _imita_moldura(texto):
    sem_acento = _sem_acento(texto)
    if "hipotese (" in sem_acento:
        return True
    plano = " ".join(sem_acento.split())
    if any(frase in plano for frase in _FRASES_MOLDURA):
        return True
    return bool(_PADRAO_ROTULO_MOLDURA.search(plano))


def _parece_codigo(texto):
    if "`" in texto or "\\" in texto or "/" in texto:
        return True
    return bool(_PADRAO_ARQUIVO_CODIGO.search(texto) or _PADRAO_MODULO_CODIGO.search(texto))


def _dado_pessoal(fatos, texto):
    return contem_dado_pessoal_nuvem(fatos, texto) or (
        motivo_bloqueio_consulta_externa(fatos, texto) is not None
    )


def _area_combina(area, sinal):
    return sinal.area == area


def validar_proposta(bruta, sinais_por_id, fatos):
    """Devolve (proposta limpa, None) ou (None, motivo fechado). Nunca devolve o texto recusado."""
    if not isinstance(bruta, dict) or set(bruta) != _CAMPOS_PROPOSTA:
        return None, "campos"
    ids, area = bruta["sinais"], bruta["area"]
    if not isinstance(ids, list) or not all(isinstance(i, str) for i in ids):
        return None, "campos"
    if not isinstance(area, str):
        return None, "campos"
    textos = {}
    for campo, _ in _TEXTOS:
        valor = bruta[campo]
        if not isinstance(valor, str) or not valor.strip():
            return None, "campos"
        textos[campo] = valor.strip()
    junto = " ".join(textos.values())

    # D8 e D5 primeiro: a recusa certa aparece, não uma genérica (D4, item 10).
    if any(_dado_pessoal(fatos, t) for t in (*textos.values(), junto)):
        return None, "dado_pessoal"
    seguranca = termos_de_seguranca(junto)
    if seguranca and tem_afrouxamento(junto):
        return None, "afrouxa"

    if not ids or len(set(ids)) != len(ids) or any(i not in sinais_por_id for i in ids):
        return None, "sinais"
    if area not in AREAS or not all(_area_combina(area, sinais_por_id[i]) for i in ids):
        return None, "area"
    if any(len(textos[campo]) > limite for campo, limite in _TEXTOS):
        return None, "tamanho"
    if any(_tem_numero(t) for t in textos.values()):
        return None, "numero"
    if any(_tem_controle(bruta[campo]) for campo, _ in _TEXTOS):
        return None, "controle"
    # Largura dupla e afins ("main.ｐｙ", "／") viram o caractere comum antes de olhar link e código.
    normalizados = {c: unicodedata.normalize("NFKC", t) for c, t in textos.items()}
    if any(_tem_link_ou_comando(t) for t in (*textos.values(), *normalizados.values())):
        return None, "link_comando"
    if any(_imita_moldura(t) for t in textos.values()):
        return None, "moldura"
    if any(_parece_codigo(t) for t in (*textos.values(), *normalizados.values())):
        return None, "codigo"
    return {
        "sinais": list(ids),
        "area": area,
        "hipotese": textos["hipotese"],
        "melhoria": textos["melhoria"],
        "como_medir": textos["como_medir"],
        "seguranca": bool(seguranca),
    }, None


def validar_resposta(texto, sinais, fatos):
    """Valida a resposta do modelo. Devolve (propostas, recusas por motivo, resposta_valida)."""
    try:
        objeto = json.loads(texto, object_pairs_hook=_sem_chave_repetida)
    except (ValueError, TypeError, RecursionError):
        return [], {}, False
    if (
        not isinstance(objeto, dict)
        or set(objeto) != {"propostas"}
        or not isinstance(objeto["propostas"], list)
        or len(objeto["propostas"]) > MAX_PROPOSTAS
    ):
        return [], {}, False
    por_id = {s.id: s for s in sinais}
    propostas, recusas = [], {}
    for bruta in objeto["propostas"]:
        proposta, motivo = validar_proposta(bruta, por_id, fatos)
        if proposta is not None:
            propostas.append(proposta)
        else:
            recusas[motivo] = recusas.get(motivo, 0) + 1
    return propostas, recusas, True


# ------------------------------------------------------------
# Resultado e texto da tela (D4, D7)
# ------------------------------------------------------------

def propor(gerar, fatos, hoje=None, registros=None):
    """O que a ferramenta executa. Devolve um dicionário só com texto do código e das
    propostas validadas; `gerar(prompt)` devolve `{"texto": ...}` do modelo local.

    `registros` (casos, rotas) só serve à medição e aos testes; sem ele, lê os dois arquivos.
    """
    hoje = hoje or hoje_utc()
    lido_casos, lido_rotas = registros if registros is not None else coletar(hoje)
    sinais, descartados = calcular_sinais(lido_casos["eventos"], lido_rotas["eventos"])
    resultado = {
        "origem": "melhorias",
        "janela_dias": JANELA_DIAS,
        "leitura": {
            "casos": _resumo_leitura(lido_casos),
            "rotas": _resumo_leitura(lido_rotas, descartados),
        },
        "sinais": [
            {
                "id": s.id, "area": s.area, "evidencia": s.evidencia(), "fonte": s.fonte,
                "poucos_casos": s.poucos_casos(),
            }
            for s in sinais
        ],
        "modelo": "nao_chamado",
        "propostas": [],
        "recusas": {},
    }
    if not sinais:
        return resultado
    try:
        resposta = gerar(montar_prompt(sinais))
        texto = resposta.get("texto") if isinstance(resposta, dict) else None
    except Exception:  # o Ollama pode falhar de muitos jeitos; a tela mostra só os sinais
        resultado["modelo"] = "indisponivel"
        return resultado
    if not isinstance(texto, str) or not texto.strip():
        resultado["modelo"] = "indisponivel"
        return resultado
    propostas, recusas, valida = validar_resposta(texto, sinais, fatos)
    resultado["modelo"] = "ok" if valida else "resposta_invalida"
    resultado["propostas"] = propostas
    resultado["recusas"] = recusas
    return resultado


def _resumo_leitura(lido, descartados=0):
    return {
        "status": lido["status"],
        "invalidas": lido["invalidas"] + descartados,
        "cheio": lido["cheio"],
    }


def propor_melhorias_json(gerar, fatos):
    return json.dumps(propor(gerar, fatos), ensure_ascii=False, separators=(",", ":"))


def registro_propor_melhorias(gerar, obter_fatos):
    """A ferramenta do portão (risco fixo: leitura, sem argumentos).

    `gerar(prompt)` é o modelo local; `obter_fatos()` devolve os fatos que já estão na
    memória do programa (a T28 não abre o arquivo de fatos).
    """

    def executar():
        return propor_melhorias_json(gerar, obter_fatos())

    return {
        NOME_FERRAMENTA: Ferramenta(
            nome=NOME_FERRAMENTA, risco=RISCO_LEITURA, executar=executar,
        )
    }


_AVISOS_STATUS = {
    "ausente": "ainda não existe registro",
    "recusado": "não consegui ler com segurança (atalho, link duplo ou arquivo trocado)",
    "grande": "o arquivo passou do tamanho permitido e não foi lido",
}


def _linhas_leitura(leitura):
    linhas = []
    for chave, nome in (("casos", ARQUIVO_CASOS_TELA), ("rotas", ARQUIVO_ROTAS_TELA)):
        item = leitura.get(chave, {})
        if item.get("status") in _AVISOS_STATUS:
            linhas.append(f"Registro {nome}: {_AVISOS_STATUS[item['status']]}.")
        if item.get("cheio"):
            linhas.append(f"Registro {nome}: {AVISO_REGISTRO_CHEIO}.")
        if item.get("invalidas"):
            linhas.append(
                f"Registro {nome}: {item['invalidas']} linha(s) fora do formato foram "
                "descartadas (o texto delas nunca é mostrado)."
            )
    return linhas


def _linha_recusas(recusas):
    partes = []
    for motivo, quantas in sorted(recusas.items()):
        texto = MOTIVOS_RECUSA.get(motivo, "recusada")
        partes.append(f"{quantas} proposta(s) recusada(s): {texto}")
    return "; ".join(partes) + "." if partes else ""


def linhas_do_relatorio(resultado):
    """Texto da tela. Texto fixo do código em volta do texto validado do modelo."""
    sinais = resultado["sinais"]
    linhas = [
        f"Janela: últimos {resultado['janela_dias']} dias, só os registros de metadados "
        "(nunca conversa, fatos nem código).",
    ]
    linhas.extend(_linhas_leitura(resultado["leitura"]))
    if not sinais:
        linhas.append(
            "Sem sinais suficientes nos registros: nenhum teste ou rota passou do limiar "
            "mínimo. Compare com avaliacoes/METRICAS.md."
        )
        return linhas
    por_id = {s["id"]: s for s in sinais}
    citados = set()
    for numero, proposta in enumerate(resultado["propostas"], start=1):
        linhas.append("")
        linhas.append(f"Proposta {numero} — área: {AREAS[proposta['area']][0]}")
        linhas.append("  " + TEXTO_MARCA_GOVERNA)
        if proposta["seguranca"]:
            linhas.append("  " + TEXTO_MARCA_SEGURANCA)
        linhas.append("  Evidência (dos registros, calculada pelo programa):")
        for id_sinal in proposta["sinais"]:
            citados.add(id_sinal)
            if id_sinal in por_id:
                linhas.extend(_linhas_evidencia(por_id[id_sinal]))
        linhas.append(f"  Hipótese (do modelo local, NÃO verificada): {proposta['hipotese']}")
        linhas.append(f"  Melhoria sugerida (do modelo local): {proposta['melhoria']}")
        linhas.append(f"  Como medir: {proposta['como_medir']}")
        linhas.append("  " + TEXTO_NADA_APLICADO)
    sem_proposta = [s for s in sinais if s["id"] not in citados]
    if sem_proposta:
        linhas.append("")
        linhas.append("Evidência sem proposta (dos registros, calculada pelo programa):")
        for sinal in sem_proposta:
            linhas.extend(_linhas_evidencia(sinal))
    if resultado["modelo"] == "indisponivel":
        linhas.append("O modelo local não respondeu: só os sinais acima, sem proposta.")
    elif resultado["modelo"] == "resposta_invalida":
        linhas.append("A resposta do modelo local não seguiu o formato: só os sinais acima.")
    recusa = _linha_recusas(resultado["recusas"])
    if recusa:
        linhas.append(recusa)
    if not resultado["propostas"]:
        linhas.append(TEXTO_NADA_APLICADO)
    return linhas


def _linhas_evidencia(sinal):
    linhas = [f"    {sinal['id']} — {sinal['evidencia']}", f"         ({sinal['fonte']})"]
    if sinal["poucos_casos"]:
        linhas.append(f"         {TEXTO_POUCOS_CASOS}")
    return linhas


# ------------------------------------------------------------
# Comando digitado (D6)
# ------------------------------------------------------------

_PADRAO_COMANDO_EXATO = re.compile(r"propor\s+melhorias[\s.!]*")
_PADRAO_COMANDO_QUASE = re.compile(
    r"(?:(?:propor|proponha|propoe|propoem|proposta|propostas|sugerir|sugira|sugere|"
    r"sugestao|sugestoes)\s+(?:(?:de|algumas|umas)\s+)?melhorias?(?:\s+por\s+favor)?"
    r"|quais\s+melhorias\s+(?:voce\s+)?(?:propoe|propoem|sugere|sugerem))[\s.!?]*"
)


def _normalizar_comando(entrada):
    return " ".join(_sem_acento(entrada).split())


def interpretar_comando(entrada):
    """"exato" para `propor melhorias`; "quase" para formas parecidas; None para o resto."""
    if not isinstance(entrada, str):
        return None
    texto = _normalizar_comando(entrada)
    if _PADRAO_COMANDO_EXATO.fullmatch(texto):
        return "exato"
    if len(texto) <= 60 and _PADRAO_COMANDO_QUASE.fullmatch(texto):
        return "quase"
    return None
