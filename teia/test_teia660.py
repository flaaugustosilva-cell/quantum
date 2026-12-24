import unittest

from teia650 import Experimento
from teia660 import Fonte, Medicao, Teia


class RevisaoCausal(unittest.TestCase):
    def setUp(self):
        t = Teia()
        self.addCleanup(t.close)
        self.t = t
        self.s = t.revisar_causal(
            {'direto': {'y': [{'x': True}]}, 'inverso': {'y': [{'x': False}]}},
            {'bancada': {'x': False}}, leituras=('y',), alvos={'x': (True,)},
            fontes={'a': Fonte('equipe-a', .95), 'copia': Fonte('equipe-a', .95),
                    'b': Fonte('equipe-b', .95), 'ruim': Fonte('equipe-c', .55),
                    'c': Fonte('equipe-c', .95), 'd': Fonte('equipe-d', .95)})

    def test_contradicao_possivel_erro_e_ausencia(self):
        s = self.s
        s.observar('bancada', {'y': None}, fonte='a')
        self.assertEqual(s.diagnosticar()['estado'], 'evidencia_insuficiente')
        s.observar('bancada', {'y': True}, fonte='ruim')
        s.observar('bancada', {'y': False}, fonte='a')
        s.observar('bancada', {'y': False}, fonte='b')
        r = s.diagnosticar()
        self.assertEqual(r['preferida'], 'direto')
        self.assertEqual(len(r['contradicoes']), 1)
        self.assertEqual(len(r['possiveis_erros']), 1)
        self.assertEqual(r['medicoes_ausentes'], 1)
        self.assertEqual(s.solicitar()['motivo'], 'replicar leitura contraditória')
        self.assertEqual(s.historico[1].medicoes[0][1].valor, True)
        self.assertEqual(self.t.db.execute('SELECT count(*) FROM fato').fetchone()[0], 0)

    def test_copia_correlacionada_nao_conta_duas_vezes(self):
        s = self.s
        s.observar('bancada', {'y': False}, fonte='a')
        antes = s.diagnosticar()
        s.observar('bancada', {'y': False}, fonte='copia')
        depois = s.diagnosticar()
        self.assertEqual(antes, depois)
        self.assertIsNone(depois['preferida'])

    def test_desativacao_e_reativacao_sao_reversiveis(self):
        s = self.s
        erro = s.observar('bancada', {'y': True}, fonte='a')
        s.observar('bancada', {'y': False}, fonte='b')
        s.observar('bancada', {'y': False}, fonte='c')
        antes = s.diagnosticar()
        s.revisar(erro.id, ativa=False, motivo='ensaio invalidado', autor='equipe')
        self.assertEqual(s.diagnosticar()['preferida'], 'direto')
        s.revisar(erro.id, ativa=True, motivo='ensaio restaurado', autor='equipe')
        self.assertEqual(s.diagnosticar(), antes)
        self.assertEqual(len(s.historico), 5)

    def test_inadequacao_em_celulas_distintas(self):
        s = self.s
        x = Experimento('bancada', (('x', True),))
        for f in ('a', 'b', 'c'):
            s.observar('bancada', {'y': True}, fonte=f)
            s.registrar_intervencao(x, {'y': True}, fonte=f)
        r = s.diagnosticar()
        self.assertEqual(r['estado'], 'possivel_inadequacao_do_conjunto')
        self.assertIsNone(r['preferida'])
        self.assertTrue(all(r['reprovacoes'].values()))
        self.assertEqual(s.solicitar()['motivo'], 'rever possível inadequação')

    def test_posterior_concentrado_nao_impede_diagnostico_de_inadequacao(self):
        s = self.s
        x = Experimento('bancada', (('x', True),))
        for f in ('a', 'b', 'c'):
            s.observar('bancada', {'y': True}, fonte=f)
            s.registrar_intervencao(x, {'y': True}, fonte=f)
        evidencia = s.registrar_intervencao(x, {'y': True}, fonte='d')
        self.assertEqual(evidencia.proveniencia, Fonte('equipe-d', .95))
        r = s.diagnosticar()
        self.assertGreater(r['confianca_relativa']['direto'], .90)
        self.assertEqual(r['estado'], 'possivel_inadequacao_do_conjunto')
        self.assertIsNone(r['preferida'])

    def test_previsao_e_teto_de_qualidade(self):
        s = self.s
        s.observar('bancada', {'y': Medicao(False, .50)}, fonte='a')
        self.assertEqual(s.diagnosticar()['unidades_efetivas'], 0)
        x = Experimento('bancada', ())
        p = s.prever(x, 'y', fonte='a')
        self.assertAlmostEqual(p['leitura_positiva'], .5)
        with self.assertRaises(ValueError):
            s.observar('bancada', {'y': Medicao(True, .1)}, fonte='a')
