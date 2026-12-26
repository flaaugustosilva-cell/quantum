import json
import os
import unittest

import teia1230
import teia1290
import teia1300 as T

AQUI = os.path.dirname(os.path.abspath(__file__))


class V130(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.leitor = T.Leitor(teia1230.Aluna.abrir(os.path.join(AQUI, 'auditoria123', 'modelo.gz')).gramatica,
                              teia1290.Vetores.abrir(os.path.join(AQUI, 'auditoria129', 'vetores.gz')))
        pares = {}
        with open(os.path.join(AQUI, 'auditoria130', 'treino.jsonl'), encoding='utf-8') as arq:
            for d in map(json.loads, arq):
                pares.setdefault(d['grupo'], []).append((d['situacao'], d['frase'], d['resposta'] == 'comparacao_justa'))
        cls.pares = list(pares.values())
        cls.aluna = T.Aluna(cls.leitor)
        cls.aluna.aprender([i for p in cls.pares for i in p])

    def quem(self, s, q='A tampa conserva o calor?'):
        return [f[1] for f in self.leitor.fatos(s, q)]

    def test_le_de_quem_e_o_fato(self):
        self.assertEqual(self.quem('Uma fica tampada; a outra, não. As duas são iguais.'), ['um', 'outro', 'todos'])
        self.assertEqual(self.quem('A da janela recebe mais água.'), ['grupo'])

    def test_texto_vazio_ou_estranho_nao_derruba(self):
        for s in ('', '...', '1,2,3', 'Oi'):
            self.assertIsInstance(self.aluna.responder(s, '')[0], bool)

    def test_sem_conferir_nunca_diz_que_sabe(self):
        self.assertFalse(self.aluna.responder(*self.pares[0][0][:2])[2])

    def test_reconhece_a_diferenca_a_mais(self):
        q = 'O chá melhora o sono?'
        justa = self.aluna.nota('Um grupo toma chá e o outro, água morna. Todos deitam às dez, em quartos iguais.', q)
        confusa = self.aluna.nota('Um grupo toma chá e o outro, água morna. Os do chá deitam às dez; os da água, às duas.', q)
        self.assertGreater(justa, confusa)


if __name__ == '__main__':
    unittest.main()
