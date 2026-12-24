from itertools import repeat
from unittest import TestCase

from teia870 import RegistroPorUnidades


class UnidadesTest(TestCase):
    def test_amplificacao_conflito_e_revisao(self):
        db=RegistroPorUnidades()
        self.addCleanup(db.close)
        k=('C','a','R','b')
        db.observar_lote([(f'A{i}',k,-1,f'alias{i}') for i in range(8)])
        db.observar_lote([('G',k,1,'G'),('H',k,1,'H'),('x',k,-1,'externa')])
        mapa=[(f'alias{i}','espelho') for i in range(8)]+[('G','G'),('H','H')]
        a=db.consultar_unidades(k,mapa)
        self.assertEqual((a.estado,a.contrarias,a.fontes_sem_unidade),
                         ('sustentada',('espelho',),(('externa',1),)))
        db.substituir('V','G','Gn',-1,autor='A',motivo='M')
        self.assertEqual(db.consultar_unidades(k,mapa).estado,'refutada')
        db.revisar('on','G',ativa=True,autor='A',motivo='M')
        self.assertEqual(db.consultar_unidades(k,mapa).conflitos,('G',))
        self.assertEqual(db.consultar_unidades(k,mapa).estado,'abstencao')
        with self.assertRaises(ValueError):
            db.consultar_unidades(k,repeat(('G','G')))
