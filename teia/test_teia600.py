import tempfile
import unittest
from pathlib import Path

from teia500 import Teia as V50
from teia600 import Teia


class Integracao(unittest.TestCase):
    def test_banco_antigo_e_semantica(self):
        with tempfile.TemporaryDirectory() as pasta:
            arquivo = str(Path(pasta) / 'legado.db')
            anterior = V50(arquivo)
            anterior.aprender('gato influencia ponte; ponte influencia cauda')
            anterior.close()
            t = Teia(arquivo)
            try:
                t.aprender_texto_contextual('O gato tem a cauda. Ele tem o pelo.', 'manual')
                for q in ('gato influencia ponte?', 'gato tem pelo e gato tem cauda?',
                          'gato tem pelo ou gato influencia ponte?'):
                    with self.subTest(q=q):
                        self.assertEqual(t.ciclo(q)['semantica'], t.pesquisar(q)['semantica'])
                r = t.pesquisar('gato tem pelo?', formato='estruturado')
                self.assertEqual(r['resposta']['valor'], 0)
                self.assertEqual(r['diagnostico']['lacunas'][0]['motivo'], 'somente alegações')
                self.assertTrue(r['selecao']['evidencias'])
                incompativel = t.pesquisar('gato tem pelo e gato não tem pelo?')
                self.assertEqual(incompativel['diagnostico']['rotas_de_confirmacao'], [])
                with self.assertRaises(ValueError):
                    t.pesquisar('frase sem análise?')
                self.assertFalse(t.db.in_transaction)
            finally:
                t.close()
