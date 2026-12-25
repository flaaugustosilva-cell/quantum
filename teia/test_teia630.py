import unittest

from teia630 import Teia


class ConceitosEstaveis(unittest.TestCase):
    def setUp(self):
        self.t = Teia()
        self.addCleanup(self.t.close)
        self.fontes = {f'{p}{j}': (p, f'g{j}', f'c{j}')
                       for p in ('descoberta', 'confirmacao') for j in range(2)}

    def popular(self, inverter=False, conflito=False, omitir_negativas=False):
        linhas = []
        for fonte, (particao, grupo, _) in self.fontes.items():
            for i in range(12):
                entidade = f'{fonte}-{i}'
                sinal = 1 if i < 6 else -1
                outro = -sinal if inverter and particao == 'confirmacao' else sinal
                lote = 1 if grupo == 'g0' else -1
                for atributo, valor in [('fibra', sinal), ('leve', outro),
                                       ('etiqueta', lote), ('remessa', lote)]:
                    if not omitir_negativas or valor > 0:
                        linhas.append((entidade, 'possui', atributo, valor, fonte))
                if omitir_negativas:
                    linhas.append((entidade, 'possui', 'marcador', 1, fonte))
                if conflito and i < 6 and particao == 'confirmacao':
                    linhas.append((entidade, 'possui', 'leve', -outro, fonte))
        with self.t.db:
            self.t.db.executemany('INSERT INTO alegacao VALUES (?,?,?,?,?)', linhas)

    def test_conceito_estavel_e_lote_confundidor(self):
        self.popular()
        r = self.t.formar_conceitos_estaveis(self.fontes)
        self.assertEqual([c['atributos'] for c in r['conceitos']], [('fibra', 'leve')])
        c = r['conceitos'][0]
        self.assertEqual(c['confianca'], 1.0)
        self.assertEqual(c['proveniencia']['confirmacao']['totais']['nn'], 12)
        self.assertTrue(any(x['atributo'] == 'etiqueta' and x['dimensao'] == 'grupo'
                            for x in r['atributos_sensiveis']))
        self.assertIn(('etiqueta', 'remessa'), [x['atributos'] for x in r['abstencoes']])

    def test_inversao_conflito_e_desconhecido(self):
        for modo, motivo in [('inverter', 'associação instável'), ('conflito', 'conflito'),
                             ('omitir_negativas', 'evidência estratificada insuficiente')]:
            with self.subTest(modo=modo), self.t.db:
                self.t.db.execute('DELETE FROM alegacao')
                self.popular(**{modo: True})
                r = self.t.formar_conceitos_estaveis(self.fontes)
                p = next(x for x in r['abstencoes'] if x['atributos'] == ('fibra', 'leve'))
                self.assertEqual(p['motivos']['confirmacao'], motivo)
                if modo == 'inverter':
                    self.assertEqual(p['evidencias']['confirmacao']['pn'], 12)
                if modo == 'conflito':
                    self.assertEqual(p['evidencias']['confirmacao']['conflito'], 12)
                if modo == 'omitir_negativas':
                    self.assertEqual(p['evidencias']['confirmacao']['faltantes'], 12)

    def test_particoes_disjuntas_e_truncamento(self):
        self.popular()
        self.assertTrue(self.t.formar_conceitos_estaveis(self.fontes, max_alegacoes=1)['truncado'])
        with self.t.db:
            self.t.db.execute("INSERT INTO alegacao VALUES ('descoberta0-0','possui','fibra',1,'confirmacao0')")
        with self.assertRaisesRegex(ValueError, 'mais de uma célula'):
            self.t.formar_conceitos_estaveis(self.fontes)

    def test_conflito_entre_fontes_na_mesma_celula(self):
        self.popular()
        fontes = {**self.fontes, 'auditoria': self.fontes['confirmacao0']}
        with self.t.db:
            self.t.db.execute("INSERT INTO alegacao VALUES ('confirmacao0-0','possui','leve',-1,'auditoria')")
        r = self.t.formar_conceitos_estaveis(fontes)
        c = r['conceitos'][0]
        self.assertEqual(c['proveniencia']['confirmacao']['totais']['conflito'], 1)
        self.assertEqual(c['proveniencia']['confirmacao']['totais']['pp'], 11)
