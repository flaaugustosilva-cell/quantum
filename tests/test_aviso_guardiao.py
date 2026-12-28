"""Testes do aviso "Guardião: aberto/fechado" da janela (porta_guardiao.py e janela.py). Sem rede."""

import gc
import ast
import os
import socket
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
    def setUp(self):
        super().setUp()
        folga = patch.object(PG, "TEMPO_CONFERIR_S", 10.0)   # máquina carregada não reprova o teste
        folga.start()
        self.addCleanup(folga.stop)

    def derrubar_guardiao(self):
        """Como o fim do processo do guardião. Aqui ele é só um fio: no Linux, fechar um socket que outro fio
        está lendo não avisa o outro lado, então o canal é derrubado antes. No Windows, fechar já basta."""
        if os.name != "nt":
            with socket.socket(fileno=os.dup(self.guardiao._ativa.bruta.fileno())) as canal:
                canal.shutdown(socket.SHUT_RDWR)
        self.guardiao.parar()

    def test_fechado_depois_aberto_depois_fechado(self):
        porta = self.abrir()
        self.assertFalse(porta.guardiao_aberto())
        self.assertFalse(porta.conferir_guardiao())
        self.subir()
        self.assertFalse(porta.guardiao_aberto())        # ler não abre o canal
        self.assertTrue(porta.conferir_guardiao())
        self.derrubar_guardiao()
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

    def test_freio_dado_durante_a_conferencia_que_falha_ainda_e_avisado(self):
        porta = self.abrir()
        porta._parada.set()
        with patch.object(porta, "_conectar", side_effect=ConnectionError), \
                patch.object(porta, "_avisar_freio_pendente") as avisar:
            porta.conferir_guardiao()
        avisar.assert_called_once_with()

    def test_aviso_indica_o_guardiao_isolado(self):
        self.assertIn("ferramentas\\guardiao-isolado.cmd", PG.AVISO_SEM_GUARDIAO)
        self.assertTrue((RAIZ / "ferramentas" / "guardiao-isolado.cmd").is_file())


class PortaFalsa:
    def __init__(self, aberto=False):
        self.aberto = aberto
        self.freio_acionado = False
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
        self.assertEqual(self.controlador(PortaFalsa(True)).situacao_guardiao(), "aberto")
        self.assertEqual(self.controlador(PortaFalsa(False)).situacao_guardiao(), "fechado")
        parada = PortaFalsa(True)
        parada.freio_acionado = True                                        # nunca diz só "aberto"
        self.assertEqual(self.controlador(parada).situacao_guardiao(), "freio")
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
    def test_nenhum_relogio_dispara_a_conferencia(self):
        donos, relogios = set(), []

        def visitar(no, caminho=()):
            if isinstance(no, (ast.FunctionDef, ast.ClassDef)):
                caminho = caminho + (no.name,)
            if isinstance(no, ast.Call):
                nome = getattr(no.func, "attr", getattr(no.func, "id", None))
                if nome == "conferir_guardiao":
                    donos.add(".".join(caminho))
                if nome in ("depois", "after"):
                    relogios.append("".join(ast.dump(a) for a in no.args[1:2]))  # a função chamada
            for filho in ast.iter_child_nodes(no):
                visitar(filho, caminho)

        visitar(ast.parse((RAIZ / "janela.py").read_text(encoding="utf-8-sig")))
        self.assertEqual(donos, {
            "Controlador.conferir_guardiao.conferir",      # o fio à parte
            "abrir_janela.ao_olhar", "abrir_janela.pedir_ao_quantum",  # enviar texto ou clicar no menu
            "abrir_janela.enviar_falado",                  # frase falada, depois do clique em Falar ou da chamada
            "abrir_janela",                                # o clique no aviso
        })
        self.assertTrue(relogios)
        for chamada in relogios:
            self.assertNotIn("ao_olhar", chamada)
            self.assertNotIn("conferir_guardiao", chamada)


@unittest.skipUnless(t30.tela_disponivel(), "sem tela ou sem Tk utilizável")
class TestJanelaDeVerdade(unittest.TestCase):
    def rodar(self, roteiro, sempre=False):
        """`roteiro(w, porta, ate)`: `ate(condicao, depois)` espera sem travar a janela."""
        porta = NucleoFalso.porta = PortaFalsa()
        controlador = janela.Controlador(main.CanalColetor(), criar_nucleo=NucleoFalso, perguntas_na_janela=True)
        chamadas = []
        controlador.conferir_guardiao = lambda: chamadas.append(1)      # só conta; o fio é testado acima
        erros = []

        def ao_iniciar(w):
            fim = time.monotonic() + 15

            def ate(condicao, depois):
                try:
                    if condicao():
                        depois()
                    elif time.monotonic() > fim:
                        erros.append("tempo esgotado: " + w.rotulo_guardiao["text"])
                        w.raiz.destroy()
                    else:
                        w.raiz.after(10, ate, condicao, depois)
                except Exception as erro:  # noqa: BLE001
                    erros.append(repr(erro))
                    w.raiz.destroy()

            ate(lambda: w.rotulo_guardiao["text"] == janela.TEXTO_GUARDIAO["fechado"],
                lambda: roteiro(w, porta, ate, chamadas))

        self.addCleanup(gc.collect)  # o Tk só pode ser recolhido no fio que o criou
        janela.abrir_janela(controlador, atraso_ms=10, ao_iniciar=ao_iniciar, sempre=sempre)
        self.assertEqual(erros, [])

    def test_o_texto_acompanha_a_situacao(self):
        def roteiro(w, porta, ate, chamadas):
            def mostra(chave):
                return lambda: w.rotulo_guardiao["text"] == janela.TEXTO_GUARDIAO[chave]

            def abriu():
                porta.aberto = False
                ate(mostra("fechado"), fechou)

            def fechou():
                porta.aberto = porta.freio_acionado = True
                ate(mostra("freio"), w.raiz.destroy)

            porta.aberto = True
            ate(mostra("aberto"), abriu)

        self.rodar(roteiro)

    def test_restaurar_a_janela_e_enviar_um_texto_conferem(self):
        for sempre in (False, True):
            with self.subTest(sempre=sempre):
                def roteiro(w, porta, ate, chamadas):
                    w.raiz.iconify()
                    w.raiz.update()
                    chamadas.clear()
                    w.ao_olhar(SimpleNamespace(widget=w.tela))           # evento de outro widget não conta
                    self.assertEqual(chamadas, [])
                    w.raiz.deiconify()                                   # o <Map> real do Tk
                    w.raiz.update()
                    self.assertTrue(chamadas)
                    self.assertIn("ao_olhar", w.raiz.bind("<Map>"))
                    self.assertIn("ao_olhar", w.raiz.bind("<FocusIn>"))
                    self.assertTrue(w.rotulo_guardiao.bind("<Button-1>"))
                    ate(lambda: str(w.enviar["state"]) == "normal", lambda: enviar(w, chamadas))

                def enviar(w, chamadas):
                    chamadas.clear()
                    w.campo.insert(0, "sair")
                    w.enviar.invoke()
                    self.assertTrue(chamadas)

                self.rodar(roteiro, sempre)


if __name__ == "__main__":
    unittest.main()
