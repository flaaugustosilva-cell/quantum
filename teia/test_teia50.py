import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from teia50 import Teia, molde, encaixes
from corpus50 import TREINO,FATOS,AVALIACAO

class Casos(unittest.TestCase):
    def setUp(self):
        self.t=Teia()
        self.addCleanup(self.t.close)
    def treino(self):
        for frase,sem in TREINO:self.t.ensinar_frase(frase,sem)
        self.t.aprender(';'.join(FATOS))
        return self.t
    def test_corpus(self):
        t=self.treino()
        for q, esperado in AVALIACAO:
            with self.subTest(q=q):
                if esperado=='fora':
                    self.assertEqual(t.interpretar(q)[0],'sem construção')
                elif esperado=='desconhecida':
                    self.assertEqual(t.interpretar(q)[0],esperado)
                else:
                    self.assertTrue(t.responder(q).startswith(esperado),t.responder(q))
    def test_sem_fato(self):
        self.t.ensinar_frase(*TREINO[0])
        self.assertEqual(self.t.db.execute('SELECT count(*) FROM fato').fetchone()[0],0)
        self.assertEqual(self.t.db.execute('SELECT count(*) FROM conceito').fetchone()[0],0)
    def test_poucos(self):
        t=self.t
        t.aprender('gato possui pelos')
        for _ in range(5): t.ensinar_frase(*TREINO[0])
        self.assertEqual(t.interpretar('gato conta com pelos?')[0],'insuficiente')
        t.ensinar_frase('ave conta com escamas','ave possui escamas')
        self.assertEqual(t.interpretar('gato conta com pelos?')[0],'insuficiente')
        t.ensinar_frase(*TREINO[1])
        self.assertEqual(t.interpretar('gato conta com pelos?')[0],'aprendida')
    def test_ambiguidade(self):
        t=self.treino()
        t.ensinar_frase('peixe conta com escamas','peixe não possui escamas')
        self.assertEqual(t.interpretar('gato conta com pelos?')[0],'ambígua')
        self.assertIn('ambígua',t.responder('gato conta com pelos?'))
    def test_canonica(self):
        t=self.treino()
        with self.assertRaises(ValueError):
            t.ensinar_frase('gato possui pelos','gato não possui pelos')
        self.assertTrue(t.responder('gato possui pelos?').startswith('Sim.'))
    def test_expressar(self):
        t=self.treino()
        texto=t.expressar('gato possui pelos')
        self.assertIn('gato conta com pelos',texto)
        self.assertIn('não verifica',texto)
    def test_proveniencia(self):
        t=self.treino()
        self.assertIn('Fonte: usuário',t.responder('gato conta com pelos?'))
        self.assertIn('2 exemplos',t.responder('por quê?'))
        t.corrigir('gato não possui pelos')
        self.assertTrue(t.responder('gato conta com pelos?').startswith('Não.'))
    def test_invalido(self):
        for x in ('ave ave com penas','avepenas','ave | penas?;'):
            with self.assertRaises(ValueError):self.t.ensinar_frase(x,'ave possui penas')
        self.assertEqual(self.t.db.execute('SELECT count(*) FROM linguagem').fetchone()[0],0)
    def test_persistencia(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'teia.db'
            t=Teia(p)
            for x in TREINO[:2]:t.ensinar_frase(*x)
            t.aprender('gato possui pelos')
            t.close()
            t=Teia(p)
            self.assertTrue(t.responder('gato conta com pelos?').startswith('Sim.'))
            t.close()
    def test_ordem(self):
        t=self.treino()
        u=Teia()
        self.addCleanup(u.close)
        for x in reversed(TREINO):u.ensinar_frase(*x)
        u.aprender(';'.join(FATOS))
        for q,_ in AVALIACAO:
            self.assertEqual(t.interpretar(q)[0],u.interpretar(q)[0])
            self.assertEqual(t.responder(q),u.responder(q))
    def test_sem_mutacao(self):
        t=self.treino()
        antes=t.db.total_changes
        for q,_ in AVALIACAO:t.responder(q)
        t.expressar('gato possui pelos')
        self.assertEqual(antes,t.db.total_changes)
    def test_colisao_segmentacao(self):
        # Dois encaixes; ambos pares de nomes existem.
        t=self.treino()
        t.aprender('gato conta com cão possui patas;gato possui cão conta com patas')
        self.assertEqual(t.interpretar('gato conta com cão conta com patas?')[0],'ambígua')
    def test_limite_construcoes(self):
        t=self.t
        t.aprender('gato possui pelos')
        for k in range(256):
            t.ensinar_frase(f'peixe conector{k} escamas','peixe possui escamas')
            t.ensinar_frase(f'ave conector{k} penas','ave possui penas')
        self.assertTrue(t.responder('gato conector255 pelos?').startswith('Sim.'))
        with self.assertRaises(ValueError):
            t.ensinar_frase('peixe conector256 escamas','peixe possui escamas')
        self.assertEqual(t.db.execute('SELECT count(*) FROM linguagem').fetchone()[0],256)
if __name__=='__main__':unittest.main()
