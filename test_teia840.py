from unittest import TestCase
from unittest.mock import patch

from teia740 import RegraDeComposicao
from teia840 import RegistroAdaptativo


class AdaptacaoTest(TestCase):
    def test_amortizacao_e_invalida_por_revisao(self):
        db=RegistroAdaptativo()
        self.addCleanup(db.close)
        k=('C','a','T','b')
        regras=[RegraDeComposicao('R','S','T')]
        db.observar_lote([('R',('C','a','R','x'),1,'F'),('S',('C','x','S','b'),1,'F')])
        for _ in range(2):
            resp=db.consultar_lote_adaptativo('C',[k]*128,regras)
            self.assertTrue(all(x.estado=='derivada' for x in resp))
            self.assertFalse(db._cache_fotos)
        self.assertEqual(db.consultar_lote_adaptativo('C',[k],regras)[0].estado,'derivada')
        self.assertIn('C',db._cache_fotos)
        db.revisar('off','S',ativa=False,autor='A',motivo='M')
        self.assertEqual(db.consultar_lote_adaptativo('C',[k],regras)[0].estado,'desconhecida')
        self.assertEqual(db._demanda['C'],1)
        with self.assertRaises(ValueError):
            db.consultar_lote_adaptativo('X',[k],regras)

    def test_contexto_acima_do_limite_mantem_sql_ate_nova_geracao(self):
        db=RegistroAdaptativo()
        self.addCleanup(db.close)
        k=('C','a','T','b')
        regras=[RegraDeComposicao('R','S','T')]
        for _ in range(2):
            db.consultar_lote_adaptativo('C',[k]*128,regras)
        with patch.object(db,'fotografar_contexto',
                          side_effect=ValueError('Limite de chaves da fotografia')) as foto:
            for _ in range(2):
                self.assertEqual(db.consultar_lote_adaptativo('C',[k],regras)[0].estado,'desconhecida')
            foto.assert_called_once_with('C')
        self.assertIsNone(db._demanda['C'])
        db.observar('N',k,-1,fonte='F')
        self.assertEqual(db.consultar_lote_adaptativo('C',[k],regras)[0].estado,'refutada')
        self.assertEqual(db._demanda['C'],1)
