"""Item 11a (achado A1 da auditoria de marco): nenhum cliente de rede do QUANTUM
obedece ao proxy do sistema.

O `httpx` (usado também pela biblioteca `ollama`) lê por padrão `HTTP_PROXY`,
`HTTPS_PROXY`, `ALL_PROXY` e o proxy do Windows. Com isso o chat do modo local,
que fala com o Ollama em 127.0.0.1, passaria por um servidor intermediário.
Estes testes não usam rede nem Ollama.
"""

import ast
import os
import unittest
from unittest.mock import Mock, patch

import httpx

import ai_engine
import consulta_cve
import fontes_cientificas
import leitor_paginas
import web_search

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROXY_FALSO = "http://proxy.exemplo.invalid:8080"
VARIAVEIS_PROXY = {
    "HTTP_PROXY": PROXY_FALSO,
    "HTTPS_PROXY": PROXY_FALSO,
    "ALL_PROXY": PROXY_FALSO,
    "http_proxy": PROXY_FALSO,
    "https_proxy": PROXY_FALSO,
    "all_proxy": PROXY_FALSO,
}
# Funções e construtores que abrem conexão de rede.
CHAMADAS_DE_REDE = {
    ("httpx", "get"), ("httpx", "post"), ("httpx", "stream"), ("httpx", "request"),
    ("httpx", "put"), ("httpx", "delete"), ("httpx", "patch"), ("httpx", "head"),
    ("httpx", "options"), ("httpx", "Client"), ("httpx", "AsyncClient"),
    ("ollama", "Client"), ("ollama", "AsyncClient"),
    # Funções de módulo do ollama usam um cliente global que obedece ao ambiente.
    ("ollama", "chat"), ("ollama", "generate"), ("ollama", "list"), ("ollama", "show"),
    ("ollama", "pull"), ("ollama", "embed"), ("ollama", "ps"),
}


def _usa_proxy(cliente, url):
    """True se o transporte que o cliente usaria para `url` passa por proxy."""
    transporte = cliente._transport_for_url(httpx.URL(url))
    return getattr(getattr(transporte, "_pool", None), "_proxy_url", None) is not None


class TestClientesReaisIgnoramProxy(unittest.TestCase):
    def test_controle_o_httpx_comum_passaria_pelo_proxy(self):
        # Sem este controle os testes abaixo poderiam passar sem provar nada.
        with patch.dict(os.environ, VARIAVEIS_PROXY):
            cliente = httpx.Client()
            self.addCleanup(cliente.close)
            self.assertTrue(_usa_proxy(cliente, "http://127.0.0.1:11434/api/chat"))

    def test_clientes_do_ollama_local_ignoram_o_proxy(self):
        with patch.dict(os.environ, VARIAVEIS_PROXY):
            provedor = ai_engine.OllamaProvider()
            for cliente in (provedor.cliente, provedor.cliente_status):
                http = cliente._client
                self.addCleanup(http.close)
                self.assertFalse(http.trust_env)
                self.assertFalse(_usa_proxy(http, "http://127.0.0.1:11434/api/chat"))

    def test_cliente_do_plano_ignora_o_proxy(self):
        with patch.dict(os.environ, VARIAVEIS_PROXY):
            provedor = ai_engine.OllamaProvider()
            capturado = {}
            original = ai_engine.ollama.Client

            def fabrica(*args, **kwargs):
                cliente = original(*args, **kwargs)
                cliente.chat = Mock(return_value={"message": {"content": "{}"}})
                capturado["cliente"] = cliente
                return cliente

            with patch("ai_engine.ollama.Client", side_effect=fabrica):
                provedor.gerar_plano("P")
            http = capturado["cliente"]._client
            self.addCleanup(http.close)
            self.assertFalse(http.trust_env)
            self.assertFalse(_usa_proxy(http, "http://127.0.0.1:11434/api/chat"))

    def test_cliente_do_ollama_cloud_ignora_o_proxy(self):
        with patch.dict(os.environ, VARIAVEIS_PROXY):
            nuvem = ai_engine.OllamaNuvemProvider.__new__(ai_engine.OllamaNuvemProvider)
            nuvem.api_key = "chave-de-teste"
            nuvem._cliente = None
            http = nuvem._obter_cliente()._client
            self.addCleanup(http.close)
            self.assertFalse(http.trust_env)
            self.assertFalse(_usa_proxy(http, "https://ollama.com/api/chat"))


class TestFuncoesDeRedeNaoConfiamNoAmbiente(unittest.TestCase):
    """Cada chamada de rede feita pelo código pede `trust_env=False`."""

    def test_groq_tavily_fontes_e_cve(self):
        chamadas = []

        def espiao(*args, **kwargs):
            chamadas.append(kwargs.get("trust_env", True))
            resposta = Mock(status_code=200)
            resposta.json.return_value = {}
            return resposta

        ambiente = dict(VARIAVEIS_PROXY, GROQ_API_KEY="chave-de-teste")
        with patch.dict(os.environ, ambiente):
            for chamada in (
                lambda: ai_engine.GroqProvider(post=espiao).gerar_resposta("oi"),
                lambda: web_search._pesquisar_tavily("consulta", "chave-de-teste", post=espiao),
                lambda: fontes_cientificas.buscar_wikipedia("atomo", get=espiao),
                lambda: fontes_cientificas.buscar_artigos("atomo", get=espiao),
                lambda: consulta_cve.buscar_cve("CVE-2021-44228", get=espiao),
            ):
                try:
                    chamada()
                except Exception:
                    pass  # a resposta vazia do espião pode dar erro depois do envio
        self.assertEqual(len(chamadas), 5)
        self.assertEqual(set(chamadas), {False})

    def test_jina_reader(self):
        with patch.dict(os.environ, VARIAVEIS_PROXY):
            with patch("leitor_paginas.httpx.stream") as stream:
                stream.side_effect = httpx.ConnectError("sem rede")
                leitor_paginas.ler_pagina("https://exemplo.com/pagina")
        self.assertTrue(stream.called)
        self.assertIs(stream.call_args.kwargs.get("trust_env"), False)


class TestNenhumClienteNovoSemTrava(unittest.TestCase):
    """Varre o código: toda chamada de rede de um `.py` do projeto precisa de
    `trust_env=False`. Pega o cliente que alguém criar daqui em diante."""

    def _arquivos(self):
        ignoradas = {"__pycache__", "dados", "dados_copia_restaurada", "biblioteca",
                     "avaliacoes", "tests"}
        for pasta, subpastas, nomes in os.walk(RAIZ):
            subpastas[:] = [
                p for p in subpastas if not p.startswith(".") and p not in ignoradas
            ]
            for nome in nomes:
                if nome.endswith((".py", ".pyw")):
                    yield os.path.join(pasta, nome)

    def test_nenhum_import_que_esconda_o_cliente_de_rede(self):
        # `from httpx import post` ou `import httpx as h` escapariam da varredura
        # abaixo, que procura `httpx.X(...)` e `ollama.X(...)`.
        suspeitos = []
        for caminho in self._arquivos():
            with open(caminho, encoding="utf-8-sig") as arquivo:
                arvore = ast.parse(arquivo.read(), filename=caminho)
            for no in ast.walk(arvore):
                local = f"{os.path.relpath(caminho, RAIZ)}:{no.lineno}" if hasattr(no, "lineno") else ""
                if isinstance(no, ast.ImportFrom) and (no.module or "").split(".")[0] in {"httpx", "ollama"}:
                    suspeitos.append(local)
                if isinstance(no, ast.Import):
                    suspeitos.extend(
                        local for alias in no.names
                        if alias.name.split(".")[0] in {"httpx", "ollama"} and alias.asname
                    )
        self.assertEqual(suspeitos, [])

    def test_o_post_padrao_do_groq_ja_vem_sem_proxy(self):
        # Scripts de avaliação chamam `provedor._post(...)` sem passar trust_env.
        chamadas = []
        with patch.object(ai_engine.httpx, "post", side_effect=lambda *a, **k: chamadas.append(k)):
            ai_engine.GroqProvider()._post("https://exemplo.invalid", timeout=1)
        self.assertEqual(chamadas, [{"timeout": 1, "trust_env": False}])

    def test_toda_chamada_de_rede_desliga_trust_env(self):
        faltando = []
        total = 0
        for caminho in self._arquivos():
            with open(caminho, encoding="utf-8-sig") as arquivo:
                arvore = ast.parse(arquivo.read(), filename=caminho)
            # `_post_sem_proxy` repassa **kwargs depois de fixar trust_env=False;
            # o teste de comportamento dela está acima.
            isentas = {id(n) for f in ast.walk(arvore)
                       if isinstance(f, ast.FunctionDef) and f.name == "_post_sem_proxy"
                       for n in ast.walk(f)}
            for no in ast.walk(arvore):
                if id(no) in isentas:
                    continue
                if not (isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute)
                        and isinstance(no.func.value, ast.Name)):
                    continue
                if (no.func.value.id, no.func.attr) not in CHAMADAS_DE_REDE:
                    continue
                total += 1
                desligado = any(
                    palavra.arg == "trust_env"
                    and isinstance(palavra.value, ast.Constant)
                    and palavra.value.value is False
                    for palavra in no.keywords
                )
                if not desligado:
                    faltando.append(f"{os.path.relpath(caminho, RAIZ)}:{no.lineno}")
        self.assertGreaterEqual(total, 6)  # o varredor está mesmo achando as chamadas
        self.assertEqual(faltando, [])


if __name__ == "__main__":
    unittest.main()
