import os
from pathlib import Path
import subprocess
import sys
import unittest

from teia1010 import Aprendiz

A, B, C = ('casa', 'rio', 'lua', 'sol'), ('vê', 'tem', 'quer', 'faz'), ('pão', 'mel', 'uva', 'chá')
MOLDE = [f'{a} {b}-{c}' for i, a in enumerate(A) for j, b in enumerate(B) for k, c in enumerate(C)
         if (i + j + k) % 3]
LIVRES = ('kqz', 'bafo', 'trem', 'xilo', 'gude', 'pomar', 'jeca', 'nuvi', 'hdwy', 'colmu', 'fys', 'rtabe')


class AprendizTest(unittest.TestCase):
    def test_compoe_combinacoes_ineditas_e_recusa_classe_trocada(self):
        m = Aprendiz(MOLDE)
        self.assertTrue(m.estrutura)
        for a in A:
            for b in B:
                for c in C:
                    self.assertTrue(m.aceita(f'{a} {b}-{c}'))
        for x in ('vê casa-pão', 'casa vê-vê', 'casa vê', 'casa vê-pão-pão', 'casa vê-pãe', '', '𐌰'):
            self.assertFalse(m.aceita(x), x)

    def test_unidades_intercambiaveis_ligam_os_mesmos_estados(self):
        m = Aprendiz(MOLDE)
        destinos = {m.analisar(f'{a} vê-pão')[-1][2] for a in A}
        self.assertEqual(len(destinos), 1)
        texto = ''.join(''.join(u) for _, u, _ in m.analisar('rio tem-mel'))
        self.assertEqual(texto, 'rio tem-mel')
        self.assertTrue(all(q in m.hipotese.classes.passos for q, _, _ in m.relacoes()))

    def test_repeticao_vale_para_caracteres_nunca_vistos(self):
        m = Aprendiz([f'{w}:{w}' for w in LIVRES])
        self.assertTrue(m.estrutura)
        self.assertTrue(m.aceita('𐌰𐌱𐌲:𐌰𐌱𐌲'))
        self.assertFalse(m.aceita('𐌰𐌱𐌲:𐌰𐌲𐌱'))
        self.assertFalse(m.aceita('𐌰𐌱𐌲:𐌰𐌱𐌲:𐌰𐌱𐌲'))

    def test_sem_padrao_diz_que_nao_achou_estrutura(self):
        import random
        r = random.Random(3)
        m = Aprendiz([''.join(r.choice('abcdefghij,;') for _ in range(r.randint(6, 16))) for _ in range(120)])
        self.assertFalse(m.estrutura)

    def test_codificacao_reversivel(self):
        for textos in (MOLDE, [f'{w}:{w}' for w in LIVRES]):
            m = Aprendiz(textos)
            for x in textos:
                codigo = m.codificar(x.encode())
                self.assertEqual(codigo[0], 'padrao')
                self.assertEqual(m.decodificar(codigo), x.encode())
        for b in (b'', b'\xff\xc3', b'\xed\xa0\x80', bytes(range(256)), 'e\u0301 é \0'.encode()):
            self.assertEqual(m.decodificar(m.codificar(b)), b)

    def test_textos_pequenos_e_invalidos(self):
        for ruim in ([], ['a', '']):
            with self.assertRaises(ValueError):
                Aprendiz(ruim)
        self.assertTrue(Aprendiz(['a']).aceita('a'))

    def test_igual_com_outra_semente_de_hash(self):
        codigo = ('from test_teia1010 import *\nm = Aprendiz(MOLDE)\n'
                  'print(m.relacoes(), m.nota, m.k, m.hipotese.classes.finais, m.codificar(b"rio tem-mel"))')
        saidas = {subprocess.run([sys.executable, '-B', '-c', codigo], cwd=Path(__file__).parent, check=True,
                                 capture_output=True, text=True,
                                 env={**os.environ, 'PYTHONHASHSEED': s, 'PYTHONUTF8': '1'}).stdout
                  for s in ('0', '1', '77')}
        self.assertEqual(len(saidas), 1)


if __name__ == '__main__':
    unittest.main()
