"""Botão Estudar: um endereço fixo, só no clique, e a auditoria recusa qualquer outra coisa. Nada é aberto aqui."""

import ast
import os
import pathlib
import re
import unittest
from unittest.mock import patch

import abrir_estudar
import auditoria_codigo as AC
import botoes_janela
from tests import test_t30_janela as t30
from tests import test_t30f2_aprovacao as f2
from tests.test_botoes_janela import NucleoPortao

RAIZ = pathlib.Path(__file__).resolve().parent.parent
ENDERECO = "https://flaaugustosilva-cell.github.io/universidade-pessoal-app/"
CODIGO = (RAIZ / "abrir_estudar.py").read_text(encoding="utf-8")


class TestAbrir(unittest.TestCase):
    def test_abre_so_o_endereco_do_app(self):
        with patch.object(os, "startfile", create=True) as startfile:
            self.assertTrue(abrir_estudar.abrir())
        startfile.assert_called_once_with(r"C:\Program Files\Google\Chrome\Application\chrome.exe", "open",
                                          "--profile-directory=Default --app=" + ENDERECO)
        self.assertIn(ENDERECO, (RAIZ / "ferramentas" / "Quantum.cmd").read_text(encoding="utf-8"))
        with self.assertRaises(TypeError):
            abrir_estudar.abrir("https://outro.exemplo/")

    def test_falha_vira_aviso(self):
        with patch.object(os, "startfile", create=True, side_effect=OSError):
            self.assertFalse(abrir_estudar.abrir())

    def test_a_auditoria_so_aceita_o_codigo_exato(self):
        self.assertTrue(AC._so_abre_o_estudar(CODIGO))
        for ruim in (CODIGO.replace("github.io", "exemplo.io"), CODIGO.replace("def abrir()", "def abrir(x=1)"),
                     CODIGO.replace("https:", "file:"), CODIGO.replace("chrome.exe", "outro.exe"),
                     CODIGO.replace("--app=", "--gpu-launcher=x --app="), CODIGO + "\nos.startfile('calc.exe')\n",
                     CODIGO.replace("return False", "return os.startfile('x')")):
            self.assertNotEqual(ruim, CODIGO)
            self.assertFalse(AC._so_abre_o_estudar(ruim))

    def test_so_o_botao_da_janela_usa(self):
        usam = []
        for arquivo in list(RAIZ.glob("*.py")) + list((RAIZ / "guardiao").glob("*.py")) + list((RAIZ / "ferramentas").glob("*.py")):
            # `melhorias.py` só tem o nome na lista de módulos do projeto, como texto.
            if re.search(r"^\s*(import|from)\b.*\babrir_estudar\b", arquivo.read_text(encoding="utf-8"), re.M):
                usam.append(arquivo.name)
        self.assertEqual(usam, ["janela.py"])
        arvore = ast.parse((RAIZ / "janela.py").read_text(encoding="utf-8"))
        donos = [f.name for f in ast.walk(arvore) if isinstance(f, ast.FunctionDef) and f.name != "abrir_janela"
                 and any(isinstance(n, ast.Name) and n.id == "abrir_estudar" for n in ast.walk(f))]
        self.assertEqual(donos, ["estudar"])
        self.assertEqual([ast.unparse(n) for n in ast.walk(arvore) if isinstance(n, ast.Attribute)
                          and any(isinstance(m, ast.Name) and m.id == "abrir_estudar" for m in ast.walk(n))],
                         ["abrir_estudar.abrir"])
        self.assertTrue(AC._achados_r1("import abrir_estudar\nabrir_estudar.os.startfile('x')\n", {}))
        # A função só é entregue ao botão: ninguém mais a chama nem a guarda.
        usos = [n for n in ast.walk(arvore) if isinstance(n, ast.Name) and n.id == "estudar"]
        self.assertEqual(len(usos), 1)
        cliques = [ast.unparse(n) for n in ast.walk(arvore) if isinstance(n, ast.Attribute) and n.attr == "invoke"]
        self.assertEqual(cliques, [])
        self.assertFalse([i for _t, itens in botoes_janela.MENU for i in itens if "estudar" in i.comando.split()[:1]])


@unittest.skipUnless(t30.tela_disponivel(), "sem tela ou sem Tk utilizável")
class TestBotao(unittest.TestCase):
    ARMAR_MS = f2.TestJanelaTkDeVerdade.ARMAR_MS
    rodar = f2.TestJanelaTkDeVerdade.rodar

    def test_abre_no_clique_e_o_duplo_nao_abre_dois(self):
        def roteiro(w, esperar_ate, registro):
            def clicar():
                registro["antes"] = abrir.call_count
                w.estudar.invoke()
                w.estudar.invoke()
                w.raiz.after(50, w.raiz.destroy)

            esperar_ate(lambda: w.estudar.winfo_viewable() and str(w.enviar["state"]) == "normal", clicar)

        with patch.object(abrir_estudar, "abrir", return_value=True) as abrir:
            registro = self.rodar(roteiro, NucleoPortao)
        self.assertEqual((registro["antes"], abrir.call_count), (0, 1))


if __name__ == "__main__":
    unittest.main()
