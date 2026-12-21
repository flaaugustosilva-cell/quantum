import unittest

from teia560 import Teia


class Contexto(unittest.TestCase):
    def test_referencia_e_abstencao(self):
        t = Teia()
        self.addCleanup(t.close)
        r = t.aprender_texto_contextual(
            'A bomba influencia o tanque. Porém, ela não possui a válvula. '
            'Ela tem saída. A bomba influencia a turbina. Ela tem motor.', 'manual')
        self.assertEqual(len(r['proposicoes']), 3)
        self.assertEqual(r['proposicoes'][1]['referente'], 'bomba')
        self.assertEqual(len(r['recusadas']), 2)
        self.assertEqual(t.avaliar_alegacao('bomba', 'possui', 'válvula')['contrarias'], 1)
        self.assertEqual(t.consultar_mensagem('bomba possui válvula?')['valor'], 0)
