import unittest
from quantum_teia_v20 import Conversa, Teia, simular, linha
from ponte import consultar

class Evolucao(unittest.TestCase):
    def test_expandir(self):
        t=Teia()
        t.responder('a antes de b;b antes de c;a não possui x')
        for n in (8,9,17,33,65,129,256):
            faltam=n-len(t.base[0])
            t.responder('aprender a,'+','.join(f'z{n}.{j}' for j in range(faltam)))
            self.assertEqual(len(t.base[0]),n)
            self.assertIn('Dedução',t.responder('a antes de c?'))
            self.assertTrue(t.responder('a possui x?').startswith('Não'))
        self.assertIn('Limite',t.responder('novo possui a'))

    def test_fecho(self):
        t=Teia()
        t.responder(';'.join(f'n{i} antes de n{i+1}' for i in range(255)))
        self.assertIn('Dedução',t.responder('n0 antes de n255?'))
        self.assertIn('recusado',t.responder('n255 antes de n0'))
        self.assertEqual(len(t.base[1]['antes de']),8192)

    def test_pequena(self):
        t=Teia()
        t.responder('a possui b')
        self.assertEqual(len(t.base[1]['possui']),8)

    def test_acima64(self):
        t=Teia()
        t.responder('aprender '+','.join(f'x{i}' for i in range(90)))
        t.responder('aprender novo,alto,teste')
        self.assertEqual(t.responder('lembrar novo,teste'),'Sugestão: alto')
        t.responder('enfraquecer')
        self.assertEqual(t.responder('lembrar novo,teste'),'Sem sugestão única.')

    def test_repetir(self):
        c=Conversa()
        for _ in range(2):
            c.responder('observar gato: pelos, patas')
        c.responder('enfraquecer')
        self.assertEqual(c.responder('lembrar pelos,patas'),'Sugestão: gato')
        c.responder('enfraquecer')
        self.assertEqual(c.responder('lembrar pelos,patas'),'Sem sugestão única.')

    def test_rejeitar(self):
        c=Conversa()
        c.responder('gato não possui asas')
        antes=c.teia.base
        c.responder('observar gato: pelos, asas')
        self.assertIs(antes,c.teia.base)
        self.assertIsNone(c.teia.mem)

    def test_resumo(self):
        c=Conversa()
        c.responder('observar gato: pelos, patas')
        self.assertIn('patas',c.responder('O que sabemos sobre o gato?'))
        self.assertTrue(c.responder('Ele apresenta pelos?').startswith('Sim.'))
        self.assertIn('pelos',c.responder('Quais são as características de gato?'))

    def test_ponte(self):
        t=Teia()
        t.responder('a antes de b;b antes de c')
        antes=t.base
        self.assertIn('Dedução',consultar(t.base,'a antes de c?'))
        for q in ('a possui b','a possui b;d possui e?','aprender a,b','enviar mensagem','oi?'):
            self.assertIsNone(consultar(t.base,q))
        self.assertIs(antes,t.base)

    def test_sinais(self):
        t=Teia()
        t.responder(';'.join(f'n{i} influencia n{i+1}' for i in range(130)))
        self.assertEqual(simular(t,['n0'])[2][1][t.base[0].index('n1')],1)
