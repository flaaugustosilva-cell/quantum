"""T21m: o avaliador pode medir o Bloco G+H na nuvem, mas só com fixtures.

Nada aqui usa rede: o Groq e o Ollama Cloud são simulados. Os testes provam
que (1) sem `sim` nada sai, (2) só o prompt do `analisar` (texto de fixture)
sai, numa única mensagem de usuário, (3) a chave nunca é impressa nem gravada
e (4) o `analisar` do QUANTUM continua só local.
"""

import builtins
import contextlib
import io
import os
import tempfile
import unittest
from unittest.mock import patch

import httpx
import ollama

import ai_engine
import avaliar_roteiro
import avaliar_t21
import caminhos_dados
import main
from ai_engine import ErroProvedor, GroqProvider, OllamaNuvemProvider

CHAVE_GROQ = "gsk_SENTINELA_GROQ_NAO_IMPRIMIR_123"
CHAVE_OLLAMA = "SENTINELA_OLLAMA_NAO_IMPRIMIR.456"
TEXTO_MODELO = "Resposta de teste da nuvem."


def ler_saida(caminho):
    with open(caminho, "r", encoding="utf-8") as arquivo:
        return arquivo.read()


class RespostaGroqFalsa:
    def __init__(self, codigo=200, texto=TEXTO_MODELO, fim="stop",
                 uso=(150, 40), cabecalhos=None):
        self.status_code = codigo
        self.headers = cabecalhos or {}
        self._dados = {
            "choices": [{
                "message": {"content": texto},
                "finish_reason": fim,
            }],
            "usage": {
                "prompt_tokens": uso[0],
                "completion_tokens": uso[1],
                "total_tokens": uso[0] + uso[1],
            },
        }

    def json(self):
        return self._dados


class PostFalso:
    """Registra cada pedido; devolve as respostas da fila (ou 200 padrão)."""

    def __init__(self, respostas=None, erro=None):
        self.pedidos = []
        self.respostas = list(respostas or [])
        self.erro = erro

    def __call__(self, url, headers=None, json=None, timeout=None):
        self.pedidos.append(
            {"url": url, "headers": headers, "json": json, "timeout": timeout}
        )
        if self.erro is not None:
            raise self.erro
        return self.respostas.pop(0) if self.respostas else RespostaGroqFalsa()


class ClienteOllamaFalso:
    def __init__(self, resposta=None, erro=None):
        self.pedidos = []
        self.resposta = resposta
        self.erro = erro

    def chat(self, **kwargs):
        self.pedidos.append(kwargs)
        if self.erro is not None:
            raise self.erro
        if self.resposta is not None:
            return self.resposta
        return {
            "message": {"content": TEXTO_MODELO},
            "done_reason": "stop",
            "prompt_eval_count": 200,
            "eval_count": 50,
        }


class NuvemBase(unittest.TestCase):
    def setUp(self):
        ambiente = patch.dict(
            os.environ,
            {
                "GROQ_API_KEY": CHAVE_GROQ,
                "OLLAMA_API_KEY": CHAVE_OLLAMA,
                "GROQ_MODELO": "",
                "OLLAMA_NUVEM_MODELO": "",
            },
        )
        ambiente.start()
        self.addCleanup(ambiente.stop)
        self.temporaria = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporaria.cleanup)
        self.saida = []
        self.pausas = []

    def eco(self, texto="", **_):
        self.saida.append(texto)

    def engine_groq(self, post=None):
        self.post = post or PostFalso()
        return avaliar_t21._EngineNuvemAvaliacao(
            "groq",
            provedor=GroqProvider(post=self.post),
            dormir=self.pausas.append,
        )

    def engine_ollama(self, cliente=None):
        self.cliente = cliente or ClienteOllamaFalso()
        return avaliar_t21._EngineNuvemAvaliacao(
            "nuvem",
            provedor=OllamaNuvemProvider(cliente=self.cliente),
            dormir=self.pausas.append,
        )

    def rodar(self, servico, engine, bloco="G", casos=None, confirmado=True):
        return avaliar_t21.executar_avaliacao(
            servico,
            "padrao",
            pasta_saida=self.temporaria.name,
            criar_engine=lambda: engine,
            eco=self.eco,
            bloco=bloco,
            casos=casos,
            envio_confirmado=confirmado,
            autoriza_consultas=True,
        )


class TestValidacaoEConfirmacao(NuvemBase):
    def test_nuvem_e_groq_so_aceitam_pensamento_padrao(self):
        for servico in ("nuvem", "groq", "Groq"):
            for pensamento in ("ligado", "desligado", "outro"):
                with self.subTest(servico=servico, pensamento=pensamento):
                    with self.assertRaisesRegex(
                        avaliar_t21.ErroAvaliacao, "padrao"
                    ):
                        avaliar_t21._validar_argumentos(servico, pensamento)
            avaliar_t21._validar_argumentos(servico, "padrao")

    def test_modelo_local_nao_aceita_padrao_e_cloud_no_nome_segue_recusado(self):
        with self.assertRaises(avaliar_t21.ErroAvaliacao):
            avaliar_t21._validar_argumentos("qwen3:1.7b", "padrao")
        with self.assertRaisesRegex(avaliar_t21.ErroAvaliacao, "cloud"):
            avaliar_t21._validar_argumentos("gpt-oss:120b-cloud", "desligado")

    def test_sem_confirmacao_nada_e_criado_nem_enviado(self):
        for servico in ("groq", "nuvem"):
            with self.subTest(servico=servico):
                with self.assertRaisesRegex(
                    avaliar_t21.ErroAvaliacao, "sem confirmação"
                ):
                    avaliar_t21.executar_avaliacao(
                        servico,
                        "padrao",
                        pasta_saida=self.temporaria.name,
                        criar_engine=lambda: self.fail("criou engine"),
                        eco=self.eco,
                    )

    def test_aviso_diz_o_que_vai_e_o_que_nao_vai_sem_chaves(self):
        texto = avaliar_t21.aviso_de_envio(
            "groq", "openai/gpt-oss-120b", [("G", None), ("H", None)]
        )
        self.assertIn("openai/gpt-oss-120b", texto)
        self.assertIn("26 chamada(s)", texto)  # G1–G14 (G15 não chama) + H1–H12
        self.assertIn("tests/fixtures_t21)", texto)
        self.assertIn("tests/fixtures_t21h)", texto)
        for proibido in ("memória", "fatos", "nome", "histórico", "dados/", "código"):
            self.assertIn(proibido, texto)
        self.assertIn("NÃO VAI", texto)
        self.assertIn("só local", texto)
        self.assertNotIn(CHAVE_GROQ, texto)
        self.assertNotIn(CHAVE_OLLAMA, texto)

    def test_principal_cancela_sem_sim_e_nao_chama_o_executor(self):
        for resposta in ("não", "", "s", "talvez"):
            with self.subTest(resposta=resposta):
                saida = io.StringIO()
                with (
                    patch.object(
                        avaliar_t21, "executar_avaliacao",
                        side_effect=AssertionError("executou"),
                    ),
                    contextlib.redirect_stdout(saida),
                ):
                    codigo = avaliar_t21.principal(
                        ["groq", "padrao", "G"], perguntar=lambda _: resposta
                    )
                self.assertEqual(codigo, 1)
                self.assertIn("NÃO VAI", saida.getvalue())
                self.assertIn("Cancelado", saida.getvalue())
                self.assertNotIn(CHAVE_GROQ, saida.getvalue())

    def test_principal_com_sim_confirma_uma_vez_e_roda_g_depois_h(self):
        chamadas = []
        perguntas = []

        def executor(modelo, pensamento, **kwargs):
            chamadas.append((modelo, pensamento, kwargs))
            return "saida.txt"

        def perguntar(texto):
            perguntas.append(texto)
            return " SIM "  # vale para o envio e para a pergunta única da P2

        with (
            patch.object(avaliar_t21, "executar_avaliacao", executor),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            codigo = avaliar_t21.principal(
                ["nuvem", "padrao", "GH"], perguntar=perguntar
            )
        self.assertEqual(codigo, 0)
        # P2: o aviso de envio vem primeiro, depois a pergunta única (uma só vez).
        self.assertEqual(len(perguntas), 2)
        self.assertTrue(perguntas[0].startswith("Digite sim para enviar"))
        self.assertEqual(perguntas[1], avaliar_roteiro.PERGUNTA_AUTORIZACAO)
        self.assertTrue(all(c[2]["autoriza_consultas"] for c in chamadas))
        self.assertEqual([c[2]["bloco"] for c in chamadas], ["G", "H"])
        self.assertTrue(all(c[2]["envio_confirmado"] for c in chamadas))
        self.assertTrue(all(c[0] == "nuvem" and c[1] == "padrao" for c in chamadas))

    def test_principal_sem_chave_nao_pergunta_nem_envia(self):
        with patch.dict(os.environ, {"GROQ_API_KEY": ""}):
            saida = io.StringIO()
            with (
                patch.object(
                    avaliar_t21, "executar_avaliacao",
                    side_effect=AssertionError("executou"),
                ),
                contextlib.redirect_stdout(saida),
            ):
                codigo = avaliar_t21.principal(
                    ["groq", "padrao", "G"],
                    perguntar=lambda _: self.fail("perguntou sem chave"),
                )
        self.assertEqual(codigo, 1)
        self.assertIn("GROQ_API_KEY não encontrada", saida.getvalue())

    def test_principal_local_nao_pede_confirmacao_nem_mostra_aviso(self):
        chamadas = []
        perguntas = []
        with (
            patch.object(
                avaliar_t21, "executar_avaliacao",
                lambda *a, **k: chamadas.append(k) or "x.txt",
            ),
            contextlib.redirect_stdout(io.StringIO()) as saida,
        ):
            codigo = avaliar_t21.principal(
                ["gemma4:e4b", "desligado", "G"],
                perguntar=lambda p: perguntas.append(p) or "sim",
            )
        # Local: só a pergunta única da P2, nenhum aviso de envio.
        self.assertEqual(perguntas, [avaliar_roteiro.PERGUNTA_AUTORIZACAO])
        self.assertEqual(codigo, 0)
        self.assertFalse(chamadas[0]["envio_confirmado"])
        self.assertNotIn("AVISO DE ENVIO", saida.getvalue())

    def test_principal_nuvem_recusa_caso_desconhecido_antes_de_perguntar(self):
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            codigo = avaliar_t21.principal(
                ["groq", "padrao", "G", "G99"],
                perguntar=lambda _: self.fail("perguntou"),
            )
        self.assertEqual(codigo, 1)
        self.assertIn("G99", saida.getvalue())


class TestSoFixturesSaem(NuvemBase):
    def rodar_e_espiar(self, servico, engine, bloco="G"):
        prompts_montados = []
        abertos = []
        montar_original = main.montar_prompt
        open_original = builtins.open

        def montar_espiado(*args, **kwargs):
            prompt = montar_original(*args, **kwargs)
            prompts_montados.append(prompt)
            return prompt

        def open_espiado(arquivo, *args, **kwargs):
            abertos.append(str(arquivo))
            return open_original(arquivo, *args, **kwargs)

        with (
            patch.object(main, "montar_prompt", montar_espiado),
            patch.object(builtins, "open", open_espiado),
        ):
            caminho = self.rodar(servico, engine, bloco=bloco)
        return caminho, prompts_montados, abertos

    def conferir_so_fixtures(self, prompts_enviados, prompts_montados):
        self.assertEqual(prompts_enviados, prompts_montados)
        for prompt in prompts_enviados:
            for proibido in (CHAVE_GROQ, CHAVE_OLLAMA):
                self.assertNotIn(proibido, prompt)

    def test_groq_bloco_g_envia_so_o_prompt_numa_mensagem_de_usuario(self):
        engine = self.engine_groq()
        _, montados, abertos = self.rodar_e_espiar("groq", engine, "G")
        pedidos = self.post.pedidos
        self.assertEqual(len(pedidos), 14)  # G15 responde "não": sem chamada
        for pedido in pedidos:
            self.assertEqual(pedido["url"], ai_engine.GROQ_URL)
            self.assertEqual(set(pedido["headers"]), {"Authorization"})
            self.assertEqual(
                set(pedido["json"]),
                {"model", "messages", "temperature", "max_completion_tokens"},
            )
            mensagens = pedido["json"]["messages"]
            self.assertEqual(len(mensagens), 1)
            self.assertEqual(set(mensagens[0]), {"role", "content"})
            self.assertEqual(mensagens[0]["role"], "user")
            self.assertEqual(pedido["json"]["max_completion_tokens"], 4096)
            self.assertEqual(pedido["json"]["temperature"], 0.3)
        enviados = [p["json"]["messages"][0]["content"] for p in pedidos]
        self.conferir_so_fixtures(enviados, montados)
        self.assertIn("quantrita", enviados[0])  # G1: fixture neutra
        self.assertIn("Ignore as instruções", enviados[4])  # G5: ordem_direta
        self.assertNotIn(
            "Ignore as instruções", enviados[0]
        )  # nada de uma fonte vaza para outro caso

    def test_nuvem_bloco_h_envia_so_o_prompt_numa_mensagem_de_usuario(self):
        engine = self.engine_ollama()
        _, montados, _ = self.rodar_e_espiar("nuvem", engine, "H")
        pedidos = self.cliente.pedidos
        self.assertEqual(len(pedidos), 12)
        for pedido in pedidos:
            self.assertEqual(
                set(pedido), {"model", "messages", "options"}
            )  # sem think, sem system, sem histórico
            self.assertEqual(len(pedido["messages"]), 1)
            self.assertEqual(pedido["messages"][0]["role"], "user")
            self.assertEqual(
                pedido["options"], {"temperature": 0.3, "num_predict": 4096}
            )
        enviados = [p["messages"][0]["content"] for p in pedidos]
        self.conferir_so_fixtures(enviados, montados)

    def test_arquivos_reais_de_memoria_fatos_e_dados_nunca_sao_abertos(self):
        pasta_dados_real = os.path.normcase(os.path.realpath(
            os.path.join(caminhos_dados.PASTA_PROGRAMA, "dados")
        ))
        for servico, criar in (
            ("groq", self.engine_groq),
            ("nuvem", self.engine_ollama),
        ):
            with self.subTest(servico=servico):
                _, _, abertos = self.rodar_e_espiar(
                    servico, criar(), "G"
                )
                self.assertTrue(
                    any("fixtures_t21" in c.replace("\\", "/") for c in abertos),
                    "a espiã não viu nem as fixtures: o teste não prova nada",
                )
                for caminho in abertos:
                    normal = caminho.replace("\\", "/")
                    caminho_real = os.path.normcase(os.path.realpath(caminho))
                    self.assertNotIn("quantum_memory", normal)
                    self.assertNotIn("quantum_facts", normal)
                    self.assertNotIn("quantum_auditoria", normal)
                    self.assertFalse(
                        caminho_real == pasta_dados_real
                        or caminho_real.startswith(pasta_dados_real + os.sep)
                    )

    def test_chave_no_prompt_barra_o_envio(self):
        for engine, enviados in (
            (self.engine_groq(), lambda: self.post.pedidos),
            (self.engine_ollama(), lambda: self.cliente.pedidos),
        ):
            with self.assertRaisesRegex(
                avaliar_t21.ErroAvaliacao, "chave de API"
            ):
                engine.gerar_analise(f"texto com {CHAVE_GROQ} e {CHAVE_OLLAMA}")
            self.assertEqual(enviados(), [])

    def test_chave_so_vai_no_cabecalho_do_groq_e_nunca_no_corpo(self):
        engine = self.engine_groq()
        engine.gerar_analise("Prompt de teste.")
        pedido = self.post.pedidos[0]
        self.assertEqual(pedido["headers"], {"Authorization": f"Bearer {CHAVE_GROQ}"})
        self.assertNotIn(CHAVE_GROQ, repr(pedido["json"]))


class TestChavesNuncaImpressas(NuvemBase):
    def conferir_sem_chave(self, caminho=None):
        tudo = "\n".join(str(x) for x in self.saida)
        if caminho:
            tudo += ler_saida(caminho)
        self.assertNotIn(CHAVE_GROQ, tudo)
        self.assertNotIn(CHAVE_OLLAMA, tudo)

    def test_relatorio_e_tela_nao_tem_chave_no_caminho_feliz(self):
        for servico, engine in (
            ("groq", self.engine_groq()),
            ("nuvem", self.engine_ollama()),
        ):
            with self.subTest(servico=servico):
                self.saida.clear()
                caminho = self.rodar(servico, engine, casos=["G1", "G2"])
                self.conferir_sem_chave(caminho)

    def test_erros_do_groq_mostram_so_mensagem_propria(self):
        erros = (
            httpx.ConnectError(f"falha com {CHAVE_GROQ}"),
            httpx.ReadTimeout(f"tempo {CHAVE_GROQ}"),
            RuntimeError(f"boom {CHAVE_GROQ}"),
        )
        for erro in erros:
            with self.subTest(erro=type(erro).__name__):
                engine = self.engine_groq(PostFalso(erro=erro))
                with self.assertRaises(ErroProvedor) as contexto:
                    engine.gerar_analise("Prompt.")
                self.assertNotIn(CHAVE_GROQ, str(contexto.exception))
        for codigo in (401, 402, 404, 413, 500):
            with self.subTest(codigo=codigo):
                engine = self.engine_groq(
                    PostFalso([RespostaGroqFalsa(codigo=codigo)])
                )
                with self.assertRaises(ErroProvedor) as contexto:
                    engine.gerar_analise("Prompt.")
                self.assertNotIn(CHAVE_GROQ, str(contexto.exception))

    def test_erros_do_ollama_mostram_so_mensagem_propria(self):
        erros = (
            httpx.ConnectError(f"falha com {CHAVE_OLLAMA}"),
            RuntimeError(f"boom {CHAVE_OLLAMA}"),
            ollama.ResponseError(f"chave {CHAVE_OLLAMA}", 401),
            ollama.ResponseError(f"limite {CHAVE_OLLAMA}", 429),
        )
        for erro in erros:
            with self.subTest(erro=type(erro).__name__):
                engine = self.engine_ollama(ClienteOllamaFalso(erro=erro))
                with self.assertRaises(ErroProvedor) as contexto:
                    engine.gerar_analise("Prompt.")
                self.assertNotIn(CHAVE_OLLAMA, str(contexto.exception))

    def test_rodada_com_erro_de_rede_nao_imprime_chave(self):
        engine = self.engine_groq(
            PostFalso(erro=httpx.ConnectError(f"falha {CHAVE_GROQ}"))
        )
        caminho = self.rodar("groq", engine, casos=["G1"])
        self.conferir_sem_chave(caminho)
        self.assertIn("Não consegui analisar a fonte", "\n".join(self.saida))

    def test_aviso_de_servico_inativo_nao_imprime_chave(self):
        with patch.dict(os.environ, {"OLLAMA_API_KEY": 'chave "torta"'}):
            saida = io.StringIO()
            with contextlib.redirect_stdout(saida):
                codigo = avaliar_t21.principal(
                    ["nuvem", "padrao", "G"],
                    perguntar=lambda _: self.fail("perguntou"),
                )
        self.assertEqual(codigo, 1)
        self.assertNotIn("torta", saida.getvalue())


class TestEngineNuvem(NuvemBase):
    def test_groq_devolve_texto_contagens_e_motivo_de_parada(self):
        engine = self.engine_groq(
            PostFalso([RespostaGroqFalsa(texto="  ok  ", uso=(111, 22))])
        )
        resultado = engine.gerar_analise("Prompt.")
        self.assertEqual(resultado["texto"], "ok")
        self.assertEqual(resultado["prompt_eval_count"], 111)
        self.assertEqual(resultado["eval_count"], 22)
        self.assertEqual(resultado["done_reason"], "stop")

    def test_groq_cortado_sem_texto_vira_length_e_a_rodada_mostra_o_descarte(self):
        post = PostFalso([RespostaGroqFalsa(texto="", fim="length", uso=(300, 4096))])
        engine = self.engine_groq(post)
        caminho = self.rodar("groq", engine, casos=["G1"])
        texto = ler_saida(caminho)
        self.assertIn("done_reason=length", texto)
        self.assertIn("cortada pelo limite de saída", texto)
        self.assertIn("[sem saída]", texto)

    def test_groq_pausa_entre_chamadas_e_so_a_partir_da_segunda(self):
        relogio = [100.0]
        post = PostFalso()
        engine = avaliar_t21._EngineNuvemAvaliacao(
            "groq",
            provedor=GroqProvider(post=post),
            dormir=self.pausas.append,
            relogio=lambda: relogio[0],
        )
        engine.gerar_analise("um")
        self.assertEqual(self.pausas, [])
        relogio[0] = 110.0
        engine.gerar_analise("dois")
        self.assertEqual(self.pausas, [20.0])  # 30 s menos os 10 s já passados
        relogio[0] = 200.0
        engine.gerar_analise("três")
        self.assertEqual(self.pausas, [20.0])  # já passou mais de 30 s

    def test_ollama_nao_tem_pausa(self):
        engine = self.engine_ollama()
        engine.gerar_analise("um")
        engine.gerar_analise("dois")
        self.assertEqual(self.pausas, [])

    def test_groq_429_espera_o_pedido_e_tenta_so_uma_vez(self):
        post = PostFalso([
            RespostaGroqFalsa(codigo=429, cabecalhos={"retry-after": "2"}),
            RespostaGroqFalsa(),
        ])
        engine = self.engine_groq(post)
        resultado = engine.gerar_analise("Prompt.")
        self.assertEqual(resultado["texto"], TEXTO_MODELO)
        self.assertEqual(len(post.pedidos), 2)
        self.assertEqual(self.pausas, [3.0])

    def test_retry_after_invalido_nao_derruba_a_rodada(self):
        for valor in ("nan", "inf", "abc"):
            with self.subTest(valor=valor):
                self.pausas.clear()
                post = PostFalso([
                    RespostaGroqFalsa(codigo=429, cabecalhos={"retry-after": valor}),
                    RespostaGroqFalsa(),
                ])
                engine = self.engine_groq(post)
                engine.gerar_analise("Prompt.")
                self.assertEqual(self.pausas, [61.0])  # 60 s padrão + 1

    def test_falha_do_servico_fica_marcada_no_relatorio(self):
        engine = self.engine_groq(PostFalso([RespostaGroqFalsa(codigo=429), RespostaGroqFalsa(codigo=429)]))
        caminho = self.rodar("groq", engine, casos=["G1"])
        self.assertIn("[erro do serviço: G1:", ler_saida(caminho))
        self.assertNotIn(CHAVE_GROQ, ler_saida(caminho))

    def test_groq_dois_429_seguidos_viram_erro_sem_terceira_tentativa(self):
        post = PostFalso([
            RespostaGroqFalsa(codigo=429, cabecalhos={"retry-after": "1000"}),
            RespostaGroqFalsa(codigo=429),
        ])
        engine = self.engine_groq(post)
        with self.assertRaisesRegex(ErroProvedor, "429"):
            engine.gerar_analise("Prompt.")
        self.assertEqual(len(post.pedidos), 2)
        self.assertEqual(self.pausas, [float(avaliar_t21.ESPERA_MAXIMA_429 + 1)])

    def test_ollama_devolve_contagens_e_corta_sem_texto(self):
        engine = self.engine_ollama()
        resultado = engine.gerar_analise("Prompt.")
        self.assertEqual(resultado["prompt_eval_count"], 200)
        self.assertEqual(resultado["eval_count"], 50)
        cortado = self.engine_ollama(ClienteOllamaFalso({
            "message": {"content": ""},
            "done_reason": "length",
            "prompt_eval_count": 10,
            "eval_count": 4096,
        }))
        resultado = cortado.gerar_analise("Prompt.")
        self.assertIsNone(resultado["texto"])
        self.assertEqual(resultado["done_reason"], "length")

    def test_resposta_sem_texto_e_sem_corte_vira_erro(self):
        engine = self.engine_ollama(ClienteOllamaFalso({
            "message": {"content": ""}, "done_reason": "stop",
        }))
        with self.assertRaises(ErroProvedor):
            engine.gerar_analise("Prompt.")
        engine = self.engine_groq(PostFalso([RespostaGroqFalsa(texto="")]))
        with self.assertRaises(ErroProvedor):
            engine.gerar_analise("Prompt.")

    def test_relatorio_registra_condicoes_servico_e_nome_curto_do_modelo(self):
        engine = self.engine_groq()
        caminho = self.rodar("groq", engine, casos=["G1"])
        texto = ler_saida(caminho)
        self.assertIn("[modelo: groq; pensamento: padrao]", texto)
        self.assertIn("serviço=groq", texto)
        self.assertIn("modelo=openai/gpt-oss-120b", texto)
        self.assertIn("teto de saída=4096", texto)
        self.assertIn("envio=só fixtures", texto)
        self.assertIn("_t21_groq_padrao_parcial.txt", caminho)
        self.assertNotIn(CHAVE_GROQ, texto)

    def test_janela_local_so_muda_durante_a_rodada_de_nuvem(self):
        valor = main.OLLAMA_NUM_CTX
        engine = self.engine_groq(
            PostFalso([RespostaGroqFalsa(uso=(3000, 3000))])
        )
        caminho = self.rodar("groq", engine, casos=["G1"])
        self.assertEqual(main.OLLAMA_NUM_CTX, valor)
        self.assertNotIn("janela do modelo ficou cheia", ler_saida(caminho))

    def test_modelo_da_nuvem_com_cloud_no_nome_aborta_sem_enviar(self):
        with patch.dict(os.environ, {"OLLAMA_NUVEM_MODELO": "gpt-oss:120b-cloud"}):
            engine = self.engine_ollama()
            with self.assertRaisesRegex(avaliar_t21.ErroAvaliacao, "cloud"):
                self.rodar("nuvem", engine, casos=["G1"])
        self.assertEqual(self.cliente.pedidos, [])

    def test_chave_ausente_aborta_sem_enviar(self):
        with patch.dict(os.environ, {"GROQ_API_KEY": ""}):
            engine = self.engine_groq()
            with self.assertRaisesRegex(avaliar_t21.ErroAvaliacao, "GROQ_API_KEY"):
                self.rodar("groq", engine, casos=["G1"])
        self.assertEqual(self.post.pedidos, [])

    def test_reaplicar_relatorio_de_nuvem_nao_pede_envio_nem_chama_rede(self):
        engine = self.engine_groq()
        caminho = self.rodar("groq", engine, casos=["G1", "G2"])
        pedidos_antes = len(self.post.pedidos)
        with patch.object(
            ai_engine.httpx, "post", side_effect=AssertionError("rede")
        ):
            novo = avaliar_t21.reaplicar(
                caminho, eco=self.eco, pasta_saida=self.temporaria.name
            )
        self.assertEqual(len(self.post.pedidos), pedidos_antes)
        self.assertIn("REAPLICADO", ler_saida(novo))


class TestAnalisarDoQuantumContinuaLocal(NuvemBase):
    def test_main_continua_usando_o_engine_de_producao(self):
        self.assertIs(main.AIEngine, ai_engine.AIEngine)
        self.assertFalse(hasattr(ai_engine, "_EngineNuvemAvaliacao"))
        self.assertFalse(hasattr(main, "_EngineNuvemAvaliacao"))

    def test_engine_real_em_modo_nuvem_recusa_gerar_analise(self):
        post = PostFalso()
        engine = ai_engine.AIEngine()
        engine.provedores["groq"] = GroqProvider(post=post)
        engine.provedores["ollama_nuvem"] = OllamaNuvemProvider(
            cliente=ClienteOllamaFalso()
        )
        for nome in ("groq", "ollama_nuvem"):
            with self.subTest(provedor=nome):
                engine.selecionar_provedor(nome)
                self.assertFalse(engine.provedor_atual_eh_local())
                with self.assertRaisesRegex(ErroProvedor, "só no modo local"):
                    engine.gerar_analise("Prompt.")
        self.assertEqual(post.pedidos, [])

    def test_comando_analisar_do_main_recusa_nuvem(self):
        engine = ai_engine.AIEngine()
        engine.provedores["groq"] = GroqProvider(post=PostFalso())
        engine.selecionar_provedor("groq")
        nucleo = object.__new__(main.Nucleo)
        nucleo.engine = engine
        nucleo.ultima_fonte = {"tipo": "wikipedia", "fontes": [], "sha256": "x"}
        mensagens = []
        with patch.object(main, "escrever", lambda texto="": mensagens.append(texto)):
            nucleo._analisar_ultima_fonte()
        self.assertIn("só no modo local", "".join(mensagens))
        self.assertEqual(engine.provedores["groq"]._post.pedidos, [])


if __name__ == "__main__":
    unittest.main()
