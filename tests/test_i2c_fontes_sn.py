"""`wikipedia X` e `artigos X` digitados pedem s/n e respeitam o freio (v1.20.2, I2c).

Regra D9-b: o termo EXATO e o destino aparecem na tela; sem "s" nada é enviado.
O freio `parar` recusa antes de perguntar. Antes, os comandos exatos enviavam o
termo à Wikipédia/OpenAlex sem perguntar e sem conferir o freio.
"""

import json
import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch

import fontes_cientificas
import main
from tests import abrir_nucleo


def resultado_fonte(termo="x"):
    return {
        "success": True, "answer": "Resumo da fonte.", "sources": [], "trechos": [],
        "links_abertos": [], "error": None, "query": termo,
    }


class BaseFontes(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        antes = os.getcwd()
        self.addCleanup(os.chdir, antes)
        os.chdir(self.pasta.name)
        os.makedirs(os.path.dirname(main.FACTS_FILE), exist_ok=True)
        with open(main.FACTS_FILE, "w", encoding="utf-8") as arquivo:
            json.dump({"usuario": {}, "quantum": {"nome": "QUANTUM"}}, arquivo)

    def abrir(self, respostas=()):
        canal = main.CanalColetor(respostas)
        nucleo = abrir_nucleo(canal)
        wiki = MagicMock(side_effect=lambda termo: resultado_fonte(termo))
        artigos = MagicMock(side_effect=lambda termo: resultado_fonte(termo))
        fontes = {
            "wikipedia": (wiki, "à Wikipédia", "Wikipédia"),
            "wikipédia": (wiki, "à Wikipédia", "Wikipédia"),
            "artigos": (artigos, "ao OpenAlex", "OpenAlex"),
        }
        patcher = patch.object(main, "_FONTES_CIENTIFICAS", fontes)
        patcher.start()
        self.addCleanup(patcher.stop)
        return nucleo, canal, wiki, artigos


class TestPedeConfirmacao(BaseFontes):
    CASOS = (
        ("wikipedia átomo", "wikipedia", "átomo", "à Wikipédia"),
        ("Wikipédia Efeito Fotoelétrico", "wikipedia", "Efeito Fotoelétrico", "à Wikipédia"),
        ("artigos fotossíntese", "artigos", "fotossíntese", "ao OpenAlex"),
        ("ARTIGOS efeito fotoelétrico", "artigos", "efeito fotoelétrico", "ao OpenAlex"),
    )

    def alvo(self, fonte, wiki, artigos):
        return artigos if fonte == "artigos" else wiki

    def test_mostra_o_termo_exato_e_o_destino_antes_de_enviar(self):
        for frase, fonte, termo, destino in self.CASOS:
            with self.subTest(frase=frase):
                nucleo, canal, wiki, artigos = self.abrir(["s"])
                nucleo.processar(frase)
                texto = canal.texto()
                self.assertIn(f"→ Proposta: {fonte} {termo}", texto)
                self.assertIn(f"A consulta será enviada {destino}.", texto)
                self.assertEqual(canal.perguntas, ["Executar? (s/n): "])
                alvo = self.alvo(fonte, wiki, artigos)
                alvo.assert_called_once_with(termo)  # o que foi mostrado = o que saiu
                outro = artigos if alvo is wiki else wiki
                outro.assert_not_called()

    def test_nada_e_enviado_antes_da_pergunta(self):
        nucleo, canal, wiki, _ = self.abrir(["s"])
        antes = []
        original = canal.perguntar

        def perguntar(texto):
            antes.append(wiki.call_count)
            return original(texto)

        with patch.object(canal, "perguntar", side_effect=perguntar):
            nucleo.processar("wikipedia átomo")
        self.assertEqual(antes, [0])
        wiki.assert_called_once()

    def test_sem_s_nada_sai_do_computador(self):
        for resposta in ("n", "não", "", "talvez", "sim, claro", " "):
            with self.subTest(resposta=resposta):
                nucleo, canal, wiki, artigos = self.abrir([resposta])
                nucleo.processar("wikipedia átomo")
                nucleo.processar("artigos átomo")  # sem 2ª resposta: EOF cancela
                wiki.assert_not_called()
                artigos.assert_not_called()
                self.assertIn("Operação cancelada", canal.texto())

    def test_s_e_sim_confirmam(self):
        for resposta in ("s", "S", "sim", " Sim "):
            with self.subTest(resposta=resposta):
                nucleo, _, wiki, _ = self.abrir([resposta])
                nucleo.processar("wikipedia átomo")
                wiki.assert_called_once()

    def test_ctrl_c_no_prompt_nada_e_enviado(self):
        nucleo, canal, wiki, artigos = self.abrir([])
        with patch.object(canal, "perguntar", side_effect=KeyboardInterrupt):
            nucleo.processar("artigos átomo")
        wiki.assert_not_called()
        artigos.assert_not_called()

    def test_o_resultado_e_a_ultima_fonte_so_depois_do_s(self):
        nucleo, _, _, _ = self.abrir(["n"])
        nucleo.processar("wikipedia átomo")
        self.assertIsNone(nucleo.ultima_fonte)
        nucleo, _, _, _ = self.abrir(["s"])
        nucleo.processar("wikipedia átomo")
        self.assertEqual(nucleo.ultima_fonte["tipo"], "wikipedia")


class TestFreio(BaseFontes):
    def test_freio_recusa_antes_de_perguntar(self):
        for frase in (
            "wikipedia átomo", "wikipédia átomo", "artigos átomo",
            "pesquise na wikipédia sobre átomo",  # pela A2
            "procure artigos sobre átomo",         # pela A2
        ):
            with self.subTest(frase=frase):
                nucleo, canal, wiki, artigos = self.abrir(["s"])
                nucleo.portao.acionar_freio()
                nucleo.processar(frase)
                wiki.assert_not_called()
                artigos.assert_not_called()
                self.assertEqual(canal.perguntas, [])
                self.assertIn(main.MSG_FREIO, canal.texto())

    def test_o_comando_parar_trava_os_comandos_seguintes(self):
        nucleo, canal, wiki, _ = self.abrir(["s"])
        nucleo.processar("parar")
        nucleo.processar("wikipedia átomo")
        wiki.assert_not_called()
        self.assertEqual(canal.perguntas, [])
        self.assertIn(main.MSG_FREIO, canal.texto())


class TestCasosEspeciais(BaseFontes):
    def test_termo_vazio_diz_o_erro_sem_pedir_sn(self):
        for frase in ("wikipedia", "artigos   ", "Wikipédia"):
            with self.subTest(frase=frase):
                nucleo, canal, wiki, artigos = self.abrir(["s"])
                nucleo.processar(frase)
                self.assertEqual(canal.perguntas, [])
                self.assertIn("Faltou dizer o que pesquisar", canal.texto())
                wiki.assert_not_called()
                artigos.assert_not_called()

    def test_termo_longo_demais_diz_o_erro_sem_pedir_sn(self):
        nucleo, canal, _, _ = self.abrir(["s"])
        reais = {"wikipedia": (fontes_cientificas.buscar_wikipedia, "à Wikipédia", "Wikipédia")}
        with (
            patch.object(main, "_FONTES_CIENTIFICAS", reais),
            patch.object(fontes_cientificas.httpx, "get") as rede,
        ):
            nucleo.processar("wikipedia " + "a" * (fontes_cientificas.MAX_TERMO + 1))
        self.assertEqual(canal.perguntas, [])
        rede.assert_not_called()  # a função real recusou antes de qualquer rede
        self.assertIn("longo demais", canal.texto())

    def test_termo_com_controle_ou_invisivel_e_recusado_sem_perguntar(self):
        for invisivel in ("​", "‮", "\x1b[8m", "\x00"):
            with self.subTest(invisivel=repr(invisivel)):
                nucleo, canal, wiki, artigos = self.abrir(["s"])
                nucleo.processar(f"wikipedia áto{invisivel}mo SEGREDO")
                wiki.assert_not_called()
                self.assertEqual(canal.perguntas, [])
                self.assertIn("nada foi enviado", canal.texto())

    def test_pergunta_sobre_a_wikipedia_nao_e_comando(self):
        nucleo, canal, wiki, artigos = self.abrir(["s"])
        with patch.object(nucleo.orquestrador, "executar", return_value={
            "success": True, "tool": "model", "answer": "x", "error": None,
        }):
            nucleo.processar("Wikipedia é confiável?")
        wiki.assert_not_called()
        self.assertNotIn("→ Proposta", canal.texto())


if __name__ == "__main__":
    unittest.main()
