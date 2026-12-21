from unittest import TestCase

from teia740 import RegraDeComposicao
from teia750 import ModeloDeExcecao
from teia760 import RegistroComAlternativas


class CaminhoAlternativoTest(TestCase):
    def setUp(self):
        self.db = RegistroComAlternativas()
        self.addCleanup(self.db.close)
        self.modelo = ModeloDeExcecao(RegraDeComposicao('R','S','T'), 'tipo','bloqueado',())
        self.chave = ('C','A','T','B')

    def inserir(self, x, bloqueia=False, contexto='C'):
        itens = [
            (f'{contexto}{x}r', (contexto,'A','R',x), 1,'mapa'),
            (f'{contexto}{x}s', (contexto,x,'S','B'), 1,'mapa'),
        ]
        if bloqueia:
            itens.append((f'{contexto}{x}m', (contexto,x,'tipo','bloqueado'), 1,'fonte'))
        self.db.observar_lote(itens)

    def test_recupera_e_revisa_alternativa(self):
        self.inserir('0', True)
        self.inserir('1', contexto='outro')
        self.assertEqual(self.db.consultar_alternativas(self.chave,self.modelo).estado,'abstencao_excecao')
        self.inserir('2')
        resultado = self.db.consultar_alternativas(self.chave,self.modelo)
        self.assertEqual(resultado.estado,'derivada')
        self.assertEqual(resultado.prova.premissas[0].identificador,'C2r')
        self.db.revisar('V','C2s',ativa=False,autor='A',motivo='M')
        self.assertEqual(self.db.consultar_alternativas(self.chave,self.modelo).estado,'abstencao_excecao')
        self.db.observar('N',self.chave,-1,fonte='A')
        self.assertEqual(self.db.consultar_alternativas(self.chave,self.modelo).estado,'refutada')

    def test_prefixo(self):
        for i in range(257):
            self.inserir(f'{i:03}', bloqueia=i < 256)
        self.assertEqual(self.db.consultar_alternativas(self.chave,self.modelo).estado,'limite')
        self.db.revisar('V','C255m',ativa=False,autor='A',motivo='M')
        self.assertEqual(self.db.consultar_alternativas(self.chave,self.modelo).estado,'derivada')
