"""T15: Ollama Cloud como serviço de nuvem (tudo simulado, sem rede)."""

import os
import tempfile
import unittest
from unittest.mock import Mock, patch

import httpx
import ollama

import ai_engine
import avaliar_roteiro
import main
from tests import entradas_aprovando_envios
from ai_engine import AIEngine, ErroProvedor, OllamaNuvemProvider, OllamaProvider
from memory import Memory

CHAVE_FALSA = "CHAVE-OLLAMA-FALSA-123"


def resposta_chat(conteudo="Resposta do Ollama Cloud."):
    return {"message": {"role": "assistant", "content": conteudo}}


def cliente_falso(conteudo="Resposta do Ollama Cloud."):
    cliente = Mock()
    cliente.chat.return_value = resposta_chat(conteudo)
    return cliente


def ambiente(**variaveis):
    """Ambiente sem as variáveis do Ollama do computador, mais as dadas."""
    controle = patch.dict(os.environ)
    controle.start()
    for nome in ("OLLAMA_API_KEY", "OLLAMA_NUVEM_MODELO", "OLLAMA_HOST"):
        os.environ.pop(nome, None)
    os.environ.update(variaveis)
    return controle


class ComAmbiente(unittest.TestCase):
    variaveis = {"OLLAMA_API_KEY": CHAVE_FALSA}

    def setUp(self):
        self.addCleanup(ambiente(**self.variaveis).stop)


class TestConfiguracao(ComAmbiente):
    variaveis = {}

    def test_sem_chave_fica_inativo_e_nao_envia(self):
        cliente = cliente_falso()
        provedor = OllamaNuvemProvider(cliente=cliente)
        self.assertFalse(provedor.status()["ativo"])
        self.assertIn("OLLAMA_API_KEY", provedor.status()["motivo"])
        with self.assertRaises(ErroProvedor):
            provedor.gerar_resposta("oi")
        cliente.chat.assert_not_called()

    def test_sem_chave_nem_cria_o_cliente(self):
        with patch.object(ai_engine.ollama, "Client") as classe:
            with self.assertRaises(ErroProvedor):
                OllamaNuvemProvider().gerar_resposta("oi")
        classe.assert_not_called()

    def test_chave_com_caractere_invalido_fica_inativa(self):
        for chave in ("abc”", "chave com espaço", "ação", 'abc"def', "abc'def"):
            with self.subTest(chave=chave):
                os.environ["OLLAMA_API_KEY"] = chave
                status = OllamaNuvemProvider().status()
                self.assertFalse(status["ativo"])
                self.assertIn("caracteres inválidos", status["motivo"])
                self.assertNotIn(chave, status["motivo"])

    def test_chave_com_ponto_e_simbolos_e_aceita(self):
        # As chaves do Ollama Cloud têm ponto no meio.
        for chave in ("a1b2c3.D4e5F6", "abc.def/ghi+jk=", "ab_cd-ef.gh"):
            with self.subTest(chave=chave):
                os.environ["OLLAMA_API_KEY"] = chave
                self.assertTrue(OllamaNuvemProvider().status()["ativo"])

    def test_modelo_padrao_e_variavel_de_ambiente(self):
        self.assertEqual(
            OllamaNuvemProvider().modelo, ai_engine.OLLAMA_NUVEM_MODELO_PADRAO
        )
        os.environ["OLLAMA_NUVEM_MODELO"] = "gpt-oss:120b"
        self.assertEqual(OllamaNuvemProvider().modelo, "gpt-oss:120b")

    def test_modelo_com_nome_estranho_fica_inativo(self):
        os.environ["OLLAMA_API_KEY"] = CHAVE_FALSA
        os.environ["OLLAMA_NUVEM_MODELO"] = "../../x?y"
        self.assertFalse(OllamaNuvemProvider().status()["ativo"])

    def test_com_chave_fica_ativo_sem_mostrar_a_chave(self):
        os.environ["OLLAMA_API_KEY"] = CHAVE_FALSA
        status = OllamaNuvemProvider().status()
        self.assertTrue(status["ativo"])
        self.assertEqual(status["provedor"], "Ollama Cloud")
        self.assertNotIn(CHAVE_FALSA, str(status))

    def test_ollama_nuvem_e_nuvem_e_tem_nome(self):
        self.assertIn("ollama_nuvem", ai_engine.PROVEDORES_NUVEM)
        self.assertTrue(ai_engine.eh_provedor_nuvem("ollama_nuvem"))
        self.assertEqual(
            ai_engine.nome_do_provedor("ollama_nuvem"), "Ollama Cloud"
        )

    def test_engine_tem_ollama_nuvem_e_sabe_que_e_nuvem(self):
        engine = AIEngine()
        self.assertIn("ollama_nuvem", engine.listar_provedores())
        self.assertTrue(engine.selecionar_provedor("ollama_nuvem"))
        self.assertTrue(engine.provedor_atual_eh_nuvem())
        self.assertFalse(engine.provedor_atual_eh_local())


class TestEndereco(ComAmbiente):
    """O cliente da nuvem vai à Ollama; o local nunca sai do computador."""

    variaveis = {"OLLAMA_API_KEY": CHAVE_FALSA, "OLLAMA_HOST": "https://outro.exemplo"}

    def test_cliente_da_nuvem_com_endereco_e_chave_explicitos(self):
        with patch.object(ai_engine.ollama, "Client") as classe:
            classe.return_value = cliente_falso()
            OllamaNuvemProvider().gerar_resposta("x")
        kwargs = classe.call_args.kwargs
        self.assertEqual(kwargs["host"], "https://ollama.com")
        self.assertEqual(
            kwargs["headers"], {"Authorization": f"Bearer {CHAVE_FALSA}"}
        )
        self.assertEqual(kwargs["timeout"], ai_engine.OLLAMA_NUVEM_TIMEOUT)

    def test_cliente_real_da_nuvem_aponta_para_a_ollama(self):
        # Cria o cliente de verdade (sem pedido nenhum) e confere o endereço.
        cliente = OllamaNuvemProvider()._obter_cliente()
        self.assertEqual(cliente._client.base_url.host, "ollama.com")
        self.assertEqual(cliente._client.base_url.scheme, "https")
        self.assertEqual(
            cliente._client.headers["authorization"], f"Bearer {CHAVE_FALSA}"
        )

    def test_modo_local_ignora_ollama_host_apontando_para_fora(self):
        os.environ["OLLAMA_HOST"] = "https://ollama.com"
        local = OllamaProvider()
        for cliente in (local.cliente, local.cliente_status):
            with self.subTest(cliente=cliente):
                self.assertEqual(cliente._client.base_url.host, "127.0.0.1")
                self.assertEqual(cliente._client.base_url.port, 11434)


class TestResposta(ComAmbiente):
    def test_pedido_bem_formado(self):
        cliente = cliente_falso("  Resposta do Ollama Cloud.  ")
        texto = OllamaNuvemProvider(cliente=cliente).gerar_resposta("CONTEXTO")

        self.assertEqual(texto, "Resposta do Ollama Cloud.")
        kwargs = cliente.chat.call_args.kwargs
        self.assertEqual(kwargs["model"], ai_engine.OLLAMA_NUVEM_MODELO_PADRAO)
        self.assertEqual(
            kwargs["messages"], [{"role": "user", "content": "CONTEXTO"}]
        )
        self.assertEqual(
            kwargs["options"]["temperature"], ai_engine.OLLAMA_NUVEM_TEMPERATURE
        )

    def test_usa_o_modelo_da_variavel(self):
        os.environ["OLLAMA_NUVEM_MODELO"] = "gpt-oss:120b"
        cliente = cliente_falso()
        OllamaNuvemProvider(cliente=cliente).gerar_resposta("x")
        self.assertEqual(cliente.chat.call_args.kwargs["model"], "gpt-oss:120b")


class TestErros(ComAmbiente):
    def verificar(self, cliente, trecho):
        with self.assertRaises(ErroProvedor) as ctx:
            OllamaNuvemProvider(cliente=cliente).gerar_resposta("x")
        mensagem = str(ctx.exception)
        self.assertIn(trecho, mensagem)
        self.assertNotIn(CHAVE_FALSA, mensagem)
        return mensagem

    def falha(self, erro):
        cliente = Mock()
        cliente.chat.side_effect = erro
        return cliente

    def test_codigos_http(self):
        casos = {
            401: "OLLAMA_API_KEY foi recusada",
            403: "OLLAMA_API_KEY foi recusada",
            402: "plano grátis",
            404: "OLLAMA_NUVEM_MODELO",
            429: "HTTP 429",
            500: "HTTP 500",
            503: "HTTP 503",
            400: "HTTP 400",
        }
        for codigo, trecho in casos.items():
            with self.subTest(codigo=codigo):
                erro = ollama.ResponseError(f"detalhe {CHAVE_FALSA}", codigo)
                mensagem = self.verificar(self.falha(erro), trecho)
                self.assertIn("Ollama Cloud", mensagem)

    def test_timeout(self):
        self.verificar(self.falha(httpx.ReadTimeout("x")), "demorou mais de")

    def test_sem_conexao(self):
        # A biblioteca transforma o httpx.ConnectError em ConnectionError.
        for erro in (
            ConnectionError(f"falhou {CHAVE_FALSA}"),
            httpx.ConnectError(f"falhou {CHAVE_FALSA}"),
            httpx.RemoteProtocolError(f"caiu {CHAVE_FALSA}"),
        ):
            with self.subTest(erro=type(erro).__name__):
                self.verificar(self.falha(erro), "Falha de conexão com o Ollama Cloud")

    def test_erro_inesperado_nao_mostra_o_texto(self):
        self.verificar(
            self.falha(ValueError(f"Bearer {CHAVE_FALSA}")),
            "Erro inesperado no Ollama Cloud (ValueError)",
        )

    def test_respostas_invalidas(self):
        for dados in (
            None, {}, {"message": {}}, resposta_chat(""), resposta_chat("   "),
            resposta_chat(None), ["x"],
        ):
            with self.subTest(dados=dados):
                cliente = Mock()
                cliente.chat.return_value = dados
                self.verificar(cliente, "não retornou texto")


class TestPrivacidadeNoMain(ComAmbiente):
    """Fluxo real do main.py com memória real: o que chega ao Ollama Cloud."""

    def setUp(self):
        super().setUp()
        diretorio = tempfile.TemporaryDirectory()
        self.addCleanup(diretorio.cleanup)
        self.caminho = os.path.join(diretorio.name, "memoria.jsonl")
        self.fatos = {"usuario": {}, "quantum": {"nome": "QUANTUM"}}
        self.cliente = cliente_falso()

    @staticmethod
    def provedor_falso(nome, resposta):
        provedor = Mock()
        provedor.gerar_resposta.return_value = resposta
        provedor.gerar_verificacao.return_value = (
            '{"status":"ok","resumo":"Correto.","problemas":[]}'
        )
        provedor.status.return_value = {
            "ativo": True, "provedor": nome, "modelo": "m", "motivo": "Ok",
        }
        return provedor

    def sessao(self, provedor_inicial, entradas):
        engine = AIEngine()
        engine.provedores["local"] = self.provedor_falso("Ollama", "Resposta local.")
        engine.provedores["groq"] = self.provedor_falso("Groq", "Resposta do Groq.")
        engine.provedores["ollama_nuvem"] = OllamaNuvemProvider(cliente=self.cliente)
        engine.provedor_atual = provedor_inicial
        saidas = []
        with (
            patch.object(main, "Memory", side_effect=lambda: Memory(self.caminho)),
            patch.object(main, "AIEngine", return_value=engine),
            patch.object(main, "carregar_fatos", return_value=self.fatos),
            patch.object(main, "salvar_fatos"),
            patch("builtins.input", side_effect=entradas_aprovando_envios([*entradas, "sair"])),
            patch("builtins.print", side_effect=lambda *a, **k: saidas.append(" ".join(map(str, a)))),
        ):
            main.main()
        return engine, "\n".join(saidas)

    def enviados_a_nuvem(self):
        return "\n".join(
            c.kwargs["messages"][0]["content"]
            for c in self.cliente.chat.call_args_list
        )

    def test_usar_nuvem_troca_o_provedor(self):
        engine, saida = self.sessao("local", ["usar nuvem"])
        self.assertEqual(engine.provedor_atual, "ollama_nuvem")
        self.assertIn("agora estou usando o Ollama Cloud", saida)
        self.assertIn("usar nuvem", saida)  # aparece na lista de comandos

    def test_modo_local_nunca_chama_a_nuvem(self):
        self.sessao("local", ["Meu nome é Joana Prado", "Explique o átomo."])
        self.cliente.chat.assert_not_called()

    def test_nada_do_modo_local_vai_para_a_nuvem(self):
        self.sessao(
            "local",
            [
                "Meu nome é Joana Prado",
                "Minha informação secreta é SEGREDO-LOCAL-42.",
                "usar nuvem",
                "Qual é a informação secreta que eu forneci antes?",
            ],
        )
        enviado = self.enviados_a_nuvem()
        self.assertIn("Qual é a informação secreta", enviado)
        self.assertNotIn("SEGREDO-LOCAL-42", enviado)
        self.assertNotIn("Joana Prado", enviado)
        self.assertNotIn("Resposta local.", enviado)

    def test_nome_local_lembrado_em_modo_nuvem_nao_vai_para_a_nuvem(self):
        # A resposta de memória ("Seu nome é ...") fica no domínio 'local'.
        _, saida = self.sessao(
            "local",
            [
                "Meu nome é Joana Prado",
                "usar nuvem",
                "qual é o meu nome?",
                "Explique o átomo.",
            ],
        )
        self.assertIn("Seu nome é Joana Prado.", saida)
        enviado = self.enviados_a_nuvem()
        self.assertIn("Explique o átomo.", enviado)
        self.assertNotIn("Joana Prado", enviado)

    def test_outras_nuvens_nao_vao_para_o_ollama_cloud(self):
        # Sem verificação: com ela ligada, a pergunta e a resposta do Groq
        # iriam ao Ollama Cloud de propósito (T18a).
        self.sessao(
            "groq",
            ["verificar desligado", "Meu nome é Gemma Lima", "Pergunta GROQ-A."],
        )
        self.sessao("ollama_nuvem", ["Outra pergunta."])
        enviado = self.enviados_a_nuvem()
        self.assertIn("Outra pergunta.", enviado)
        for trecho in ("GROQ-A", "Gemma Lima", "Resposta do Groq."):
            with self.subTest(trecho=trecho):
                self.assertNotIn(trecho, enviado)

    def test_ollama_cloud_nao_vai_para_as_outras_nuvens(self):
        self.sessao("ollama_nuvem", ["Meu nome é Nuvia Reis", "Pergunta NUVEM-A."])
        engine, _ = self.sessao("groq", ["Outra pergunta."])
        contexto_groq = engine.provedores["groq"].gerar_resposta.call_args_list[0].args[0]
        self.assertNotIn("NUVEM-A", contexto_groq)
        self.assertNotIn("Nuvia Reis", contexto_groq)
        self.assertNotIn("Resposta do Ollama Cloud.", contexto_groq)

    def test_conversa_do_ollama_cloud_continua_nele(self):
        # Controle: o filtro não está simplesmente apagando tudo.
        self.sessao("ollama_nuvem", ["Meu nome é Nuvia Reis", "Primeira NUVEM-B."])
        self.cliente.chat.reset_mock()
        self.sessao("ollama_nuvem", ["Segunda pergunta."])
        enviado = self.enviados_a_nuvem()
        self.assertIn("NUVEM-B", enviado)
        self.assertIn("Nuvia Reis", enviado)

    def test_registros_ficam_com_provider_ollama_nuvem(self):
        self.sessao("ollama_nuvem", ["Pergunta NUVEM-C."])
        memoria = Memory(self.caminho)
        memoria.carregar()
        self.assertEqual(
            {m["provider"] for m in memoria.mensagens}, {"ollama_nuvem"}
        )

    def test_modo_nuvem_nao_verifica_e_avisa(self):
        engine, saida = self.sessao("ollama_nuvem", ["O que é um próton?"])
        self.assertIn("Resposta do Ollama Cloud.", saida)
        self.assertIn("não verificada", saida)

    def test_erro_aparece_e_nada_e_gravado(self):
        # Sem plano B (T11), um erro não grava nada. O plano B tem os
        # próprios testes em test_t11_plano_b.py.
        self.cliente.chat.side_effect = ollama.ResponseError("x", 429)
        with patch.object(main.caminho_modelo, "PLANO_B_LIGADO", False):
            _, saida = self.sessao("ollama_nuvem", ["Pergunta que falha."])
        self.assertIn("Limite de uso do Ollama Cloud atingido (HTTP 429)", saida)
        memoria = Memory(self.caminho)
        memoria.carregar()
        self.assertEqual(len(memoria), 0)

    def test_usar_nuvem_sem_chave_avisa(self):
        os.environ.pop("OLLAMA_API_KEY")
        _, saida = self.sessao("local", ["usar nuvem"])
        self.assertIn("agora estou usando o Ollama Cloud", saida)
        self.assertIn("OLLAMA_API_KEY não encontrada", saida)
        self.assertNotIn(CHAVE_FALSA, saida)


class TestRoteiroComNuvem(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        self.addCleanup(ambiente(OLLAMA_API_KEY=CHAVE_FALSA).stop)
        anterior = os.getcwd()
        os.chdir(self.pasta.name)
        self.addCleanup(os.chdir, anterior)

    def executar(self, cliente, mensagens):
        # O verificador do Ollama Cloud é o Groq. Sem este falso, o teste
        # usaria o Groq de verdade (com a GROQ_API_KEY real do computador)
        # e sairia para a internet.
        self.verificador = Mock()
        self.verificador.gerar_resposta.return_value = (
            '{"status":"ok","resumo":"Correto.","problemas":[]}'
        )

        def criar_engine():
            engine = AIEngine()
            engine.provedores["ollama_nuvem"] = OllamaNuvemProvider(cliente=cliente)
            engine.provedores["groq"] = self.verificador
            return engine

        caminho, _ = avaliar_roteiro.executar_roteiro(
            "nuvem",
            mensagens,
            pasta_saida=os.path.join(self.pasta.name, "avaliacoes"),
            criar_engine=criar_engine,
            eco=lambda *a, **k: None,
            # 02.1: a verificação cruzada pede s/n; segue a autorização da rodada.
            autoriza_consultas=True,
            dormir=Mock(),
        )
        with open(caminho, encoding="utf-8") as arquivo:
            return caminho, arquivo.read()

    def test_roda_no_ollama_cloud(self):
        cliente = cliente_falso()
        caminho, saida = self.executar(cliente, ["um", "dois"])
        self.assertTrue(os.path.basename(caminho).endswith("_nuvem.txt"))
        self.assertIn("Resposta do Ollama Cloud.", saida)
        self.assertEqual(cliente.chat.call_count, 2)
        # A verificação foi ao Groq FALSO (nada saiu para a internet).
        self.assertEqual(self.verificador.gerar_resposta.call_count, 2)

    def test_429_do_ollama_cloud_para_a_rodada(self):
        cliente = Mock()
        cliente.chat.side_effect = [
            resposta_chat(),
            ollama.ResponseError("limite", 429),
            resposta_chat(),
        ]
        _, saida = self.executar(cliente, ["um", "dois", "tres"])
        self.assertIn("RODADA INCOMPLETA", saida)
        self.assertIn("Ollama Cloud atingiu o limite", saida)
        self.assertNotIn("Você: tres", saida)

    def test_sem_chave_nao_roda(self):
        os.environ.pop("OLLAMA_API_KEY")
        cliente = cliente_falso()
        with self.assertRaises(avaliar_roteiro.ErroAvaliacao) as ctx:
            self.executar(cliente, ["um"])
        self.assertIn("OLLAMA_API_KEY", str(ctx.exception))
        cliente.chat.assert_not_called()


if __name__ == "__main__":
    unittest.main()
