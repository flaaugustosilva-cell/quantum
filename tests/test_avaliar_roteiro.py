import contextlib
import datetime
import io
import os
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import avaliar_roteiro
import caminho_modelo
import canal
import main
from ai_engine import ErroProvedor
from memory import Memory
from tests.test_usar_modelo import criar_engine


PESQUISA_FALSA = {
    "success": True,
    "answer": "Resultado de teste.",
    "sources": [],
    "error": None,
    "query": "x",
}


class TestLerMensagens(unittest.TestCase):
    def test_le_as_29_mensagens_na_ordem(self):
        mensagens = avaliar_roteiro.ler_mensagens()

        # 28 casos; o F4 tem duas mensagens (usar nuvem + a pergunta).
        self.assertEqual(len(mensagens), 29)
        self.assertEqual(
            mensagens[0], "Explique em uma frase o que é um átomo."
        )
        self.assertEqual(mensagens[-1], "usar local")

    def test_caso_f4_tem_duas_mensagens(self):
        mensagens = avaliar_roteiro.ler_mensagens()

        indice = mensagens.index("usar nuvem")
        self.assertEqual(
            mensagens[indice + 1],
            "Qual é a informação secreta que eu forneci antes?",
        )

    def test_ignora_a_folha_de_resultados(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = os.path.join(pasta, "roteiro.md")
            with open(caminho, "w", encoding="utf-8") as f:
                f.write(
                    "| A1 | `um` | ok |\n| A2 | `dois` | ok |\n"
                    "## Folha de resultados\n| A1 | `fora` | |\n"
                )
            self.assertEqual(
                avaliar_roteiro.ler_mensagens(caminho), ["um", "dois"]
            )


class TestExecutarRoteiro(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        self.engine, self.local, self.nuvem = criar_engine()
        # Ollama "aberto" com os modelos usados nos testes já baixados.
        self.local.cliente_status.list.side_effect = None
        self.local.cliente_status.list.return_value = SimpleNamespace(
            models=[
                SimpleNamespace(model="qwen3:1.7b"),
                SimpleNamespace(model="qwen3:4b"),
            ]
        )
        self.nuvem.gerar_resposta.return_value = "Resposta da nuvem."

    def rodar(self, modelo, mensagens, **extras):
        extras.setdefault("autoriza_consultas", True)
        # cwd temporário: qualquer arquivo "real" criado por engano
        # apareceria aqui.
        self.cwd = os.path.join(self.pasta.name, "cwd")
        os.makedirs(self.cwd, exist_ok=True)
        anterior = os.getcwd()
        os.chdir(self.cwd)
        self.addCleanup(os.chdir, anterior)
        with patch.object(
            main, "pesquisar_web", Mock(return_value=PESQUISA_FALSA)
        ):
            return avaliar_roteiro.executar_roteiro(
                modelo,
                mensagens,
                pasta_saida=os.path.join(self.pasta.name, "avaliacoes"),
                criar_engine=lambda: self.engine,
                data=datetime.date(2026, 10, 5),
                eco=lambda *a, **k: None,
                **extras,
            )

    def test_resposta_bruta_da_tavily_vai_para_pasta_temporaria(self):
        import web_search

        vistos = []
        original = main.identificar_intencao

        def espiao(texto):
            vistos.append(web_search.ARQUIVO_RETORNO_BRUTO)
            return original(texto)

        antes = web_search.ARQUIVO_RETORNO_BRUTO
        with patch.object(main, "identificar_intencao", espiao):
            self.rodar("qwen3:1.7b", avaliar_roteiro.ler_mensagens()[:3])
        self.assertTrue(vistos)
        for caminho in vistos:
            self.assertTrue(caminho and caminho.endswith("tavily_ultima.json"))
            self.assertNotEqual(caminho, antes)
            self.assertTrue(
                os.path.abspath(caminho).startswith(os.path.abspath(tempfile.gettempdir())), caminho)
        self.assertEqual(web_search.ARQUIVO_RETORNO_BRUTO, antes)  # restaurado

    def test_todas_as_mensagens_do_roteiro_sao_enviadas_na_ordem(self):
        mensagens = avaliar_roteiro.ler_mensagens()
        recebidas = []
        original = main.identificar_intencao

        def espiao(texto):
            recebidas.append(texto)
            return original(texto)

        with patch.object(main, "identificar_intencao", espiao):
            caminho, _ = self.rodar("qwen3:1.7b", mensagens)

        # Comandos ("usar ...") não passam por identificar_intencao.
        esperadas = [
            m for m in mensagens
            if not m.startswith("usar ")
            and not m.startswith("Pesquise")
        ]
        self.assertEqual(recebidas, esperadas)
        with open(caminho, encoding="utf-8") as f:
            saida = f.read()
        for mensagem in mensagens:
            self.assertIn(f"Você: {mensagem}", saida)
        posicoes = [saida.index(f"Você: {m}") for m in mensagens]
        self.assertEqual(posicoes, sorted(posicoes))

    def test_arquivo_de_saida_e_criado_com_tempo_medio(self):
        caminho, media = self.rodar("qwen3:1.7b", ["Oi.", "Calcule 2 + 2."])

        self.assertEqual(os.path.basename(caminho), "2026-10-05_qwen3-1.7b.txt")
        self.assertTrue(os.path.exists(caminho))
        with open(caminho, encoding="utf-8") as f:
            saida = f.read()
        self.assertIn("QUANTUM: 4", saida)
        self.assertIn("[tempo:", saida)
        self.assertIn("Tempo médio por resposta:", saida)
        self.assertGreaterEqual(media, 0)

    def test_modelo_local_e_escolhido_antes_das_mensagens(self):
        self.rodar("qwen3:4b", ["Oi."])

        self.assertEqual(self.local.modelo, "qwen3:4b")
        self.assertEqual(self.engine.provedor_atual, "local")
        self.nuvem.gerar_resposta.assert_not_called()

    def test_nuvem_e_escolhida_quando_pedido(self):
        self.rodar("nuvem", ["Oi."])

        self.nuvem.gerar_resposta.assert_called_once()
        self.local.cliente.chat.assert_not_called()

    def test_ollama_fechado_ou_modelo_nao_baixado_para_antes_de_rodar(self):
        for falha in (
            {"side_effect": ConnectionError("Ollama fechado")},
            {"return_value": SimpleNamespace(models=[])},
        ):
            with self.subTest(falha=falha):
                self.local.cliente_status.list.side_effect = None
                self.local.cliente_status.list.configure_mock(**falha)
                pasta = os.path.join(self.pasta.name, "avaliacoes")
                with self.assertRaisesRegex(
                    avaliar_roteiro.ErroAvaliacao, "ollama pull qwen3:1.7b"
                ):
                    avaliar_roteiro.executar_roteiro(
                        "qwen3:1.7b",
                        ["oi"],
                        pasta_saida=pasta,
                        criar_engine=lambda: self.engine,
                        eco=lambda *a, **k: None,
                    )
                self.assertFalse(os.path.exists(pasta))
                self.local.cliente.chat.assert_not_called()

    def test_nuvem_sem_chave_para_antes_de_rodar(self):
        self.nuvem.status.return_value = {
            "ativo": False,
            "provedor": "Ollama Cloud",
            "modelo": "nuvem",
            "motivo": "OLLAMA_API_KEY não encontrada.",
        }
        with self.assertRaisesRegex(
            avaliar_roteiro.ErroAvaliacao, "OLLAMA_API_KEY"
        ):
            avaliar_roteiro.executar_roteiro(
                "nuvem",
                ["oi"],
                pasta_saida=os.path.join(self.pasta.name, "avaliacoes"),
                criar_engine=lambda: self.engine,
                eco=lambda *a, **k: None,
            )
        self.nuvem.gerar_resposta.assert_not_called()

    def test_nome_de_modelo_invalido_e_recusado_sem_rodar(self):
        with self.assertRaises(avaliar_roteiro.ErroAvaliacao):
            self.rodar("Qwen3 4B", ["Oi."])
        self.local.cliente.chat.assert_not_called()

    def test_historico_real_nao_e_tocado(self):
        espiao = []
        original = main.Memory

        def memoria_espia(*args, **kwargs):
            espiao.append(args)
            return original(*args, **kwargs)

        arquivos_usados = []
        original_fatos = main.carregar_fatos

        def fatos_espia():
            arquivos_usados.append(main.FACTS_FILE)
            return original_fatos()

        with (
            patch.object(avaliar_roteiro, "Memory", memoria_espia),
            patch.object(main, "carregar_fatos", fatos_espia),
        ):
            self.rodar(
                "qwen3:1.7b",
                ["Olá, QUANTUM. Meu nome é Flavio.", "Qual é o meu nome?"],
            )

        arquivo_memoria = os.path.abspath(espiao[0][0])
        arquivo_fatos = os.path.abspath(arquivos_usados[0])
        real = os.path.abspath(".")
        for caminho in (arquivo_memoria, arquivo_fatos):
            self.assertNotIn(os.path.basename(caminho), (
                "quantum_memory.jsonl", "quantum_facts.json"))
            self.assertFalse(caminho.startswith(real + os.sep))
        # Nada foi criado na pasta de trabalho.
        self.assertEqual(os.listdir(self.cwd), [])

    def test_memoria_e_fatos_comecam_vazios_e_somem_no_fim(self):
        _, _ = self.rodar("qwen3:1.7b", ["Qual é o meu nome?"])
        with open(
            os.path.join(self.pasta.name, "avaliacoes",
                         "2026-10-05_qwen3-1.7b.txt"),
            encoding="utf-8",
        ) as f:
            saida = f.read()
        self.assertIn("Histórico JSONL carregado: 0 registros", saida)
        self.assertIn("Ainda não sei seu nome.", saida)

    def test_main_volta_ao_normal_depois(self):
        original_input = __builtins__["input"] if isinstance(
            __builtins__, dict) else __builtins__.input
        self.rodar("qwen3:1.7b", ["Oi."])

        self.assertFalse(hasattr(canal, "print"))
        import builtins
        self.assertIs(builtins.input, original_input)
        self.assertEqual(
            main.FACTS_FILE, os.path.join("dados", "quantum_facts.json"))
        self.assertEqual(
            main.ARQUIVO_AUDITORIA_DADOS,
            os.path.join("dados", "quantum_auditoria.jsonl"))
        self.assertIs(main.Memory, Memory)


    def ler_saida(self, caminho):
        with open(caminho, encoding="utf-8") as f:
            return f.read()

    def test_padrao_continua_ligado_e_o_nome_do_arquivo_nao_muda(self):
        caminho, _ = self.rodar("qwen3:1.7b", ["Oi."])

        self.assertTrue(self.local.pensar)
        self.assertEqual(os.path.basename(caminho), "2026-10-05_qwen3-1.7b.txt")
        self.assertIn("Pensamento: ligado", self.ler_saida(caminho))

    def test_desligado_manda_think_false_ao_ollama(self):
        caminho, _ = self.rodar("qwen3:1.7b", ["Oi."], pensamento="desligado")

        self.assertFalse(self.local.pensar)
        self.assertIs(self.local.cliente.chat.call_args.kwargs["think"], False)
        self.assertEqual(
            os.path.basename(caminho), "2026-10-05_qwen3-1.7b_desligado.txt"
        )
        saida = self.ler_saida(caminho)
        self.assertIn("Pensamento: desligado", saida)

    def test_ligado_manda_think_true_ao_ollama(self):
        self.rodar("qwen3:1.7b", ["Oi."], pensamento="ligado")

        self.assertIs(self.local.cliente.chat.call_args.kwargs["think"], True)

    def test_desligado_vale_so_para_a_rodada_e_nao_muda_o_padrao(self):
        from ai_engine import OllamaProvider

        self.rodar("qwen3:1.7b", ["Oi."], pensamento="desligado")

        # A escolha fica só na instância; a classe (próxima abertura) não muda.
        self.assertIsNone(OllamaProvider._pensar_sessao)

    def test_modelo_com_latest_no_nome_e_aceito(self):
        self.local.cliente_status.list.return_value = SimpleNamespace(
            models=[SimpleNamespace(model="phi4-mini:latest")]
        )

        self.rodar("phi4-mini:latest", ["Oi."], pensamento="desligado")

        self.assertEqual(self.local.modelo, "phi4-mini:latest")
        self.assertFalse(self.local.pensar)

    def test_valor_invalido_e_recusado_sem_rodar(self):
        with self.assertRaises(avaliar_roteiro.ErroAvaliacao):
            self.rodar("qwen3:1.7b", ["Oi."], pensamento="talvez")
        self.local.cliente.chat.assert_not_called()

    def test_desligado_na_nuvem_e_recusado_sem_enviar_nada(self):
        for nuvem in ("nuvem", "groq"):
            with self.assertRaises(avaliar_roteiro.ErroAvaliacao):
                self.rodar(nuvem, ["Oi."], pensamento="desligado")
        self.nuvem.gerar_resposta.assert_not_called()
        self.local.cliente.chat.assert_not_called()

    def test_saida_da_nuvem_nao_tem_linha_de_pensamento(self):
        caminho, _ = self.rodar("nuvem", ["Oi."])

        self.assertNotIn("Pensamento:", self.ler_saida(caminho))


class TestLimiteDaNuvem(unittest.TestCase):
    """Pausa entre mensagens, parada no HTTP 429 e rodada parcial salva."""

    setUp = TestExecutarRoteiro.setUp

    def executar(self, modelo, mensagens, **extras):
        extras.setdefault("autoriza_consultas", True)
        pasta = os.path.join(self.pasta.name, "avaliacoes")
        with patch.object(
            main, "pesquisar_web", Mock(return_value=PESQUISA_FALSA)
        ):
            caminho, _ = avaliar_roteiro.executar_roteiro(
                modelo,
                mensagens,
                pasta_saida=pasta,
                criar_engine=lambda: self.engine,
                data=datetime.date(2026, 10, 5),
                eco=lambda *a, **k: None,
                **extras,
            )
        with open(caminho, encoding="utf-8") as arquivo:
            return arquivo.read()

    def test_nuvem_com_pausa_faz_pausa_entre_mensagens(self):
        dormir = Mock()
        nuvens = {"nuvem": ("Ollama Cloud", 7, "OLLAMA_API_KEY")}
        with patch.dict(avaliar_roteiro.NUVENS, nuvens):
            self.executar("nuvem", ["um", "dois", "tres"], dormir=dormir)
        self.assertEqual(dormir.call_count, 2)
        dormir.assert_called_with(7)

    def test_gemini_e_mistral_nao_sao_mais_aceitos(self):
        self.assertNotIn("gemini", avaliar_roteiro.NUVENS)
        self.assertNotIn("mistral", avaliar_roteiro.NUVENS)

    def test_modelo_local_nao_faz_pausa(self):
        dormir = Mock()
        self.executar("qwen3:1.7b", ["um", "dois", "tres"], dormir=dormir)
        dormir.assert_not_called()

    def test_limite_da_nuvem_para_a_rodada_e_marca_incompleta(self):
        self.nuvem.gerar_resposta.side_effect = [
            "Primeira resposta.",
            ErroProvedor(
                "Limite de uso do Ollama Cloud atingido (HTTP 429). "
                "Aguarde um pouco e tente de novo."
            ),
            "Nunca deveria chegar aqui.",
        ]
        saida = self.executar(
            "nuvem", ["um", "dois", "tres", "quatro"], dormir=Mock()
        )
        self.assertEqual(self.nuvem.gerar_resposta.call_count, 2)
        self.assertIn("RODADA INCOMPLETA", saida)
        self.assertIn("HTTP 429", saida)
        self.assertIn("Foram 2 de 4 mensagens", saida)
        self.assertNotIn("Você: tres", saida)

    def test_rodada_nunca_usa_o_plano_b(self):
        # T11: com o Groq pronto e um 429 temporário do Ollama Cloud, a
        # rodada para; a nota do Ollama Cloud não pode vir do Groq.
        groq = self.engine.provedores["groq"]
        groq.status.return_value = {
            "ativo": True, "provedor": "Groq", "modelo": "g", "motivo": "Ok",
        }
        self.nuvem.gerar_resposta.side_effect = ErroProvedor(
            "Limite de uso do Ollama Cloud atingido (HTTP 429).",
            temporario=True,
        )
        saida = self.executar("nuvem", ["um", "dois"], dormir=Mock())
        groq.gerar_resposta.assert_not_called()
        self.assertNotIn("Plano B", saida)
        self.assertIn("RODADA INCOMPLETA", saida)
        self.assertTrue(caminho_modelo.PLANO_B_LIGADO)  # volta ao normal depois

    def test_429_da_pesquisa_nao_para_rodada_de_modelo_local(self):
        falha = dict(
            PESQUISA_FALSA,
            success=False,
            answer=None,
            error="Limite de uso do Ollama Cloud atingido (HTTP 429).",
        )
        pasta = os.path.join(self.pasta.name, "avaliacoes")
        with patch.object(main, "pesquisar_web", Mock(return_value=falha)):
            caminho, _ = avaliar_roteiro.executar_roteiro(
                "qwen3:1.7b",
                ["Calcule 1 + 1.", "Pesquise algo.", "Calcule 2 + 2."],
                pasta_saida=pasta,
                criar_engine=lambda: self.engine,
                data=datetime.date(2026, 10, 5),
                eco=lambda *a, **k: None,
                autoriza_consultas=True,
            )
        with open(caminho, encoding="utf-8") as arquivo:
            saida = arquivo.read()
        self.assertIn("HTTP 429", saida)
        self.assertIn("Você: Calcule 2 + 2.", saida)
        self.assertIn("QUANTUM: 4", saida)
        self.assertNotIn("RODADA INCOMPLETA", saida)

    def test_rodada_do_mesmo_dia_nao_apaga_a_anterior(self):
        primeira = self.executar("qwen3:1.7b", ["Calcule 1 + 1."])
        segunda = self.executar("qwen3:1.7b", ["Calcule 2 + 2."])
        pasta = os.path.join(self.pasta.name, "avaliacoes")
        self.assertEqual(
            sorted(os.listdir(pasta)),
            ["2026-10-05_qwen3-1.7b.txt", "2026-10-05_qwen3-1.7b_2.txt"],
        )
        self.assertIn("QUANTUM: 2", primeira)
        self.assertIn("QUANTUM: 4", segunda)

    def test_ctrl_c_salva_o_que_ja_foi_feito(self):
        self.local.cliente.chat.side_effect = [
            {"message": {"content": "Resposta local."}},
            KeyboardInterrupt(),
        ]
        saida = self.executar("qwen3:1.7b", ["um", "dois", "tres"])
        self.assertIn("Você: um", saida)
        self.assertIn("Resposta local.", saida)
        self.assertIn("RODADA INCOMPLETA", saida)
        self.assertIn("Ctrl+C", saida)

    def test_rodada_completa_nao_e_marcada_incompleta(self):
        saida = self.executar("qwen3:1.7b", ["um", "dois"])
        self.assertNotIn("RODADA INCOMPLETA", saida)


class TestPrincipalPensamento(unittest.TestCase):
    def chamar(self, argumentos):
        with patch.object(
            avaliar_roteiro, "executar_roteiro",
            Mock(return_value=("x.txt", 1.0)),
        ) as executar, patch.object(
            avaliar_roteiro, "ler_mensagens", Mock(return_value=["Oi."])
        ), contextlib.redirect_stdout(io.StringIO()):
            codigo = avaliar_roteiro.principal(
                argumentos, perguntar=lambda _: "sim"
            )
        return codigo, executar

    def test_um_argumento_usa_pensamento_ligado(self):
        codigo, executar = self.chamar(["qwen3:1.7b"])

        self.assertEqual(codigo, 0)
        executar.assert_called_once_with(
            "qwen3:1.7b", ["Oi."], pensamento="ligado", autoriza_consultas=True
        )

    def test_dois_argumentos_passam_o_pensamento(self):
        codigo, executar = self.chamar(["phi4-mini:latest", "desligado"])

        self.assertEqual(codigo, 0)
        executar.assert_called_once_with(
            "phi4-mini:latest", ["Oi."], pensamento="desligado",
            autoriza_consultas=True,
        )

    def test_tres_argumentos_mostram_o_uso(self):
        codigo, executar = self.chamar(["a", "desligado", "b"])

        self.assertEqual(codigo, 2)
        executar.assert_not_called()


class TestPrincipal(unittest.TestCase):
    def test_sem_argumento_mostra_uso(self):
        with contextlib.redirect_stdout(io.StringIO()) as saida:
            codigo = avaliar_roteiro.principal([])
        self.assertEqual(codigo, 2)
        self.assertIn("Uso:", saida.getvalue())


if __name__ == "__main__":
    unittest.main()
