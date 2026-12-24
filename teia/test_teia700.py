from itertools import repeat
from unittest import TestCase

from teia670 import Arquivo, compactar
from teia680 import LoteRelacional
from teia690 import Apoio, RegistroContinuo
from teia700 import Teia


class SessaoCompostaTest(TestCase):
    def test_conflito_historico_independente_do_apoio_e_ativacao(self):
        arquivo = Arquivo(compactar([('a', 'r', 'b', 1, 'f'), ('a', 'r', 'b', -1, 'g')]))
        grafo = LoteRelacional(3, [(0, 1, 1)])
        registro = RegistroContinuo()
        self.addCleanup(registro.close)
        teia = Teia()
        self.addCleanup(teia.close)
        chave, espelho = ('x', 'a', 'r', 'b'), ('y', 'a', 'r', 'b')
        registro.observar('E', chave, 1, fonte='f')
        sessao = teia.preparar_sessao_composta(arquivo, grafo, registro)
        itens = [(chave, grafo.estado({0: 3})), (espelho, grafo.estado({}))]
        com_apoio, sem_apoio = sessao.consultar(itens, rodadas=1)
        self.assertEqual(com_apoio.historico, ('conflito', ((-1, 'g'), (1, 'f'))))
        self.assertEqual(sem_apoio.historico, com_apoio.historico)
        self.assertEqual(com_apoio.apoio, Apoio(1, 0))
        self.assertEqual(sem_apoio.apoio, Apoio(0, 0))
        self.assertEqual(com_apoio.ativacao, grafo.estado({0: 2, 1: 2}))
        self.assertEqual(sem_apoio.ativacao, grafo.estado({}))
        self.assertEqual(sessao.consultar(reversed(itens), rodadas=1), (sem_apoio, com_apoio))
        self.assertEqual(teia.db.execute('SELECT count(*) FROM fato').fetchone()[0], 0)
        with self.assertRaises(ValueError):
            sessao.consultar(repeat(itens[0]))
