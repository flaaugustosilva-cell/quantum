"""Testes do Item 4f — Registro de provedores.

Valida a centralização dos metadados de provedores em provedores.py
(REGISTRO_PROVEDORES, InfoProvedor), as derivações automáticas (PROVEDORES_NUVEM,
VERIFICADOR_DE, RESERVA_DE, NOMES_PROVEDORES), as regras e invariantes de
segurança/privacidade, e a paridade total com a reexportação em ai_engine.py.
"""

from dataclasses import FrozenInstanceError
import unittest

import ai_engine
import provedores
from provedores import (
    CODIGOS_HTTP_PLANO_B,
    InfoProvedor,
    NOMES_PROVEDORES,
    PROVEDOR_LOCAL,
    PROVEDORES_NUVEM,
    REGISTRO_PROVEDORES,
    RESERVA_DE,
    VERIFICADOR_DE,
    eh_provedor_nuvem,
    erro_http_aciona_plano_b,
    nome_do_provedor,
    obter_info_provedor,
    reserva_de,
    validar_registro_provedores,
    verificador_de,
)


class TestRegistroProvedoresEstrutura(unittest.TestCase):
    def test_provedores_esperados_no_registro(self):
        self.assertEqual(
            set(REGISTRO_PROVEDORES.keys()),
            {"local", "ollama_nuvem", "groq", "tavily"},
        )
        # Provedores descartados ou futuros não estão presentes
        self.assertNotIn("nvidia", REGISTRO_PROVEDORES)
        self.assertNotIn("gemini", REGISTRO_PROVEDORES)
        self.assertNotIn("mistral", REGISTRO_PROVEDORES)

    def test_imutabilidade_info_provedor(self):
        info = REGISTRO_PROVEDORES["local"]
        self.assertIsInstance(info, InfoProvedor)
        with self.assertRaises(FrozenInstanceError):
            info.nome_exibicao = "novo nome"

    def test_obter_info_provedor(self):
        info_local = obter_info_provedor("local")
        self.assertIsNotNone(info_local)
        self.assertEqual(info_local.identificador, "local")
        self.assertEqual(info_local.nome_exibicao, "modelo local")
        self.assertFalse(info_local.eh_nuvem)

        info_groq = obter_info_provedor("groq")
        self.assertIsNotNone(info_groq)
        self.assertEqual(info_groq.identificador, "groq")
        self.assertTrue(info_groq.eh_nuvem)

        for invalido in ("nvidia", "gemini", 123, None, "", []):
            with self.subTest(invalido=invalido):
                self.assertIsNone(obter_info_provedor(invalido))


class TestDerivacoesRegistro(unittest.TestCase):
    def test_provedores_nuvem_derivados(self):
        self.assertEqual(PROVEDORES_NUVEM, frozenset({"ollama_nuvem", "groq"}))
        self.assertNotIn(PROVEDOR_LOCAL, PROVEDORES_NUVEM)
        self.assertNotIn("tavily", PROVEDORES_NUVEM)

    def test_verificador_de_derivado(self):
        self.assertEqual(
            VERIFICADOR_DE,
            {"ollama_nuvem": "groq", "groq": "ollama_nuvem"},
        )
        self.assertNotIn(PROVEDOR_LOCAL, VERIFICADOR_DE)
        self.assertNotIn("tavily", VERIFICADOR_DE)

    def test_reserva_de_derivada(self):
        self.assertEqual(
            RESERVA_DE,
            {"ollama_nuvem": "groq", "groq": "ollama_nuvem"},
        )
        self.assertNotIn(PROVEDOR_LOCAL, RESERVA_DE)
        self.assertNotIn(PROVEDOR_LOCAL, RESERVA_DE.values())
        self.assertNotIn("tavily", RESERVA_DE)

    def test_nomes_provedores_derivados(self):
        self.assertEqual(
            NOMES_PROVEDORES,
            {
                "local": "modelo local",
                "ollama_nuvem": "Ollama Cloud",
                "groq": "Groq",
                "tavily": "Tavily",
            },
        )


class TestInvariantesSegurancaEValidacao(unittest.TestCase):
    def test_validacao_padrao_sucesso(self):
        # O registro oficial deve passar sem erros
        validar_registro_provedores(REGISTRO_PROVEDORES)

    def test_registro_vazio_ou_sem_local_falha(self):
        with self.assertRaisesRegex(ValueError, "não pode ser vazio"):
            validar_registro_provedores({})
        with self.assertRaisesRegex(ValueError, "provedor local"):
            validar_registro_provedores({"ollama_nuvem": REGISTRO_PROVEDORES["ollama_nuvem"]})

    def test_local_como_nuvem_falha(self):
        reg = dict(REGISTRO_PROVEDORES)
        reg["local"] = InfoProvedor("local", "modelo local", eh_nuvem=True)
        with self.assertRaisesRegex(ValueError, "não pode ser classificado como nuvem"):
            validar_registro_provedores(reg)

    def test_local_com_verificador_falha(self):
        reg = dict(REGISTRO_PROVEDORES)
        reg["local"] = InfoProvedor("local", "modelo local", verificador="groq")
        with self.assertRaisesRegex(ValueError, "não pode ter verificador"):
            validar_registro_provedores(reg)

    def test_local_com_reserva_falha(self):
        reg = dict(REGISTRO_PROVEDORES)
        reg["local"] = InfoProvedor("local", "modelo local", reserva="groq")
        with self.assertRaisesRegex(ValueError, "não pode ter reserva"):
            validar_registro_provedores(reg)

    def test_verificador_auto_referente_falha(self):
        reg = dict(REGISTRO_PROVEDORES)
        reg["groq"] = InfoProvedor("groq", "Groq", eh_nuvem=True, verificador="groq", reserva="ollama_nuvem")
        with self.assertRaisesRegex(ValueError, "aponta para si mesmo"):
            validar_registro_provedores(reg)

    def test_reserva_auto_referente_falha(self):
        reg = dict(REGISTRO_PROVEDORES)
        reg["groq"] = InfoProvedor("groq", "Groq", eh_nuvem=True, verificador="ollama_nuvem", reserva="groq")
        with self.assertRaisesRegex(ValueError, "aponta para si mesmo"):
            validar_registro_provedores(reg)

    def test_verificador_inexistente_falha(self):
        reg = dict(REGISTRO_PROVEDORES)
        reg["groq"] = InfoProvedor("groq", "Groq", eh_nuvem=True, verificador="inexistente")
        with self.assertRaisesRegex(ValueError, "não está no registro"):
            validar_registro_provedores(reg)

    def test_reserva_inexistente_falha(self):
        reg = dict(REGISTRO_PROVEDORES)
        reg["groq"] = InfoProvedor("groq", "Groq", eh_nuvem=True, reserva="inexistente")
        with self.assertRaisesRegex(ValueError, "não está no registro"):
            validar_registro_provedores(reg)

    def test_verificador_apontando_para_local_falha(self):
        reg = dict(REGISTRO_PROVEDORES)
        reg["groq"] = InfoProvedor("groq", "Groq", eh_nuvem=True, verificador="local")
        with self.assertRaisesRegex(ValueError, "deve ser um serviço de nuvem"):
            validar_registro_provedores(reg)

    def test_reserva_apontando_para_local_falha(self):
        reg = dict(REGISTRO_PROVEDORES)
        reg["groq"] = InfoProvedor("groq", "Groq", eh_nuvem=True, reserva="local")
        with self.assertRaisesRegex(ValueError, "deve ser um serviço de nuvem"):
            validar_registro_provedores(reg)

    def test_servico_nao_nuvem_com_verificador_ou_reserva_falha(self):
        reg = dict(REGISTRO_PROVEDORES)
        reg["tavily"] = InfoProvedor("tavily", "Tavily", eh_nuvem=False, verificador="groq")
        with self.assertRaisesRegex(ValueError, "Apenas serviços de nuvem podem ter verificador"):
            validar_registro_provedores(reg)

        reg2 = dict(REGISTRO_PROVEDORES)
        reg2["tavily"] = InfoProvedor("tavily", "Tavily", eh_nuvem=False, reserva="groq")
        with self.assertRaisesRegex(ValueError, "Apenas serviços de nuvem podem ter reserva"):
            validar_registro_provedores(reg2)


class TestFuncoesConsulta(unittest.TestCase):
    def test_eh_provedor_nuvem(self):
        self.assertTrue(eh_provedor_nuvem("ollama_nuvem"))
        self.assertTrue(eh_provedor_nuvem("groq"))
        self.assertFalse(eh_provedor_nuvem("local"))
        self.assertFalse(eh_provedor_nuvem("tavily"))
        self.assertFalse(eh_provedor_nuvem("gemini"))
        self.assertFalse(eh_provedor_nuvem("mistral"))
        self.assertFalse(eh_provedor_nuvem(None))
        self.assertFalse(eh_provedor_nuvem(123))

    def test_verificador_de_funcao(self):
        self.assertEqual(verificador_de("ollama_nuvem"), "groq")
        self.assertEqual(verificador_de("groq"), "ollama_nuvem")
        self.assertIsNone(verificador_de("local"))
        self.assertIsNone(verificador_de("tavily"))
        self.assertIsNone(verificador_de("desconhecido"))
        self.assertIsNone(verificador_de(None))

    def test_reserva_de_funcao(self):
        self.assertEqual(reserva_de("ollama_nuvem"), "groq")
        self.assertEqual(reserva_de("groq"), "ollama_nuvem")
        self.assertIsNone(reserva_de("local"))
        self.assertIsNone(reserva_de("tavily"))
        self.assertIsNone(reserva_de("desconhecido"))
        self.assertIsNone(reserva_de(None))

    def test_nome_do_provedor_funcao(self):
        self.assertEqual(nome_do_provedor("local"), "modelo local")
        self.assertEqual(nome_do_provedor("ollama_nuvem"), "Ollama Cloud")
        self.assertEqual(nome_do_provedor("groq"), "Groq")
        self.assertEqual(nome_do_provedor("tavily"), "Tavily")
        self.assertEqual(nome_do_provedor("outro"), "outro")
        self.assertEqual(nome_do_provedor(None), "")

    def test_erro_http_aciona_plano_b(self):
        self.assertTrue(erro_http_aciona_plano_b(402))
        self.assertTrue(erro_http_aciona_plano_b(429))
        self.assertTrue(erro_http_aciona_plano_b(500))
        self.assertTrue(erro_http_aciona_plano_b(503))
        self.assertFalse(erro_http_aciona_plano_b(200))
        self.assertFalse(erro_http_aciona_plano_b(400))
        self.assertFalse(erro_http_aciona_plano_b(401))
        self.assertFalse(erro_http_aciona_plano_b(403))
        self.assertFalse(erro_http_aciona_plano_b(404))
        self.assertFalse(erro_http_aciona_plano_b(413))
        self.assertFalse(erro_http_aciona_plano_b("500"))
        self.assertFalse(erro_http_aciona_plano_b(None))


class TestParidadeComAIEngine(unittest.TestCase):
    def test_reexportacoes_em_ai_engine(self):
        self.assertIs(ai_engine.REGISTRO_PROVEDORES, REGISTRO_PROVEDORES)
        self.assertEqual(ai_engine.PROVEDOR_LOCAL, PROVEDOR_LOCAL)
        self.assertEqual(ai_engine.PROVEDORES_NUVEM, PROVEDORES_NUVEM)
        self.assertEqual(ai_engine.VERIFICADOR_DE, VERIFICADOR_DE)
        self.assertEqual(ai_engine.RESERVA_DE, RESERVA_DE)
        self.assertEqual(ai_engine.NOMES_PROVEDORES, NOMES_PROVEDORES)
        self.assertEqual(ai_engine.CODIGOS_HTTP_PLANO_B, CODIGOS_HTTP_PLANO_B)
        self.assertIs(ai_engine.verificador_de, verificador_de)
        self.assertIs(ai_engine.reserva_de, reserva_de)
        self.assertIs(ai_engine.obter_info_provedor, obter_info_provedor)
        self.assertIs(ai_engine.erro_http_aciona_plano_b, erro_http_aciona_plano_b)


if __name__ == "__main__":
    unittest.main()
