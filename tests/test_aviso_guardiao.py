"""Testes do aviso "Guardião: aberto/fechado" da janela (porta_guardiao.py e janela.py). Sem rede."""

import ast
import threading
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import janela
import main
import porta_guardiao as PG
from tests import test_022d_porta_guardiao as t22d
from tests import test_t30_janela as t30

RAIZ = Path(__file__).resolve().parent.parent


def esperar(condicao, tempo=5.0):
    fim = time.monotonic() + tempo
    while time.monotonic() < fim:
        if condicao():
            return True
        time.sleep(0.01)
    return condicao()


class TestPorta(t22d.BasePorta):
    def test_fechado_depois_aberto_depois_fechado(self):
        porta = self.abrir()
        self.assertFalse(porta.guardiao_aberto())
        self.assertFalse(porta.conferir_guardiao())
        self.subir()
        self.assertFalse(porta.guardiao_aberto())        # ler não abre o canal
        self.assertTrue(porta.conferir_guardiao())
        self.guardiao.parar()
        self.assertTrue(esperar(lambda: not porta.guardiao_aberto()))  # a queda aparece sem conferir
        self.assertFalse(porta.conferir_guardiao())

    def test_conferir_nunca_executa_nem_pede(self):
        self.subir()
        porta = self.abrir()
        with patch.object(PG._Canal, "enviar", autospec=True, side_effect=PG._Canal.enviar) as enviar:
            self.assertTrue(porta.conferir_guardiao())
            self.assertTrue(porta.conferir_guardiao())
        self.assertEqual([c.args[1] for c in enviar.call_args_list], ["ola"])
        self.assertEqual(self.execucoes, [])
        self.assertIsNone(porta.ultimo_pedido)

    def test_nao_espera_a_acao_em_curso(self):
        porta = self.abrir()
        with porta._trava, patch.object(porta, "_conectar") as conectar:
            inicio = time.monotonic()
            self.assertFalse(porta.conferir_guardiao())
            self.assertLess(time.monotonic() - inicio, 1.0)
        conectar.assert_not_called()

    def test_a_trava_e_solta_depois_de_falhar(self):
        porta = self.abrir()
        porta.conferir_guardiao()
        self.assertTrue(porta._trava.acquire(blocking=False))
        porta._trava.release()

    def test_freio_dado_antes_chega_ao_guardiao_que_abriu_depois(self):
        porta = self.abrir()
        porta.acionar_freio()
        self.subir()
        porta.conferir_guardiao()
        self.assertTrue(esperar(self.guardiao.freio.is_set))
        self.assertTrue(porta.freio_acionado)            # conferir nunca solta o freio

    def test_aviso_indica_o_guardiao_isolado(self):
        self.assertIn("ferramentas\\guardiao-isolado.cmd", PG.AVISO_SEM_GUARDIAO)
        self.assertTrue((RAIZ / "ferramentas" / "guardiao-isolado.cmd").is_file())


class PortaFalsa:
    def __init__(self, aberto=False):
        self.aberto = aberto
        self.conferencias = 0
        self.liberar = threading.Event()
        self.liberar.set()

    def guardiao_aberto(self):
        return self.aberto

    def conferir_guardiao(self):
        self.conferencias += 1
        self.liberar.wait(5)
        self.aberto = True


class NucleoFalso:
    porta = None

    def __init__(self, canal):
        self.portao = NucleoFalso.porta

    def processar(self, texto):
        return texto != "sair"


class TestControlador(unittest.TestCase):
    def controlador(self, portao):
        c = janela.Controlador(main.CanalColetor(), criar_nucleo=NucleoFalso, perguntas_na_janela=True)
        c.nucleo = SimpleNamespace(portao=portao)
        return c

    def test_situacao(self):
        self.assertIs(self.controlador(PortaFalsa(True)).situacao_guardiao(), True)
        self.assertIs(self.controlador(PortaFalsa(False)).situacao_guardiao(), False)
        self.assertIsNone(self.controlador(object()).situacao_guardiao())   # outra porta
        c = self.controlador(None)
        c.nucleo = None
        self.assertIsNone(c.situacao_guardiao())
        c.conferir_guardiao()                                               # não quebra

    def test_uma_conferencia_por_vez_e_nenhuma_se_ja_esta_aberto(self):
        porta = PortaFalsa()
        porta.liberar.clear()
        c = self.controlador(porta)
        inicio = time.monotonic()
        c.conferir_guardiao()
        c.conferir_guardiao()
        self.assertLess(time.monotonic() - inicio, 1.0)                     # não trava a janela
        self.assertTrue(esperar(lambda: porta.conferencias == 1))
        porta.liberar.set()
        self.assertTrue(esperar(lambda: not c._conferindo.locked()))
        c.conferir_guardiao()
        self.assertEqual(porta.conferencias, 1)

    def test_erro_ao_conferir_libera_a_proxima(self):
        porta = PortaFalsa()
        porta.conferir_guardiao = lambda: 1 / 0
        c = self.controlador(porta)
        c.conferir_guardiao()
        self.assertTrue(esperar(lambda: not c._conferindo.locked()))


class TestCodigo(unittest.TestCase):
    def test_so_o_flavio_dispara_a_conferencia(self):
        donos = set()

        def visitar(no, atual=None):
            if isinstance(no, ast.FunctionDef):
                atual = no.name
            if (isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute)
                    and no.func.attr == "conferir_guardiao"):
                donos.add(atual)
            for filho in ast.iter_child_nodes(no):
                visitar(filho, atual)

        visitar(ast.parse((RAIZ / "janela.py").read_text(encoding="utf-8-sig")))
        # `conferir` é o fio aberto por Controlador.conferir_guardiao; nunca `drenar` nem outro relógio.
        self.assertEqual(donos, {"ao_olhar", "enviar", "conferir"})


@unittest.skipUnless(t30.tela_disponivel(), "sem tela ou sem Tk utilizável")
class TestJanelaDeVerdade(unittest.TestCase):
    def rodar(self, sempre):
        porta = NucleoFalso.porta = PortaFalsa()
        controlador = janela.Controlador(main.CanalColetor(), criar_nucleo=NucleoFalso, perguntas_na_janela=True)
        visto = {}

        def ao_iniciar(w):
            fim = time.monotonic() + 10

            def ate(texto, depois):
                if w.rotulo_guardiao["text"] == texto:
                    depois()
                elif time.monotonic() > fim:
                    visto["erro"] = (texto, w.rotulo_guardiao["text"])
                    w.raiz.destroy()
                else:
                    w.raiz.after(10, ate, texto, depois)

            def fechado():
                visto["antes"] = porta.conferencias
                w.ao_olhar(SimpleNamespace(widget=w.tela))       # evento de outro widget não conta
                visto["outro"] = porta.conferencias
                w.ao_olhar(SimpleNamespace(widget=w.raiz))
                ate(janela.TEXTO_GUARDIAO[True], aberto)

            def aberto():
                porta.liberar.clear()                            # daqui em diante, nada reabre
                porta.aberto = False                             # o guardião foi fechado
                ate(janela.TEXTO_GUARDIAO[False], w.raiz.destroy)

            porta.liberar.clear()                                # eventos reais de foco não abrem sozinhos
            ate(janela.TEXTO_GUARDIAO[False], lambda: (porta.liberar.set(), fechado()))

        janela.abrir_janela(controlador, atraso_ms=10, ao_iniciar=ao_iniciar, sempre=sempre)
        self.assertNotIn("erro", visto)
        self.assertEqual(visto["antes"], visto["outro"])

    def test_janela_comum(self):
        self.rodar(False)

    def test_modo_sempre(self):
        self.rodar(True)


if __name__ == "__main__":
    unittest.main()
