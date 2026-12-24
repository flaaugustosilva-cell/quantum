import os
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from teia620 import Teia


class ContextoAdaptativo(unittest.TestCase):
    def preencher(self, t):
        t.aprender('ponte influencia areia; ponte influencia lago; '
                   'lago influencia vale; areia inibe vale; vale influencia nuvem; '
                   'nuvem influencia ponte; lago possui marca; neve possui cume')
        t.sinonimo('passagem', 'ponte')
        with t.db:
            t.db.execute('INSERT INTO conceito VALUES (?,?)', (200, 'distante'))
            t.db.execute("INSERT INTO fato VALUES (200,'influencia',?,1,1)", (t.id('vale'),))

    def test_transicao_esparso_compacto_e_troca_de_motor(self):
        t = Teia()
        self.addCleanup(t.close)
        self.preencher(t)
        biblioteca = os.getenv('TEIA_NATIVE27')
        passos = (
            ('passagem possui marca?', 1, 100, None, 1, 'esparso'),
            ('neve possui cume?', 3, 1, None, 1, 'csr'),
            ('distante possui marca?', 4, 1, biblioteca, 4 if biblioteca else 1, 'csr'),
            ('ponte possui marca?', 2, 1, None, 1, 'csr'),
        )
        for q, rodadas, max_arestas, lib, trabalhadores, motor in passos:
            with self.subTest(q=q):
                dense = t.ciclo(q, rodadas=rodadas)
                r = t.pesquisar_contexto(q, rodadas=rodadas, max_arestas=max_arestas,
                                         biblioteca=lib, trabalhadores=trabalhadores)
                self.assertEqual(r['qualidade_contexto'], 'exato')
                self.assertEqual(r['motor'], motor)
                self.assertEqual(r['semantica'], dense['semantica'])
                self.assertEqual(r['contexto'], dense['contexto'])
        self.assertIsInstance(t._estado62, bytes)

    def test_qualidade_aproximada_nao_canoniza_estado(self):
        t = Teia()
        self.addCleanup(t.close)
        self.preencher(t)
        q = 'ponte possui marca?'
        opcoes = {'compactar': False, 'max_arestas': 2}
        r = t.pesquisar_contexto(q, **opcoes)
        self.assertEqual((r['qualidade_contexto'], r['rodadas_concluidas']), ('interrompido', 1))
        self.assertEqual(t.pesquisar_contexto('neve possui cume?')['motivo'], 'trajetória pendente')
        r = t.pesquisar_contexto(q, aproximar=True, **opcoes)
        self.assertEqual((r['qualidade_contexto'], r['rodadas_concluidas']), ('aproximado', 1))
        self.assertEqual(t.pesquisar_contexto(q)['motivo'], 'histórico aproximado')
        self.assertEqual(t.pesquisar_contexto(q, aproximar=True)['qualidade_contexto'], 'aproximado')
        self.assertEqual(t.pesquisar_contexto(q, persistir=False)['qualidade_contexto'], 'exato')
        t.limpar_contexto()
        self.assertEqual(t.pesquisar_contexto(q)['qualidade_contexto'], 'exato')

    def test_invalida_snapshot_apos_edicao_de_outra_conexao(self):
        with tempfile.TemporaryDirectory() as d:
            caminho = str(Path(d) / 'teia.db')
            t = Teia(caminho)
            try:
                self.preencher(t)
                q = 'ponte possui marca?'
                self.assertEqual(t.pesquisar_contexto(q, max_arestas=1)['motor'], 'csr')
                antigo = t._grafo62
                with closing(sqlite3.connect(caminho)) as externo, externo:
                    externo.execute("DELETE FROM fato WHERE r='inibe'")
                r = t.pesquisar_contexto(q, max_arestas=1)
                self.assertIsNot(t._grafo62, antigo)
                self.assertEqual(r['contexto'], t.ciclo(q)['contexto'])
            finally:
                t.close()

    def test_repetir_turno_com_orcamento_maior(self):
        t = Teia()
        self.addCleanup(t.close)
        self.preencher(t)
        q = 'ponte possui marca?'
        self.assertTrue(t.pesquisar_contexto(q, max_arestas=1, compactar=False)['truncado'])
        r = t.pesquisar_contexto(q, max_arestas=1)
        self.assertEqual(r['qualidade_contexto'], 'exato')
        self.assertEqual(r['contexto'], t.ciclo(q)['contexto'])
