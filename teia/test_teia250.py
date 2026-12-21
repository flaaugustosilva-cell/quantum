import unittest
from teia250 import Teia

class Teste25(unittest.TestCase):
    def setUp(self):
        self.t=Teia();self.addCleanup(self.t.close)
        # target condition requires BOTH x and y; each alone has counterexamples.
        for i in range(4):
            self.t.observar(f'a{i} possui x; a{i} possui y; a{i} possui z','f')
            self.t.observar(f'b{i} possui x; b{i} não possui z','f')
            self.t.observar(f'c{i} possui y; c{i} não possui z','f')
        self.t.observar('alvo possui x; alvo possui y','f')
    def test_dupla(self):
        r=self.t.inferir_atributo('alvo','z')
        self.assertEqual(r['sinal'],1)
        self.assertEqual(r['regras'][0]['antecedentes'],['x','y'])
        self.assertEqual(r['regras'][0]['total'],4)
    def test_ausentes(self):
        for i in range(4):self.t.observar(f'u{i} possui x; u{i} possui y','f')
        self.assertEqual(self.t.inferir_atributo('alvo','z')['sinal'],0)
        r=self.t.inferir_atributo('alvo','z',cobertura=.5)
        self.assertEqual(r['regras'][0]['ausentes'],4)
    def test_conflito(self):
        self.t.observar('a0 não possui z','g')
        self.assertEqual(self.t.inferir_atributo('alvo','z')['sinal'],0)
    def test_deduplicacao(self):
        self.t.observar('a0 possui z','g')
        self.assertEqual(self.t.inferir_atributo('alvo','z')['regras'][0]['positivos'],4)
    def test_limite(self):
        self.assertEqual(self.t.inferir_atributo('alvo','z',max_exemplos=4)['estado'],'limite de exemplos')
        self.assertEqual(self.t.inferir_atributo('alvo','z',max_perfil=1)['estado'],'limite de perfil')
    def test_alvo(self):
        self.t.observar('alvo não possui z','f')
        self.assertEqual(self.t.inferir_atributo('alvo','z')['estado'],'atributo já observado')
    def test_negativa(self):
        self.assertEqual(self.t.inferir_atributo('alvo','q')['sinal'],0)
        for i in range(4):self.t.observar(f'a{i} não possui q','f')
        self.assertEqual(self.t.inferir_atributo('alvo','q',cobertura=.5)['sinal'],-1)
    def test_orcamento(self):
        for i in range(200):self.t.observar(f'w{i} possui x; w{i} possui y; w{i} possui z','f')
        self.assertEqual(self.t.inferir_atributo('alvo','z',max_passos=1000)['estado'],'limite de operações')
        self.assertFalse(self.t.db.in_transaction)
