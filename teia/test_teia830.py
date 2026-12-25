from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from teia740 import RegraDeComposicao
from teia830 import RegistroComCache


class CacheTest(TestCase):
    def test_invalida_escritas_locais_e_externas(self):
        with TemporaryDirectory() as tmp:
            caminho=Path(tmp)/'db'
            db=RegistroComCache(caminho)
            peer=RegistroComCache(caminho)
            try:
                k=('C','a','T','b')
                regras=[RegraDeComposicao('R','S','T')]
                db.observar_lote([('R',('C','a','R','x'),1,'F'),('S',('C','x','S','b'),1,'F')])
                self.assertEqual(db.consultar_lote_atual('C',[k],regras)[0].estado,'derivada')
                peer.revisar('off','S',ativa=False,autor='A',motivo='M')
                self.assertEqual(db.consultar_lote_atual('C',[k],regras)[0].estado,'desconhecida')
                db.revisar('on','S',ativa=True,autor='A',motivo='M')
                self.assertEqual(db.consultar_lote_atual('C',[k],regras)[0].estado,'derivada')
                for c in 'ABDE':
                    db.consultar_lote_atual(c,[(c,*k[1:])],regras)
                self.assertEqual(tuple(db._cache_fotos),tuple('ABDE'))
                db._db.execute('BEGIN')
                with self.assertRaises(ValueError):
                    db.consultar_lote_atual('C',[k],regras)
                db._db.rollback()
            finally:
                peer.close()
                db.close()
