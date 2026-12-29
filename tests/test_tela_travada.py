"""Com o Windows travado (Win+L), a voz não ouve nem fala (`tela_travada`)."""

import threading
import types
import unittest
from unittest import mock

import tela_travada


class TestProcurar(unittest.TestCase):
    def no_windows(self, processos):
        falso = types.SimpleNamespace(process_iter=processos)
        with mock.patch.object(tela_travada.os, "name", "nt"), mock.patch.dict("sys.modules", {"psutil": falso}):
            return tela_travada.procurar()

    def test_reconhece_a_tela_de_bloqueio(self):
        def com(*nomes):
            return lambda campos: [types.SimpleNamespace(info={"name": n}) for n in nomes]
        self.assertTrue(self.no_windows(com("explorer.exe", "LogonUI.exe")))
        self.assertFalse(self.no_windows(com("explorer.exe", None)))

    def test_sem_conseguir_conferir_vale_como_travada(self):
        self.assertTrue(self.no_windows(mock.Mock(side_effect=OSError)))


class TestAgora(unittest.TestCase):
    def esperar(self):
        for fio in threading.enumerate():
            if fio.name == "tela-travada":
                fio.join(5)

    def test_so_vale_uma_resposta_recente(self):
        agora, valor = [0.0], [False]
        t = tela_travada.TelaTravada(lambda: valor[0], lambda: agora[0])
        self.assertTrue(t.agora())  # ainda não procurou
        self.esperar()
        self.assertFalse(t.agora())
        valor[0], agora[0] = True, tela_travada.INTERVALO_S
        t.agora()
        self.esperar()
        self.assertTrue(t.agora())
        valor[0], agora[0] = False, 1000.0
        self.assertTrue(t.agora())  # o computador dormiu: a resposta antiga não vale
        self.esperar()
        self.assertFalse(t.agora())


if __name__ == "__main__":
    unittest.main()
