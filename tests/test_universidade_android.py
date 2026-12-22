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
        self.assertIn("M01.U03", html)
        self.assertIn("UP.registrarUnidade", html)
        self.assertIn("URL.createObjectURL", html)

    def test_um_so_botao_q(self):
        """U1: o botão Q é só o app/consulta.js do app; o assistente.html antigo saiu."""
        html = montar()
        self.assertEqual(html.count("document.getElementById('up-q')"), 1)
        self.assertNotIn('id="qAbrir"', html)
        self.assertFalse((Path(__file__).resolve().parent.parent / "universidade" / "assistente.html").exists())

    def test_pagina_portatil_avisa_progresso_separado(self):
        html = montar()
        self.assertEqual(html.count('id="aviso-portatil"'), 1)
        self.assertLess(html.index('id="aviso-portatil"'), html.rindex("</body>"))
        aviso = html[html.index('id="aviso-portatil"'):html.rindex("</body>")]
        self.assertIn('onclick="this.parentNode.remove()"', aviso)  # cobre as abas no celular: precisa sair
        self.assertIn("Entendi", aviso)
        self.assertNotIn('src="icon-192.png"', html)  # sem a pasta ao lado, a imagem apareceria quebrada

    def test_pagina_portatil_sem_link_privado(self):
        html = montar()
        for proibido in ("flaaugustosilva-cell/quantum", "github.dev", "codespaces"):
            self.assertNotIn(proibido, html)
