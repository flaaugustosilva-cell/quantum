"""Testes da v120. As frases daqui são inventadas; as do Flavio não ficam no repositório."""
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

import teia1200 as T

AQUI = Path(__file__).resolve().parent / 'auditoria120'
PARES = [('Como a chuva se forma?', 'perguntar'), ('Por que o céu é azul?', 'perguntar'),
         ('Crie uma lista de compras', 'criar'), ('Faça um resumo do livro', 'criar'),
         ('Pode seguir', 'seguir'), ('Vamos continuar', 'seguir'),
         ('Deu certo aqui', 'contar'), ('Não funcionou no celular', 'contar')] * 4


def carregar(nome='preparar'):
    sys.path.insert(0, str(AQUI))
    ficha = importlib.util.spec_from_file_location(nome + '120', AQUI / (nome + '.py'))
    modulo = importlib.util.module_from_spec(ficha)
    try:
        ficha.loader.exec_module(modulo)
    finally:
        sys.path.remove(str(AQUI))
        sys.modules.pop('preparar', None)
    return modulo


class TestV120(unittest.TestCase):
    def test_escrita_de_conversa_igualada(self):
        self.assertEqual(T.palavras('Vc tá bem? Pq não veio'), T.palavras('você está bem porque nao veio'))
        self.assertIn('vc', T.palavras('vc', igualar=False))

    def test_cortesia_nao_esconde_a_abertura(self):
        a, b = (T.tracos(f, T.RECEITA) for f in ('Agora crie um texto', 'Crie um texto'))
        self.assertIn('a0crie', a)
        self.assertIn('a0crie', b)

    def test_frase_vazia_ou_so_sinais(self):
        m = T.Modelo(PARES)
        for f in ('', '?!', '🥳'):
            m.interpretar(f)
        self.assertEqual(T.tracos('', T.RECEITA), sorted(T.tracos('', T.RECEITA)))

    def test_aprende_e_reabre_igual(self):
        m = T.treinar(PARES)
        self.assertEqual(m.decidir('Crie uma lista de filmes')[0], 'criar')
        self.assertEqual(m.decidir('Vamos seguir')[0], 'seguir')
        with tempfile.TemporaryDirectory() as pasta:
            m.salvar(Path(pasta) / 'm.gz')
            salvo = T.Modelo.abrir(Path(pasta) / 'm.gz')
        self.assertEqual([m.interpretar(f) for f, _ in PARES], [salvo.interpretar(f) for f, _ in PARES])

    def test_limite_nunca_responde_quando_tudo_erra(self):
        pares = [('mesma frase', t) for t in T.TIPOS] * 3
        self.assertIsNone(T.treinar(pares, erro=0.0).interpretar('mesma frase'))

    def test_preparo_tira_link_conta_anexo_e_frase_longa(self):
        p = carregar()
        self.assertEqual(p.limpar('veja https://exemplo.com'), '')
        self.assertEqual(p.limpar('siga @alguem'), '')
        self.assertEqual(p.limpar('a' * 301), '')
        self.assertEqual(p.limpar('[anexo: imagem]  oi   você'), 'oi você')

    def test_gemini_so_o_que_a_pessoa_escreveu(self):
        p = carregar('preparar2')
        pagina = ('<div class="x mdl-typography--body-1">Prompted\xa0Crie um poema<br>01/02/2026, 10:00:00 -03:00 GMT<br>'
                  '<p>Resposta do Gemini</p></div>'
                  '<div class="x mdl-typography--body-1">Cleared previous feedback<br>01/02/2026, 10:00:00</div>')
        self.assertEqual(list(p.mensagens(pagina)), [('i1', 'Crie um poema')])
        self.assertEqual(p.limpar('Faça outra 1 generated image.'), 'Faça outra')
        self.assertEqual(p.limpar('Tem outra? Audio included.'), 'Tem outra?')
        self.assertEqual(p.limpar('Https://exemplo.com veja'), '')
        self.assertEqual(p.limpar('a\nb\nc\nd'), '')

    def test_repositorio_so_tem_codigos_e_rotulos(self):
        rotulos = {}
        for nome in ('rotulos.json', 'rotulos2.json'):
            rotulos.update(json.loads((AQUI / nome).read_text(encoding='utf-8')))
        self.assertTrue(all(c[0] in 'gmfi' and c[1:].isdigit() for c in rotulos))
        self.assertLessEqual(set(rotulos.values()), set(T.TIPOS))


if __name__ == '__main__':
    unittest.main()
