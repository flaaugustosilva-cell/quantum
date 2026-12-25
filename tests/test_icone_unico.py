"""Ícone único do Windows (`ferramentas/icone-unico.ps1` e `abrir-tudo.cmd`): App, sistema e guardião por um atalho só.

Aqui só o texto dos arquivos; o teste de verdade, no Windows, é `tests/icone_unico_windows.ps1`."""

import unittest
from pathlib import Path

from guardiao import servidor

RAIZ = Path(__file__).resolve().parents[1]
SCRIPT = RAIZ / "ferramentas" / "icone-unico.ps1"
ABRIR = RAIZ / "ferramentas" / "abrir-tudo.cmd"


class TestTexto(unittest.TestCase):
    def setUp(self):
        self.texto = SCRIPT.read_text(encoding="utf-8-sig")

    def test_powershell_5_le_os_acentos(self):
        self.assertTrue(SCRIPT.read_bytes().startswith(b"\xef\xbb\xbf"))

    def test_usa_o_canal_do_guardiao_isolado(self):
        nome = servidor.ENDERECO_ISOLADO.rsplit("\\", 1)[1]
        self.assertIn(f"$canal = '{nome}'", self.texto)

    def test_nunca_guarda_senha_nem_troca_o_jeito_de_abrir_o_guardiao(self):
        for proibido in ("runas", "Read-Host", "Credential", "SecureString", "RunAs"):
            self.assertNotIn(proibido, self.texto + ABRIR.read_text(encoding="ascii"))
        self.assertIn(r"%~dp0guardiao-isolado.cmd", ABRIR.read_text(encoding="ascii"))

    def test_o_instalador_so_mexe_em_atalhos(self):
        for proibido in ("Start-Process", ".Run(", "ShellExecute", "cmd /c"):
            self.assertNotIn(proibido, self.texto)

    def test_arquivos_que_ele_abre_existem(self):
        for nome in ("ferramentas/Quantum.cmd", "ferramentas/guardiao-isolado.cmd", "ferramentas/quantum.ico",
                     "ferramentas/trava_instancia.txt", "janela.py"):
            self.assertTrue((RAIZ / nome).is_file(), nome)


if __name__ == "__main__":
    unittest.main()
