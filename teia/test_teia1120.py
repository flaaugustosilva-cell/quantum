"""Testes da v112: perguntas sobre o próprio QUANTUM."""
import unittest

from teia1120 import Assistente, Leitor

MANUAL = {
    'criar nota': ('criar nota <nome>', 'Cria uma nota nova com o texto que você digitar.'),
    'versao': ('versao', 'Diz qual versão do QUANTUM você está usando.'),
    'sistema': ('sistema', 'Mostra como está o computador (memória e disco).'),
}
SEM = 'O QUANTUM ainda não tem um comando para isso.'
TREINO = [
    ('Como faço para criar uma nota?', ('como', 'criar nota')),
    ('Como faço para anotar numa nota nova?', ('como', 'criar nota')),
    ('Como faço para ver a sua versão?', ('como', 'versao')),
    ('Como faço para saber a versão do QUANTUM?', ('como', 'versao')),
    ('Como faço para ver a memória do computador?', ('como', 'sistema')),
    ('Como faço para ver como está o computador?', ('como', 'sistema')),
    ('Como faço para mandar um e-mail?', ('como', 'nenhum')),
    ('Como faço para tocar música?', ('como', 'nenhum')),
    ('Para que serve o criar nota?', ('oque', 'criar nota')),
    ('Para que serve o versao?', ('oque', 'versao')),
    ('Para que serve o sistema?', ('oque', 'sistema')),
]


class TestAssistente(unittest.TestCase):
    def setUp(self):
        self.m = Assistente(TREINO, MANUAL, 'nenhum', SEM)

    def test_resposta_vem_do_manual(self):
        self.assertEqual(self.m.responder('Como faço para criar uma nota?'),
                         'Digite: criar nota <nome>. Cria uma nota nova com o texto que você digitar.')

    def test_nome_do_comando_e_aprendido(self):
        self.assertEqual(self.m.entender('Para que serve o criar nota?'), 'criar nota')

    def test_palavra_sozinha_fraca_nao_decide(self):
        pares = TREINO + [('Como faço para pedir melhorias?', ('como', 'propor melhorias')),
                          ('Como faço para ver as melhorias?', ('como', 'propor melhorias')),
                          ('Para que serve o propor melhorias?', ('oque', 'propor melhorias'))]
        m = Assistente(pares, dict(MANUAL, **{'propor melhorias': ('propor melhorias', 'Propõe melhorias.')}), 'nenhum', SEM)
        self.assertNotEqual(m.entender('Como faço para pedir comida?'), 'propor melhorias')

    def test_manual_tambem_ensina(self):
        # "disco" só aparece na descrição do manual, e mesmo assim a TEIA sabe de que comando ele é.
        self.assertEqual(set(self.m.comando.donos['disco']), {'sistema'})

    def test_sem_comando(self):
        self.assertEqual(self.m.responder('Como faço para mandar um e-mail?'), SEM)

    def test_nao_sei_e_nunca_inventa(self):
        r = self.m.responder('Xyzw qwerty plimp?')
        self.assertIsNone(r)
        for pergunta in ('Como faço para pedir um táxi?', 'Para que serve o foguete?', 'Como faço?'):
            r = self.m.responder(pergunta)
            self.assertTrue(r is None or r == SEM or any(s in r for s, _ in MANUAL.values()), pergunta)

    def test_voto_medido_dentro_da_classe(self):
        # Uma classe com muitas frases não ganha só por ser grande.
        pares = [('a b c', 'x'), ('a b d', 'x'), ('a b e', 'x'), ('a b f', 'x'), ('g h', 'y')]
        self.assertEqual(Leitor(pares)._pelas_palavras('g h a'), 'y')

    def test_bytes_modelo_pequeno(self):
        self.assertLess(self.m.bytes_modelo(), 30000)


if __name__ == '__main__':
    unittest.main()
