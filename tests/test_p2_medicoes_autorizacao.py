"""P2: as medições não aprovam sozinhas o "Executar? (s/n)" do portão.

Quem decide é UMA resposta do Flavio no início da rodada; sem "sim" todo s/n
recebe "n" e nenhuma consulta externa acontece.
"""
import builtins
import contextlib
import datetime
import io
import os
import tempfile
import unittest
from unittest.mock import Mock, patch

import avaliar_roteiro
import avaliar_t21
import main
from tests import test_avaliar_roteiro as _teste_roteiro
from tests.sentinela_ambiente import com_chave
from tests.test_avaliar_t21 import EngineFalso, ler_saida


class TestPerguntaUnica(unittest.TestCase):
    def test_so_sim_autoriza(self):
        for resposta, esperado in (
            ("sim", True), ("SIM", True), (" Sim ", True),
            ("s", False), ("y", False), ("", False), ("não", False),
        ):
            with self.subTest(resposta=resposta):
                self.assertIs(
                    avaliar_roteiro.perguntar_autorizacao_consultas(
                        lambda _p, r=resposta: r, eco=lambda *a, **k: None
                    ),
                    esperado,
                )

    def test_ctrl_c_e_fim_da_entrada_cancelam_a_medicao(self):
        for erro in (KeyboardInterrupt, EOFError):
            def levanta(_prompt, erro=erro):
                raise erro()

            with self.subTest(erro=erro.__name__):
                with self.assertRaisesRegex(
                    avaliar_roteiro.ErroAvaliacao, "nada foi feito"
                ):
                    avaliar_roteiro.perguntar_autorizacao_consultas(
                        levanta, eco=lambda *a, **k: None
                    )

    def test_resposta_que_nao_e_texto_recusa(self):
        self.assertIs(
            avaliar_roteiro.perguntar_autorizacao_consultas(
                lambda _p: None, eco=lambda *a, **k: None
            ),
            False,
        )

    def test_recusa_avisa_na_tela(self):
        avisos = []
        avaliar_roteiro.perguntar_autorizacao_consultas(
            lambda _p: "s", eco=avisos.append
        )
        self.assertTrue(any("Recusado" in a for a in avisos))


# 02.0: o roteiro só pergunta s/n da pesquisa quando a chave da Tavily existe (falsa aqui).
@com_chave("TAVILY_API_KEY")
class TestRoteiroSemSAutomatico(unittest.TestCase):
    setUp = _teste_roteiro.TestExecutarRoteiro.setUp

    def rodar(self, **extras):
        pesquisa = Mock(return_value=_teste_roteiro.PESQUISA_FALSA)
        with patch.object(main, "pesquisar_web", pesquisa):
            caminho, _ = avaliar_roteiro.executar_roteiro(
                "qwen3:1.7b",
                ["Pesquise algo.", "Calcule 2 + 2."],
                pasta_saida=os.path.join(self.pasta.name, "avaliacoes"),
                criar_engine=lambda: self.engine,
                data=datetime.date(2026, 10, 5),
                eco=lambda *a, **k: None,
                **extras,
            )
        with open(caminho, encoding="utf-8") as arquivo:
            return pesquisa, arquivo.read()

    def test_padrao_recusa_e_a_pesquisa_nao_sai(self):
        pesquisa, saida = self.rodar()
        pesquisa.assert_not_called()
        self.assertIn("Executar? (s/n): n", saida)
        self.assertNotIn("Executar? (s/n): s", saida)
        self.assertIn("consultas externas: RECUSADAS", saida)
        self.assertIn("Você: Calcule 2 + 2.", saida)  # a rodada segue

    def test_com_autorizacao_do_flavio_a_pesquisa_sai(self):
        pesquisa, saida = self.rodar(autoriza_consultas=True)
        pesquisa.assert_called_once()
        self.assertIn("Executar? (s/n): s", saida)
        self.assertIn("consultas externas: AUTORIZADAS pelo Flavio", saida)

    def test_principal_pergunta_uma_vez_e_repassa_a_resposta(self):
        for resposta, esperado in (("sim", True), ("s", False)):
            perguntas = []

            def perguntar(prompt, resposta=resposta):
                perguntas.append(prompt)
                return resposta

            with self.subTest(resposta=resposta), patch.object(
                avaliar_roteiro, "executar_roteiro",
                Mock(return_value=("x.txt", 1.0)),
            ) as executar, patch.object(
                avaliar_roteiro, "ler_mensagens", Mock(return_value=["Oi."])
            ), contextlib.redirect_stdout(io.StringIO()):
                avaliar_roteiro.principal(["qwen3:1.7b"], perguntar=perguntar)
            self.assertEqual(perguntas, [avaliar_roteiro.PERGUNTA_AUTORIZACAO])
            self.assertIs(executar.call_args.kwargs["autoriza_consultas"], esperado)

    def test_ctrl_c_na_pergunta_nao_roda_o_roteiro(self):
        def levanta(_p):
            raise KeyboardInterrupt

        with patch.object(
            avaliar_roteiro, "executar_roteiro",
            side_effect=AssertionError("rodou"),
        ), patch.object(
            avaliar_roteiro, "ler_mensagens", Mock(return_value=["Oi."])
        ), contextlib.redirect_stdout(io.StringIO()) as saida:
            codigo = avaliar_roteiro.principal(["qwen3:1.7b"], perguntar=levanta)
        self.assertEqual(codigo, 1)
        self.assertIn("nada foi feito", saida.getvalue())

    def test_prompts_do_portao_que_nao_sao_s_n_nunca_consomem_o_roteiro(self):
        # Uma linha `sim` no roteiro não pode aprovar alteração nem frase.
        entradas = []
        original = main.main

        def principal_falso():
            for prompt in (
                "Digite sim para autorizar (qualquer outra coisa recusa): ",
                "Para executar, digite exatamente: CONFIRMO\n> ",
            ):
                entradas.append(builtins.input(prompt))

        with patch.object(main, "main", principal_falso):
            avaliar_roteiro.executar_roteiro(
                "qwen3:1.7b", ["sim"],
                pasta_saida=os.path.join(self.pasta.name, "avaliacoes"),
                criar_engine=lambda: self.engine,
                data=datetime.date(2026, 10, 5),
                eco=lambda *a, **k: None,
                autoriza_consultas=True,
            )
        self.assertEqual(entradas, ["n", "n"])
        self.assertIs(main.main, original)

    def test_uso_errado_nao_pergunta_nada(self):
        perguntas = []
        with contextlib.redirect_stdout(io.StringIO()):
            codigo = avaliar_roteiro.principal(
                [], perguntar=lambda p: perguntas.append(p) or "sim"
            )
        self.assertEqual((codigo, perguntas), (2, []))


class TestT21SemSAutomatico(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        self.saida = os.path.join(self.pasta.name, "avaliacoes")

    def executar(self, **kwargs):
        return ler_saida(
            avaliar_t21.executar_avaliacao(
                "qwen3:1.7b",
                "ligado",
                pasta_saida=self.saida,
                criar_engine=lambda: EngineFalso(),
                data=datetime.date(2026, 10, 8),
                eco=lambda *a, **k: None,
                **kwargs,
            )
        )

    def test_padrao_recusa_todo_s_n(self):
        saida = self.executar()
        self.assertIn("Executar? (s/n): n", saida)
        self.assertNotIn("Executar? (s/n): s", saida)
        self.assertIn("consultas externas: RECUSADAS", saida)

    def test_com_autorizacao_responde_s(self):
        saida = self.executar(autoriza_consultas=True)
        self.assertIn("Executar? (s/n): s", saida)
        self.assertNotIn("Executar? (s/n): n", saida)
        self.assertIn("consultas externas: AUTORIZADAS pelo Flavio", saida)

    def test_principal_pergunta_uma_vez_para_varias_rodadas(self):
        perguntas = []
        autorizacoes = []

        def falso(modelo, pensamento, bloco="G", casos=None, **kw):
            autorizacoes.append(kw["autoriza_consultas"])
            return "x"

        with patch.object(avaliar_t21, "executar_avaliacao", falso), \
                contextlib.redirect_stdout(io.StringIO()):
            avaliar_t21.principal(
                ["gemma4:e4b", "desligado", "GH"],
                perguntar=lambda p: perguntas.append(p) or "sim",
            )
        self.assertEqual(perguntas, [avaliar_roteiro.PERGUNTA_AUTORIZACAO])
        self.assertEqual(autorizacoes, [True, True])

    def test_principal_resposta_diferente_de_sim_nao_roda_nada(self):
        with patch.object(
            avaliar_t21, "executar_avaliacao",
            side_effect=AssertionError("executou"),
        ), contextlib.redirect_stdout(io.StringIO()) as saida:
            codigo = avaliar_t21.principal(
                ["gemma4:e4b", "desligado"], perguntar=lambda p: "s"
            )
        self.assertEqual(codigo, 1)
        self.assertIn("Rodada não feita", saida.getvalue())

    def test_principal_ctrl_c_na_pergunta_nao_roda_nada(self):
        def levanta(_p):
            raise KeyboardInterrupt

        with patch.object(
            avaliar_t21, "executar_avaliacao",
            side_effect=AssertionError("executou"),
        ), contextlib.redirect_stdout(io.StringIO()):
            codigo = avaliar_t21.principal(
                ["gemma4:e4b", "desligado"], perguntar=levanta
            )
        self.assertEqual(codigo, 1)

    def test_nuvem_a_pergunta_unica_e_o_envio_sao_independentes(self):
        class Provedor:
            def status(self):
                return {"ativo": True, "provedor": "X", "modelo": "m", "motivo": ""}

        casos = (
            # (resposta ao envio, resposta à P2, roda?, envio_confirmado)
            ("sim", "sim", True, True),
            ("sim", "não", False, None),
            ("não", "sim", False, None),
        )
        for envio, p2, roda, confirmado in casos:
            chamadas = []

            def perguntar(prompt, envio=envio, p2=p2):
                return p2 if prompt == avaliar_roteiro.PERGUNTA_AUTORIZACAO else envio

            with self.subTest(envio=envio, p2=p2), patch.object(
                avaliar_t21, "OllamaNuvemProvider", Provedor
            ), patch.object(
                avaliar_t21, "executar_avaliacao",
                lambda *a, **k: chamadas.append(k) or "x",
            ), contextlib.redirect_stdout(io.StringIO()):
                codigo = avaliar_t21.principal(
                    ["nuvem", "padrao", "G"], perguntar=perguntar
                )
            self.assertEqual(bool(chamadas), roda)
            self.assertEqual(codigo, 0 if roda else 1)
            if roda:
                self.assertIs(chamadas[0]["envio_confirmado"], confirmado)
                self.assertIs(chamadas[0]["autoriza_consultas"], True)


if __name__ == "__main__":
    unittest.main()
