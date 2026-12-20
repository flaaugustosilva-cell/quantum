import unittest

from teia650 import Experimento, SessaoCausal, Teia


class PlanejamentoCausal(unittest.TestCase):
    def setUp(self):
        self.hipoteses = {
            'cadeia': {'b': [{'a': True}], 'c': [{'b': True}]},
            'cancelamento': {'b': [{'a': True}], 'c': [{'b': True, 'a': False}]},
        }
        self.contextos = {'pulso': {'a': False}}

    def sessao(self, alvos, **opcoes):
        return SessaoCausal(self.hipoteses, self.contextos, leituras=('c',), alvos=alvos, **opcoes)

    def test_equivalencia_observacional_e_selecao_ativa(self):
        t = Teia()
        self.addCleanup(t.close)
        s = t.planejar_causal(self.hipoteses, self.contextos, leituras=('c',),
                              alvos={'a': (False, True), 'b': (False, True)}, max_fixacoes=2)
        s.observar('pulso', {'c': False}, fonte='controle')
        self.assertEqual(len(s.diagnosticar()['classes_observacionais']), 1)
        self.assertEqual(len(s.disponiveis()), 8)
        escolha = s.sugerir()
        self.assertEqual(escolha['experimento'], Experimento('pulso', (('a', True),)))
        self.assertEqual(escolha['pares_separados'], 1)
        r = s.registrar_intervencao(escolha['experimento'], {'c': False}, fonte='bancada')
        self.assertEqual(r.eliminadas, ('cadeia',))
        self.assertEqual(s.diagnosticar()['estado'], 'identificada_no_conjunto')
        self.assertEqual(t.db.execute('SELECT count(*) FROM fato').fetchone()[0], 0)

    def test_indistinguivel_dentro_do_espaco(self):
        s = self.sessao({'b': (True,)})
        self.assertIsNone(s.sugerir())
        self.assertEqual(s.diagnosticar()['estado'], 'indistinguivel_no_espaco')
        self.assertEqual(len(s.sobreviventes), 2)

    def test_rejeita_intervencao_invalida_e_registra_inconsistencia(self):
        s = self.sessao({'b': (False,)})
        with self.assertRaisesRegex(ValueError, 'fora do espaço'):
            s.registrar_intervencao(Experimento('pulso', (('a', True),)), {'c': True}, fonte='x')
        self.assertEqual(s.historico, ())
        s.registrar_intervencao(s.disponiveis()[0], {'c': True}, fonte='bancada')
        self.assertEqual(s.diagnosticar()['estado'], 'inconsistente')
        self.assertIsNone(s.sugerir())

    def test_medicao_parcial_permite_completar_experimento(self):
        s = SessaoCausal(self.hipoteses, self.contextos, leituras=('b', 'c'),
                        alvos={'a': (True,)})
        x = s.sugerir()['experimento']
        s.registrar_intervencao(x, {'b': True}, fonte='sensor-a')
        self.assertEqual(s.sugerir()['experimento'], x)
        self.assertEqual(len(s.sobreviventes), 2)
        s.registrar_intervencao(x, {'c': False}, fonte='sensor-b')
        self.assertEqual(s.disponiveis(), ())
        self.assertEqual(s.sobreviventes, ('cancelamento',))

    def test_nao_e_identificacao_se_ja_existe_uma_so_hipotese(self):
        s = SessaoCausal({'cadeia': self.hipoteses['cadeia']}, self.contextos, leituras=('c',),
                        alvos={})
        s.observar('pulso', {'c': False}, fonte='controle')
        self.assertEqual(s.diagnosticar()['estado'], 'hipotese_unica')

    def test_modelo_ciclico_e_contexto_incompleto_recusados(self):
        with self.assertRaisesRegex(ValueError, 'ciclo'):
            SessaoCausal({'m': {'c': [{'c': True}]}}, self.contextos,
                        leituras=('c',), alvos={})
        with self.assertRaisesRegex(ValueError, 'exógenos completos'):
            SessaoCausal(self.hipoteses, {'pulso': {'b': False}}, leituras=('c',), alvos={})

    def test_compilador_e_v54_coincidem_em_todas_as_fixacoes(self):
        t = Teia()
        self.addCleanup(t.close)
        s = self.sessao({'a': (False, True), 'b': (False, True)}, max_fixacoes=2)
        for x in s.disponiveis():
            esperado = tuple(t.contrafactual(self.hipoteses[n], self.contextos[x.contexto],
                                             dict(x.fixacoes))['alternativo']['c']
                             for n in sorted(self.hipoteses))
            obtido = tuple(bool(v) for v in s._assinaturas(x))
            self.assertEqual(obtido, esperado)
        with self.assertRaisesRegex(ValueError, 'formato canônico'):
            Experimento('pulso', (('a', 1),))
