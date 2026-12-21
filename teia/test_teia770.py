from dataclasses import replace
from unittest import TestCase

from teia740 import RegraDeComposicao
from teia750 import ModeloDeExcecao
from teia770 import RegistroConservador


class MarcadorExplicitoTest(TestCase):
    def test_contraprova_contextual_e_revisao(self):
        db=RegistroConservador()
        self.addCleanup(db.close)
        regra=RegraDeComposicao('R','S','T')
        modelo=ModeloDeExcecao(regra,'tipo','excecao',())
        chave=('C','a','T','b')
        db.observar_lote([
            ('r',('C','a','R','x'),1,'F'), ('s',('C','x','S','b'),1,'F'),
            ('neg-vizinho',('D','x','tipo','excecao'),-1,'F'),
        ])
        self.assertEqual(db.consultar_conservador(chave,modelo).estado,'abstencao_marcador_ausente')
        self.assertEqual(db.consultar_conservador(chave,replace(modelo,valor=None)).estado,'abstencao_sem_modelo')
        self.assertEqual(db.consultar_alternativas(chave,modelo).estado,'derivada')
        db.observar('neg',('C','x','tipo','excecao'),-1,fonte='F')
        self.assertEqual(db.consultar_conservador(chave,modelo).marcador.identificador,'neg')
        db.observar('pos',('C','x','tipo','excecao'),1,fonte='G')
        self.assertEqual(db.consultar_conservador(chave,modelo).estado,'marcador_contraditorio')
        db.revisar('off','pos',ativa=False,autor='A',motivo='M')
        self.assertEqual(db.consultar_conservador(chave,modelo).estado,'derivada')
