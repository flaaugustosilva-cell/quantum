"""Testes da v118: correção na hora, intenção nova, conferência e consolidação."""
import unittest

from teia1180 import SEPARAR, Aprendiz

TREINO = [('que horas são', 'hora'), ('me diz as horas', 'hora'), ('vai chover hoje', 'tempo'),
          ('como está o tempo', 'tempo'), ('toca uma música', 'musica'), ('põe a minha música', 'musica')] * 5


class TestAprendiz(unittest.TestCase):
    def setUp(self):
        self.a = Aprendiz(TREINO)
        self.a.usar('que horas são')  # o uso 0 é separado para a conferência

    def test_corrige_na_hora_e_aprende_intencao_nova(self):
        for _ in range(8):
            if self.a.usar('apaga a luz da sala') != 'luz':
                self.a.corrigir('apaga a luz da sala', 'luz')
        self.assertEqual(self.a.usar('apaga a luz do quarto'), 'luz')
        self.assertEqual(self.a.usar('que horas são'), 'hora')

    def test_uso_separado_nao_e_estudado(self):
        a = Aprendiz(TREINO)
        a.usar('apaga a luz')
        self.assertFalse(a.corrigir('apaga a luz', 'luz'))
        self.assertIn(('apaga a luz', 'luz'), a._confiaveis(True))
        self.assertNotIn(('apaga a luz', 'luz'), a._confiaveis(False))

    def test_corrigir_sem_usar_antes(self):
        self.a.corrigir('apaga a luz', 'luz')
        self.assertEqual(self.a.usos[-1][1:2], ['luz'])
        self.assertFalse(self.a.corrigir('', 'luz'))

    def test_incerta_nao_corrigida_fica_de_fora(self):
        self.a.usar('xyzw')
        self.assertNotIn('xyzw', [f for f, _ in self.a._confiaveis(False)])

    def test_consolidar_troca_quando_nao_piora(self):
        self.a.corrigir('apaga a luz da sala', 'luz')
        antes = self.a.modelo
        self.assertTrue(self.a.consolidar())
        self.assertIsNot(self.a.modelo, antes)
        self.assertEqual(self.a.modelo.decidir('apaga a luz da sala')[0], 'luz')

    def test_consolidar_recusa_o_que_piora(self):
        for k in range(1, 3 * SEPARAR):
            for f, _ in TREINO[:6]:
                self.a.usar(f'{f} {k}')
                self.a.corrigir(f'{f} {k}', 'tempo')
        self.a.reserva = [('que horas são', 'hora')] * 500
        self.a.modelo = Aprendiz(TREINO).modelo
        antes = self.a.modelo
        self.assertFalse(self.a.consolidar())
        self.assertIs(self.a.modelo, antes)


if __name__ == '__main__':
    unittest.main()
