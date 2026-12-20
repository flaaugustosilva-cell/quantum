import json
import unittest

from teia670 import Teia, compactar, expandir, consultar, MAX_PERFIL


class TesteHierarquia(unittest.TestCase):
    def setUp(self):
        self.linhas = [
            ('animal:manga', 'possui', 'fibras', 1, 'A'),
            ('animal:manga', 'possui', 'fibras', -1, 'B'),
            ('fruta:manga', 'possui', 'fibras', 1, 'A'),
            ('fruta:manga', 'possui', 'asa', -1, 'C'),
            ('outro', 'possui', 'fibras', 1, 'A'),
        ]

    def test_roundtrip_e_determinismo(self):
        for m in ('plano', 'trie', 'adaptativo'):
            b = compactar(self.linhas, m)
            self.assertEqual(expandir(b), tuple(sorted(self.linhas)))
            self.assertEqual(b, compactar(reversed(self.linhas), m))
            self.assertEqual(expandir(compactar([], m)), ())

    def test_consulta_nao_herda(self):
        b = compactar(self.linhas)
        self.assertEqual(consultar(b, 'animal:manga', 'possui', 'fibras'),
                         ('conflito', ((-1, 'B'), (1, 'A'))))
        self.assertEqual(consultar(b, 'fruta:manga', 'possui', 'asa'), ('negativo', ((-1, 'C'),)))
        self.assertEqual(consultar(b, 'outro', 'possui', 'fibras'), ('positivo', ((1, 'A'),)))
        for a in ('manga', 'novo', 'animal:manga'):
            self.assertEqual(consultar(b, a, 'possui', 'asa'), ('desconhecido', ()))

    def test_adaptativo_e_folha_interna(self):
        p = [('a', 'r', 'b', 1, 'f')]
        p += [(f'x{i}', 'r', f'b{j}', 1, 'f') for i in range(12) for j in range(30)]
        p += [(f'x{i}', 'r', 'b', 1, 'f') for i in range(12)]
        a, f, t = (compactar(p, m) for m in ('adaptativo', 'plano', 'trie'))
        self.assertEqual(len(a), min(len(f), len(t)))
        self.assertEqual(expandir(a), tuple(sorted(p)))

    def test_entrada_recusada(self):
        for p in ([self.linhas[0]] * 2, [('a', 'r', 'b', True, 'f')],
                  [('a', 'r', 'b', 0, 'f')], [('a', '', 'b', 1, 'f')],
                  [('a', 'r', 'b' * 257, 1, 'f')], [('a', 'r', 'b', 1, '\ud800')],
                  [('a', 'r', str(i), 1, 'f') for i in range(MAX_PERFIL + 1)]):
            with self.assertRaises(ValueError):
                compactar(p)
        with self.assertRaises(ValueError):
            compactar([], 'incerto')

    def test_decodificador_rejeita_ciclo_indice_e_ambiguidade(self):
        blob = compactar(self.linhas, 'trie')
        for alterar in (lambda o: o['n'][0].__setitem__(0, 0),
                        lambda o: o['n'][0].__setitem__(1, len(o['t'])),
                        lambda o: o['a'].append(o['a'][0]),
                        lambda o: o['d'].append(o['d'][0]),
                        lambda o: o['n'][0].__setitem__(0, True),
                        lambda o: o['a'][0].__setitem__(1, -1)):
            o = json.loads(blob)
            alterar(o)
            with self.assertRaises(ValueError):
                expandir(json.dumps(o).encode())
        for ruim in (b'{"v":67,"v":67}', b'[]', b'\xff', b''):
            with self.assertRaises(ValueError):
                expandir(ruim)

    def test_expansao_limitada(self):
        p = [(f'x{i}', 'r', f'b{j}', 1, 'f') for i in range(256) for j in range(256)]
        b = compactar(p, 'trie')
        self.assertEqual(len(expandir(b)), 65536)
        o = json.loads(b)
        o['d'].append('zz')
        o['a'].append([len(o['d']) - 1, o['a'][-1][1]])
        with self.assertRaises(ValueError):
            expandir(json.dumps(o).encode())

    def test_snapshot_sem_escrita(self):
        t = Teia()
        try:
            with t.db:
                t.db.executemany('INSERT INTO alegacao VALUES (?,?,?,?,?)', self.linhas)
            antes = list(t.db.iterdump())
            self.assertEqual(expandir(t.snapshot_alegacoes()), tuple(sorted(self.linhas)))
            self.assertEqual(antes, list(t.db.iterdump()))
        finally:
            t.close()
