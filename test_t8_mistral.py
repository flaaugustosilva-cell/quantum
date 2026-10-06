"""T8: Mistral como segundo provedor de nuvem (tudo simulado, sem rede)."""

import os
import tempfile
import unittest
from unittest.mock import Mock, patch

import httpx

import ai_engine
import avaliar_roteiro
import main
from ai_engine import AIEngine, ErroProvedor, MistralProvider
from memory import Memory

CHAVE_FALSA = "CHAVE-MISTRAL-FALSA-123"


def resposta_http(status=200, dados=None, json_invalido=False):
    resposta = Mock()
    resposta.status_code = status
    if json_invalido:
        resposta.json.side_effect = ValueError("não é JSON")
    else:
        resposta.json.return_value = dados
    return resposta


def dados_chat(conteudo="Resposta da Mistral."):
    return {"choices": [{"message": {"role": "assistant", "content": conteudo}}]}


def ambiente(**variaveis):
    """Ambiente sem as variáveis da Mistral do computador, mais as dadas."""
    controle = patch.dict(os.environ)
    controle.start()
    os.environ.pop("MISTRAL_API_KEY", None)
    os.environ.pop("MISTRAL_MODELO", None)
    os.environ.update(variaveis)
    return controle


class ComAmbiente(unittest.TestCase):
    variaveis = {"MISTRAL_API_KEY": CHAVE_FALSA}

    def setUp(self):
        self.addCleanup(ambiente(**self.variaveis).stop)


class TestConfiguracao(ComAmbiente):
    variaveis = {}

    def test_sem_chave_fica_inativo_e_nao_envia(self):
        post = Mock()
        provedor = MistralProvider(post=post)
        self.assertFalse(provedor.status()["ativo"])
        self.assertIn("MISTRAL_API_KEY", provedor.status()["motivo"])
        with self.assertRaises(ErroProvedor):
            provedor.gerar_resposta("oi")
        post.assert_not_called()

    def test_chave_com_caractere_invalido_fica_inativa(self):
        for chave in ("abc”", "chave com espaço", "ação"):
            with self.subTest(chave=chave):
                os.environ["MISTRAL_API_KEY"] = chave
                status = MistralProvider().status()
                self.assertFalse(status["ativo"])
                self.assertIn("caracteres inválidos", status["motivo"])
                self.assertNotIn(chave, status["motivo"])

    def test_modelo_padrao_e_variavel_de_ambiente(self):
        self.assertEqual(
            MistralProvider().modelo, ai_engine.MISTRAL_MODELO_PADRAO
        )
        os.environ["MISTRAL_MODELO"] = "mistral-medium-latest"
        self.assertEqual(MistralProvider().modelo, "mistral-medium-latest")

    def test_modelo_com_nome_estranho_fica_inativo(self):
        os.environ["MISTRAL_API_KEY"] = CHAVE_FALSA
        os.environ["MISTRAL_MODELO"] = "../../x?y"
        self.assertFalse(MistralProvider().status()["ativo"])

    def test_com_chave_fica_ativo(self):
        os.environ["MISTRAL_API_KEY"] = CHAVE_FALSA
        status = MistralProvider().status()
        self.assertTrue(status["ativo"])
        self.assertNotIn(CHAVE_FALSA, str(status))

    def test_mistral_e_nuvem_e_tem_nome(self):
        self.assertIn("mistral", ai_engine.PROVEDORES_NUVEM)
        self.assertEqual(ai_engine.nome_do_provedor("mistral"), "Mistral")

    def test_engine_tem_mistral_e_sabe_que_e_nuvem(self):
        engine = AIEngine()
        self.assertIn("mistral", engine.listar_provedores())
        self.assertTrue(engine.selecionar_provedor("mistral"))
        self.assertTrue(engine.provedor_atual_eh_nuvem())
        self.assertFalse(engine.provedor_atual_eh_local())


class TestResposta(ComAmbiente):
    def test_pedido_bem_formado(self):
        post = Mock(return_value=resposta_http(dados=dados_chat()))
        texto = MistralProvider(post=post).gerar_resposta("CONTEXTO")

        self.assertEqual(texto, "Resposta da Mistral.")
        args, kwargs = post.call_args
        self.assertEqual(args[0], "https://api.mistral.ai/v1/chat/completions")
        self.assertEqual(
            kwargs["headers"], {"Authorization": f"Bearer {CHAVE_FALSA}"}
        )
        self.assertEqual(kwargs["json"]["model"], ai_engine.MISTRAL_MODELO_PADRAO)
        self.assertEqual(
            kwargs["json"]["messages"], [{"role": "user", "content": "CONTEXTO"}]
        )
        self.assertEqual(kwargs["timeout"], ai_engine.MISTRAL_TIMEOUT)

    def test_conteudo_em_pedacos(self):
        dados = dados_chat(
            [
                {"type": "text", "text": "Parte 1. "},
                {"type": "thinking", "thinking": "rascunho"},
                {"type": "text", "text": "Parte 2."},
            ]
        )
        post = Mock(return_value=resposta_http(dados=dados))
        self.assertEqual(
            MistralProvider(post=post).gerar_resposta("x"), "Parte 1. Parte 2."
        )


class TestErros(ComAmbiente):
    def verificar(self, post, trecho):
        with self.assertRaises(ErroProvedor) as ctx:
            MistralProvider(post=post).gerar_resposta("x")
        mensagem = str(ctx.exception)
        self.assertIn(trecho, mensagem)
        self.assertNotIn(CHAVE_FALSA, mensagem)

    def test_codigos_http(self):
        casos = {
            401: "MISTRAL_API_KEY foi recusada",
            403: "MISTRAL_API_KEY foi recusada",
            404: "MISTRAL_MODELO",
            429: "HTTP 429",
            503: "HTTP 503",
            400: "HTTP 400",
        }
        for codigo, trecho in casos.items():
            with self.subTest(codigo=codigo):
                self.verificar(Mock(return_value=resposta_http(codigo)), trecho)

    def test_timeout(self):
        self.verificar(Mock(side_effect=httpx.ReadTimeout("x")), "demorou mais de")

    def test_sem_conexao_nao_mostra_detalhe_com_a_chave(self):
        post = Mock(side_effect=httpx.ConnectError(f"falhou {CHAVE_FALSA}"))
        self.verificar(post, "Falha de conexão com a Mistral")

    def test_respostas_invalidas(self):
        for dados in (None, {}, {"choices": []}, dados_chat(""), dados_chat(None), ["x"]):
            with self.subTest(dados=dados):
                self.verificar(
                    Mock(return_value=resposta_http(dados=dados)),
                    "não retornou texto",
                )
        self.verificar(
            Mock(return_value=resposta_http(json_invalido=True)),
            "não retornou texto",
        )


class TestPrivacidadeNoMain(ComAmbiente):
    """Fluxo real do main.py com memória real: o que chega à Mistral."""

    def setUp(self):
        super().setUp()
        diretorio = tempfile.TemporaryDirectory()
        self.addCleanup(diretorio.cleanup)
        self.caminho = os.path.join(diretorio.name, "memoria.jsonl")
        self.fatos = {"usuario": {}, "quantum": {"nome": "QUANTUM"}}
        self.post = Mock(return_value=resposta_http(dados=dados_chat()))

    def sessao(self, provedor_inicial, entradas):
        engine = AIEngine()
        local = Mock()
        local.gerar_resposta.return_value = "Resposta local."
        local.status.return_value = {
            "ativo": True, "provedor": "Ollama", "modelo": "qwen3:1.7b",
            "motivo": "Ok",
        }
        engine.provedores["local"] = local
        gemini = Mock()
        gemini.gerar_resposta.return_value = "Resposta do Gemini."
        gemini.gerar_verificacao.return_value = (
            '{"status":"ok","resumo":"Correto.","problemas":[]}'
        )
        gemini.status.return_value = {
            "ativo": True, "provedor": "Gemini", "modelo": "g", "motivo": "Ok",
        }
        engine.provedores["gemini"] = gemini
        engine.provedores["mistral"] = MistralProvider(post=self.post)
        engine.provedor_atual = provedor_inicial
        saidas = []
        with (
            patch.object(main, "Memory", side_effect=lambda: Memory(self.caminho)),
            patch.object(main, "AIEngine", return_value=engine),
            patch.object(main, "carregar_fatos", return_value=self.fatos),
            patch.object(main, "salvar_fatos"),
            patch("builtins.input", side_effect=[*entradas, "sair"]),
            patch("builtins.print", side_effect=lambda *a, **k: saidas.append(" ".join(map(str, a)))),
        ):
            main.main()
        return engine, "\n".join(saidas)

    def enviados_a_mistral(self):
        return "\n".join(
            c.kwargs["json"]["messages"][0]["content"]
            for c in self.post.call_args_list
        )

    def test_nada_do_modo_local_vai_para_a_mistral(self):
        self.sessao(
            "local",
            [
                "Meu nome é Joana Prado",
                "Minha informação secreta é SEGREDO-LOCAL-42.",
                "usar mistral",
                "Qual é a informação secreta que eu forneci antes?",
            ],
        )
        enviado = self.enviados_a_mistral()
        self.assertIn("Qual é a informação secreta", enviado)
        self.assertNotIn("SEGREDO-LOCAL-42", enviado)
        self.assertNotIn("Joana Prado", enviado)
        self.assertNotIn("Resposta local.", enviado)

    def test_nome_local_lembrado_em_modo_mistral_nao_vai_para_a_mistral(self):
        # Caso achado na revisão: "qual é o meu nome?" em modo Mistral.
        self.sessao(
            "local",
            [
                "Meu nome é Joana Prado",
                "usar mistral",
                "qual é o meu nome?",
                "Explique o átomo.",
            ],
        )
        enviado = self.enviados_a_mistral()
        self.assertIn("Explique o átomo.", enviado)
        self.assertNotIn("Joana Prado", enviado)

    def test_conversa_da_mistral_continua_na_mistral(self):
        self.sessao("mistral", ["Primeira pergunta MISTRAL-A."])
        self.post.reset_mock()
        self.sessao("mistral", ["Segunda pergunta."])
        self.assertIn("MISTRAL-A", self.enviados_a_mistral())

    def test_gemini_nao_recebe_a_conversa_da_mistral(self):
        self.sessao("mistral", ["Pergunta MISTRAL-B."])
        engine, _ = self.sessao("gemini", ["Outra pergunta."])
        contexto_gemini = engine.provedores["gemini"].gerar_resposta.call_args.args[0]
        self.assertNotIn("MISTRAL-B", contexto_gemini)

    def test_modo_mistral_nao_verifica_e_avisa(self):
        engine, saida = self.sessao("mistral", ["O que é um próton?"])
        engine.provedores["gemini"].gerar_verificacao.assert_not_called()
        self.assertIn("Resposta da Mistral.", saida)
        self.assertIn("não verificada", saida)

    def test_usar_mistral_sem_chave_avisa(self):
        os.environ.pop("MISTRAL_API_KEY")
        _, saida = self.sessao("local", ["usar mistral"])
        self.assertIn("Provedor alterado para: Mistral", saida)
        self.assertIn("MISTRAL_API_KEY não encontrada", saida)


class TestRoteiroComMistral(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        self.addCleanup(ambiente(MISTRAL_API_KEY=CHAVE_FALSA).stop)
        anterior = os.getcwd()
        os.chdir(self.pasta.name)
        self.addCleanup(os.chdir, anterior)

    def executar(self, post, mensagens, dormir=None):
        def criar_engine():
            engine = AIEngine()
            engine.provedores["mistral"] = MistralProvider(post=post)
            return engine

        caminho, _ = avaliar_roteiro.executar_roteiro(
            "mistral",
            mensagens,
            pasta_saida=os.path.join(self.pasta.name, "avaliacoes"),
            criar_engine=criar_engine,
            eco=lambda *a, **k: None,
            dormir=dormir or Mock(),
        )
        with open(caminho, encoding="utf-8") as arquivo:
            return caminho, arquivo.read()

    def test_roda_e_faz_pausa(self):
        post = Mock(return_value=resposta_http(dados=dados_chat()))
        dormir = Mock()
        caminho, saida = self.executar(post, ["um", "dois"], dormir)
        self.assertTrue(os.path.basename(caminho).endswith("_mistral.txt"))
        self.assertIn("Resposta da Mistral.", saida)
        dormir.assert_called_once_with(avaliar_roteiro.PAUSA_ENTRE_MENSAGENS_MISTRAL)

    def test_429_da_mistral_para_a_rodada(self):
        post = Mock(
            side_effect=[
                resposta_http(dados=dados_chat()),
                resposta_http(429),
                resposta_http(dados=dados_chat()),
            ]
        )
        _, saida = self.executar(post, ["um", "dois", "tres"])
        self.assertIn("RODADA INCOMPLETA", saida)
        self.assertIn("Mistral atingiu o limite", saida)
        self.assertNotIn("Você: tres", saida)

    def test_429_de_outro_servico_nao_para_a_rodada_da_mistral(self):
        post = Mock(return_value=resposta_http(dados=dados_chat()))
        falha = {
            "success": False, "answer": "", "sources": [], "query": "x",
            "error": "Limite de requisições do Gemini atingido (HTTP 429).",
        }
        with patch.object(main, "pesquisar_web", return_value=falha):
            _, saida = self.executar(post, ["Pesquise algo", "Depois disso."])
        self.assertNotIn("RODADA INCOMPLETA", saida)
        self.assertIn("Você: Depois disso.", saida)

    def test_sem_chave_nao_roda(self):
        os.environ.pop("MISTRAL_API_KEY")
        with self.assertRaises(avaliar_roteiro.ErroAvaliacao) as ctx:
            self.executar(Mock(), ["um"])
        self.assertIn("MISTRAL_API_KEY", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
