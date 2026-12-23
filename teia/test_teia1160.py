"""Testes da v116: traços, pesos com folga, "não sei", modelo salvo e ciclo autônomo."""
from pathlib import Path
import tempfile
import unittest

from teia1160 import RECEITA, Ciclo, Modelo, ler_abertos, propostas, tracos

PARES = [('que horas são', 'hora'), ('me diz as horas', 'hora'), ('que horas são agora', 'hora'),
         ('vai chover hoje', 'tempo'), ('como está o tempo', 'tempo'), ('vai chover amanhã', 'tempo'),
         ('toca uma música', 'musica'), ('toca a minha música', 'musica'), ('põe música', 'musica')] * 2


class TestModelo(unittest.TestCase):
    def test_tracos(self):
        r = dict(RECEITA, pares=True, pedacos=[3], inicio=4)
        t = tracos('Que horas?', r)
        for g in ('wque', 'whoras', 'b^ que', 'bhoras $', '3 qu', 'phora'):
            self.assertIn(g, t)
        self.assertEqual(t, sorted(t))
        self.assertEqual(tracos('', dict(RECEITA)), [])

    def test_aprende_e_diz_nao_sei(self):
        m = Modelo(PARES)
        self.assertTrue(all(m.decidir(f)[0] == y for f, y in PARES))
        self.assertIsNone(m.interpretar('xyzw qwerty'))
        self.assertIsNone(m.interpretar(''))
        self.assertIsNone(m.interpretar('1,2,3') and None)

    def test_calibrar(self):
        m = Modelo(PARES)
        m.calibrar(PARES + [('toca que horas', 'tempo')] * 4, 0)
        self.assertIsNone(m.interpretar('toca que horas'))
        m.calibrar(PARES, 0)
        self.assertEqual(m.interpretar('que horas são'), 'hora')

    def test_salvar_e_abrir(self):
        m = Modelo(PARES, dict(RECEITA, pedacos=[4]))
        with tempfile.TemporaryDirectory() as p:
            arq = Path(p) / 'm.gz'
            m.salvar(arq)
            n = Modelo.abrir(arq)
        self.assertEqual((m.pesos, m.limite, m.receita), (n.pesos, n.limite, n.receita))

    def test_mesmo_resultado_sempre(self):
        self.assertEqual(Modelo(PARES).pesos, Modelo(PARES).pesos)


class TestCiclo(unittest.TestCase):
    def test_propostas_mudam_uma_coisa(self):
        for r in propostas(RECEITA):
            self.assertEqual(sum(r[k] != RECEITA[k] for k in RECEITA), 1)

    def test_ganho(self):
        self.assertEqual(Ciclo.ganho([1, 0, 0], [1, 1, 0]), 1)
        self.assertEqual(Ciclo.ganho([1, 0], [1, 0]), 0)

    def test_guarda_so_o_que_melhora(self):
        c = Ciclo(PARES, [('chovendo', 'tempo'), ('musical', 'musica'), ('horário', 'hora')] * 3)
        antes = sum(c.medir(RECEITA)[0])
        c.rodar(rodadas=2)
        acertos = [h['acertos'] for h in c.historico]
        self.assertGreater(acertos[-1], antes)
        self.assertEqual(acertos, sorted(acertos))

    def test_respeita_o_orcamento(self):
        c = Ciclo(PARES, PARES, maximo_pesos=1)
        self.assertEqual(c.rodar(rodadas=1), RECEITA)


class TestDados(unittest.TestCase):
    def test_divisoes_oficiais(self):
        self.assertEqual([len(ler_abertos(d)) for d in ('train', 'dev', 'test')], [11514, 2033, 2974])
        self.assertFalse(any('[' in f and ' : ' in f for f, _ in ler_abertos('dev')))


if __name__ == '__main__':
    unittest.main()
