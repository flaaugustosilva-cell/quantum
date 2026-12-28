"""Lentidão do modo local, ajuste (a2): a linha '⏱ Respondido em X s' ganha o
detalhe que o Ollama informa (carregar o modelo, ler o contexto, gerar tokens).

Só medição e tela: nada vai à memória, a modelo ou à nuvem.
"""

import os
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import main
from tests import entradas_aprovando_envios
from ai_engine import AIEngine, ErroProvedor, OllamaProvider, medicao_da_resposta
from memory import Memory
from tests.test_lentidao_tempo import provedor_falso

# Resposta de exemplo do Ollama (tempos em nanossegundos).
RESPOSTA_COM_MEDICAO = {
    "message": {"content": "ok"},
    "load_duration": 21_300_000_000,
    "prompt_eval_duration": 3_200_000_000,
    "prompt_eval_count": 680,
    "eval_duration": 36_000_000_000,
    "eval_count": 410,
}

MEDICAO_PRONTA = {
    "carregar_s": 21.3,
    "contexto_s": 3.2,
    "contexto_tokens": 680,
    "gerar_s": 36.0,
    "tokens": 410,
}


class TestLeitorDaMedicao(unittest.TestCase):
    def test_converte_nanossegundos_em_segundos_e_conta_tokens(self):
        medicao = medicao_da_resposta(RESPOSTA_COM_MEDICAO)
        self.assertAlmostEqual(medicao["carregar_s"], 21.3)
        self.assertAlmostEqual(medicao["contexto_s"], 3.2)
        self.assertAlmostEqual(medicao["gerar_s"], 36.0)
        self.assertEqual(medicao["contexto_tokens"], 680)
        self.assertEqual(medicao["tokens"], 410)

    def test_sem_nenhum_campo_devolve_none(self):
        self.assertIsNone(medicao_da_resposta({"message": {"content": "ok"}}))
        self.assertIsNone(medicao_da_resposta(None))
        self.assertIsNone(medicao_da_resposta("texto"))

    def test_valores_invalidos_sao_ignorados_e_os_validos_ficam(self):
        medicao = medicao_da_resposta({
            "load_duration": "muito",       # texto
            "prompt_eval_duration": -5,     # negativo
            "prompt_eval_count": True,      # bool não é número aqui
            "eval_duration": 2_000_000_000,
            "eval_count": 20,
        })
        self.assertIsNone(medicao["carregar_s"])
        self.assertIsNone(medicao["contexto_s"])
        self.assertIsNone(medicao["contexto_tokens"])
        self.assertAlmostEqual(medicao["gerar_s"], 2.0)
        self.assertEqual(medicao["tokens"], 20)

    def test_objeto_com_atributos_tambem_funciona(self):
        resposta = SimpleNamespace(eval_count=7, eval_duration=1_000_000_000)
        medicao = medicao_da_resposta(resposta)
        self.assertEqual(medicao["tokens"], 7)
        self.assertAlmostEqual(medicao["gerar_s"], 1.0)

    def test_funciona_com_o_objeto_real_da_biblioteca_ollama(self):
        import ollama

        resposta = ollama.ChatResponse(
            model="qwen3:1.7b",
            message=ollama.Message(role="assistant", content="ok"),
            load_duration=21_300_000_000,
            prompt_eval_count=680,
            prompt_eval_duration=3_200_000_000,
            eval_count=410,
            eval_duration=36_000_000_000,
        )
        self.assertEqual(medicao_da_resposta(resposta), MEDICAO_PRONTA)
        vazia = ollama.ChatResponse(
            model="qwen3:1.7b",
            message=ollama.Message(role="assistant", content="ok"),
        )
        self.assertIsNone(medicao_da_resposta(vazia))

    def test_objeto_que_recusa_indice_usa_atributos(self):
        class SoComAtributos:
            eval_count = 3

            def __getitem__(self, nome):
                raise KeyError(nome)

        self.assertEqual(medicao_da_resposta(SoComAtributos())["tokens"], 3)


def provedor_simulado(resposta=None):
    prov = OllamaProvider.__new__(OllamaProvider)
    prov.cliente = Mock()
    prov.cliente.chat.return_value = (
        RESPOSTA_COM_MEDICAO if resposta is None else resposta
    )
    prov.cliente_status = Mock()
    return prov


class TestProvedorLocalGuardaAMedicao(unittest.TestCase):
    def test_guarda_a_medicao_da_resposta(self):
        prov = provedor_simulado()
        prov.gerar_resposta("oi")
        self.assertEqual(prov.ultima_medicao["tokens"], 410)

    def test_resposta_sem_medicao_deixa_none(self):
        prov = provedor_simulado({"message": {"content": "ok"}})
        prov.gerar_resposta("oi")
        self.assertIsNone(prov.ultima_medicao)

    def test_falha_limpa_a_medicao_anterior(self):
        prov = provedor_simulado()
        prov.gerar_resposta("oi")
        self.assertIsNotNone(prov.ultima_medicao)
        prov.cliente.chat.side_effect = ConnectionError("fora")
        with self.assertRaises(ErroProvedor):
            prov.gerar_resposta("oi de novo")
        self.assertIsNone(prov.ultima_medicao)

    def test_texto_vazio_nao_deixa_medicao(self):
        prov = provedor_simulado({
            "message": {"content": "   "},
            "eval_count": 5,
            "eval_duration": 1_000_000_000,
        })
        with self.assertRaises(ErroProvedor):
            prov.gerar_resposta("oi")
        self.assertIsNone(prov.ultima_medicao)

    def test_a_medicao_nao_muda_o_texto_devolvido(self):
        prov = provedor_simulado({
            "message": {"content": " Resposta. "},
            "eval_count": 5,
        })
        self.assertEqual(prov.gerar_resposta("oi"), "Resposta.")


class TestEngineMedicao(unittest.TestCase):
    def engine(self, medicao):
        engine = AIEngine.__new__(AIEngine)
        local = Mock()
        local.ultima_medicao = medicao
        engine.provedores = {"local": local, "groq": Mock()}
        engine.provedor_atual = "local"
        return engine

    def test_devolve_a_medicao_do_provedor(self):
        engine = self.engine(dict(MEDICAO_PRONTA))
        self.assertEqual(
            engine.medicao_da_ultima_resposta("local"), MEDICAO_PRONTA
        )

    def test_provedor_sem_medicao_ou_desconhecido_devolve_none(self):
        engine = self.engine(dict(MEDICAO_PRONTA))
        self.assertIsNone(engine.medicao_da_ultima_resposta("groq"))
        self.assertIsNone(engine.medicao_da_ultima_resposta("nao_existe"))

    def test_so_aceita_dicionario(self):
        self.assertIsNone(self.engine("texto").medicao_da_ultima_resposta("local"))
        self.assertIsNone(self.engine(None).medicao_da_ultima_resposta("local"))


class TestFormatarComMedicao(unittest.TestCase):
    def test_linha_completa(self):
        self.assertEqual(
            main.formatar_tempo_resposta(58.0, MEDICAO_PRONTA),
            "⏱ Respondido em 58,0 s (carregar o modelo: 21,3 s; "
            "ler o contexto: 3,2 s, 680 tokens; gerar: 410 tokens a 11,4 tokens/s).",
        )

    def test_modelo_ja_carregado_nao_mostra_carregamento(self):
        medicao = {**MEDICAO_PRONTA, "carregar_s": 0.05}
        linha = main.formatar_tempo_resposta(40.0, medicao)
        self.assertNotIn("carregar", linha)
        self.assertIn("gerar: 410 tokens", linha)

    def test_so_tokens_sem_tempo_nao_inventa_taxa(self):
        linha = main.formatar_tempo_resposta(10.0, {"tokens": 410})
        self.assertEqual(linha, "⏱ Respondido em 10,0 s (gerar: 410 tokens).")

    def test_tempo_de_gerar_zero_nao_divide(self):
        linha = main.formatar_tempo_resposta(
            10.0, {"tokens": 410, "gerar_s": 0}
        )
        self.assertNotIn("tokens/s", linha)

    def test_um_token_fica_no_singular(self):
        linha = main.formatar_tempo_resposta(1.0, {"tokens": 1, "gerar_s": 0.5})
        self.assertIn("gerar: 1 token a 2,0 tokens/s", linha)

    def test_contexto_precisa_de_tempo_e_tokens(self):
        linha = main.formatar_tempo_resposta(5.0, {"contexto_s": 3.2})
        self.assertNotIn("contexto", linha)

    def test_sem_medicao_ou_medicao_estranha_fica_como_antes(self):
        esperado = "⏱ Respondido em 47,3 s."
        for medicao in (None, {}, "texto", 12, [1, 2], Mock()):
            with self.subTest(medicao=medicao):
                self.assertEqual(
                    main.formatar_tempo_resposta(47.3, medicao), esperado
                )

    def test_valores_negativos_ou_texto_sao_ignorados(self):
        medicao = {"carregar_s": -3, "tokens": "muitos", "gerar_s": "x"}
        self.assertEqual(
            main.formatar_tempo_resposta(5.0, medicao), "⏱ Respondido em 5,0 s."
        )


class TestMedicaoTolerante(unittest.TestCase):
    def test_engine_sem_o_metodo_vira_none(self):
        self.assertIsNone(main._medicao_da_resposta(object(), "local"))

    def test_erro_inesperado_vira_none(self):
        engine = Mock()
        engine.medicao_da_ultima_resposta.side_effect = RuntimeError("falhou")
        self.assertIsNone(main._medicao_da_resposta(engine, "local"))

    def test_resposta_que_nao_e_dicionario_vira_none(self):
        engine = Mock()
        engine.medicao_da_ultima_resposta.return_value = "texto"
        self.assertIsNone(main._medicao_da_resposta(engine, "local"))

    def test_dicionario_passa(self):
        engine = Mock()
        engine.medicao_da_ultima_resposta.return_value = {"tokens": 1}
        self.assertEqual(
            main._medicao_da_resposta(engine, "local"), {"tokens": 1}
        )


class TestMedicaoNoMain(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.caminho = os.path.join(pasta.name, "memoria.jsonl")
        self.fatos = {"usuario": {}, "quantum": {"nome": "QUANTUM"}}
        self.local = provedor_falso("Ollama", "Resposta local.")
        self.local.ultima_medicao = dict(MEDICAO_PRONTA)
        self.nuvem = provedor_falso("Ollama Cloud", "Resposta da nuvem.")
        self.groq = provedor_falso("Groq", "Resposta do Groq.")
        self.engine = AIEngine.__new__(AIEngine)
        self.engine.provedores = {
            "local": self.local,
            "ollama_nuvem": self.nuvem,
            "groq": self.groq,
        }
        self.engine.provedor_atual = "local"
        self.saidas = []

    def rodar(self, entradas, relogio):
        with (
            patch.object(main, "Memory", side_effect=lambda: Memory(self.caminho)),
            patch.object(main, "AIEngine", return_value=self.engine),
            patch.object(main, "carregar_fatos", return_value=self.fatos),
            patch.object(main, "salvar_fatos"),
            patch.object(main.caminho_modelo, "_agora", side_effect=list(relogio)),
            patch("builtins.input", side_effect=entradas_aprovando_envios([*entradas, "sair"])),
            patch(
                "builtins.print",
                side_effect=lambda *a, **k: self.saidas.append(" ".join(map(str, a))),
            ),
        ):
            main.main()
        return "\n".join(self.saidas)

    def gravado(self):
        memoria = Memory(self.caminho)
        memoria.carregar()
        return memoria.mensagens

    def test_modo_local_mostra_o_detalhe_depois_da_resposta(self):
        saida = self.rodar(["O que é um próton?"], [0.0, 58.0])
        esperado = (
            "⏱ Respondido em 58,0 s (carregar o modelo: 21,3 s; "
            "ler o contexto: 3,2 s, 680 tokens; gerar: 410 tokens a 11,4 tokens/s)."
        )
        self.assertIn(esperado, saida)
        self.assertLess(
            saida.index("QUANTUM: Resposta local."), saida.index(esperado)
        )

    def test_sem_medicao_do_ollama_mostra_so_o_tempo(self):
        self.local.ultima_medicao = None
        saida = self.rodar(["O que é um próton?"], [0.0, 12.0])
        self.assertIn("⏱ Respondido em 12,0 s.", saida)
        self.assertNotIn("gerar:", saida)

    def test_nuvem_mostra_so_o_tempo(self):
        self.engine.provedor_atual = "ollama_nuvem"
        saida = self.rodar(["O que é um próton?"], [0.0, 3.0])
        self.assertIn("⏱ Respondido em 3,0 s.", saida)
        self.assertNotIn("gerar:", saida)

    def test_plano_b_nao_usa_a_medicao_do_modo_local(self):
        # O modo era a nuvem; quem respondeu foi o Groq. A medição velha do
        # provedor local (que ficou na memória do programa) não pode aparecer.
        self.engine.provedor_atual = "ollama_nuvem"
        self.nuvem.gerar_resposta.side_effect = ErroProvedor(
            "Limite (HTTP 429).", temporario=True
        )
        saida = self.rodar(["O que é um próton?"], [0.0, 30.0, 40.0, 44.2])
        self.assertIn("Respondida pelo Groq (plano B)", saida)
        self.assertIn("⏱ Respondido em 4,2 s.", saida)
        self.assertNotIn("gerar:", saida)

    def test_calculadora_nao_mostra_detalhe(self):
        saida = self.rodar(["Calcule 2 + 2."], [0.0, 0.1])
        self.assertNotIn("Respondido em", saida)
        self.assertNotIn("gerar:", saida)

    def test_medicao_nao_vai_a_memoria_nem_ao_modelo(self):
        self.rodar(["Pergunta um?", "Pergunta dois?"], [0.0, 12.0, 20.0, 31.5])
        for registro in self.gravado():
            conteudo = registro.get("content", "")
            self.assertNotIn("Respondido em", conteudo)
            self.assertNotIn("tokens/s", conteudo)
        segunda = str(self.local.gerar_resposta.call_args_list[1])
        self.assertNotIn("tokens/s", segunda)
        self.assertNotIn("carregar o modelo", segunda)

    def test_engine_que_falha_ao_medir_nao_derruba_a_resposta(self):
        with patch.object(
            AIEngine, "medicao_da_ultima_resposta", side_effect=RuntimeError("x")
        ):
            saida = self.rodar(["O que é um próton?"], [0.0, 5.0])
        self.assertIn("QUANTUM: Resposta local.", saida)
        self.assertIn("⏱ Respondido em 5,0 s.", saida)


if __name__ == "__main__":
    unittest.main()
