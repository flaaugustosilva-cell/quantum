"""A suíte deve terminar sem tentativas de abrir sockets."""

import unittest

from tests import sentinela_rede


class TestSentinelaRede(unittest.TestCase):
    def test_suite_nao_tentou_conexoes(self):
        self.assertEqual(sentinela_rede.tentativas_de_conexao(), 0)


if __name__ == "__main__":
    unittest.main()
