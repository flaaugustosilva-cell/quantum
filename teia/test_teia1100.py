import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'auditoria110'))
from completo import Instancia  # noqa: E402
from teia1100 import Aprendiz, numero  # noqa: E402


class TesteCompleto(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        inst = Instancia(7)
        cls.m = Aprendiz(inst.treino, inst.pares)

    def test_numero(self):
        self.assertEqual([numero(2), numero(0.5), numero(10 / 3)], ['2', '0,5', '3,333'])

    def test_conta_aprendida(self):
        self.assertEqual(self.m.contas['λ'], 'igual(div(q({v};m/s);q({f};Hz));q({λ};m))')

    def test_pergunta_e_resposta(self):
        frases = ['Uma onda tem frequência de 5 Hz.', 'A velocidade inicial é 20 m/s.', 'A frequência dobra.',
                  'A velocidade não muda.', 'O que acontece com o comprimento de onda?']
        self.assertEqual(self.m.responder(frases),
                         'Com a velocidade constante, o comprimento de onda final é 20 m/s ÷ 10 Hz = 2 m.')
        self.assertEqual(self.m.responder(frases[:3] + frases[4:]),
                         'Falta saber a velocidade final. Supondo que não mude, o comprimento de onda final será 2 m.')

    def test_mudanca_sem_fator_nao_vale(self):
        # "segue" lembra "Em seguida", mas a frase não diz qual mudança.
        fato = self.m.leitor.ler('A fonte segue a mesma.')
        self.assertTrue(fato is None or fato[0] != 'muda')

    def test_frase_sem_grandeza_nao_tem_conteudo(self):
        self.assertTrue(self.m.leitor._sem_conteudo('Leia com cuidado.'))
        # A regra só vale para frases que não se leem; uma premissa nova é lida como premissa.
        self.assertEqual(self.m.leitor.ler('A fonte fica a mesma.'), ('constante', 'f'))

    def test_nao_sei(self):
        self.assertIsNone(self.m.responder(['Uma onda tem frequência de 5 Hz.']))


if __name__ == '__main__':
    unittest.main()
