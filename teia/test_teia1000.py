from unittest import TestCase

from teia1000 import Hipotese, ModeloDeExcecao, RegraDeComposicao, Teia


class ConsolidacaoTest(TestCase):
    def test_fluxo_completo_pela_entrada_publica(self):
        db=Teia.abrir_registro_deliberativo()
        self.addCleanup(db.close)
        k=('C','a','T','b')
        s=('C','p','sonda','v')
        regra=RegraDeComposicao('R','S','T')
        modelo=ModeloDeExcecao(regra,'tipo','bloqueado',())
        db.observar_lote([('R',('C','a','R','x'),1,'F'),('S',('C','x','S','b'),1,'F'),
                          ('M',('C','x','tipo','bloqueado'),1,'F')])
        self.assertEqual(db.consultar_alternativas(k,modelo).estado,'abstencao_excecao')
        h=Hipotese('H',((s,1),))
        mapa=[('A','A'),('B','B')]
        self.assertEqual(db.decidir(k,[(h,regra)],mapa).estado,'insuficiente')
        db.observar_lote([('A',s,1,'A'),('B',s,1,'B')])
        self.assertEqual(db.decidir(k,[(h,regra)],mapa).estado,'derivada')
        foto=db.fotografar_contexto('C')
        prova=Teia.consultar_caminho(foto,k,('R','S'))
        self.assertEqual([p.identificador for p in prova.premissas],['R','S'])
        db.revisar('off','S',ativa=False,autor='A',motivo='controle')
        self.assertEqual(Teia.consultar_caminho(db.fotografar_contexto('C'),k,('R','S')).estado,'desconhecida')
        self.assertEqual(Teia.consultar_caminho(foto,k,('R','S')),prova)
        self.assertEqual(db.consultar(k).estado,'desconhecida')
