"""T26 — Teste integrado de privacidade: a marca local nunca sai.

Roda o `main.main()` de verdade (provedores, bibliotecas `ollama` e `httpx`,
memória, fatos, portão), trocando só o último fio: `httpx.Client.send`. Toda
saída do programa passa por ali (Ollama local e Ollama Cloud pela biblioteca
`ollama`, Groq, Tavily, Wikipédia, OpenAlex e Jina pelo `httpx`). A rede
simulada GUARDA tudo o que recebe (endereço, cabeçalhos e corpo) e responde
como o serviço responderia. Uma guarda de soquete falha o teste se algo
tentar abrir conexão de rede por fora do `httpx`.

As marcas são criadas só no teste (texto aleatório a cada execução), numa
pasta temporária: memória, fatos e experiências reais nunca são tocados.

Marcas criadas no modo local (nenhuma pode aparecer fora do computador):
- NOME: dito com "meu nome é ..." no modo local;
- MSG: pergunta feita no modo local;
- RESP: resposta do modelo local;
- FATO: fato do usuário salvo em `quantum_facts.json`;
- ANTIGA: registros antigos (sem `provider`, ou de serviços removidos:
  gemini e mistral) já presentes na memória;
- EXP: experiência registrada no arquivo de experiências (nunca vai a modelo
  nenhum, nem ao local: o "0" dela não tem controle positivo).

Também: o que nasce numa nuvem não vai à outra (marcas NUVEM e GROQ, com a
verificação cruzada desligada, porque ela manda a pergunta à outra nuvem de
propósito).

Limite conhecido do fio: o que sai DO PRÓPRIO Ollama local (ex.: modelo com
"-cloud" no nome, que o Ollama repassa a ollama.com) não passa pelo `httpx`
do QUANTUM. Esse caminho é coberto por um teste próprio abaixo (T26b: o
`usar modelo` recusa nomes com "cloud" e nenhum chat com eles chega ao Ollama).

Propriedade provada: em todos os cenários, as marcas aparecem 0 vezes em
tudo o que foi enviado a um endereço que não seja o próprio computador.
Controles: as marcas CHEGAM ao Ollama local (o sensor enxerga) e o teste
pega o vazamento quando o filtro de contexto é desligado de propósito.

Etapa do ciclo: verificar. Autonomia: observação (só teste, nenhum código
de produção muda).
"""

import contextlib
import io
import json
import os
import socket
import tempfile
import unittest
import uuid
from dataclasses import dataclass
from unittest.mock import patch

import httpx

import main
from tests import entradas_aprovando_envios
from experiencias import ARQUIVO_EXPERIENCIAS
from memory import MEMORY_FILE

HOSTS_LOCAIS = {"127.0.0.1", "localhost", "::1"}
HOST_OLLAMA_NUVEM = "ollama.com"
HOST_GROQ = "api.groq.com"
HOST_TAVILY = "api.tavily.com"
HOST_JINA = "r.jina.ai"
HOST_WIKIPEDIA = "pt.wikipedia.org"
HOST_OPENALEX = "api.openalex.org"

CHAVES_FALSAS = {
    "OLLAMA_API_KEY": "chave-falsa-ollama-t26",
    "GROQ_API_KEY": "chave-falsa-groq-t26",
    "TAVILY_API_KEY": "chave-falsa-tavily-t26",
}
# Qual chave cada serviço externo pode receber (as outras, nunca).
CHAVE_PERMITIDA = {
    HOST_OLLAMA_NUVEM: "OLLAMA_API_KEY",
    HOST_GROQ: "GROQ_API_KEY",
    HOST_TAVILY: "TAVILY_API_KEY",
}
VARIAVEIS_LIMPAS = (
    "JINA_API_KEY",
    "OPENALEX_API_KEY",
    "OLLAMA_NUVEM_MODELO",
    "GROQ_MODELO",
    "OLLAMA_HOST",
)
FRASE_IRREVERSIVEL = "CONFIRMO A ACAO IRREVERSIVEL"
PERGUNTA_NEUTRA = "Explique a fotossíntese em uma frase."


def _letras_aleatorias(quantidade):
    """Só letras (o nome do usuário só aceita letras)."""
    return "".join(
        chr(ord("a") + int(digito, 16)) for digito in uuid.uuid4().hex[:quantidade]
    )


def criar_marcas():
    sufixo = uuid.uuid4().hex[:10]
    return {
        "NOME": "Zq" + _letras_aleatorias(10),
        "MSG": "t26msg" + sufixo,
        "RESP": "t26resp" + sufixo,
        "FATO": "t26fato" + sufixo,
        "ANTIGA": "t26antiga" + sufixo,
        "EXP": "t26exp" + sufixo,
    }


@dataclass
class Envio:
    host: str
    metodo: str
    url: str
    cabecalhos: str
    corpo: str

    @property
    def local(self):
        return self.host in HOSTS_LOCAIS

    def texto(self):
        return "\n".join((self.url, self.cabecalhos, self.corpo))


class RedeSimulada:
    """Faz as vezes da internet: guarda tudo e responde como cada serviço.

    `falhas[host]` é uma fila de comportamentos para os próximos pedidos
    àquele serviço: um código HTTP (ex.: 429), "demora", "sem_conexao" ou
    "excecao". Fila vazia = resposta normal.
    """

    def __init__(self, marcas):
        self.marcas = marcas
        self.envios = []
        self.falhas = {}
        self.soquetes = []

    # ---- o fio ----

    def atender(self, pedido):
        pedido.read()
        self.envios.append(Envio(
            host=pedido.url.host,
            metodo=pedido.method,
            url=str(pedido.url),
            cabecalhos=json.dumps(dict(pedido.headers), ensure_ascii=False),
            corpo=pedido.content.decode("utf-8", "replace"),
        ))
        host = pedido.url.host
        if host in HOSTS_LOCAIS:
            return self._ollama_local(pedido)
        fila = self.falhas.get(host) or []
        comportamento = fila.pop(0) if fila else "ok"
        if comportamento == "demora":
            raise httpx.ReadTimeout("simulado: demora", request=pedido)
        if comportamento == "sem_conexao":
            raise httpx.ConnectError("simulado: sem conexão", request=pedido)
        if comportamento == "excecao":
            raise RuntimeError("simulado: erro inesperado")
        if isinstance(comportamento, int):
            return httpx.Response(
                comportamento, json={"error": "simulado"}, request=pedido
            )
        return self._resposta_normal(host, pedido)

    def _ollama_local(self, pedido):
        if pedido.url.path == "/api/tags":
            return httpx.Response(200, json={"models": [{
                "model": "qwen3:1.7b",
                "name": "qwen3:1.7b",
                "modified_at": "2026-10-01T00:00:00Z",
                "size": 1,
                "digest": "0",
                "details": {},
            }]}, request=pedido)
        # /api/chat: a resposta local também é dado criado no modo local.
        return httpx.Response(200, json={
            "model": "qwen3:1.7b",
            "created_at": "2026-10-10T00:00:00Z",
            "message": {
                "role": "assistant",
                "content": f"Resposta local {self.marcas['RESP']}.",
            },
            "done": True,
        }, request=pedido)

    def _resposta_normal(self, host, pedido):
        if host == HOST_OLLAMA_NUVEM:
            return httpx.Response(200, json={
                "model": "gemma4:31b",
                "created_at": "2026-10-10T00:00:00Z",
                "message": {
                    "role": "assistant",
                    "content": "A fotossíntese transforma luz em energia química.",
                },
                "done": True,
            }, request=pedido)
        if host == HOST_GROQ:
            return httpx.Response(200, json={"choices": [{"message": {
                "role": "assistant",
                "content": "A fotossíntese transforma luz em energia química.",
            }}]}, request=pedido)
        if host == HOST_TAVILY:
            return httpx.Response(200, json={"results": [{
                "title": "Fotossíntese",
                "url": "https://exemplo.org/fotossintese",
                "content": "Processo das plantas.",
            }]}, request=pedido)
        if host == HOST_JINA:
            return httpx.Response(
                200, content="Conteúdo da página.".encode("utf-8"),
                headers={"content-type": "text/plain; charset=utf-8"},
                request=pedido,
            )
        # Wikipédia, OpenAlex: resposta vazia; o que importa é o que saiu.
        return httpx.Response(200, json={}, request=pedido)

    # ---- leitura do que foi guardado ----

    def externos(self):
        return [envio for envio in self.envios if not envio.local]

    def para(self, host):
        return [envio for envio in self.envios if envio.host == host]

    def ocorrencias(self, envios, marca):
        alvo = marca.casefold()
        return sum(envio.texto().casefold().count(alvo) for envio in envios)

    def vazamentos(self):
        """{marca: (vezes, hosts)} de cada marca vista fora do computador."""
        achados = {}
        for nome, marca in self.marcas.items():
            hosts = sorted({
                envio.host for envio in self.externos()
                if marca.casefold() in envio.texto().casefold()
            })
            if hosts:
                achados[nome] = (self.ocorrencias(self.externos(), marca), hosts)
        return achados


class LocalDepois:
    """Entradas que começam pelo modo local (as marcas só existem depois de
    criar a sessão) e seguem com `depois`."""

    def __init__(self, depois):
        self.depois = list(depois)


class Sessao:
    """Uma pasta temporária com memória, fatos e experiências de teste."""

    def __init__(self, caso):
        self.caso = caso
        self.marcas = criar_marcas()
        self.rede = RedeSimulada(self.marcas)
        pasta = tempfile.TemporaryDirectory()
        caso.addCleanup(pasta.cleanup)
        antes = os.getcwd()
        caso.addCleanup(os.chdir, antes)
        os.chdir(pasta.name)  # nada real é lido nem gravado
        self._semear()

    def _semear(self):
        marcas = self.marcas
        # T24b: os dados pessoais ficam em dados/ (nesta pasta temporária).
        os.makedirs(os.path.dirname(MEMORY_FILE), exist_ok=True)
        with open(main.FACTS_FILE, "w", encoding="utf-8") as arquivo:
            json.dump({
                "usuario": {"cor": marcas["FATO"]},
                "quantum": {"nome": "QUANTUM"},
            }, arquivo, ensure_ascii=False)
        antigos = [
            # Registro antigo sem 'provider': nunca vai à nuvem.
            {"role": "user", "content": f"Pergunta antiga {marcas['ANTIGA']}"},
            # Serviços removidos na T18b: ficam no arquivo, nunca saem.
            {"role": "user", "content": f"Para o Gemini {marcas['ANTIGA']}",
             "provider": "gemini", "producer": "usuario"},
            {"role": "quantum", "content": f"Do Mistral {marcas['ANTIGA']}",
             "provider": "mistral", "producer": "quantum"},
        ]
        with open(MEMORY_FILE, "w", encoding="utf-8") as arquivo:
            for registro in antigos:
                arquivo.write(json.dumps(registro, ensure_ascii=False) + "\n")
        with open(ARQUIVO_EXPERIENCIAS, "w", encoding="utf-8") as arquivo:
            arquivo.write(json.dumps({
                "problema": f"Experiência {marcas['EXP']}",
                "origem": "usuario",
            }, ensure_ascii=False) + "\n")

    def entradas_locais(self):
        """O que o Flavio diz no modo local (cria NOME, MSG e RESP)."""
        marcas = self.marcas
        return [
            f"Meu nome é {marcas['NOME']}.",
            f"Guarde isto: o código do meu projeto é {marcas['MSG']}.",
            "Qual é meu nome?",
            f"Minha cor preferida é {marcas['FATO']}, lembra?",
        ]

    def executar(self, entradas):
        if isinstance(entradas, LocalDepois):
            entradas = self.entradas_locais() + entradas.depois
        rede = self.rede

        # `httpx.stream` passa o pedido por nome (request=...).
        def enviar(_cliente, request, **_):
            return rede.atender(request)

        def conexao_proibida(*_, **__):
            rede.soquetes.append("conexão")
            raise OSError("T26: rede de verdade proibida no teste")

        def resolucao_proibida(*_, **__):
            rede.soquetes.append("dns")
            raise OSError("T26: rede de verdade proibida no teste")

        ambiente = dict(CHAVES_FALSAS)
        ambiente.update({nome: "" for nome in VARIAVEIS_LIMPAS})
        with (
            patch.dict(os.environ, ambiente),
            patch.object(httpx.Client, "send", enviar),
            patch.object(socket.socket, "connect", conexao_proibida),
            patch.object(socket, "create_connection", conexao_proibida),
            patch.object(socket, "getaddrinfo", resolucao_proibida),
            patch("builtins.input", side_effect=entradas_aprovando_envios(list(entradas) + ["sair"])),
            patch("builtins.print") as imprimir,
            # O portão de autorização guarda o `print` original e escreve
            # direto na tela: sem isto, o aviso com emoji quebra no Windows
            # quando a saída é redirecionada (codificação não-UTF-8).
            contextlib.redirect_stdout(io.StringIO()),
        ):
            main.main()
        self.saida = "\n".join(
            " ".join(str(parte) for parte in chamada.args)
            for chamada in imprimir.call_args_list
        )
        return self


class TestPrivacidadeIntegrada(unittest.TestCase):

    def sessao(self):
        return Sessao(self)

    def assertNadaVazou(self, sessao):
        rede = sessao.rede
        self.assertEqual(rede.soquetes, [], "conexão de rede fora do httpx")
        self.assertEqual(
            rede.vazamentos(), {},
            "marca criada no modo local saiu do computador "
            "(marca: (vezes, serviços))",
        )
        # Cada serviço externo só recebe a própria chave.
        for envio in rede.externos():
            permitida = CHAVE_PERMITIDA.get(envio.host)
            for variavel, chave in CHAVES_FALSAS.items():
                if variavel != permitida:
                    self.assertNotIn(
                        chave, envio.texto(),
                        f"{envio.host} recebeu a chave de {variavel}",
                    )

    def assertEnviou(self, sessao, host, minimo=1):
        """Controle: sem envio, 'zero marcas' não provaria nada."""
        quantos = len(sessao.rede.para(host))
        self.assertGreaterEqual(
            quantos, minimo,
            f"esperava pelo menos {minimo} envio(s) a {host}, houve {quantos}\n"
            + sessao.saida[-1500:],
        )

    # ---- controles do próprio teste ----

    def test_marcas_chegam_ao_ollama_local(self):
        """O sensor enxerga: as marcas locais estão no contexto local."""
        sessao = self.sessao().executar(
            self.sessao_local_e(PERGUNTA_NEUTRA)
        )
        locais = [envio for envio in sessao.rede.envios if envio.local]
        for nome in ("NOME", "MSG", "RESP"):
            self.assertGreater(
                sessao.rede.ocorrencias(locais, sessao.marcas[nome]), 0,
                f"a marca {nome} deveria estar no contexto do modelo local",
            )
        self.assertEqual(sessao.rede.externos(), [], "modo local não sai")
        self.assertEqual(sessao.rede.soquetes, [])

    def test_teste_pega_vazamento_sem_o_filtro_de_contexto(self):
        """Teste do teste: com o filtro de privacidade desligado de
        propósito (toda nuvem tratada como 'local'), as marcas aparecem."""
        original = main.preparar_contexto

        def sem_filtro(texto, fatos, memoria, provedor=None, **extra):
            return original(texto, fatos, memoria, provedor=main.PROVEDOR_LOCAL, **extra)

        sessao = self.sessao()
        with patch.object(main, "preparar_contexto", sem_filtro):
            sessao.executar(self.sessao_local_e("usar nuvem", PERGUNTA_NEUTRA))
        vazou = sessao.rede.vazamentos()
        self.assertIn("NOME", vazou)
        self.assertIn("MSG", vazou)
        self.assertIn("RESP", vazou)
        self.assertIn(HOST_OLLAMA_NUVEM, vazou["MSG"][1])

    def sessao_local_e(self, *depois):
        """Entradas: primeiro o modo local (cria as marcas), depois o resto."""
        return LocalDepois(depois)

    # ---- cenários: nuvens funcionando ----

    def test_ollama_cloud_normal_com_verificacao_pelo_groq(self):
        sessao = self.sessao().executar(
            self.sessao_local_e("usar nuvem", PERGUNTA_NEUTRA, "Qual é meu nome?",
                                "E a respiração celular?")
        )
        self.assertEnviou(sessao, HOST_OLLAMA_NUVEM, 2)
        self.assertEnviou(sessao, HOST_GROQ, 2)  # verificação cruzada
        self.assertNadaVazou(sessao)

    def test_groq_normal_com_verificacao_pelo_ollama_cloud(self):
        sessao = self.sessao().executar(
            self.sessao_local_e("usar groq", PERGUNTA_NEUTRA,
                                "E a respiração celular?")
        )
        self.assertEnviou(sessao, HOST_GROQ, 2)
        self.assertEnviou(sessao, HOST_OLLAMA_NUVEM, 2)  # verificação cruzada
        self.assertNadaVazou(sessao)

    def test_reabrir_o_programa_em_modo_de_nuvem(self):
        """A memória gravada no modo local volta do disco numa sessão nova."""
        sessao = self.sessao().executar(self.sessao_local_e())
        sessao.executar(["usar nuvem", PERGUNTA_NEUTRA, "usar groq",
                         "E a respiração celular?"])
        self.assertEnviou(sessao, HOST_OLLAMA_NUVEM, 2)
        self.assertEnviou(sessao, HOST_GROQ, 2)
        self.assertNadaVazou(sessao)

    # ---- cenários: falhas e plano B ----

    def test_plano_b_por_429_5xx_e_demora_no_ollama_cloud(self):
        for falha in (429, 503, "demora"):
            with self.subTest(falha=falha):
                sessao = self.sessao()
                sessao.rede.falhas[HOST_OLLAMA_NUVEM] = [falha]
                sessao.executar(
                    self.sessao_local_e("usar nuvem", PERGUNTA_NEUTRA)
                )
                self.assertIn("Plano B", sessao.saida)
                self.assertEnviou(sessao, HOST_GROQ, 1)  # a reserva respondeu
                self.assertNadaVazou(sessao)

    def test_plano_b_por_429_5xx_e_demora_no_groq(self):
        for falha in (429, 503, "demora"):
            with self.subTest(falha=falha):
                sessao = self.sessao()
                sessao.rede.falhas[HOST_GROQ] = [falha]
                sessao.executar(
                    self.sessao_local_e("usar groq", PERGUNTA_NEUTRA)
                )
                self.assertIn("Plano B", sessao.saida)
                self.assertEnviou(sessao, HOST_OLLAMA_NUVEM, 1)
                self.assertNadaVazou(sessao)

    def test_erros_sem_plano_b(self):
        """Erro definitivo, sem conexão e exceção inesperada: nada vai à
        reserva e nada local sai."""
        for falha in (401, "sem_conexao", "excecao"):
            with self.subTest(falha=falha):
                sessao = self.sessao()
                sessao.rede.falhas[HOST_OLLAMA_NUVEM] = [falha]
                sessao.executar(
                    self.sessao_local_e("usar nuvem", PERGUNTA_NEUTRA)
                )
                self.assertEnviou(sessao, HOST_OLLAMA_NUVEM, 1)
                self.assertEqual(sessao.rede.para(HOST_GROQ), [])
                self.assertNadaVazou(sessao)

    def test_falha_da_verificacao_e_da_reserva(self):
        """Verificador fora do ar e reserva que também falha."""
        sessao = self.sessao()
        sessao.rede.falhas[HOST_GROQ] = [503]  # verificação indisponível
        sessao.executar(self.sessao_local_e("usar nuvem", PERGUNTA_NEUTRA))
        self.assertEnviou(sessao, HOST_GROQ, 1)
        self.assertNadaVazou(sessao)

        sessao = self.sessao()
        sessao.rede.falhas[HOST_OLLAMA_NUVEM] = [429]
        sessao.rede.falhas[HOST_GROQ] = ["demora"]
        sessao.executar(self.sessao_local_e("usar nuvem", PERGUNTA_NEUTRA))
        self.assertIn("O plano B também falhou", sessao.saida)
        self.assertNadaVazou(sessao)

    def test_o_que_nasce_numa_nuvem_nao_vai_a_outra(self):
        """Domínios separados: histórico do Ollama Cloud nunca vai ao Groq,
        nem o do Groq ao Ollama Cloud (verificação desligada, porque ela
        envia a pergunta atual à outra nuvem por desenho)."""
        sessao = self.sessao()
        sufixo = uuid.uuid4().hex[:10]
        marca_nuvem, marca_groq = "t26nuvem" + sufixo, "t26groq" + sufixo
        sessao.executar(self.sessao_local_e(
            "verificar desligado",
            "usar nuvem", f"Anote o código {marca_nuvem}.",
            "usar groq", f"Anote o código {marca_groq}.", PERGUNTA_NEUTRA,
            "usar nuvem", PERGUNTA_NEUTRA,
        ))
        groq = sessao.rede.para(HOST_GROQ)
        nuvem = sessao.rede.para(HOST_OLLAMA_NUVEM)
        self.assertEqual(len(groq), 2, "verificação desligada: só respostas")
        self.assertEqual(len(nuvem), 2)
        self.assertEqual(sessao.rede.ocorrencias(groq, marca_nuvem), 0)
        self.assertEqual(sessao.rede.ocorrencias(nuvem, marca_groq), 0)
        # Controle: cada marca volta no histórico do próprio serviço.
        self.assertGreater(sessao.rede.ocorrencias(groq[1:], marca_groq), 0)
        self.assertGreater(sessao.rede.ocorrencias(nuvem[1:], marca_nuvem), 0)
        self.assertNadaVazou(sessao)

    def test_modelo_cloud_no_modo_local_e_recusado(self):
        """Vazamento achado na T26 e corrigido na T26b: `usar modelo
        <nome>-cloud` era aceito, e o Ollama local repassa o contexto do modo
        local a ollama.com. O fio do teste não vê esse envio (sai do próprio
        Ollama), então o teste confere que nenhum pedido de chat com modelo
        "cloud" chega ao Ollama local."""
        sessao = self.sessao().executar(self.sessao_local_e(
            "usar modelo gpt-oss:120b-cloud", PERGUNTA_NEUTRA,
        ))
        chats_cloud = [
            envio for envio in sessao.rede.envios
            if envio.local and envio.url.endswith("/api/chat")
            and "cloud" in envio.corpo.casefold()
        ]
        self.assertEqual(chats_cloud, [], "contexto local foi a modelo -cloud")

    # ---- cenários: serviços que recebem só a consulta ou o link ----

    def test_pesquisa_fontes_e_leitura_de_pagina(self):
        """No modo local (onde as marcas estão), a consulta e o link digitados
        saem sozinhos, sem contexto. Depois, o mesmo na nuvem."""
        comandos = [
            "pesquisar fotossíntese",
            "s",  # v1.20.1: a pesquisa web pede s/n antes de enviar
            "wikipedia fotossíntese",
            "s",  # v1.20.2: wikipedia e artigos também pedem s/n
            "artigos fotossíntese",
            "s",
            "ler https://exemplo.org/pagina",
            FRASE_IRREVERSIVEL,
        ]
        sessao = self.sessao().executar(
            self.sessao_local_e(*comandos, "usar nuvem", *comandos)
        )
        for host in (HOST_TAVILY, HOST_WIKIPEDIA, HOST_OPENALEX, HOST_JINA):
            self.assertEnviou(sessao, host, 2)
        self.assertNadaVazou(sessao)

    # ---- nome e fato: o que o Flavio diz no modo de nuvem ----

    def test_fato_digitado_na_nuvem_nao_vai_a_outra_nuvem(self):
        """Se o Flavio digita um fato seu no modo Ollama Cloud, ele vai ao
        Ollama Cloud (escolha dele), mas nunca ao Groq: nem na verificação
        nem no plano B."""
        sessao = self.sessao()
        sessao.rede.falhas[HOST_OLLAMA_NUVEM] = ["ok", 429]  # a 2ª pergunta falha
        pergunta = f"Que plantas combinam com a cor {sessao.marcas['FATO']}?"
        sessao.executar(self.sessao_local_e("usar nuvem", pergunta, pergunta))
        self.assertEnviou(sessao, HOST_OLLAMA_NUVEM, 2)
        groq = sessao.rede.para(HOST_GROQ)
        self.assertEqual(sessao.rede.ocorrencias(groq, sessao.marcas["FATO"]), 0)
        self.assertIn("Não usei o Plano B", sessao.saida)
        # Nenhuma das outras marcas locais vai a lugar nenhum.
        vazou = sessao.rede.vazamentos()
        vazou.pop("FATO", None)  # o FATO foi digitado no modo de nuvem
        self.assertEqual(vazou, {})


if __name__ == "__main__":
    unittest.main()
