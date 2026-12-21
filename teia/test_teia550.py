import unittest

from teia550 import Teia


class Transferencia(unittest.TestCase):
    def test_analogia_sem_sobrescrever(self):
        t = Teia()
        self.addCleanup(t.close)
        t.aprender('bomba influencia tubo; tubo influencia tanque; bomba inibe tanque; '
                   'coração influencia artéria; artéria influencia tecido')
        def consultar():
            return t.transferir_conhecimento(
                ['bomba', 'tubo', 'tanque'], ['coração', 'artéria', 'tecido'],
                ancoras=['influencia'], transferiveis=['inibe'])
        self.assertEqual(consultar()['propostas'][0]['proposicao'],
                         ('coração', 'inibe', 'tecido', 1))
        t.aprender('coração não inibe tecido')
        self.assertEqual(consultar()['propostas'], [])
