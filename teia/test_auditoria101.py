"""Material de avaliação da v101: dados, oráculo e comparadores (ainda sem candidato)."""
from pathlib import Path
import sys
import unittest

PASTA = str(Path(__file__).parent / 'auditoria101')
sys.path.insert(0, PASTA)
try:
    import comparadores
    import gerador
finally:
    sys.path.remove(PASTA)


class GeradorTest(unittest.TestCase):
    def test_testes_sao_ineditos_e_o_oraculo_separa(self):
        for familia in gerador.DESENVOLVIMENTO + gerador.RETIDAS:
            for semente in range(5):
                with self.subTest(familia=familia.__name__, semente=semente):
                    inst = familia(semente)
                    pos, neg = inst.teste()
                    self.assertEqual((len(pos), len(neg)), (40, 40))
                    self.assertEqual(len(set(pos + neg)), 80)
                    self.assertFalse(set(pos + neg) & set(inst.treino))
                    self.assertTrue(all(map(inst.membro, pos)))
                    self.assertFalse(any(map(inst.membro, neg)))

    def test_mesma_semente_mesmos_dados(self):
        for familia in gerador.DESENVOLVIMENTO + gerador.RETIDAS + (gerador.Aleatoria,):
            self.assertEqual(familia(7).treino, familia(7).treino)
            self.assertNotEqual(familia(7).treino, familia(8).treino)

    def test_oraculo_em_casos_escritos_a_mao(self):
        c = gerador.Copia(0)
        s = c.sep[0]
        self.assertTrue(c.membro('ab' + s + 'ab'))
        self.assertFalse(c.membro('ab' + s + 'ba'))
        e = gerador.Espelho(0)
        s = e.sep[0]
        self.assertTrue(e.membro('ab' + s + 'ba'))
        self.assertFalse(e.membro('ab' + s + 'ab'))
        n = gerador.Aninhada(0)
        a, f = n.sep[:2]
        p = n.p[0]
        self.assertTrue(n.membro(p + a + p + a + p + f + f))
        self.assertFalse(n.membro(p + a + p + a + p + f))
        k = gerador.Concordancia(0)
        self.assertTrue(k.membro(k.juntar(1, k.b[0], k.c[0], 1)))
        self.assertFalse(k.membro(k.juntar(1, k.b[0], k.c[0], 2)))

    def test_textos_reversiveis_incluem_bytes_invalidos(self):
        textos = gerador.textos_reversiveis(0)
        invalidos = 0
        for b in textos:
            try:
                b.decode()
            except UnicodeDecodeError:
                invalidos += 1
        self.assertGreater(invalidos, 50)
        self.assertGreater(len(textos) - invalidos, 200)


class ComparadoresTest(unittest.TestCase):
    def test_todos_aceitam_o_treino_menos_a_compressao(self):
        treino = gerador.Molde(0).treino
        for classe in comparadores.COMPARADORES:
            with self.subTest(comparador=classe.nome):
                m = classe(treino)
                self.assertGreater(m.bytes_modelo(), 0)
                if classe is not comparadores.Compressao:
                    self.assertTrue(all(map(m.aceita, treino)))

    def test_controle_aleatorio_nao_vira_estrutura(self):
        treino = gerador.Aleatoria(0).treino
        for classe in (comparadores.Bytes, comparadores.Caracteres, comparadores.Categorias, comparadores.Pares):
            self.assertFalse(classe(treino).estrutura)


if __name__ == '__main__':
    unittest.main()
