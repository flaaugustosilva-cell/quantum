"""Ícone único do Windows (`ferramentas/icone-unico.ps1` e `abrir-tudo.cmd`): App, sistema e guardião por um atalho só.

Aqui só o texto dos arquivos; o teste de verdade, no Windows, é `tests/icone_unico_windows.ps1`."""

import re
import unittest
from pathlib import Path

from guardiao import botoes as B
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

    def test_um_clique_mostra_uma_janela_so(self):
        texto = ABRIR.read_text(encoding="ascii")
        clique = texto[:texto.index("\n:app")]
        self.assertNotIn("app.lnk", clique)                      # o App só abre pelo menu Iniciar
        self.assertNotIn("Quantum.cmd", clique)
        self.assertIn('/min %ESPERAR% cmd /c call "%~dp0guardiao-isolado.cmd"', clique)   # sem /c sobra uma janela preta
        self.assertLess(clique.index("guardiao-isolado.cmd\""), clique.index("janela.py\""))    # a senha vem antes
        self.assertIn("Show-Janela 'TkTopLevel' 'QUANTUM' ", self.texto)

    def test_painel_do_guardiao_nao_depende_do_quantum(self):
        """O atalho só mostra a janela do guardião: não fala com o canal, não aperta nada e usa o título de verdade."""
        self.assertIn("Show-Janela '#32770' '%s' " % B.TerminalBotoes.TITULO, self.texto)
        self.assertEqual(sorted(set(re.findall(r"extern \w+ (\w+)", self.texto))),
                         ["FindWindowW", "IsIconic", "IsWindowVisible", "SetForegroundWindow", "ShowWindow"])
        texto = ABRIR.read_text(encoding="ascii")
        self.assertIn("-Guardiao", texto[texto.index("\n:guardiao"):texto.index("\n:app")])

    def test_uma_pergunta_de_senha_por_vez(self):
        trava = r"Local\quantum-senha-guardiao"                   # quem abre a caixa e quem confere usam o mesmo nome
        self.assertIn(trava, self.texto)
        self.assertIn(trava, (RAIZ / "ferramentas" / "abrir-guardiao.ps1").read_text(encoding="utf-8-sig"))
        self.assertIn('if "%ESTADO%"=="20" exit /b 0', ABRIR.read_text(encoding="ascii"))

    def test_o_instalador_so_mexe_em_atalhos(self):
        for proibido in ("Start-Process", ".Run(", "ShellExecute", "cmd /c"):
            self.assertNotIn(proibido, self.texto)

    def test_arquivos_que_ele_abre_existem(self):
        for nome in ("ferramentas/Quantum.cmd", "ferramentas/guardiao-isolado.cmd", "ferramentas/quantum.ico",
                     "ferramentas/trava_instancia.txt", "janela.py"):
            self.assertTrue((RAIZ / nome).is_file(), nome)


if __name__ == "__main__":
    unittest.main()
