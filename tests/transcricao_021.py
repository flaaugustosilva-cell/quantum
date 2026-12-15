"""Etapa 02, pacote 02.1: transcrições de referência (gravadas ANTES da porta de ação).

Roda sessões roteirizadas do QUANTUM, cada uma numa pasta temporária, com entradas
fixas, respostas s/n fixas e a REDE SIMULADA no ponto mais fundo possível: o transporte
do httpx (`httpx.HTTPTransport.handle_request`). Assim nenhuma função do QUANTUM é
trocada nos caminhos de rede (pesquisa, Wikipédia, OpenAlex, NVD, leitor de páginas,
Ollama local, Ollama Cloud, Groq) e a transcrição continua válida depois da refatoração.
Só as leituras do próprio PC (sistema, áudio, segurança, conferir arquivo, auditar
código) recebem um resultado fixo, porque dependem da máquina.

Cada cenário registra: o que apareceu na tela, as perguntas feitas, cada pedido de rede
(destino, modelo e um resumo do conteúdo: tamanho e SHA-256, sem chaves) e as linhas da
auditoria do portão (sem a hora). O que muda de uma execução para outra (hora, tempo de
resposta, pasta temporária, códigos aleatórios) é normalizado e o normalizador diz qual
regra usou.

Sem chaves reais (só a chave falsa da suíte), sem conexão (o transporte nunca abre
socket; a sentinela de rede continua ligada) e sem ler `dados/` de verdade (cada
cenário roda na sua pasta temporária).

Uso: `python -m tests.transcricao_021 <arquivo_de_saida>` grava a transcrição atual.
A transcrição congelada da v1.51.2 fica em `tests/fixtures_021/` e nunca é regravada.
"""

import dataclasses
import hashlib
import io
import json
import os
import re
import secrets
import sys
import tempfile
from contextlib import ExitStack, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import httpx

from tests import abrir_nucleo
from tests.sentinela_ambiente import CHAVE_FALSA_DE_TESTE

PASTA_FIXTURES = Path(__file__).resolve().parent / "fixtures_021"
CHAVES_FALSAS = {
    "TAVILY_API_KEY": CHAVE_FALSA_DE_TESTE,
    "OLLAMA_API_KEY": CHAVE_FALSA_DE_TESTE,
    "GROQ_API_KEY": CHAVE_FALSA_DE_TESTE,
}

# ---------------------------------------------------------------- respostas simuladas

RESPOSTA_VERIFICADOR_OK = json.dumps(
    {"status": "ok", "resumo": "Sem problemas relevantes (simulado).", "problemas": []},
    ensure_ascii=False,
)
MARCA_VERIFICADOR = "verificador científico independente"

TAVILY = {
    "query": "x",
    "answer": "Resumo simulado da Tavily.",
    "results": [{"title": "Fonte A", "url": "https://exemplo.test/a",
                 "content": "A fotossíntese converte luz em energia química."}],
}
WIKIPEDIA = {"query": {"pages": [{
    "title": "Átomo",
    "extract": "O átomo é a menor unidade de um elemento químico (texto simulado).",
    "fullurl": "https://pt.wikipedia.org/wiki/%C3%81tomo",
}]}}
OPENALEX = {"results": [{
    "id": "https://openalex.org/W1",
    "display_name": "Fotossíntese em C4 (simulado)",
    "publication_year": 2020,
    "authorships": [{"author": {"display_name": "Ana Lima"}}],
    "doi": "https://doi.org/10.1000/xyz",
    "primary_location": {"landing_page_url": "https://exemplo.test/artigo"},
    "cited_by_count": 42,
}]}
NVD = {"vulnerabilities": [{"cve": {
    "id": "CVE-2021-44228",
    "published": "2021-12-10T10:15:09.143",
    "lastModified": "2023-11-06T18:15:13.000",
    "vulnStatus": "Analyzed",
    "descriptions": [{"lang": "en", "value": "Apache Log4j2 JNDI features do not protect (simulado)."}],
    "metrics": {"cvssMetricV31": [{"cvssData": {
        "baseScore": 10.0, "baseSeverity": "CRITICAL",
        "vectorString": "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H"}}]},
    "weaknesses": [{"description": [{"lang": "en", "value": "CWE-502"}]}],
    "references": [{"url": "https://logging.apache.org/log4j/2.x/security.html"}],
}}]}
JINA = {"data": {"title": "Página de teste", "url": "https://exemplo.org/pagina",
                 "content": "Texto simulado da página de teste sobre átomos."}}

# Leituras do próprio PC: resultado fixo (a máquina não entra na transcrição).
SISTEMA = {"origem": "sistema", "cpu_percent": 12.5,
           "ram": {"total_mb": 8000.0, "usada_mb": 4000.0, "livre_mb": 4000.0, "percent": 50.0},
           "disco": {"total_gb": 250.0, "usado_gb": 100.0, "livre_gb": 150.0, "percent": 40.0},
           "processos": [{"nome": "python", "pid": 10, "ram_mb": 100.0}],
           "ollama": {"presente": True, "processos": 1, "ram_mb": 900.0},
           "portas": {"permissao": True, "total": 1,
                      "lista": [{"endereco": "127.0.0.1", "porta": 11434, "pid": 20, "nome": "ollama"}]}}
AUDIO = {"origem": "audio", "suportado": False, "servicos": {}, "dispositivos": [],
         "resumo_dispositivos": {"total": 0, "ativos": 0, "desativados": 0,
                                 "desconectados": 0, "nao_presentes": 0},
         "drivers": [],
         "diagnostico": {"codigo": "plataforma_nao_suportada",
                         "veredito": "Diagnóstico simulado.", "recomendacao": "Nenhuma (simulado).",
                         "avisos": [], "tipos_aviso": []}}
SEGURANCA = {"origem": "seguranca_pc", "indicadores": [
    {"codigo": "I1", "nome": "Antivírus", "estado": "ok", "texto": "ligado (simulado)", "onde": ""}]}
CONFERIR = {"origem": "conferir_arquivo", "erro": "nao_encontrado"}
AUDITORIA_CODIGO = {"origem": "auditar_codigo", "lidos": {"total": 3, "py": 2},
                    "pulados": {"atalho": 0, "grande": 0, "sem_permissao": 0},
                    "contagem": {"R1": 0, "R2": 0, "R3": 0, "R4": 0, "R5": 0},
                    "incompleto": {"R1": False, "R2": False, "R3": False, "R4": False, "R5": False},
                    "exemplos_ignorados": 0, "achados": [], "cortado": False, "nao_verificado": []}


def _fixo(dados):
    texto = json.dumps(dados, ensure_ascii=False, separators=(",", ":"))
    return lambda *_args, **_kw: texto


# ---------------------------------------------------------------- rede simulada

def _resumo_texto(texto):
    texto = normalizar(texto)
    digest = hashlib.sha256(texto.encode("utf-8")).hexdigest()[:16]
    return f"{len(texto)} caracteres, sha256 {digest}"


class RedeSimulada:
    """Responde pelo transporte do httpx e anota cada pedido (sem chaves)."""

    def __init__(self, falhas=None):
        self.falhas = dict(falhas or {})  # host -> código HTTP
        self.pedidos = []

    def tratar(self, request):
        url = request.url
        destino = f"{request.method} {url.scheme}://{url.host}{url.path}"
        linha = [destino]
        if "authorization" in request.headers:
            linha.append("com Authorization")
        corpo = {}
        if request.content:
            try:
                corpo = json.loads(request.content.decode("utf-8"))
            except ValueError:
                linha.append(f"corpo {_resumo_texto(request.content.decode('utf-8', 'replace'))}")
        if isinstance(corpo, dict):
            if "model" in corpo:
                linha.append(f"modelo={corpo['model']}")
            for mensagem in corpo.get("messages") or []:
                linha.append(f"{mensagem.get('role')}: {_resumo_texto(str(mensagem.get('content')))}")
            if "query" in corpo:
                linha.append(f"consulta={normalizar(str(corpo['query']))!r}")
        if url.params:
            for chave in ("gsrsearch", "search", "cveId"):
                if chave in url.params:
                    linha.append(f"{chave}={url.params[chave]!r}")
        self.pedidos.append(" | ".join(linha))

        if url.host in self.falhas:
            return httpx.Response(self.falhas[url.host], json={"error": "simulado"})
        return self._responder(url, corpo)

    def _responder(self, url, corpo):
        host, caminho = url.host, url.path
        if host == "api.tavily.com":
            return httpx.Response(200, json=TAVILY)
        if host.endswith("wikipedia.org"):
            return httpx.Response(200, json=WIKIPEDIA)
        if host == "api.openalex.org":
            return httpx.Response(200, json=OPENALEX)
        if host == "services.nvd.nist.gov":
            return httpx.Response(200, json=NVD)
        if host == "r.jina.ai":
            return httpx.Response(200, json=JINA)
        conteudo = " ".join(str(m.get("content")) for m in corpo.get("messages") or [])
        modelo = corpo.get("model", "?")
        texto = (RESPOSTA_VERIFICADOR_OK if MARCA_VERIFICADOR in conteudo
                 else f"Resposta simulada do modelo {modelo}.")
        if host == "api.groq.com":
            return httpx.Response(200, json={"choices": [{"message": {"role": "assistant", "content": texto}}]})
        if caminho in ("/api/chat",):
            return httpx.Response(200, json={
                "model": modelo, "created_at": "2026-01-01T00:00:00Z",
                "message": {"role": "assistant", "content": texto},
                "done": True, "done_reason": "stop",
                "prompt_eval_count": 500, "eval_count": 50})
        if caminho in ("/api/tags",):
            return httpx.Response(200, json={"models": []})
        return httpx.Response(404, json={"error": "destino não simulado"})


# ---------------------------------------------------------------- normalização

_REGRAS = (
    # (nome da regra, padrão, troca)
    ("pasta_temporaria", None, "<PASTA>"),
    ("tempo_resposta", re.compile(r"(\d+[.,]\d+|\d+) ?s\b"), "<T> s"),
    ("data_hora_iso", re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(\.\d+)?([+-]\d{2}:?\d{2}|Z)?"), "<DATA_HORA>"),
    ("data", re.compile(r"\b\d{4}-\d{2}-\d{2}\b(?!T)"), "<DATA>"),
    ("hora", re.compile(r"\b\d{2}:\d{2}(:\d{2})?\b"), "<HORA>"),
    ("uuid", re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b"), "<UUID>"),
)
_PASTA_ATUAL = []  # pastas temporárias em uso (trocadas por <PASTA>)


def normalizar(texto):
    for pasta in _PASTA_ATUAL:
        for variante in {pasta, os.path.realpath(pasta), pasta.replace("\\", "\\\\")}:
            texto = texto.replace(variante, "<PASTA>")
    for _nome, padrao, troca in _REGRAS[1:]:
        texto = padrao.sub(troca, texto)
    return texto


REGRAS_DE_NORMALIZACAO = tuple(nome for nome, _p, _t in _REGRAS)


# ---------------------------------------------------------------- cenários

@dataclasses.dataclass(frozen=True)
class Cenario:
    nome: str
    entradas: tuple
    respostas: tuple = ()  # o que o Flavio responderia (s/n, frases) na ordem
    falhas: tuple = ()  # (host, código HTTP)
    arquivos: tuple = ()  # (caminho relativo, conteúdo) criados antes
    pastas: tuple = ()  # pastas vazias criadas antes (ex.: notas)


FRASE = "CONFIRMO A ACAO IRREVERSIVEL"

CENARIOS = (
    Cenario("sistema", ("sistema",)),
    Cenario("seguranca", ("seguranca",)),
    Cenario("audio", ("audio",)),
    Cenario("conferir_arquivo", ("conferir arquivo teste.exe",)),
    Cenario("checar_link", ("checar link https://exemplo.org/x",)),
    Cenario("auditar_codigo", ("auditar codigo",)),
    Cenario("propor_melhorias", ("propor melhorias",)),
    Cenario("biblioteca", ("biblioteca", "biblioteca texto.txt"),
            arquivos=(("biblioteca/texto.txt", "Um texto curto da biblioteca de teste.\n"),)),
    Cenario("pesquisar_sim", ("pesquisar fotossíntese",), respostas=("s",)),
    Cenario("pesquisar_nao", ("pesquisar fotossíntese",), respostas=("n",)),
    Cenario("pesquisar_sem_resposta", ("pesquisar fotossíntese",)),
    Cenario("wikipedia", ("wikipedia átomo",), respostas=("s",)),
    Cenario("artigos", ("artigos fotossíntese",), respostas=("s",)),
    Cenario("cve", ("cve CVE-2021-44228",), respostas=("s",)),
    Cenario("ler_pagina_frase", ("ler https://exemplo.org/pagina",), respostas=(FRASE,)),
    Cenario("ler_pagina_recusa", ("ler https://exemplo.org/pagina",), respostas=("n",)),
    Cenario("analisar_nuvem", ("wikipedia átomo", "analisar nuvem"),
            respostas=("s", "O que é um átomo?", FRASE)),
    Cenario("analisar_local", ("wikipedia átomo", "analisar"), respostas=("s", "O que é um átomo?")),
    Cenario("sintetizar_nuvem", ("pesquisar fotossíntese", "sintetizar nuvem 1"),
            respostas=("s", "", FRASE)),
    Cenario("usar_automatico_frase", ("usar automatico",), respostas=(FRASE,)),
    Cenario("usar_automatico_recusa", ("usar automatico",), respostas=("n",)),
    Cenario("criar_nota_e_desfazer", ("criar nota teste021", "desfazer", "desfazer e49404f45e7e"),
            respostas=("Texto da nota de teste.", "fim", "sim", "sim"), pastas=("notas",)),
    Cenario("criar_nota_recusa", ("criar nota teste021",),
            respostas=("Texto da nota de teste.", "fim", "n"), pastas=("notas",)),
    Cenario("parar", ("parar", "pesquisar fotossíntese")),
    Cenario("chat_local", ("o que é um elétron?",)),
    Cenario("chat_nuvem_com_verificacao", ("usar nuvem", "verificar ligado", "o que é um elétron?")),
    Cenario("chat_nuvem_sem_verificacao", ("usar nuvem", "verificar desligado", "o que é um elétron?")),
    Cenario("chat_groq", ("usar groq", "o que é um elétron?")),
    # 02.1: cenários novos (só existem na transcrição revisada): verificação aprovada.
    Cenario("chat_nuvem_verificacao_aprovada", ("usar nuvem", "o que é um elétron?"),
            respostas=("s",)),
    Cenario("chat_groq_verificacao_aprovada", ("usar groq", "o que é um elétron?"),
            respostas=("s",)),
    # 02.1, revisão do Flavio (ponto 3): com o freio, o chat direto na nuvem não envia;
    # 'usar local' volta a conversar no computador.
    Cenario("chat_nuvem_com_freio", ("usar nuvem", "parar", "o que é um elétron?",
                                     "usar local", "o que é um elétron?")),
    Cenario("plano_b_nuvem_falha", ("usar nuvem", "o que é um elétron?"),
            respostas=("s", "s"), falhas=(("ollama.com", 503),)),
    Cenario("plano_b_groq_falha", ("usar groq", "o que é um elétron?"),
            respostas=("s", "s"), falhas=(("api.groq.com", 503),)),
    Cenario("automatico_pergunta_local", ("usar automatico", "o que é um elétron?"),
            respostas=(FRASE,)),
    Cenario("automatico_subida_sim", ("usar automatico", "explique em detalhes a relatividade geral"),
            respostas=(FRASE, "s")),
    Cenario("automatico_subida_nao", ("usar automatico", "explique em detalhes a relatividade geral"),
            respostas=(FRASE, "n")),
    Cenario("melhorar_frase", ("melhorar frase a fotossintese e importante pras plantas",)),
    Cenario("calculo", ("quanto é 2 + 3 * 4?",)),
)


def _tela(texto, mostrar_abertura):
    """A abertura (versão, comandos) só aparece no primeiro cenário."""
    if mostrar_abertura or "» " not in texto:
        return texto
    return "(abertura igual à do primeiro cenário)\n" + texto[texto.index("» "):]


def _rodar_cenario(cenario, mostrar_abertura=False):
    import main  # importado aqui: o pacote tests/ já instalou as travas

    rede = RedeSimulada(dict(cenario.falhas))

    def transporte(_self, request):
        return rede.tratar(request)

    pasta = tempfile.mkdtemp(prefix="quantum_021_")
    _PASTA_ATUAL[:] = [pasta]
    antes = os.getcwd()
    canal = main.CanalColetor(cenario.respostas)
    saida_direta = io.StringIO()  # o portão escreve com print(), fora do canal
    try:
        os.chdir(pasta)
        os.makedirs(os.path.dirname(main.FACTS_FILE) or ".", exist_ok=True)
        with open(main.FACTS_FILE, "w", encoding="utf-8") as arquivo:
            json.dump({"usuario": {"nome": "Flavio"}, "quantum": {"nome": "QUANTUM"}}, arquivo)
        for relativa in cenario.pastas:
            os.makedirs(os.path.join(pasta, relativa), exist_ok=True)
        for relativo, conteudo in cenario.arquivos:
            caminho = Path(pasta) / relativo
            caminho.parent.mkdir(parents=True, exist_ok=True)
            # A transcrição mede bytes. Preserve LF também no Windows.
            caminho.write_text(conteudo, encoding="utf-8", newline="\n")
        with ExitStack() as pilha:
            pilha.enter_context(patch.dict(os.environ, CHAVES_FALSAS))
            pilha.enter_context(patch.object(httpx.HTTPTransport, "handle_request", transporte))
            # A biblioteca de verdade (pasta do programa) nunca é lida: a do cenário fica
            # na pasta temporária.
            import biblioteca
            pilha.enter_context(patch.object(biblioteca, "PASTA_PROJETO", pasta))
            # O nonce das análises é aleatório; aqui vem de uma sequência fixa.
            sequencia = iter(f"c0ffee{n:02x}" for n in range(1, 256))
            pilha.enter_context(patch.object(secrets, "token_hex", lambda _n=16: next(sequencia)))
            import auditoria_codigo, conferir_arquivo, percepcao, percepcao_audio, seguranca_pc
            for modulo, registro, dados in (
                (percepcao, "REGISTRO_PERCEPCAO", SISTEMA),
                (percepcao_audio, "REGISTRO_PERCEPCAO_AUDIO", AUDIO),
                (seguranca_pc, "REGISTRO_SEGURANCA", SEGURANCA),
                (conferir_arquivo, "REGISTRO_CONFERIR", CONFERIR),
            ):
                dicionario = getattr(modulo, registro)
                novos = {nome: dataclasses.replace(f, executar=_fixo(dados)) for nome, f in dicionario.items()}
                pilha.enter_context(patch.dict(dicionario, novos))
            dic_aud = auditoria_codigo.REGISTRO_AUDITORIA_CODIGO
            pilha.enter_context(patch.dict(dic_aud, {
                nome: dataclasses.replace(f, executar=_fixo(AUDITORIA_CODIGO)) for nome, f in dic_aud.items()}))
            pilha.enter_context(redirect_stdout(saida_direta))
            nucleo = abrir_nucleo(canal)
            for entrada in cenario.entradas:
                canal.escrever(f"» {entrada}")
                try:
                    nucleo.processar(entrada)
                except Exception as erro:  # a transcrição mostra a exceção, não esconde
                    canal.escrever(f"!! EXCEÇÃO {type(erro).__name__}: {erro}")
        auditoria = []
        for candidato in Path(pasta).rglob("quantum_auditoria*.jsonl"):
            for linha in candidato.read_text(encoding="utf-8").splitlines():
                try:
                    registro_aud = json.loads(linha)
                except ValueError:
                    auditoria.append(f"(linha inválida) {linha}")
                    continue
                registro_aud.pop("hora", None)
                auditoria.append(json.dumps(registro_aud, ensure_ascii=False, sort_keys=True))
        partes = [f"=== cenário: {cenario.nome}",
                  f"entradas: {list(cenario.entradas)}",
                  f"respostas combinadas: {list(cenario.respostas)}",
                  f"falhas simuladas: {list(cenario.falhas)}",
                  "--- tela", _tela(canal.texto(), mostrar_abertura).rstrip(),
                  "--- saída direta (print do portão)", saida_direta.getvalue().rstrip(),
                  "--- perguntas", *[repr(p) for p in canal.perguntas],
                  "--- rede", *rede.pedidos,
                  "--- auditoria", *auditoria]
        return normalizar("\n".join(partes))
    finally:
        os.chdir(antes)
        _PASTA_ATUAL.clear()
        import shutil
        shutil.rmtree(pasta, ignore_errors=True)


def gerar():
    """Texto completo da transcrição atual (todos os cenários, na ordem)."""
    cabecalho = ["# Transcrição de referência do QUANTUM (Etapa 02, pacote 02.1)",
                 f"# normalizações: {', '.join(REGRAS_DE_NORMALIZACAO)}"]
    return "\n\n".join(["\n".join(cabecalho)] + [_rodar_cenario(c, i == 0) for i, c in enumerate(CENARIOS)]) + "\n"


def separar_cenarios(texto):
    blocos = {}
    for bloco in texto.split("\n\n=== cenário: ")[1:]:
        nome = bloco.split("\n", 1)[0]
        blocos[nome] = "=== cenário: " + bloco.rstrip("\n")
    return blocos


if __name__ == "__main__":
    destino = Path(sys.argv[1])
    destino.write_text(gerar(), encoding="utf-8", newline="\n")
    print(f"gravado: {destino}")
