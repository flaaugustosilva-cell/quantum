import unittest

from teia640 import Contraste, Sonda, Teia


class TransferenciaSeletiva(unittest.TestCase):
    def setUp(self):
        self.t = Teia()
        self.addCleanup(self.t.close)
        self.a = ('forno', 'tubo', 'placa', 'visor')
        self.b = ('bomba', 'eixo', 'roda', 'painel')
        self.chave = self.a[0], 'influencia', self.a[2]
        dados = [f'{a} faz parte de {b}' for g in (self.a, self.b) for a, b in zip(g, g[1:])]
        self.t.aprender('; '.join(dados + ['forno influencia placa']))
        self.origem = (Sonda('forno', 'tubo', 'fixo'), Sonda('tubo', 'placa', 'fixo'))
        self.destino = (Sonda('bomba', 'eixo', 'fixo'), Sonda('eixo', 'roda', 'fixo'))
        self.fontes = {f'{dominio}{i}': (f'equipe-{dominio}{i}', 'intervencao')
                       for dominio in ('a', 'b') for i in (0, 1)}

    def executar(self, contrastes, **opcoes):
        return self.t.transferir_hipoteses(
            self.a, self.b, ancoras=['faz parte de'], transferiveis=['influencia'],
            contexto='operação', planos={self.chave: self.origem},
            fontes=self.fontes, contrastes=contrastes, **opcoes)

    def contrastes(self, sinal_ruim=None):
        return [Contraste(s, 'operação', f'{dominio}{i}', inv, not inv)
                for dominio, sondas in [('a', self.origem), ('b', self.destino)]
                for s in sondas for i in (0, 1)
                for inv in [s == sinal_ruim]]

    def test_estrutura_sozinha_e_hipotese_justificada(self):
        r = self.executar([])
        self.assertEqual(r['candidatos_estruturais'], 1)
        self.assertEqual(r['decisoes'][0]['estado'], 'abstenção')
        r = self.executar(self.contrastes())
        self.assertEqual(r['propostas'][0]['confianca'], 'moderada')
        self.assertEqual(r['propostas'][0]['proposicao'], ('bomba', 'influencia', 'roda', 1))
        self.assertEqual(self.t.consultar_mensagem('bomba influencia roda?')['valor'], 0)

    def test_negativa_replicada_e_contradicao(self):
        r = self.executar(self.contrastes(self.destino[1]))
        self.assertEqual(r['decisoes'][0]['estado'], 'incompatível')
        c = self.contrastes()
        c.append(Contraste(self.destino[1], 'operação', 'b0', True, False))
        r = self.executar(c)
        self.assertEqual(r['decisoes'][0]['motivo'], 'contrastes contraditórios')

    def test_independencia_e_contexto(self):
        self.fontes['b1'] = self.fontes['b0']
        r = self.executar(self.contrastes())
        self.assertFalse(r['propostas'])
        c = [Contraste(x.sonda, 'repouso', x.fonte, x.controle, x.tratamento)
             for x in self.contrastes()]
        r = self.executar(c)
        self.assertEqual(r['ignorados']['contexto'], len(c))
        self.assertEqual(r['decisoes'][0]['estado'], 'abstenção')

    def test_sonda_direta_e_reuso_da_relacao(self):
        self.origem = (Sonda('placa', 'forno', 'fixo'),)
        with self.assertRaisesRegex(ValueError, 'indireta'):
            self.executar([])
        self.origem = (Sonda('forno', 'tubo', 'fixo'), Sonda('tubo', 'forno', 'outra'))
        with self.assertRaisesRegex(ValueError, 'distinta'):
            self.executar([])

    def test_dado_local_negativo_impede_transferencia(self):
        self.t.aprender('bomba não influencia roda')
        r = self.executar(self.contrastes())
        self.assertEqual(r['candidatos_estruturais'], 0)
        self.assertFalse(r['propostas'])

    def test_sinal_negativo_em_ambos_os_dominios_pode_ser_compativel(self):
        original = self.contrastes()
        negativas = [Contraste(x.sonda, x.contexto, x.fonte, True, False)
                     if x.sonda in (self.origem[1], self.destino[1]) else x for x in original]
        r = self.executar(negativas)
        p = r['propostas'][0]
        self.assertEqual(p['sondas'][1]['evidencia_destino']['sinais'], [-1])
        self.assertEqual(p['sondas'][1]['estado'], 'compatível')
        self.assertEqual(p['proposicao'][-1], 1)
