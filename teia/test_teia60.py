import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from teia60 import Teia
from corpus60 import FATOS,TERMOS,CONECTORES,AVALIACAO,preparar,semantica

class Casos(unittest.TestCase):
    def setUp(self):
        self.t=Teia()
        self.addCleanup(self.t.close)
    def test_corpus(self):
        preparar(self.t)
        for q,sem,resp in AVALIACAO:
            with self.subTest(q=q):
                self.assertEqual(semantica(self.t,q),sem)
                self.assertTrue(self.t.responder(q).startswith(resp),self.t.responder(q))
    def test_descobertas(self):
        preparar(self.t,False)
        for termo,(nome,_) in TERMOS.items():
            self.assertEqual(self.t.candidatos_termo(termo),('única',[self.t.id(nome)],3))
            self.assertIsNone(self.t.id(termo))
        for meio,(rotulo,_) in CONECTORES.items():
            estado,cs,n=self.t.candidatos_conector(meio)
            self.assertEqual((estado,n),('única',3))
            self.assertEqual(self.t.rotulo(cs[0]),rotulo)
        self.assertEqual(self.t.db.execute('SELECT count(*) FROM alias').fetchone()[0],0)
        self.assertEqual(self.t.db.execute('SELECT count(*) FROM linguagem').fetchone()[0],0)
    def test_nao_cria_fatos(self):
        t=self.t;t.aprender(FATOS)
        cont=lambda: t.db.execute('SELECT count(*) FROM fato').fetchone()[0]
        antes=cont()
        for termo,(nome,fs) in TERMOS.items():
            for f in fs:t.observar_termo(f)
            t.confirmar_termo(termo,nome)
        for meio,(r,fs) in CONECTORES.items():
            for f in fs:t.observar_conector(f)
            t.confirmar_conector(meio,r)
        self.assertEqual(antes,cont())
    def test_termo_ambiguo(self):
        t=self.t;t.aprender('a possui x;a possui y;a possui z;b possui x;b possui y;b possui z')
        for x in 'xyz':t.observar_termo('u possui '+x)
        self.assertEqual(t.candidatos_termo('u')[0],'ambígua')
        with self.assertRaises(ValueError):t.confirmar_termo('u','a')
        self.assertIsNone(t.id('u'))
    def test_termo_negativo_e_objeto(self):
        t=self.t;t.aprender('a não possui x;b possui x;c influencia x;a possui y;b possui y;c influencia y')
        for f in ['a não possui u','b possui u','c influencia u']:t.observar_termo(f)
        self.assertEqual(t.candidatos_termo('u')[1],[t.id('x')])
        t.confirmar_termo('u','x')
        self.assertTrue(t.responder('a possui u?').startswith('Não.'))
    def test_sem_ancoras_distintas(self):
        t=self.t;t.aprender('a possui x;a influencia x;a inibe x')
        for f in ['u possui x','u influencia x','u inibe x']*2:t.observar_termo(f)
        self.assertEqual(t.candidatos_termo('u'),('insuficiente',[],3))
    def test_conector_ambiguo(self):
        t=self.t;t.aprender('a possui x;a influencia x;b possui y;b influencia y;c possui z;c influencia z')
        for a,b in zip('abc','xyz'):t.observar_conector(f'{a} conecta {b}')
        self.assertEqual(t.candidatos_conector('conecta')[0],'ambígua')
        with self.assertRaises(ValueError):t.confirmar_conector('conecta','possui (direta)')
    def test_revisao_invalida_proposta(self):
        t=self.t;t.aprender(FATOS)
        for f in TERMOS['bichano'][1]:t.observar_termo(f)
        t.corrigir('gato não possui pelos')
        self.assertEqual(t.candidatos_termo('bichano')[0],'sem consenso')
        with self.assertRaises(ValueError):t.confirmar_termo('bichano','gato')
    def test_conector_revisao(self):
        t=self.t;t.aprender(FATOS)
        for f in CONECTORES['é dotado de'][1]:t.observar_conector(f)
        t.corrigir('ave não possui penas')
        self.assertEqual(t.candidatos_conector('é dotado de')[0],'sem consenso')
        with self.assertRaises(ValueError):t.confirmar_conector('é dotado de','possui (direta)')
    def test_persistencia(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'teia.db';t=Teia(p);preparar(t,False);t.close()
            t=Teia(p)
            t.confirmar_termo('bichano','gato')
            t.confirmar_conector('é dotado de','possui (direta)')
            t.close();t=Teia(p)
            self.assertTrue(t.responder('bichano é dotado de bigodes?').startswith('Sim.'));t.close()
    def test_rejeita_dois_desconhecidos(self):
        with self.assertRaises(ValueError):self.t.observar_termo('u possui v')
        self.assertEqual(self.t.db.execute('SELECT count(*) FROM contexto_termo').fetchone()[0],0)
    def test_rejeita_segmentacao(self):
        t=self.t;t.aprender('nó possui b;nó x possui b')
        with self.assertRaises(ValueError):t.observar_conector('nó x conecta b')
    def test_ordem(self):
        t=self.t;t.aprender(FATOS)
        for f in reversed(TERMOS['bichano'][1]):t.observar_termo(f)
        for f in reversed(CONECTORES['está presente em'][1]):t.observar_conector(f)
        self.assertEqual(t.candidatos_termo('bichano')[1],[t.id('gato')])
        self.assertEqual(t.candidatos_conector('está presente em')[1],[('possui',1,1)])
    def test_conflito_regra_legada(self):
        t=self.t;t.aprender(FATOS)
        for f in CONECTORES['é dotado de'][1]:t.observar_conector(f)
        t.ensinar_frase('peixe é dotado de escamas','peixe não possui escamas')
        with self.assertRaises(ValueError):t.confirmar_conector('é dotado de','possui (direta)')
        self.assertEqual(t.db.execute('SELECT count(*) FROM linguagem').fetchone()[0],1)
    def test_para_frase(self):
        preparar(self.t)
        self.assertIn('Paráfrase',self.t.expressar('bichano possui bigodes'))
    def test_limite(self):
        t=self.t;t.aprender(';'.join(f'a possui x{i}' for i in range(17)))
        for i in range(16):t.observar_termo(f'u possui x{i}')
        with self.assertRaises(ValueError):t.observar_termo('u possui x16')
        self.assertEqual(t.db.execute('SELECT count(*) FROM contexto_termo').fetchone()[0],16)
    def test_intersecao_diferencial(self):
        from random import Random
        rng=Random(60)
        for caso in range(100):
            t=Teia()
            try:
                # Varia densidade para exercitar caminho raro e agrupado.
                densidade=(.1,.5,.95)[caso%3]
                fatos=[f'n{i} possui x{j}' for i in range(24) for j in range(3) if rng.random()<densidade]
                fatos += [f'âncora possui x{j}' for j in range(3)]
                t.aprender(';'.join(fatos))
                for j in range(3):t.observar_termo(f'u possui x{j}')
                self.assertEqual(t.candidatos_termo('u')[1],t._agrupado('u',3))
            finally:t.close()
if __name__=='__main__':unittest.main()
