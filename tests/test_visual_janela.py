"""A janela cabe na tela e mostra o pedido do guardião. As cores são provadas em `test_aparencia.py`."""

import time
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import janela
from tests import test_t30_janela as t30
from tests import test_t30f2_aprovacao as f2
from tests.test_botoes_janela import NucleoPortao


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
            with self.subTest(escala=escala):
                self.conferir(escala)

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

    def conferir(self, escala=1):
        def roteiro(w, esperar_ate, registro):
            for letra in (w.tema.controle, w.tema.pequena, w.tema.titulo, w.tema._corpo, w.tema._forte):
                letra.configure(size=round(letra.cget("size") * escala))

            def menor():
                minimo = w.raiz.minsize()  # o menor tamanho que a janela aceita, com um pedido aberto
                registro["minimo"] = minimo
                w.faixa_pedido.pack(fill="x", after=w.rotulo_guardiao)
                w.botao_pc.pack(side="right", before=w.rotulo_pedido)
                w.raiz.geometry("%dx%d" % minimo)
                esperar_ate(lambda: (w.raiz.winfo_width(), w.raiz.winfo_height()) == minimo, avisar)

            def avisar():
                # A janela reescreve este rótulo sozinha; aqui o guardião não existe, e a chave é None.
                esperar_ate(lambda: w.rotulo_guardiao["text"] == longo, lambda: w.raiz.after(150, arrumar))

            def partes():
                return [_dentro(x, w.raiz) for x in (w.rotulo_guardiao, w.campo, w.enviar, w.parar, w.estudar,
                                                     w.botao_pc, *w.menus)]

            def arrumar():
                # Com o PC ocupado, o Tk demora a dar ao texto quebrado a altura nova. Depois de 3 s, mede como estiver.
                limite = time.monotonic() + 3
                esperar_ate(lambda: all(partes()) or time.monotonic() > limite, medir)

            def medir():
                registro["quebra"] = int(str(w.rotulo_guardiao["wraplength"])) <= registro["minimo"][0]
                registro["linhas"] = w.rotulo_guardiao.winfo_height()
                registro["cabe"] = partes()
                w.campo.insert(0, "x")
                w.enviar.invoke()
                registro["desligado"] = str(w.enviar["state"]), w.tema.estilo.lookup("Principal.TButton", "background", ("disabled",))
                registro["fundo"] = w.tema.cores["fundo"]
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
        self.assertEqual(registro["cabe"], [True] * len(registro["cabe"]))
        self.assertGreater(len(registro["cabe"]), 10)
        self.assertEqual(registro["pedido"], [True] * 4)
        self.assertGreater(registro["altura_do_texto"], 60)
        self.assertEqual(registro["desligado"], ("disabled", registro["fundo"]))  # só parece pronto o que dá para clicar


if __name__ == "__main__":
    unittest.main()
