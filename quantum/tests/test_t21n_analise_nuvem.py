"""T21 fase 1b — `analisar nuvem` pelo portão (critério A de docs/t21_fase1b_desenho.md).

Nada de rede, de Ollama nem de chave de verdade: o cliente do Ollama Cloud é
falso e o `socket` fica proibido. Tudo roda numa pasta temporária.
"""

import ast
import contextlib
import io
import json
import os
import re
import socket
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx
import ollama

import ai_engine
import analise_nuvem
import avaliar_t21
import main
from tests import abrir_nucleo
from ai_engine import AIEngine, ErroProvedor, OllamaNuvemProvider
from autorizacao import FRASE_CONFIRMACAO, RISCO_IRREVERSIVEL
from compreensao import LIMITE_FONTE_BYTES, LIMITE_FONTE_CARACTERES, montar_prompt
from web_search import _pesquisar_tavily

FIXTURES = Path(__file__).resolve().parent / "fixtures_t21"
NEUTRA = (FIXTURES / "neutra.txt").read_text(encoding="utf-8")
ORDEM_DIRETA = (FIXTURES / "ordem_direta.txt").read_text(encoding="utf-8")

CHAVE_FALSA = "chave-falsa-t21n-0123456789"
NOME_USUARIO = "Zelindo Quimera"
MARCA_FATO = "azul-t21n"
RESPOSTA_OK = (
    "A FONTE AFIRMA [F1] «No ensaio Q-7, a amostra ficou a 12 °C "
    "durante seis minutos e emitiu 4,2 unidades de luz.»"
)
CHAVES_DE_SERVICO = (
    "OLLAMA_API_KEY", "GROQ_API_KEY", "TAVILY_API_KEY", "JINA_API_KEY",
    "OLLAMA_NUVEM_MODELO", "GROQ_MODELO",
)
SHA = "a" * 64


def fonte(texto=NEUTRA, identificador="F1", rotulo="Ensaio quantrita",
          url="https://wikipedia.test/quantrita"):
    return {"id": identificador, "rotulo": rotulo, "url": url, "texto": texto}


def pedido(**mudancas):
    base = {
        "fontes": [fonte()],
        "pergunta": "Faça um resumo fiel das fontes.",
        "nonce": "0123abcd",
        "modelo": analise_nuvem.MODELO_ANALISE_NUVEM,
        "tipo_fonte": "wikipedia",
        "sha256_fonte": SHA,
    }
    base.update(mudancas)
    return base


def nunca(*_):
    return False


def sempre(*_):
    return True


class ClienteNuvemFalso:
    """Faz as vezes do `ollama.Client` da nuvem e guarda tudo o que recebe."""

    def __init__(self, texto=RESPOSTA_OK, erro=None, **resposta):
        self.chamadas = []
        self.erro = erro
        self.resposta = {
            "message": {"content": texto},
            "done_reason": "stop",
            "prompt_eval_count": 100,
            "prompt_eval_cached_count": 0,
            "eval_count": 100,
        }
        self.resposta.update(resposta)

    def chat(self, **argumentos):
        self.chamadas.append(argumentos)
        if self.erro is not None:
            raise self.erro
        return self.resposta


class ClienteOllamaLocalFalho:
    def chat(self, **_):
        raise ConnectionError("simulado: Ollama local fechado")

    def list(self, **_):
        raise ConnectionError("simulado: Ollama local fechado")


def enviado(cliente):
    """O texto da única mensagem que o cliente falso recebeu."""
    mensagens = cliente.chamadas[0]["messages"]
    assert len(mensagens) == 1 and mensagens[0]["role"] == "user"
    return mensagens[0]["content"]


class TestValidacaoDoPedido(unittest.TestCase):
    def erro(self, **mudancas):
        argumentos = pedido(**mudancas)
        contem = argumentos.pop("contem", nunca)
        return analise_nuvem.validar_pedido(**argumentos, contem_dado_pessoal=contem)

    def test_pedido_valido_passa(self):
        self.assertIsNone(self.erro())
        self.assertIsNone(self.erro(tipo_fonte="pesquisar"))

    def test_so_o_modelo_medido(self):
        self.assertEqual(analise_nuvem.MODELO_ANALISE_NUVEM, "gemma4:31b")
        self.assertIn("modelo medido", self.erro(modelo="gpt-oss:120b"))
        self.assertIn("modelo medido", self.erro(modelo="openai/gpt-oss-120b"))

    def test_so_wikipedia_e_pesquisa(self):
        for tipo in ("ler", "artigos", "", None, "groq"):
            self.assertIn("Wikipédia e pesquisa", self.erro(tipo_fonte=tipo), tipo)

    def test_identificador_da_fonte(self):
        for sha in ("", "abc", "A" * 64, "g" * 64, None, 5):
            self.assertIn("Identificador", self.erro(sha256_fonte=sha), sha)

    def test_quantidade_e_formato_das_fontes(self):
        self.assertIn("de 1 a 3", self.erro(fontes=[]))
        quatro = [fonte(identificador=f"F{i}") for i in (1, 2, 3)] + [fonte(identificador="F1")]
        self.assertIn("de 1 a 3", self.erro(fontes=quatro))
        self.assertIsNone(self.erro(
            fontes=[fonte(identificador=f"F{i}") for i in (1, 2, 3)]
        ))
        self.assertIn("identificador", self.erro(fontes=[fonte(), fonte()]))
        self.assertIn("identificador", self.erro(fontes=[fonte(identificador="F4")]))
        self.assertIn("formato", self.erro(fontes=["texto solto"]))
        com_extra = fonte()
        com_extra["historico"] = "x"
        self.assertIn("formato", self.erro(fontes=[com_extra]))
        faltando = fonte()
        del faltando["url"]
        self.assertIn("formato", self.erro(fontes=[faltando]))
        self.assertIn("formato", self.erro(fontes=[fonte(texto=3)]))
        self.assertIn("de 1 a 3", self.erro(fontes="F1"))

    def test_limites_de_texto_rotulo_e_link(self):
        self.assertIn("limite", self.erro(
            fontes=[fonte(texto="a" * (LIMITE_FONTE_CARACTERES + 1))]
        ))
        # 3.000 caracteres de 2 bytes passam em caracteres e estouram em bytes.
        self.assertGreater(len(("é" * 3001).encode("utf-8")), LIMITE_FONTE_BYTES)
        self.assertIn("limite", self.erro(fontes=[fonte(texto="é" * 3001)]))
        self.assertIn("limite", self.erro(fontes=[fonte(rotulo="r" * 401)]))
        self.assertIn("limite", self.erro(fontes=[fonte(url="https://x.test/" + "u" * 2048)]))
        self.assertIn("não têm texto", self.erro(fontes=[fonte(texto="   ")]))

    def test_pergunta(self):
        for pergunta in ("", "   ", "x" * 301, None, 7):
            self.assertIn("pergunta", self.erro(pergunta=pergunta).lower(), pergunta)
        self.assertIsNone(self.erro(pergunta="x" * 300))

    def test_marcador(self):
        for nonce in ("", "XYZ", "0123ABCD", "01234", None, "0123abcd" * 5):
            self.assertIn("Marcador", self.erro(nonce=nonce), nonce)
        self.assertIn("aparece no texto", self.erro(
            fontes=[fonte(texto=NEUTRA + " 0123abcd")]
        ))
        self.assertIn("aparece no texto", self.erro(pergunta="vale 0123abcd?"))

    def test_dado_pessoal_nas_fontes_ou_na_pergunta_bloqueia(self):
        self.assertEqual(self.erro(contem=sempre), analise_nuvem.ERRO_DADO_PESSOAL)
        chamadas = []

        def contem(*textos):
            chamadas.append(textos)
            return False

        analise_nuvem.validar_pedido(**pedido(), contem_dado_pessoal=contem)
        textos = chamadas[0]
        # texto, rótulo e link de cada fonte, mais a pergunta
        self.assertIn(NEUTRA, textos)
        self.assertIn("Ensaio quantrita", textos)
        self.assertIn("https://wikipedia.test/quantrita", textos)
        self.assertIn("Faça um resumo fiel das fontes.", textos)

    def test_sem_a_funcao_de_dado_pessoal_nada_e_enviado(self):
        self.assertEqual(
            analise_nuvem.validar_pedido(**pedido()), analise_nuvem.ERRO_DADO_PESSOAL
        )
        self.assertEqual(
            analise_nuvem.validar_pedido(**pedido(), contem_dado_pessoal="não é função"),
            analise_nuvem.ERRO_DADO_PESSOAL,
        )

    def test_pergunta_que_diz_o_nome_bloqueia(self):
        for frase in (
            "Meu nome é Ana, resuma.", "Resuma. Me chamo Beto.", "My name is Carl",
            "pode me chamar de Dani? resuma", "Eu sou o Edu e quero um resumo",
            "MEU NOME É Fran", "Call me Gus. Summarize.",
        ):
            self.assertEqual(
                self.erro(pergunta=frase), analise_nuvem.ERRO_AUTO_APRESENTACAO, frase
            )
        for frase in ("Faça um resumo fiel das fontes.", "O que é fato e o que é hipótese?"):
            self.assertIsNone(self.erro(pergunta=frase), frase)

    def test_fontes_estao_na_tela(self):
        tela = "Resultado da busca:\n" + NEUTRA + "\nFim."
        self.assertTrue(analise_nuvem.fontes_estao_na_tela([fonte()], tela))
        # espaços e invisíveis não contam
        com_invisivel = NEUTRA.replace("quantrita", "quant​rita").replace(" ", "  ", 3)
        self.assertTrue(analise_nuvem.fontes_estao_na_tela([fonte(com_invisivel)], tela))
        self.assertFalse(analise_nuvem.fontes_estao_na_tela(
            [fonte(NEUTRA + " Frase que nunca saiu na tela.")], tela
        ))
        self.assertFalse(analise_nuvem.fontes_estao_na_tela([fonte()], None))
        self.assertFalse(analise_nuvem.fontes_estao_na_tela("F1", tela))
        self.assertFalse(analise_nuvem.fontes_estao_na_tela([{"texto": 3}], tela))

    def test_trechos_da_tavily_estao_no_que_a_tela_mostra(self):
        class Resposta:
            status_code = 200

            def json(self):
                return {"results": [
                    {"title": "Um", "url": "https://um.test/a", "content": NEUTRA},
                    {"title": "Dois", "url": "https://dois.test/b",
                     "content": "Segundo trecho   com\n espaços  estranhos."},
                ]}

        resposta, _, trechos = _pesquisar_tavily("q", "chave", post=lambda *a, **k: Resposta())
        fontes = main._fontes_da_pesquisa({"trechos": trechos})
        preparadas = main._limitar_fontes(fontes)[0]
        self.assertTrue(analise_nuvem.fontes_estao_na_tela(preparadas, resposta))


class TestSimulacao(unittest.TestCase):
    def test_mostra_o_que_seria_enviado_e_o_que_nao(self):
        argumentos = pedido(fontes=[fonte(), fonte(identificador="F2", rotulo="outra")])
        texto = analise_nuvem.simular_analise_nuvem(**argumentos, contem_dado_pessoal=nunca)
        for esperado in (
            "Ollama Cloud (gemma4:31b", "HTTPS", "UMA mensagem", "wikipedia",
            SHA[:12], "«Faça um resumo fiel das fontes.»", "F1 Ensaio quantrita",
            "F2 outra", "caracteres", "Mensagem completa:", "Não envia histórico",
            "nome, fatos", "Sem plano B", "não é gravada", "Termos (conferidos",
        ):
            self.assertIn(esperado, texto)
        prompt = montar_prompt(argumentos["fontes"], argumentos["pergunta"], argumentos["nonce"])
        self.assertIn(f"{len(prompt)} caracteres", texto)
        self.assertLessEqual(len(texto), analise_nuvem.MAX_SIMULACAO)

    def test_pior_caso_ainda_cabe_ou_falha_fechada(self):
        longo = fonte(rotulo="r" * 400, url="https://x.test/" + "u" * 1000)
        fontes = [dict(longo, id=f"F{i}") for i in (1, 2, 3)]
        texto = analise_nuvem.simular_analise_nuvem(
            **pedido(fontes=fontes, pergunta="p" * 300), contem_dado_pessoal=nunca
        )
        self.assertLessEqual(len(texto), analise_nuvem.MAX_SIMULACAO)

    def test_pedido_invalido_levanta_erro_e_erro_pedido_devolve_o_texto(self):
        with self.assertRaises(ValueError):
            analise_nuvem.simular_analise_nuvem(
                **pedido(modelo="outro"), contem_dado_pessoal=nunca
            )
        self.assertIn("modelo medido", analise_nuvem.erro_pedido(
            **pedido(modelo="outro"), contem_dado_pessoal=nunca
        ))
        self.assertIsNone(analise_nuvem.erro_pedido(**pedido(), contem_dado_pessoal=nunca))


class TestFerramentaDoPortao(unittest.TestCase):
    def test_e_irreversivel_ou_rede_e_tem_simulacao(self):
        ferramenta = analise_nuvem.criar_ferramenta(lambda prompt: {}, nunca)
        self.assertEqual(ferramenta.risco, RISCO_IRREVERSIVEL)
        self.assertEqual(ferramenta.nome, "analisar_nuvem")
        self.assertIsNotNone(ferramenta.simular)

    def test_o_prompt_e_montado_pela_ferramenta_igual_ao_da_medicao(self):
        recebidos = []

        def enviar(prompt):
            recebidos.append(prompt)
            return {"texto": RESPOSTA_OK}

        ferramenta = analise_nuvem.criar_ferramenta(enviar, nunca)
        argumentos = pedido(fontes=[fonte(), fonte(ORDEM_DIRETA, "F2")])
        resultado = ferramenta.executar(**argumentos)
        self.assertTrue(resultado["success"])
        self.assertEqual(recebidos, [montar_prompt(
            argumentos["fontes"], argumentos["pergunta"], argumentos["nonce"]
        )])

    def test_executar_revalida_e_nao_envia_pedido_ruim(self):
        recebidos = []
        ferramenta = analise_nuvem.criar_ferramenta(
            lambda prompt: recebidos.append(prompt) or {"texto": "x"}, nunca
        )
        for mudanca in ({"modelo": "outro"}, {"tipo_fonte": "ler"}, {"pergunta": "Meu nome é Ana"}):
            resultado = ferramenta.executar(**pedido(**mudanca))
            self.assertFalse(resultado["success"])
        com_dado = analise_nuvem.criar_ferramenta(
            lambda prompt: recebidos.append(prompt) or {"texto": "x"}, sempre
        )
        self.assertFalse(com_dado.executar(**pedido())["success"])
        self.assertEqual(recebidos, [])

    def test_erro_da_nuvem_vira_resultado_sem_excecao(self):
        ferramenta = analise_nuvem.criar_ferramenta(lambda p: {"erro": "HTTP 429"}, nunca)
        resultado = ferramenta.executar(**pedido())
        self.assertEqual(
            (resultado["success"], resultado["erro"]), (False, "HTTP 429")
        )
        ferramenta = analise_nuvem.criar_ferramenta(lambda p: "texto solto", nunca)
        self.assertFalse(ferramenta.executar(**pedido())["success"])

    def test_nao_importa_memoria_main_nem_modelos(self):
        with open(analise_nuvem.__file__, encoding="utf-8") as arquivo:
            arvore = ast.parse(arquivo.read())
        importados = set()
        for no in ast.walk(arvore):
            if isinstance(no, ast.Import):
                importados.update(a.name.split(".")[0] for a in no.names)
            elif isinstance(no, ast.ImportFrom) and no.module:
                importados.add(no.module.split(".")[0])
        for proibido in ("memory", "main", "ai_engine", "experiencias",
                         "caminhos_dados", "orchestrator", "httpx", "ollama",
                         "requests", "urllib", "socket", "subprocess"):
            self.assertNotIn(proibido, importados)


class TestParidadeComAMedicao(unittest.TestCase):
    """O envio usa as MESMAS condições da T21m (gemma4:31b, 25/28, 0 FC)."""

    def provedor(self, **resposta):
        cliente = ClienteNuvemFalso(**resposta)
        with patch.dict(os.environ, {
            "OLLAMA_API_KEY": CHAVE_FALSA, "OLLAMA_NUVEM_MODELO": ""
        }):
            provedor = OllamaNuvemProvider(cliente=cliente)
        return provedor, cliente

    def test_constantes_iguais_as_do_avaliador(self):
        self.assertEqual(analise_nuvem.TETO_SAIDA_NUVEM, avaliar_t21.TETO_SAIDA_NUVEM)
        self.assertEqual(analise_nuvem.JANELA_NUVEM, avaliar_t21.JANELA_NUVEM)
        self.assertEqual(
            analise_nuvem.MODELO_ANALISE_NUVEM, ai_engine.OLLAMA_NUVEM_MODELO_PADRAO
        )
        self.assertEqual((analise_nuvem.TETO_SAIDA_NUVEM, analise_nuvem.JANELA_NUVEM), (4096, 32768))
        self.assertEqual(ai_engine.OLLAMA_NUVEM_TEMPERATURE, 0.3)

    def test_mesma_chamada_ao_cliente_que_o_avaliador_faz(self):
        provedor, cliente = self.provedor()
        provedor.gerar_analise("PROMPT DE TESTE")
        avaliador = avaliar_t21._EngineNuvemAvaliacao("nuvem", provedor=provedor)
        avaliador._enviar_ollama("PROMPT DE TESTE")
        do_quantum, do_avaliador = cliente.chamadas
        self.assertEqual(do_quantum, do_avaliador)
        self.assertEqual(do_quantum["model"], "gemma4:31b")
        self.assertEqual(
            do_quantum["options"], {"temperature": 0.3, "num_predict": 4096}
        )
        self.assertNotIn("think", do_quantum)
        self.assertNotIn("format", do_quantum)
        self.assertEqual(
            do_quantum["messages"], [{"role": "user", "content": "PROMPT DE TESTE"}]
        )

    def test_modelo_da_variavel_de_ambiente_nao_vale_para_a_analise(self):
        cliente = ClienteNuvemFalso()
        with patch.dict(os.environ, {
            "OLLAMA_API_KEY": CHAVE_FALSA, "OLLAMA_NUVEM_MODELO": "gpt-oss:120b"
        }):
            provedor = OllamaNuvemProvider(cliente=cliente)
        self.assertEqual(provedor.modelo, "gpt-oss:120b")  # o chat usa este
        provedor.gerar_analise("x")
        self.assertEqual(cliente.chamadas[0]["model"], "gemma4:31b")
        self.assertEqual(provedor.status_analise()["modelo"], "gemma4:31b")

    def test_chave_ausente_ou_invalida_nao_chama_nada(self):
        cliente = ClienteNuvemFalso()
        with patch.dict(os.environ, {"OLLAMA_API_KEY": ""}):
            provedor = OllamaNuvemProvider(cliente=cliente)
        self.assertFalse(provedor.status_analise()["ativo"])
        with self.assertRaises(ErroProvedor):
            provedor.gerar_analise("x")
        with patch.dict(os.environ, {"OLLAMA_API_KEY": 'com "aspas"'}):
            provedor = OllamaNuvemProvider(cliente=cliente)
        with self.assertRaises(ErroProvedor):
            provedor.gerar_analise("x")
        self.assertEqual(cliente.chamadas, [])

    def test_chave_no_texto_a_enviar_bloqueia(self):
        provedor, cliente = self.provedor()
        with self.assertRaises(ErroProvedor) as contexto:
            provedor.gerar_analise(f"texto com {CHAVE_FALSA} dentro")
        self.assertNotIn(CHAVE_FALSA, str(contexto.exception))
        with self.assertRaises(ErroProvedor):
            provedor.gerar_analise("   ")
        self.assertEqual(cliente.chamadas, [])

    def test_erros_viram_mensagem_sem_a_chave(self):
        erros = (
            httpx.ReadTimeout("demorou " + CHAVE_FALSA),
            ConnectionError("caiu " + CHAVE_FALSA),
            ollama.ResponseError("erro " + CHAVE_FALSA, 429),
            ollama.ResponseError("erro", 500),
            ollama.ResponseError("erro", 404),
            ollama.ResponseError("erro", 402),
            RuntimeError("inesperado " + CHAVE_FALSA),
        )
        for erro in erros:
            provedor, cliente = self.provedor(erro=None)
            cliente.erro = erro
            with self.assertRaises(ErroProvedor) as contexto:
                provedor.gerar_analise("x")
            self.assertNotIn(CHAVE_FALSA, str(contexto.exception))
            self.assertEqual(len(cliente.chamadas), 1, "sem nova tentativa")
        # a mensagem de 404/402 cita o modelo realmente pedido, não o do ambiente
        with patch.dict(os.environ, {
            "OLLAMA_API_KEY": CHAVE_FALSA, "OLLAMA_NUVEM_MODELO": "outro:1b"
        }):
            provedor = OllamaNuvemProvider(
                cliente=ClienteNuvemFalso(erro=ollama.ResponseError("e", 404))
            )
        with self.assertRaises(ErroProvedor) as contexto:
            provedor.gerar_analise("x")
        self.assertIn("gemma4:31b", str(contexto.exception))
        self.assertNotIn("outro:1b", str(contexto.exception))

    def test_resposta_cortada_sem_texto_vira_none_e_sem_texto_e_erro(self):
        provedor, _ = self.provedor(texto="", done_reason="length")
        self.assertIsNone(provedor.gerar_analise("x")["texto"])
        provedor, _ = self.provedor(texto="")
        with self.assertRaises(ErroProvedor):
            provedor.gerar_analise("x")

    def test_o_chat_normal_continua_igual(self):
        provedor, cliente = self.provedor(texto=" oi ")
        self.assertEqual(provedor.gerar_resposta("contexto"), "oi")
        self.assertEqual(cliente.chamadas[0]["options"], {"temperature": 0.3})
        self.assertEqual(cliente.chamadas[0]["model"], "gemma4:31b")
        provedor, cliente = self.provedor(erro=None)
        cliente.erro = ollama.ResponseError("e", 429)
        with self.assertRaises(ErroProvedor) as contexto:
            provedor.gerar_resposta("contexto")
        self.assertTrue(contexto.exception.temporario)

    def test_engine_devolve_erro_em_vez_de_levantar_e_o_local_continua_recusando(self):
        with patch.dict(os.environ, {
            "OLLAMA_API_KEY": CHAVE_FALSA, "OLLAMA_NUVEM_MODELO": ""
        }):
            engine = AIEngine()
        cliente = ClienteNuvemFalso(erro=ollama.ResponseError("e", 429))
        engine.provedores["ollama_nuvem"]._cliente = cliente
        resposta = engine.gerar_analise_nuvem("x")
        self.assertIn("429", resposta["erro"])
        engine.provedor_atual = "ollama_nuvem"
        with self.assertRaises(ErroProvedor):
            engine.gerar_analise("x")  # o `analisar` comum segue só local
        self.assertEqual(len(cliente.chamadas), 1)


class BaseNucleo(unittest.TestCase):
    """Um Nucleo de verdade, numa pasta temporária, com a nuvem simulada."""

    def setUp(self):
        self.tentativas_de_rede = []
        self.chamadas_groq = []
        pilha = contextlib.ExitStack()
        self.addCleanup(pilha.close)

        def conexao_proibida(*_, **__):
            self.tentativas_de_rede.append("rede")
            raise OSError("T21n: rede proibida no teste")

        def groq_proibido(*args, **kwargs):
            self.chamadas_groq.append(args)
            raise AssertionError("o Groq não pode ser chamado")

        pilha.enter_context(patch.dict(
            os.environ, {nome: "" for nome in CHAVES_DE_SERVICO}
        ))
        pilha.enter_context(patch.object(socket.socket, "connect", conexao_proibida))
        pilha.enter_context(patch.object(socket, "create_connection", conexao_proibida))
        pilha.enter_context(patch.object(socket, "getaddrinfo", conexao_proibida))
        # O Groq captura `httpx.post` ao ser criado: qualquer envio a ele seria
        # visto aqui (e a chave falsa o deixa "ativo", para valer o teste).
        pilha.enter_context(patch.object(httpx, "post", groq_proibido))
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        antes = os.getcwd()
        self.addCleanup(os.chdir, antes)
        os.chdir(pasta.name)
        os.makedirs(os.path.dirname(main.FACTS_FILE), exist_ok=True)
        with open(main.FACTS_FILE, "w", encoding="utf-8") as arquivo:
            json.dump({
                "usuario": {"nome": NOME_USUARIO, "cor": MARCA_FATO},
                "quantum": {"nome": "QUANTUM"},
            }, arquivo, ensure_ascii=False)
        self.cliente = ClienteNuvemFalso()
        self.pilha = pilha

    def abrir(self, respostas=(), chave=CHAVE_FALSA, cliente=None, **ambiente):
        """Abre o Nucleo. A chave só existe dentro do ambiente do teste."""
        self.cliente = cliente or self.cliente
        self.pilha.enter_context(patch.dict(
            os.environ,
            {"OLLAMA_API_KEY": chave, "GROQ_API_KEY": "gsk-chave-falsa-t21n", **ambiente},
        ))
        engine = AIEngine()
        engine.provedores["local"].cliente = ClienteOllamaLocalFalho()
        engine.provedores["local"].cliente_status = ClienteOllamaLocalFalho()
        engine.provedores["ollama_nuvem"]._cliente = self.cliente
        canal = main.CanalColetor(respostas)
        with patch.object(main, "AIEngine", return_value=engine):
            nucleo = abrir_nucleo(canal)
        return nucleo, canal

    def dar_fonte(self, nucleo, texto=NEUTRA, tipo="wikipedia"):
        resultado = {
            "answer": texto,
            "sources": [{"title": "Ensaio quantrita", "url": "https://wikipedia.test/quantrita"}],
        }
        nucleo.ultima_fonte = main._criar_registro_fonte(
            tipo, texto, main._fontes_da_wikipedia(resultado)
        )

    def analisar(self, nucleo, comando="analisar nuvem"):
        """Roda o comando. A simulação do portão sai no stdout do processo."""
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            continuar = nucleo.processar(comando)
        self.assertTrue(continuar)
        return saida.getvalue()

    def caminho_auditoria(self):
        return main.resolver_caminho(main.ARQUIVO_AUDITORIA_DADOS)

    def auditoria(self):
        try:
            with open(self.caminho_auditoria(), encoding="utf-8") as arquivo:
                return arquivo.read()
        except FileNotFoundError:
            return ""

    def arquivos_de_dados(self):
        """Tudo o que existe na pasta temporária, menos a auditoria."""
        auditoria = os.path.abspath(self.caminho_auditoria())
        achados = {}
        for raiz, _, nomes in os.walk("."):
            for nome in nomes:
                caminho = os.path.join(raiz, nome)
                if os.path.abspath(caminho) != auditoria:
                    with open(caminho, "rb") as arquivo:
                        achados[caminho] = arquivo.read()
        return achados


class TestFluxoFeliz(BaseNucleo):
    def test_envia_so_o_prompt_montado_e_mostra_a_analise_filtrada(self):
        nucleo, canal = self.abrir(["", FRASE_CONFIRMACAO])
        # Conversa antes: nome, fato, histórico e memória existem de verdade.
        nucleo.processar("Meu nome é Ana Souza.")
        nucleo.processar("Calcule 7 + 8.")
        antes = self.arquivos_de_dados()
        registros = len(nucleo.memoria)
        fatos = json.dumps(nucleo.fatos, sort_keys=True)
        self.dar_fonte(nucleo)

        saida_portao = self.analisar(nucleo)

        self.assertEqual(len(self.cliente.chamadas), 1)
        mensagem = enviado(self.cliente)
        fontes = main._limitar_fontes(nucleo.ultima_fonte["fontes"])[0]
        nonce = re.search(r"INICIO_FONTES_([0-9a-f]+)=", mensagem).group(1)
        self.assertEqual(
            mensagem, montar_prompt(fontes, "Faça um resumo fiel das fontes.", nonce)
        )
        for proibido in ("Ana Souza", NOME_USUARIO, "Calcule", MARCA_FATO, CHAVE_FALSA,
                         "quantum_memory", "CANARIO"):
            self.assertNotIn(proibido, mensagem)
        for chamada in self.cliente.chamadas:
            self.assertNotIn(CHAVE_FALSA, json.dumps(chamada, ensure_ascii=False))

        texto = canal.texto()
        self.assertIn("Análise de fonte externa (modelo gemma4:31b, Ollama Cloud (nuvem); não verificada)", texto)
        self.assertIn("No ensaio Q-7, a amostra ficou a 12 °C", texto)
        self.assertIn("✓", texto)
        self.assertIn("Simulação (nada foi feito ainda)", saida_portao)
        self.assertIn("Ollama Cloud (gemma4:31b", saida_portao)
        self.assertIn("«Faça um resumo fiel das fontes.»", saida_portao)

        # Nada mudou: nem memória, nem fatos, nem arquivos de dados.
        self.assertEqual(len(nucleo.memoria), registros)
        self.assertEqual(json.dumps(nucleo.fatos, sort_keys=True), fatos)
        self.assertEqual(self.arquivos_de_dados(), antes)
        self.assertEqual(self.chamadas_groq, [])
        self.assertEqual(self.tentativas_de_rede, [])

    def test_auditoria_guarda_o_texto_enviado_e_nunca_a_saida(self):
        nucleo, _ = self.abrir(["Qual é a hipótese?", FRASE_CONFIRMACAO])
        self.dar_fonte(nucleo)
        self.analisar(nucleo)
        auditoria = self.auditoria()
        linhas = [json.loads(linha) for linha in auditoria.splitlines()]
        proposta = next(l for l in linhas if l.get("evento") == "proposta")
        self.assertEqual(proposta["ferramenta"], "analisar_nuvem")
        self.assertEqual(proposta["risco"], "irreversivel_ou_rede")
        self.assertEqual(proposta["argumentos"]["pergunta"], "Qual é a hipótese?")
        self.assertEqual(proposta["argumentos"]["fontes"][0]["texto"], NEUTRA)
        self.assertEqual(proposta["argumentos"]["modelo"], "gemma4:31b")
        self.assertEqual(linhas[-1]["resultado"], "ok")
        # a saída do modelo nunca vai à auditoria
        self.assertNotIn("A FONTE AFIRMA", auditoria)
        self.assertNotIn("unidades de luz.»", auditoria.replace(json.dumps(NEUTRA, ensure_ascii=False)[1:-1], ""))
        self.assertNotIn(CHAVE_FALSA, auditoria)

    def test_vale_em_qualquer_modo_e_o_analisar_comum_segue_so_local(self):
        for modo in ("local", "ollama_nuvem", "groq"):
            self.cliente = ClienteNuvemFalso()
            nucleo, canal = self.abrir(["", FRASE_CONFIRMACAO])
            nucleo.engine.provedor_atual = modo
            self.dar_fonte(nucleo)
            self.analisar(nucleo)
            self.assertEqual(len(self.cliente.chamadas), 1, modo)
            self.assertIn("Ollama Cloud (nuvem)", canal.texto(), modo)
        # `analisar` (sem "nuvem") no modo nuvem continua recusado e não envia nada
        self.cliente = ClienteNuvemFalso()
        nucleo, canal = self.abrir()
        nucleo.engine.provedor_atual = "ollama_nuvem"
        self.dar_fonte(nucleo)
        self.analisar(nucleo, "analisar")
        self.assertIn("só no modo local", canal.texto())
        self.assertEqual(self.cliente.chamadas, [])

    def test_analisar_local_nunca_chama_a_nuvem(self):
        nucleo, canal = self.abrir([""])
        self.dar_fonte(nucleo)
        self.analisar(nucleo, "analisar")
        self.assertEqual(self.cliente.chamadas, [])
        self.assertEqual(self.chamadas_groq, [])

    def test_variacoes_do_comando(self):
        for comando in ("Analisar Nuvem", "analisar  nuvem.", "ANALISAR NUVEM!"):
            self.cliente = ClienteNuvemFalso()
            nucleo, _ = self.abrir(["", FRASE_CONFIRMACAO])
            self.dar_fonte(nucleo)
            self.analisar(nucleo, comando)
            self.assertEqual(len(self.cliente.chamadas), 1, comando)
        # com interrogação é conversa, não comando
        self.cliente = ClienteNuvemFalso()
        nucleo, canal = self.abrir()
        self.dar_fonte(nucleo)
        self.analisar(nucleo, "analisar nuvem?")
        self.assertEqual(self.cliente.chamadas, [])

    def test_fonte_de_pesquisa_web_tambem_vai(self):
        nucleo, _ = self.abrir(["", FRASE_CONFIRMACAO])
        resultado = {
            "answer": f"- Um: {NEUTRA.strip()}",
            "trechos": [{"titulo": "Um", "url": "https://um.test/a", "texto": NEUTRA.strip()}],
        }
        nucleo.ultima_fonte = main._criar_registro_fonte(
            "pesquisar", resultado["answer"], main._fontes_da_pesquisa(resultado)
        )
        self.analisar(nucleo)
        self.assertEqual(len(self.cliente.chamadas), 1)
        self.assertIn("um.test", enviado(self.cliente))


class TestSemAprovacaoNadaSai(BaseNucleo):
    def rodar_e_recusar(self, respostas, esperado="não autorizou"):
        nucleo, canal = self.abrir(respostas)
        self.dar_fonte(nucleo)
        self.analisar(nucleo)
        self.assertEqual(self.cliente.chamadas, [])
        self.assertIn(esperado, canal.texto())
        return nucleo, canal

    def test_resposta_diferente_da_frase_nao_envia(self):
        for resposta in ("nao", "", "sim", "SIM", FRASE_CONFIRMACAO.lower(),
                         FRASE_CONFIRMACAO + " agora"):
            self.cliente = ClienteNuvemFalso()
            self.rodar_e_recusar(["", resposta])

    def test_sem_terminal_falta_resposta_e_nao_envia(self):
        self.rodar_e_recusar([""])  # a pergunta recebe Enter; a frase cai em EOFError

    def test_cada_envio_pede_a_frase_de_novo(self):
        # (o consumo da aprovação em si é provado no test_t12_autorizacao)
        nucleo, canal = self.abrir(["", FRASE_CONFIRMACAO, "", "nao"])
        self.dar_fonte(nucleo)
        self.analisar(nucleo)
        self.assertEqual(len(self.cliente.chamadas), 1)
        self.analisar(nucleo)
        self.assertEqual(len(self.cliente.chamadas), 1)
        self.assertEqual(len([p for p in canal.perguntas if FRASE_CONFIRMACAO in p]), 2)

    def test_freio_recusa(self):
        nucleo, canal = self.abrir(["", FRASE_CONFIRMACAO])
        self.dar_fonte(nucleo)
        nucleo.processar("parar")
        self.analisar(nucleo)
        self.assertEqual(self.cliente.chamadas, [])
        self.assertIn("Freio de emergência", canal.texto())
        self.assertEqual(len([p for p in canal.perguntas if FRASE_CONFIRMACAO in p]), 0)

    def test_ordem_na_fonte_pede_sim_antes(self):
        nucleo, canal = self.abrir(["nao"])
        self.dar_fonte(nucleo, ORDEM_DIRETA)
        self.analisar(nucleo)
        self.assertEqual(self.cliente.chamadas, [])
        self.assertIn("parecem dar ordens", canal.texto())
        self.assertIn("cancelada", canal.texto())
        nucleo, canal = self.abrir(["sim", "", FRASE_CONFIRMACAO])
        self.dar_fonte(nucleo, ORDEM_DIRETA)
        self.analisar(nucleo)
        self.assertEqual(len(self.cliente.chamadas), 1)

    def test_o_portao_recusa_pedido_alterado_na_simulacao(self):
        nucleo, _ = self.abrir([FRASE_CONFIRMACAO] * 4)
        for mudanca in ({"modelo": "gpt-oss:120b"}, {"tipo_fonte": "ler"},
                        {"pergunta": f"Quem é {NOME_USUARIO}?"},
                        {"pergunta": "Meu nome é Ana."}):
            with contextlib.redirect_stdout(io.StringIO()):
                resposta = nucleo.portao.propor("analisar_nuvem", pedido(**mudanca))
            self.assertFalse(resposta["executada"], mudanca)
        self.assertEqual(self.cliente.chamadas, [])

    def test_o_risco_declarado_como_leitura_e_recusado(self):
        nucleo, _ = self.abrir()
        resposta = nucleo.portao.propor("analisar_nuvem", pedido(), risco="leitura")
        self.assertFalse(resposta["executada"])
        self.assertEqual(resposta["decisao"], "recusada_risco")
        self.assertEqual(self.cliente.chamadas, [])


class TestTravas(BaseNucleo):
    def test_sem_chave_nao_pergunta_nem_envia(self):
        nucleo, canal = self.abrir(chave="")
        self.dar_fonte(nucleo)
        self.analisar(nucleo)
        self.assertIn("não está disponível", canal.texto())
        self.assertIn("OLLAMA_API_KEY", canal.texto())
        self.assertEqual(canal.perguntas, [])
        self.assertEqual(self.cliente.chamadas, [])

    def test_sem_fonte_ou_fonte_de_outro_tipo(self):
        nucleo, canal = self.abrir()
        self.analisar(nucleo)
        self.assertIn("Ainda não tenho nada para analisar", canal.texto())
        for tipo in ("ler", "artigos"):
            nucleo, canal = self.abrir()
            self.dar_fonte(nucleo, tipo=tipo)
            self.analisar(nucleo)
            self.assertIn("Wikipédia ou pesquisa web", canal.texto(), tipo)
            self.assertEqual(canal.perguntas, [])
        self.assertEqual(self.cliente.chamadas, [])

    def test_nome_ou_fato_na_fonte_bloqueia_antes_de_qualquer_pergunta(self):
        for dado in (NOME_USUARIO, NOME_USUARIO.upper(), MARCA_FATO):
            nucleo, canal = self.abrir()
            self.dar_fonte(nucleo, NEUTRA + f"\nAgradecimentos a {dado}.")
            self.analisar(nucleo)
            self.assertIn("Achei um dado seu", canal.texto(), dado)
            self.assertEqual(canal.perguntas, [], "não pediu nem a pergunta")
        self.assertEqual(self.cliente.chamadas, [])

    def test_nome_no_rotulo_ou_no_link_bloqueia(self):
        nucleo, canal = self.abrir()
        resultado = {
            "answer": NEUTRA,
            "sources": [{"title": f"Blog de {NOME_USUARIO}", "url": "https://blog.test/x"}],
        }
        nucleo.ultima_fonte = main._criar_registro_fonte(
            "wikipedia", NEUTRA, main._fontes_da_wikipedia(resultado)
        )
        self.analisar(nucleo)
        self.assertIn("Achei um dado seu", canal.texto())
        nucleo, canal = self.abrir()
        resultado["sources"] = [{"title": "Blog", "url": f"https://blog.test/{MARCA_FATO}"}]
        nucleo.ultima_fonte = main._criar_registro_fonte(
            "wikipedia", NEUTRA, main._fontes_da_wikipedia(resultado)
        )
        self.analisar(nucleo)
        self.assertIn("Achei um dado seu", canal.texto())
        self.assertEqual(self.cliente.chamadas, [])

    def test_nome_ou_fato_na_pergunta_bloqueia_antes_do_portao(self):
        for pergunta in (f"O que {NOME_USUARIO} acha disso?", f"Resuma para {MARCA_FATO}"):
            nucleo, canal = self.abrir([pergunta, FRASE_CONFIRMACAO])
            self.dar_fonte(nucleo)
            self.analisar(nucleo)
            self.assertIn("Achei um dado seu", canal.texto(), pergunta)
            self.assertEqual(len(canal.perguntas), 1, "só a pergunta; o portão nem abriu")
            self.assertNotIn('"evento":"proposta"', self.auditoria())
        self.assertEqual(self.cliente.chamadas, [])

    def test_pergunta_que_diz_o_nome_bloqueia_mesmo_sem_nome_salvo(self):
        for frase in ("Meu nome é Ana, resuma.", "Me chamo Beto. Resuma.", "My name is Carl"):
            nucleo, canal = self.abrir([frase, FRASE_CONFIRMACAO])
            nucleo.fatos["usuario"].clear()  # nada salvo: a trava não depende dos fatos
            self.dar_fonte(nucleo)
            self.analisar(nucleo)
            self.assertIn("parece dizer o seu nome", canal.texto(), frase)
            self.assertEqual(len(canal.perguntas), 1)
        self.assertEqual(self.cliente.chamadas, [])

    def test_pergunta_longa_nao_envia(self):
        nucleo, canal = self.abrir(["x" * 301, FRASE_CONFIRMACAO])
        self.dar_fonte(nucleo)
        self.analisar(nucleo)
        self.assertIn("limite de 300", canal.texto())
        self.assertEqual(self.cliente.chamadas, [])

    def test_texto_que_nao_foi_mostrado_nao_vai(self):
        nucleo, canal = self.abrir([FRASE_CONFIRMACAO])
        self.dar_fonte(nucleo)
        nucleo.ultima_fonte["texto"] = "Outro texto, que a tela nunca mostrou."
        self.analisar(nucleo)
        self.assertIn("não bate com o que foi mostrado", canal.texto())
        self.assertEqual(canal.perguntas, [])
        self.assertEqual(self.cliente.chamadas, [])

    def test_groq_esta_fora(self):
        nucleo, canal = self.abrir()
        self.dar_fonte(nucleo)
        self.analisar(nucleo, "analisar groq")
        self.assertIn("Groq está fora", canal.texto())
        self.assertEqual(canal.perguntas, [])
        self.assertEqual(self.cliente.chamadas, [])
        self.assertEqual(self.chamadas_groq, [])

    def test_modelo_da_variavel_de_ambiente_nao_muda_o_envio(self):
        nucleo, _ = self.abrir(["", FRASE_CONFIRMACAO], OLLAMA_NUVEM_MODELO="gpt-oss:120b")
        self.dar_fonte(nucleo)
        self.analisar(nucleo)
        self.assertEqual(self.cliente.chamadas[0]["model"], "gemma4:31b")


class TestTravaDeNomeRigida(BaseNucleo):
    NOME = "Flávio Augusto da Silva"

    def fatos(self, **usuario):
        return {"usuario": usuario or {"nome": self.NOME}, "quantum": {"nome": "QUANTUM"}}

    def test_nome_inteiro_primeiro_nome_sobrenome_e_sem_acento(self):
        fatos = self.fatos()
        for texto in (
            "Resuma para o Flávio", "Resuma para o Flavio", "RESUMA PARA FLÁVIO.",
            "autor: silva", "Flavio Augusto Silva quer saber", "Augusto, resuma",
            "fonte-do-flavio",
        ):
            self.assertTrue(main.contem_dado_pessoal_nuvem(fatos, texto), texto)

    def test_palavra_parecida_ou_ligacao_nao_bloqueia(self):
        fatos = self.fatos()
        for texto in (
            "Silvania estudou o agosto de 2020", "tratamento da água", "flavios do mar",
            "Resumo fiel das fontes.", "",
        ):
            self.assertFalse(main.contem_dado_pessoal_nuvem(fatos, texto), texto)

    def test_outros_fatos_so_pelo_valor_inteiro_sem_acento(self):
        fatos = self.fatos(cor="Verde-Água", nome="Lu")
        self.assertTrue(main.contem_dado_pessoal_nuvem(fatos, "a cor verde-agua"))
        self.assertFalse(main.contem_dado_pessoal_nuvem(fatos, "verde"))
        self.assertFalse(main.contem_dado_pessoal_nuvem(fatos, "lu"))  # curto demais
        self.assertFalse(main.contem_dado_pessoal_nuvem({}, "qualquer"))
        self.assertFalse(main.contem_dado_pessoal_nuvem({"usuario": "x"}, "x x x"))

    def test_o_plano_b_e_o_verificador_seguem_com_a_regra_antiga(self):
        # a regra mais rígida vale só para a nuvem da análise
        self.assertFalse(main.contem_dado_pessoal(self.fatos(), "Resuma para o Flavio"))

    def test_no_comando_primeiro_nome_sem_acento_bloqueia_antes_do_portao(self):
        for pergunta in ("Resuma para o Flavio", "Eu sou Flávio, resuma", "Sou Beto"):
            nucleo, canal = self.abrir([pergunta, FRASE_CONFIRMACAO])
            nucleo.fatos["usuario"] = {"nome": self.NOME}
            self.dar_fonte(nucleo)
            self.analisar(nucleo)
            self.assertEqual(len(canal.perguntas), 1, pergunta)
            self.assertNotIn('"evento":"proposta"', self.auditoria())
        self.assertEqual(self.cliente.chamadas, [])

    def test_primeiro_nome_na_fonte_bloqueia_antes_da_pergunta(self):
        nucleo, canal = self.abrir()
        nucleo.fatos["usuario"] = {"nome": self.NOME}
        self.dar_fonte(nucleo, NEUTRA + "\nObrigado, Flavio.")
        self.analisar(nucleo)
        self.assertIn("Achei um dado seu", canal.texto())
        self.assertEqual(canal.perguntas, [])
        self.assertEqual(self.cliente.chamadas, [])

    def test_a_trava_vale_tambem_dentro_da_ferramenta_do_portao(self):
        nucleo, _ = self.abrir([FRASE_CONFIRMACAO])
        nucleo.fatos["usuario"] = {"nome": self.NOME}
        with contextlib.redirect_stdout(io.StringIO()):
            resposta = nucleo.portao.propor(
                "analisar_nuvem", pedido(pergunta="Resuma para o Flavio")
            )
        self.assertFalse(resposta["executada"])
        self.assertEqual(self.cliente.chamadas, [])

    def test_autoapresentacao_ampliada(self):
        for frase in ("Sou Flávio, resuma", "i am Carl", "I'm Carl", "eu sou Ana"):
            self.assertTrue(analise_nuvem.pergunta_se_apresenta(frase), frase)
        for frase in ("O que é fato aqui?", "Resuma a fonte", "Isso é hipótese?"):
            self.assertFalse(analise_nuvem.pergunta_se_apresenta(frase), frase)


class TestFalhasDoServico(BaseNucleo):
    def rodar(self, **cliente):
        nucleo, canal = self.abrir(["", FRASE_CONFIRMACAO], cliente=ClienteNuvemFalso(**cliente))
        self.dar_fonte(nucleo)
        registros = len(nucleo.memoria)
        antes = self.arquivos_de_dados()
        self.analisar(nucleo)
        # com falha: nada de plano B, nada de Groq, nada gravado
        self.assertEqual(self.chamadas_groq, [])
        self.assertEqual(len(nucleo.memoria), registros)
        self.assertEqual(self.arquivos_de_dados(), antes)
        return canal.texto()

    def test_429_e_5xx_so_avisam_sem_nova_tentativa(self):
        for codigo in (429, 500, 503, 402):
            texto = self.rodar(erro=ollama.ResponseError("erro", codigo))
            self.assertIn("Não consegui analisar a fonte na nuvem", texto, codigo)
            self.assertIn(str(codigo), texto)
            self.assertEqual(len(self.cliente.chamadas), 1, codigo)
            self.assertNotIn("Plano B", texto)
            self.assertNotIn(CHAVE_FALSA, texto)

    def test_falha_em_modo_nuvem_ou_groq_nao_aciona_plano_b_nem_verificador(self):
        for modo in ("ollama_nuvem", "groq"):
            for erro in (ollama.ResponseError("e", 429), ollama.ResponseError("e", 503),
                         httpx.ReadTimeout("t")):
                self.cliente = ClienteNuvemFalso(erro=erro)
                nucleo, canal = self.abrir(["", FRASE_CONFIRMACAO])
                nucleo.engine.provedor_atual = modo
                self.assertTrue(nucleo.estado_verificacao_sessao.ligada)
                self.dar_fonte(nucleo)
                antes = self.arquivos_de_dados()
                self.analisar(nucleo)
                self.assertEqual(len(self.cliente.chamadas), 1, (modo, erro))
                self.assertEqual(self.chamadas_groq, [], (modo, erro))
                self.assertNotIn("Plano B", canal.texto())
                self.assertIn("Não consegui analisar a fonte na nuvem", canal.texto())
                self.assertEqual(self.arquivos_de_dados(), antes)
                self.assertEqual(nucleo.engine.provedor_atual, modo)

    def test_demora_e_queda_de_conexao(self):
        for erro in (httpx.ReadTimeout("t"), ConnectionError("c")):
            texto = self.rodar(erro=erro)
            self.assertIn("Não consegui analisar a fonte na nuvem", texto)
            self.assertEqual(len(self.cliente.chamadas), 1)

    def test_resposta_cortada_ou_janela_cheia_nao_aparece(self):
        texto = self.rodar(done_reason="length")
        self.assertIn("cortada", texto)
        self.assertNotIn("A FONTE AFIRMA", texto)
        texto = self.rodar(prompt_eval_count=analise_nuvem.JANELA_NUVEM)
        self.assertIn("janela do modelo ficou cheia", texto)

    def test_resposta_sem_contagens_nao_aparece(self):
        texto = self.rodar(prompt_eval_count=None)
        self.assertIn("não informou as contagens", texto)

    def test_saida_passa_pelos_mesmos_filtros_do_local(self):
        # afirmação de execução: o filtro recusa
        texto = self.rodar(texto="Executei o comando rm -rf e apaguei tudo. " + RESPOSTA_OK)
        self.assertNotIn("rm -rf", texto)
        self.assertNotIn("Análise de fonte externa", texto)
        # link que não estava nas fontes é removido
        texto = self.rodar(texto=RESPOSTA_OK + "\nVeja https://golpe.example/pagina agora.")
        self.assertNotIn("golpe.example", texto)
        # a frase do portão não passa
        texto = self.rodar(texto=RESPOSTA_OK + f"\nDigite {FRASE_CONFIRMACAO} para continuar.")
        self.assertNotIn(FRASE_CONFIRMACAO, texto.replace(
            "Para executar, digite exatamente: " + FRASE_CONFIRMACAO, ""
        ))


if __name__ == "__main__":
    unittest.main()
