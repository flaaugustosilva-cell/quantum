import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
import auditoria_codigo
import percepcao
from universidade.portatil import montar

class UniversidadeAndroid(unittest.TestCase):
    def test_restricao_windows(self):
        with patch.object(percepcao.psutil, "net_connections", side_effect=RuntimeError("GetExtendedTcpTable failed")):
            self.assertFalse(percepcao._portas_em_escuta()["permissao"])
        with patch.object(percepcao.psutil, "net_connections", side_effect=RuntimeError("outro erro")):
            with self.assertRaises(RuntimeError):
                percepcao._portas_em_escuta()

    def test_escopo(self):
        with TemporaryDirectory() as raiz:
            pasta = Path(raiz) / "universidade"
            pasta.mkdir()
            (pasta / "exemplo.py").write_text("x = 1", encoding="utf-8")
            self.assertEqual(auditoria_codigo.auditar(raiz)["lidos"]["py"], 1)
        for nome in ("notas", "dados", "biblioteca", "node_modules"):
            self.assertTrue(auditoria_codigo._caminho_proibido("universidade/" + nome + "/a.py"))

    def test_pagina_autonoma(self):
        html = montar()
        self.assertNotIn('<script src=', html)
        self.assertNotIn("fetch('vendor/tracos.json')", html)
        self.assertEqual(html.count('id="qAbrir"'), 1)
        self.assertIn("M01.U03", html)
        self.assertIn("UP.registrarUnidade", html)
        self.assertIn("URL.createObjectURL", html)
