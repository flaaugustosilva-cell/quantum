"""T16: peça única no formato da OpenAI e o Groq (tudo simulado, sem rede)."""

import os
import tempfile
import unittest
from unittest.mock import Mock, patch

import httpx

import ai_engine
import avaliar_roteiro
import main
from ai_engine import (
    AIEngine,
    ErroProvedor,
    GroqProvider,
    MistralProvider,
    ProvedorCompativelOpenAI,
    nome_modelo_api_valido,
)
from memory import Memory

CHAVE_FALSA = "gsk_CHAVE.GROQ-FALSA/123"
VARIAVEIS = ("GROQ_API_KEY", "GROQ_MODELO", "MISTRAL_API_KEY", "MISTRAL_MODELO")


def resposta_http(status=200, dados=None, json_invalido=False):
    resposta = Mock()
    resposta.status_code = status
    if json_invalido:
        resposta.json.side_effect = ValueError("não é JSON")
    else:
        resposta.json.return_value = dados
    return resposta


def dados_chat(conteudo="Resposta do Groq.", raciocinio=None):
    mensagem = {"role": "assistant", "content": conteudo}
    if raciocinio is not None:
        mensagem["reasoning"] = raciocinio
    return {"choices": [{"message": mensagem}]}


class ComAmbiente(unittest.TestCase):
    variaveis = {"GROQ_API_KEY": CHAVE_FALSA}

    def setUp(self):
        controle = patch.dict(os.environ)
        controle.start()
        self.addCleanup(controle.stop)
        for nome in VARIAVEIS:
            os.environ.pop(nome, None)
        os.environ.update(self.variaveis)


class TestPecaUnica(ComAmbiente):
    def test_mistral_e_groq_usam_a_mesma_peca(self):
        self.assertIsInstance(GroqProvider(), ProvedorCompativelOpenAI)
        self.assertIsInstance(MistralProvider(), ProvedorCompativelOpenAI)

    def test_nomes_de_modelo_com_barra(self):
        for nome in ("openai/gpt-oss-120b", "qwen/qwen3.8-27b", "mistral-small-latest"):
            with self.subTest(nome=nome):
                self.assertTrue(nome_modelo_api_valido(nome))
        for nome in ("", "/abc", "a b", "../x?y", "a" * 101, None):
            with self.subTest(nome=nome):
                self.assertFalse(nome_modelo_api_valido(nome))


class TestConfiguracaoGroq(ComAmbiente):
    variaveis = {}

    def test_sem_chave_fica_inativo_e_nao_envia(self):
        post = Mock()
        provedor = GroqProvider(post=post)
        self.assertFalse(provedor.status()["ativo"])
        self.assertIn("GROQ_API_KEY", provedor.status()["motivo"])
        with self.assertRaises(ErroProvedor):
            provedor.gerar_resposta("oi")
        post.assert_not_called()

    def test_chave_com_caractere_invalido_fica_inativa(self):
        for chave in ("gsk_abc”", "gsk abc", "gsk_ação", 'gsk"x'):
            with self.subTest(chave=chave):
                os.environ["GROQ_API_KEY"] = chave
                status = GroqProvider().status()
                self.assertFalse(status["ativo"])
                self.assertIn("caracteres inválidos", status["motivo"])

    def test_modelo_padrao_e_variavel(self):
        self.assertEqual(GroqProvider().modelo, ai_engine.GROQ_MODELO_PADRAO)
        os.environ["GROQ_MODELO"] = "qwen/qwen3.8-27b"
        self.assertEqual(GroqProvider().modelo, "qwen/qwen3.8-27b")
        os.environ["GROQ_API_KEY"] = CHAVE_FALSA
        self.assertTrue(GroqProvider().status()["ativo"])

    def test_com_chave_fica_ativo_sem_mostrar_a_chave(self):
        os.environ["GROQ_API_KEY"] = CHAVE_FALSA
        status = GroqProvider().status()
        self.assertTrue(status["ativo"])
        self.assertEqual(status["provedor"], "Groq")
        self.assertNotIn(CHAVE_FALSA, str(status))

    def test_groq_e_nuvem_com_nome_e_no_engine(self):
        self.assertIn("groq", ai_engine.PROVEDORES_NUVEM)
        self.assertEqual(ai_engine.nome_do_provedor("groq"), "Groq")
        engine = AIEngine()
        self.assertTrue(engine.selecionar_provedor("groq"))
        self.assertTrue(engine.provedor_atual_eh_nuvem())


class TestRespostaGroq(ComAmbiente):
    def test_pedido_bem_formado(self):
        post = Mock(return_value=resposta_http(dados=dados_chat()))
        texto = GroqProvider(post=post).gerar_resposta("CONTEXTO")

        self.assertEqual(texto, "Resposta do Groq.")
        args, kwargs = post.call_args
        self.assertEqual(
            args[0], "https://api.groq.com/openai/v1/chat/completions"
        )
        self.assertEqual(
            kwargs["headers"], {"Authorization": f"Bearer {CHAVE_FALSA}"}
        )
        self.assertEqual(kwargs["json"]["model"], "openai/gpt-oss-120b")
        self.assertEqual(
            kwargs["json"]["messages"], [{"role": "user", "content": "CONTEXTO"}]
        )
        self.assertEqual(kwargs["timeout"], ai_engine.GROQ_TIMEOUT)

    def test_raciocinio_nao_aparece_na_resposta(self):
        dados = dados_chat("Resposta final.", raciocinio="RACIOCINIO-INTERNO")
        post = Mock(return_value=resposta_http(dados=dados))
        texto = GroqProvider(post=post).gerar_resposta("x")
        self.assertEqual(texto, "Resposta final.")
        self.assertNotIn("RACIOCINIO-INTERNO", texto)


class TestErrosGroq(ComAmbiente):
    def verificar(self, post, trecho):
        with self.assertRaises(ErroProvedor) as ctx:
            GroqProvider(post=post).gerar_resposta("x")
        mensagem = str(ctx.exception)
        self.assertIn(trecho, mensagem)
        self.assertNotIn(CHAVE_FALSA, mensagem)

    def test_codigos_http(self):
        casos = {
            401: "GROQ_API_KEY foi recusada",
            404: "não encontrado no Groq",
            413: "grande demais para o limite do Groq",
            429: "Limite de requisições do Groq",
            503: "servidor do Groq",
            400: "O Groq recusou",
        }
        for codigo, trecho in casos.items():
            with self.subTest(codigo=codigo):
                self.verificar(Mock(return_value=resposta_http(codigo)), trecho)

    def test_timeout_e_conexao(self):
        self.verificar(Mock(side_effect=httpx.ReadTimeout("x")), "O Groq demorou")
        self.verificar(
            Mock(side_effect=httpx.ConnectError(f"falhou {CHAVE_FALSA}")),
            "Falha de conexão com o Groq",
        )

    def test_respostas_invalidas(self):
        for dados in (None, {}, {"choices": []}, dados_chat(""), dados_chat(None)):
            with self.subTest(dados=dados):
                self.verificar(
                    Mock(return_value=resposta_http(dados=dados)),
                    "O Groq não retornou texto",
                )


class TestPrivacidadeGroqNoMain(ComAmbiente):
    """Fluxo real do main.py com memória real: o que chega ao Groq."""

    def setUp(self):
        super().setUp()
        diretorio = tempfile.TemporaryDirectory()
        self.addCleanup(diretorio.cleanup)
        self.caminho = os.path.join(diretorio.name, "memoria.jsonl")
        self.fatos = {"usuario": {}, "quantum": {"nome": "QUANTUM"}}
        self.post_groq = Mock(return_value=resposta_http(dados=dados_chat()))
        self.post_mistral = Mock(
            return_value=resposta_http(dados=dados_chat("Resposta da Mistral."))
        )
        os.environ["MISTRAL_API_KEY"] = "CHAVE-MISTRAL-FALSA"

    def sessao(self, provedor_inicial, entradas):
        engine = AIEngine()
        local = Mock()
        local.gerar_resposta.return_value = "Resposta local."
        local.status.return_value = {
            "ativo": True, "provedor": "Ollama", "modelo": "qwen3:1.7b",
            "motivo": "Ok",
        }
        engine.provedores["local"] = local
        engine.provedores["gemini"] = Mock()
        engine.provedores["ollama_nuvem"] = Mock()
        engine.provedores["groq"] = GroqProvider(post=self.post_groq)
        engine.provedores["mistral"] = MistralProvider(post=self.post_mistral)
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

    @staticmethod
    def enviados(post):
        return "\n".join(
            c.kwargs["json"]["messages"][0]["content"] for c in post.call_args_list
        )

    def test_nada_do_modo_local_vai_para_o_groq(self):
        self.sessao(
            "local",
            [
                "Meu nome é Joana Prado",
                "Minha informação secreta é SEGREDO-LOCAL-42.",
                "usar groq",
                "qual é o meu nome?",
                "Qual é a informação secreta que eu forneci antes?",
            ],
        )
        enviado = self.enviados(self.post_groq)
        self.assertIn("Qual é a informação secreta", enviado)
        self.assertNotIn("SEGREDO-LOCAL-42", enviado)
        self.assertNotIn("Joana Prado", enviado)
        self.assertNotIn("Resposta local.", enviado)

    def test_groq_e_mistral_nao_se_misturam(self):
        self.sessao("groq", ["Pergunta GROQ-A."])
        self.sessao("mistral", ["Pergunta MISTRAL-A."])
        self.post_groq.reset_mock()
        self.post_mistral.reset_mock()
        self.sessao("groq", ["Outra para o Groq."])
        self.sessao("mistral", ["Outra para a Mistral."])

        para_groq = self.enviados(self.post_groq)
        para_mistral = self.enviados(self.post_mistral)
        self.assertIn("GROQ-A", para_groq)
        self.assertNotIn("MISTRAL-A", para_groq)
        self.assertIn("MISTRAL-A", para_mistral)
        self.assertNotIn("GROQ-A", para_mistral)

    def test_modo_groq_nao_verifica(self):
        engine, saida = self.sessao("groq", ["O que é um próton?"])
        engine.provedores["gemini"].gerar_verificacao.assert_not_called()
        self.assertIn("Resposta do Groq.", saida)
        self.assertIn("não verificada", saida)

    def test_usar_groq_sem_chave_avisa(self):
        os.environ.pop("GROQ_API_KEY")
        _, saida = self.sessao("local", ["usar groq"])
        self.assertIn("Provedor alterado para: Groq", saida)
        self.assertIn("GROQ_API_KEY não encontrada", saida)


class TestRoteiroComGroq(ComAmbiente):
    def setUp(self):
        super().setUp()
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.pasta = pasta.name
        anterior = os.getcwd()
        os.chdir(self.pasta)
        self.addCleanup(os.chdir, anterior)

    def executar(self, post, mensagens, dormir):
        def criar_engine():
            engine = AIEngine()
            engine.provedores["groq"] = GroqProvider(post=post)
            return engine

        caminho, _ = avaliar_roteiro.executar_roteiro(
            "groq",
            mensagens,
            pasta_saida=os.path.join(self.pasta, "avaliacoes"),
            criar_engine=criar_engine,
            eco=lambda *a, **k: None,
            dormir=dormir,
        )
        with open(caminho, encoding="utf-8") as arquivo:
            return arquivo.read()

    def test_roda_com_pausa(self):
        dormir = Mock()
        saida = self.executar(
            Mock(return_value=resposta_http(dados=dados_chat())), ["um", "dois"], dormir
        )
        self.assertIn("Resposta do Groq.", saida)
        dormir.assert_called_once_with(avaliar_roteiro.PAUSA_ENTRE_MENSAGENS_GROQ)

    def test_429_do_groq_para_a_rodada(self):
        post = Mock(side_effect=[resposta_http(dados=dados_chat()), resposta_http(429)])
        saida = self.executar(post, ["um", "dois", "tres"], Mock())
        self.assertIn("RODADA INCOMPLETA", saida)
        self.assertNotIn("Você: tres", saida)


if __name__ == "__main__":
    unittest.main()
