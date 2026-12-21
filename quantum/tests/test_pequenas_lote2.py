"""Pequenas correções do lote 2 (07/11/2026): avisos sem repetição, freio sem aviso da Jina, nome com :latest."""
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import ai_engine
import main
import proposta_comando as pc
from tests.test_i2c_fontes_sn import BaseFontes


class TestAvisoNaoSeRepete(BaseFontes):
    def test_wikipedia_com_a2_mostra_o_destino_uma_vez(self):
        nucleo, canal, wiki, _ = self.abrir(["s"])
        nucleo.processar("pesquise na wikipédia sobre átomo")
        self.assertEqual(canal.texto().count("A consulta será enviada"), 1)
        wiki.assert_called_once_with("átomo")

    def test_artigos_digitado_nao_repete_o_aviso_depois_do_s(self):
        nucleo, canal, _, artigos = self.abrir(["s"])
        nucleo.processar("artigos fotossíntese")
        self.assertEqual(canal.texto().count("A consulta será enviada"), 1)
        artigos.assert_called_once_with("fotossíntese")


class TestFreioSemAvisoDaJina(unittest.TestCase):
    def consultar(self, freio):
        saida = []
        portao = SimpleNamespace(
            freio_acionado=freio,
            propor=MagicMock(return_value={"executada": False, "erro": "Freio acionado.", "resultado": None}),
        )
        with patch.object(main, "escrever", lambda *a, **k: saida.append(" ".join(map(str, a)))):
            resultado = main.consultar_pagina("https://exemplo.org/pagina", portao)
        return resultado, "\n".join(saida)

    def test_com_freio_nao_mostra_o_aviso_de_envio(self):
        resultado, texto = self.consultar(True)
        self.assertIsNone(resultado)
        self.assertNotIn(main.AVISO_LEITURA_PAGINA, texto)
        self.assertIn("Freio acionado.", texto)

    def test_sem_freio_o_aviso_continua(self):
        _, texto = self.consultar(False)
        self.assertIn(main.AVISO_LEITURA_PAGINA, texto)


class TestBordasDoTermo(unittest.TestCase):
    def test_quebra_de_linha_no_meio_do_termo_nao_vira_proposta(self):
        self.assertIsNone(pc.identificar_proposta("pesquise na wikipédia sobre a\nb"))

    def test_quebra_de_linha_no_fim_e_ignorada(self):
        self.assertEqual(pc.identificar_proposta("pesquise na wikipédia sobre átomo\n").argumento, "átomo")


class TestNomeComLatest(unittest.TestCase):
    def provedor(self, modelo, nomes):
        p = ai_engine.OllamaProvider.__new__(ai_engine.OllamaProvider)
        p.modelo = modelo
        modelos = SimpleNamespace(models=[SimpleNamespace(model=n) for n in nomes])
        p.cliente_status = SimpleNamespace(list=lambda: modelos)
        return p.status()

    def test_nome_sem_versao_acha_o_latest(self):
        self.assertTrue(self.provedor("phi4-mini", ["phi4-mini:latest"])["ativo"])

    def test_nome_com_versao_continua_exato(self):
        self.assertFalse(self.provedor("phi4-mini:q4", ["phi4-mini:latest"])["ativo"])

    def test_nome_de_nuvem_com_latest_continua_recusado(self):
        self.assertFalse(self.provedor("gpt-oss-cloud", ["gpt-oss-cloud:latest"])["ativo"])

    def test_modelo_ausente_continua_ausente(self):
        self.assertFalse(self.provedor("outro", ["phi4-mini:latest"])["ativo"])


if __name__ == "__main__":
    unittest.main()
