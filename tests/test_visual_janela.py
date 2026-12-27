"""Visual da janela (2.0): cores legíveis, iguais às do App, e módulo que só cuida da aparência."""

import ast
import pathlib
import re
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import janela
import visual_janela as V
from tests import test_t30_janela as t30
from tests import test_t30f2_aprovacao as f2
from tests.test_botoes_janela import NucleoPortao

RAIZ = pathlib.Path(__file__).resolve().parent.parent


def _luz(cor):
    partes = [int(cor[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    partes = [p / 12.92 if p <= 0.04045 else ((p + 0.055) / 1.055) ** 2.4 for p in partes]
    return 0.2126 * partes[0] + 0.7152 * partes[1] + 0.0722 * partes[2]


def contraste(a, b):
    maior, menor = sorted((_luz(a), _luz(b)), reverse=True)
    return (maior + 0.05) / (menor + 0.05)


class TestVisual(unittest.TestCase):
    def test_todo_texto_tem_contraste_de_leitura(self):
        pares = [(V.TEXTO, V.FUNDO), (V.APOIO, V.FUNDO), (V.DESTAQUE, V.FUNDO), (V.TEXTO, V.SUPERFICIE),
                 (V.DESTAQUE, V.SUPERFICIE), (V.BRANCO, V.MARCA)]
        for fundo, texto, por_cima, desligado in V._CORES.values():
            pares += [(texto, fundo), (texto, por_cima), (desligado, fundo)]
        for texto, fundo in pares:
            with self.subTest(texto=texto, fundo=fundo):
                self.assertGreaterEqual(contraste(texto, fundo), 4.5 if (texto, fundo) != (V.APOIO, V.MARCA) else 3)

    def test_cores_iguais_as_do_app_no_modo_escuro(self):
        pagina = (RAIZ / "universidade" / "index.html").read_text(encoding="utf-8").lower()
        for cor in (V.FUNDO, V.SUPERFICIE, V.TEXTO, V.APOIO, V.LINHA, V.DESTAQUE, V.MARCA):
            with self.subTest(cor=cor):
                self.assertRegex(pagina, r"--q-[\w-]+:\s*" + re.escape(cor.lower()))

    def test_so_aparencia(self):
        arvore = ast.parse((RAIZ / "visual_janela.py").read_text(encoding="utf-8"))
        self.assertFalse([no for no in ast.walk(arvore) if isinstance(no, (ast.Import, ast.ImportFrom))])


def _dentro(widget, topo):
    """O widget inteiro cabe na janela e não foi espremido abaixo do que pede."""
    x, y = widget.winfo_rootx() - topo.winfo_rootx(), widget.winfo_rooty() - topo.winfo_rooty()
    return (x >= 0 and y >= 0 and x + widget.winfo_width() <= topo.winfo_width()
            and y + widget.winfo_height() <= topo.winfo_height() and widget.winfo_height() >= widget.winfo_reqheight())


@unittest.skipUnless(t30.tela_disponivel(), "sem tela ou sem Tk utilizável")
class TestCabeNaTela(unittest.TestCase):
    ARMAR_MS = f2.TestJanelaTkDeVerdade.ARMAR_MS
    rodar = f2.TestJanelaTkDeVerdade.rodar
    botao_livre = f2.TestJanelaTkDeVerdade.botao_livre

    def test_na_menor_janela_nada_importante_some(self):
        self.conferir()

    def test_cabe_tambem_com_a_escala_do_windows_em_125_e_150(self):
        """Só a letra cresce e a janela não: é mais apertado que a escala de verdade."""
        for escala in (1.25, 1.5):
            letras = {n: (f[0], round(f[1] * escala), *f[2:]) for n, f in vars(V).items() if n.startswith("LETRA")}
            with self.subTest(escala=escala), patch.multiple(V, **letras):
                self.conferir()

    def test_pedido_no_guardiao_mostra_o_estado_e_o_botao_so_chama_o_cartao(self):
        portao = SimpleNamespace()

        def nucleo(canal):
            novo = NucleoPortao(canal)
            novo.portao = portao
            return novo

        def roteiro(w, esperar_ate, registro):
            portao.pode_mostrar_no_pc = lambda: True
            portao.mostrar_no_pc = lambda: registro.setdefault("chamadas", []).append(1) or True
            portao.pedido_esperando = lambda: ("celular", "a")

            def pedido():
                registro["texto"] = w.rotulo_pedido["text"]
                w.botao_pc.invoke()
                w.botao_pc.invoke()                                # vale uma vez por pedido
                portao.pedido_esperando = lambda: ("celular", "b")
                esperar_ate(lambda: str(w.botao_pc["state"]) == "normal", outro)

            def outro():
                portao.pedido_esperando = lambda: None
                esperar_ate(lambda: not w.rotulo_pedido.winfo_viewable(), w.raiz.destroy)

            esperar_ate(lambda: w.rotulo_pedido.winfo_viewable() and w.botao_pc.winfo_viewable(), pedido)

        nucleo.caixa = {}
        registro = self.rodar(roteiro, nucleo)
        self.assertEqual(registro["texto"], janela.TEXTO_PEDIDO["celular"])
        self.assertEqual(registro["chamadas"], [1])

    def conferir(self):
        def roteiro(w, esperar_ate, registro):
            def menor():
                w.raiz.geometry("760x480")
                esperar_ate(lambda: w.raiz.winfo_width() == 760 and w.raiz.winfo_height() == 480, avisar)

            def avisar():
                # A janela reescreve este rótulo sozinha; aqui o guardião não existe, e a chave é None.
                esperar_ate(lambda: w.rotulo_guardiao["text"] == longo, lambda: w.raiz.after(150, medir))

            def medir():
                registro["quebra"] = int(str(w.rotulo_guardiao["wraplength"])) <= 760
                registro["linhas"] = w.rotulo_guardiao.winfo_height()
                registro["cabe"] = [_dentro(x, w.raiz) for x in (w.rotulo_guardiao, w.campo, w.enviar, w.parar)]
                w.campo.insert(0, "x")
                w.enviar.invoke()
                registro["desligado"] = str(w.enviar["bg"])
                esperar_ate(lambda: w.aprovacao() is not None, encolher)

            def encolher():
                topo = w.aprovacao()["topo"]
                topo.geometry("600x420")
                # O tamanho novo chega antes de o Tk rearrumar o que está dentro.
                esperar_ate(lambda: topo.winfo_width() == 600 and topo.winfo_height() == 420,
                            lambda: w.raiz.after(150, medir_pedido))

            def medir_pedido():
                ap = w.aprovacao()
                registro["pedido"] = [_dentro(ap[n], ap["topo"]) for n in ("aviso", "entrada", "botao", "recusar")]
                registro["altura_do_texto"] = ap["texto"].winfo_height()
                w.recusar_aprovacao()
                w.raiz.after(100, w.raiz.destroy)

            esperar_ate(lambda: self.botao_livre(w) and w.parar.winfo_height() > 1, menor)

        longo = janela.TEXTO_GUARDIAO["fechado"] * 2
        with patch.dict(janela.TEXTO_GUARDIAO, {None: longo}):
            registro = self.rodar(roteiro, NucleoPortao)
        self.assertTrue(registro["quebra"])
        self.assertGreater(registro["linhas"], 25)  # quebrou em mais de uma linha
        self.assertEqual(registro["cabe"], [True] * 4)
        self.assertEqual(registro["pedido"], [True] * 4)
        self.assertGreater(registro["altura_do_texto"], 60)
        self.assertEqual(registro["desligado"], V.SUPERFICIE)


if __name__ == "__main__":
    unittest.main()
