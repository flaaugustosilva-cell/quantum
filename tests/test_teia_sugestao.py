"""v113: a TEIA sugere comandos dentro do QUANTUM, só mostrando, nunca executando.

Regras provadas aqui:
- a sugestão vem DESLIGADA e só o comando `teia ligado` a liga (só nesta sessão);
- ligada, ela só escreve qual comando entendeu: nada é executado e a frase segue o caminho normal;
- a cópia do leitor da TEIA responde como o aprovado na v114 e na v121, nas frases fixas abaixo;
- em conversa comum ela se cala, e a nota da v121 só recusa: nunca troca o comando;
- conversa, frase vazia, frase enorme e "não sei" não mostram nada.
"""

import ast
import json
import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch

import main
import teia_palavras
import teia_sugestao
from teia_sugestao import Sugestor
from tests import abrir_nucleo

# Respostas da v114 (teia/teia1140.py) com o mesmo treino, conferidas na hora da cópia.
FIXAS = {
    'Cria uma nota chamada compras.': 'criar nota compras',
    'Como está o meu computador?': 'sistema',
    'Bom dia!': None,
    'Xyzw qwerty plimp.': None,
    'Qual é a sua versão?': 'versao',
    'Mostra o seu status.': 'status',
    'O antivírus está ligado?': 'seguranca',
    'Audita o seu código.': 'auditar codigo',
    'Quais provedores existem?': 'provedores',
    'O que você sabe sobre mim?': 'fatos',
    'Esse link é seguro? https://exemplo.com/a1': 'checar link https://exemplo.com/a1',
    'Busca artigos científicos sobre fotossíntese.': 'artigos fotossíntese',
    'Mostra a lista de comandos.': 'ajuda',
    'Propõe melhorias para você.': 'propor melhorias',
    'O áudio do computador parou de funcionar.': 'audio',
    'Procura na internet energia escura.': 'pesquisar energia escura',
    'O que a Wikipédia diz sobre Marie Curie?': 'wikipedia Marie Curie',
    'Fala da falha CVE-2021-44228.': 'cve CVE-2021-44228',
    'Lê o link https://exemplo.com/a2': 'ler https://exemplo.com/a2',
    'Confere o arquivo boleto17.pdf da pasta Downloads.': 'conferir arquivo boleto17.pdf',
    'Busca nas experiências sobre impressora.': 'buscar experiencia impressora',
}

# Conversa comum em que a v114 sugeria um comando sem motivo (frases escritas para este teste).
CONVERSAS = (
    'Agora em português', 'Melhore essa foto', 'E agora?', 'Quanto tempo dura o presunto?',
    'Qual é a diferença?', 'Agora faça o passo a passo com os nossos dados', 'Quais outros textos falam sobre o mesmo tema?',
)


class TestSugestor(unittest.TestCase):
    def setUp(self):
        self.s = Sugestor()

    def test_frases_fixas(self):
        for frase, esperado in FIXAS.items():
            self.assertEqual(self.s.sugerir(frase), esperado, frase)

    def test_frases_fixas_cobrem_todos_os_comandos(self):
        cobertos = {c for c in teia_sugestao.COMANDOS_SUGERIDOS for r in FIXAS.values() if r and (r + ' ').startswith(c + ' ')}
        self.assertEqual(cobertos, set(teia_sugestao.COMANDOS_SUGERIDOS))

    def test_conversa_comum_nao_sugere(self):
        for frase in CONVERSAS:
            self.assertIsNone(self.s.sugerir(frase), frase)

    def test_a_nota_so_recusa(self):
        self.s.sugerir('Bom dia!')
        m = self.s._leitor
        for frase in (*FIXAS, *CONVERSAS):
            self.assertIn(m.interpretar(frase), (None, m.leitor.interpretar(frase)))
        self.assertTrue(any(m.leitor.interpretar(f) not in (None, 'conversa') for f in CONVERSAS))

    def test_tabela_de_palavras(self):
        c = teia_palavras.contagens()
        self.assertEqual(sum(len(t.split(' ')) for _, t in teia_palavras.GRUPOS), len(c))
        self.assertTrue(all(r and len(r) <= teia_sugestao.RAIZ and n >= 2 for r, n in c.items()))
        self.assertLessEqual(sum(c.values()), teia_palavras.TOTAL)

    def test_entradas_estranhas_nao_sugerem(self):
        for entrada in (None, '', '   ', 42, 'a' * (teia_sugestao.MAX_FRASE + 1),
                        'compare as versões 1,2,3', 'custa 10,000,000'):
            self.assertIsNone(self.s.sugerir(entrada))

    def test_so_sugere_comandos_da_lista(self):
        self.assertTrue(all(c in {n.split(' <')[0].split(' [')[0] for n, _ in main.COMANDOS}
                            or c == 'audio' for c in teia_sugestao.COMANDOS_SUGERIDOS))

    def test_aprende_so_na_primeira_consulta(self):
        self.assertIsNone(self.s._leitor)
        self.s.sugerir('Bom dia!')
        self.assertIsNotNone(self.s._leitor)

    def test_modulo_nao_grava_nem_usa_rede(self):
        with open(teia_sugestao.__file__, encoding='utf-8') as arquivo:
            arvore = ast.parse(arquivo.read())
        importados = {a.name.split('.')[0] for n in ast.walk(arvore) if isinstance(n, ast.Import) for a in n.names}
        importados |= {n.module.split('.')[0] for n in ast.walk(arvore) if isinstance(n, ast.ImportFrom)}
        self.assertEqual(importados, {'collections', 'fractions', 'math', 'unicodedata', 'teia_palavras'})
        chamadas = {n.func.id for n in ast.walk(arvore) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
        self.assertNotIn('open', chamadas)


class TestNucleo(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        antes = os.getcwd()
        self.addCleanup(os.chdir, antes)
        os.chdir(self.pasta.name)
        os.makedirs(os.path.dirname(main.FACTS_FILE), exist_ok=True)
        with open(main.FACTS_FILE, 'w', encoding='utf-8') as arquivo:
            json.dump({'usuario': {'nome': 'Zenóbio Quimera'}, 'quantum': {'nome': 'QUANTUM'}}, arquivo)
        self.canal = main.CanalColetor()
        self.nucleo = abrir_nucleo(self.canal)

    def modelo(self):
        falso = MagicMock(return_value={'success': True, 'tool': 'model', 'answer': 'Resposta do modelo.', 'error': None})
        return patch.object(self.nucleo.orquestrador, 'executar', falso), falso

    def test_comeca_desligada(self):
        self.assertFalse(self.nucleo.teia_ligada)
        ctx, falso = self.modelo()
        with ctx, patch.object(teia_sugestao.Sugestor, 'sugerir') as sugerir:
            self.nucleo.processar('Cria uma nota chamada compras.')
        sugerir.assert_not_called()
        self.assertNotIn('TEIA:', self.canal.texto())

    def test_liga_desliga(self):
        self.nucleo.processar('teia ligado')
        self.assertTrue(self.nucleo.teia_ligada)
        self.assertIn('Sugestões da TEIA ligadas', self.canal.texto())
        self.nucleo.processar('teia desligado')
        self.assertFalse(self.nucleo.teia_ligada)
        self.assertIn('Sugestões da TEIA desligadas', self.canal.texto())

    def test_ligada_so_mostra_e_segue_o_caminho_normal(self):
        self.nucleo.processar('teia ligado')
        ctx, falso = self.modelo()
        with ctx, patch.object(self.nucleo, '_tratar_proposta') as tratar:
            self.nucleo.processar('Esse link é seguro? https://exemplo.com/a1')
        tratar.assert_not_called()
        texto = self.canal.texto()
        self.assertIn('TEIA: acho que você pediu o comando "checar link https://exemplo.com/a1". '
                      'Nada foi executado', texto)
        # A sugestão não roda o comando: a frase vai ao modelo como sem a TEIA.
        self.assertNotIn('Triagem', texto)
        falso.assert_called_once()

    def test_numero_estranho_nao_derruba(self):
        self.nucleo.processar('teia ligado')
        ctx, falso = self.modelo()
        with ctx:
            self.assertTrue(self.nucleo.processar('compare as versões 1,2,3'))
        falso.assert_called_once()

    def test_defeito_na_sugestao_nao_derruba(self):
        self.nucleo.processar('teia ligado')
        ctx, falso = self.modelo()
        with ctx, patch.object(teia_sugestao.Sugestor, 'sugerir', side_effect=RuntimeError('x')):
            # uma frase de conversa (desde a rodada 010, "mostra o seu status" já é o comando `status`)
            self.assertTrue(self.nucleo.processar('Como anda a sua disposição hoje?'))
        falso.assert_called_once()

    def test_conversa_nao_mostra_nada(self):
        self.nucleo.processar('teia ligado')
        ctx, _ = self.modelo()
        with ctx:
            self.nucleo.processar('Bom dia!')
        self.assertNotIn('TEIA: acho', self.canal.texto())


if __name__ == '__main__':
    unittest.main()
