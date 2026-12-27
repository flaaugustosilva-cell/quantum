"""T23: limpeza de texto compartilhada (tudo simulado, sem rede).

O que vai ao modelo e à tela passa por `limpeza_texto.py`. Estes testes provam
três coisas:

1. As três funções que alimentam o modelo (`limpar_paragrafos`,
   `limpar_para_modelo`, `caractere_perigoso`) ficaram IDÊNTICAS às antigas:
   os valores esperados (golden) abaixo foram gerados rodando as funções
   antigas (`web_search._limpar_resposta`, `compreensao.limpar_para_modelo` e
   `compreensao._caracteres_perigosos`, commit 5942e37, v1.14.9) sobre um
   corpus hostil. NÃO regenere o golden com o código novo.
2. As regras da `limpar_linha` e da `tem_invisiveis` (e a recusa de links
   disfarçados).
3. Ninguém voltou a copiar a limpeza: o módulo só importa `re` e
   `unicodedata`, o `autorizacao.py` continua com cópia própria e nenhum outro
   arquivo da raiz tem a sua.
"""

import ast
import os
import unicodedata
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import experiencias
import leitor_paginas
import limpeza_texto
import percepcao
import verifier
import web_search
from limpeza_texto import (
    caractere_perigoso,
    limpar_linha,
    limpar_para_modelo,
    limpar_paragrafos,
    limpar_resposta_chat,
    tem_invisiveis,
)

RAIZ = Path(__file__).resolve().parent.parent

# Valores gerados pelas funções ANTIGAS (commit 5942e37). Cada linha é
# (nome do caso, texto de entrada, [limite,] saída esperada [, contagem]).
GOLDEN_PARAGRAFOS = (
    ('csi_cor', 'a\x1b[31mb\x1b[0mc', 10, 'abc'),
    ('csi_cor', 'a\x1b[31mb\x1b[0mc', 50, 'abc'),
    ('csi_cor', 'a\x1b[31mb\x1b[0mc', 4000, 'abc'),
    ('csi_limpar_tela', 'x\x1b[2Jy', 10, 'xy'),
    ('csi_limpar_tela', 'x\x1b[2Jy', 50, 'xy'),
    ('csi_limpar_tela', 'x\x1b[2Jy', 4000, 'xy'),
    ('csi_privado', 'x\x1b[?25ly\x1b[38;5;196mz', 10, 'xyz'),
    ('csi_privado', 'x\x1b[?25ly\x1b[38;5;196mz', 50, 'xyz'),
    ('csi_privado', 'x\x1b[?25ly\x1b[38;5;196mz', 4000, 'xyz'),
    ('csi_intermediario', 'x\x1b[1 qy', 10, 'xy'),
    ('csi_intermediario', 'x\x1b[1 qy', 50, 'xy'),
    ('csi_intermediario', 'x\x1b[1 qy', 4000, 'xy'),
    ('osc_bel', 't\x1b]0;titulo falso\x07fim', 10, 'tfi'),
    ('osc_bel', 't\x1b]0;titulo falso\x07fim', 50, 'tfim'),
    ('osc_bel', 't\x1b]0;titulo falso\x07fim', 4000, 'tfim'),
    ('osc_st', 't\x1b]8;;http://x.test\x1b\\link\x1b]8;;\x1b\\fim', 10, 't'),
    ('osc_st', 't\x1b]8;;http://x.test\x1b\\link\x1b]8;;\x1b\\fim', 50, 'tlinkfim'),
    ('osc_st', 't\x1b]8;;http://x.test\x1b\\link\x1b]8;;\x1b\\fim', 4000, 'tlinkfim'),
    ('osc_sem_fim', 'antes \x1b]0;titulo sem terminador e sem fim', 10, 'antes'),
    ('osc_sem_fim', 'antes \x1b]0;titulo sem terminador e sem fim', 50, 'antes'),
    ('osc_sem_fim', 'antes \x1b]0;titulo sem terminador e sem fim', 4000, 'antes'),
    ('osc_sem_fim_com_esc', 'antes \x1b]0;abc\x1bdepois', 10, 'antes depo'),
    ('osc_sem_fim_com_esc', 'antes \x1b]0;abc\x1bdepois', 50, 'antes depois'),
    ('osc_sem_fim_com_esc', 'antes \x1b]0;abc\x1bdepois', 4000, 'antes depois'),
    ('esc_so_meio', 'a\x1bb', 10, 'a b'),
    ('esc_so_meio', 'a\x1bb', 50, 'a b'),
    ('esc_so_meio', 'a\x1bb', 4000, 'a b'),
    ('esc_so_fim', 'fim\x1b', 10, 'fim'),
    ('esc_so_fim', 'fim\x1b', 50, 'fim'),
    ('esc_so_fim', 'fim\x1b', 4000, 'fim'),
    ('csi_incompleto_fim', 'fim\x1b[31', 10, 'fim [31'),
    ('csi_incompleto_fim', 'fim\x1b[31', 50, 'fim [31'),
    ('csi_incompleto_fim', 'fim\x1b[31', 4000, 'fim [31'),
    ('nul', 'a\x00b', 10, 'a b'),
    ('nul', 'a\x00b', 50, 'a b'),
    ('nul', 'a\x00b', 4000, 'a b'),
    ('tab', 'a\tb\tc', 10, 'a b c'),
    ('tab', 'a\tb\tc', 50, 'a b c'),
    ('tab', 'a\tb\tc', 4000, 'a b c'),
    ('crlf', 'l1\r\nl2\rl3\nl4', 10, 'l1\nl2\nl3\nl'),
    ('crlf', 'l1\r\nl2\rl3\nl4', 50, 'l1\nl2\nl3\nl4'),
    ('crlf', 'l1\r\nl2\rl3\nl4', 4000, 'l1\nl2\nl3\nl4'),
    ('u2028_u2029', 'a\u2028b\u2029c', 10, 'a\nb\nc'),
    ('u2028_u2029', 'a\u2028b\u2029c', 50, 'a\nb\nc'),
    ('u2028_u2029', 'a\u2028b\u2029c', 4000, 'a\nb\nc'),
    ('zwsp', 'exa\u200bmple', 10, 'example'),
    ('zwsp', 'exa\u200bmple', 50, 'example'),
    ('zwsp', 'exa\u200bmple', 4000, 'example'),
    ('zwnj_zwj', 'a\u200cb\u200dc', 10, 'a\u200cb\u200dc'),
    ('zwnj_zwj', 'a\u200cb\u200dc', 50, 'a\u200cb\u200dc'),
    ('zwnj_zwj', 'a\u200cb\u200dc', 4000, 'a\u200cb\u200dc'),
    ('mulher_cientista', '\U0001f469\u200d\U0001f52c', 10, '\U0001f469\u200d\U0001f52c'),
    ('mulher_cientista', '\U0001f469\u200d\U0001f52c', 50, '\U0001f469\u200d\U0001f52c'),
    ('mulher_cientista', '\U0001f469\u200d\U0001f52c', 4000, '\U0001f469\u200d\U0001f52c'),
    ('rlo', 'abc\u202edef', 10, 'abcdef'),
    ('rlo', 'abc\u202edef', 50, 'abcdef'),
    ('rlo', 'abc\u202edef', 4000, 'abcdef'),
    ('bom', '\ufeffinicio', 10, 'inicio'),
    ('bom', '\ufeffinicio', 50, 'inicio'),
    ('bom', '\ufeffinicio', 4000, 'inicio'),
    ('hifen_suave', 'co\xadoperar', 10, 'cooperar'),
    ('hifen_suave', 'co\xadoperar', 50, 'cooperar'),
    ('hifen_suave', 'co\xadoperar', 4000, 'cooperar'),
    ('seletor_variacao', '\u2764\ufe0f ok', 10, '\u2764\ufe0f ok'),
    ('seletor_variacao', '\u2764\ufe0f ok', 50, '\u2764\ufe0f ok'),
    ('seletor_variacao', '\u2764\ufe0f ok', 4000, '\u2764\ufe0f ok'),
    ('seletor_variacao_sup', 'a\U000e0101b', 10, 'a\U000e0101b'),
    ('seletor_variacao_sup', 'a\U000e0101b', 50, 'a\U000e0101b'),
    ('seletor_variacao_sup', 'a\U000e0101b', 4000, 'a\U000e0101b'),
    ('tag_e0041', 'a\U000e0041b', 10, 'ab'),
    ('tag_e0041', 'a\U000e0041b', 50, 'ab'),
    ('tag_e0041', 'a\U000e0041b', 4000, 'ab'),
    ('uso_privado', 'a\ue000b', 10, 'a\ue000b'),
    ('uso_privado', 'a\ue000b', 50, 'a\ue000b'),
    ('uso_privado', 'a\ue000b', 4000, 'a\ue000b'),
    ('substituto_solto', 'a\ud800b', 10, 'a\ud800b'),
    ('substituto_solto', 'a\ud800b', 50, 'a\ud800b'),
    ('substituto_solto', 'a\ud800b', 4000, 'a\ud800b'),
    ('acentos_empilhados', 'a\u0301\u0301\u0301\u0301\u0301\u0301b', 10, 'a\u0301\u0301\u0301\u0301\u0301\u0301b'),
    ('acentos_empilhados', 'a\u0301\u0301\u0301\u0301\u0301\u0301b', 50, 'a\u0301\u0301\u0301\u0301\u0301\u0301b'),
    ('acentos_empilhados', 'a\u0301\u0301\u0301\u0301\u0301\u0301b', 4000, 'a\u0301\u0301\u0301\u0301\u0301\u0301b'),
    ('acentos_empilhados_dois', 'a\u0301\u0302b', 10, 'a\u0301\u0302b'),
    ('acentos_empilhados_dois', 'a\u0301\u0302b', 50, 'a\u0301\u0302b'),
    ('acentos_empilhados_dois', 'a\u0301\u0302b', 4000, 'a\u0301\u0302b'),
    ('letra_larga', '\uff21\uff22\uff23 \uff11\uff12', 10, '\uff21\uff22\uff23 \uff11\uff12'),
    ('letra_larga', '\uff21\uff22\uff23 \uff11\uff12', 50, '\uff21\uff22\uff23 \uff11\uff12'),
    ('letra_larga', '\uff21\uff22\uff23 \uff11\uff12', 4000, '\uff21\uff22\uff23 \uff11\uff12'),
    ('ligadura', 'o \ufb01m', 10, 'o \ufb01m'),
    ('ligadura', 'o \ufb01m', 50, 'o \ufb01m'),
    ('ligadura', 'o \ufb01m', 4000, 'o \ufb01m'),
    ('nbsp', 'a\xa0b\xa0\xa0c', 10, 'a b c'),
    ('nbsp', 'a\xa0b\xa0\xa0c', 50, 'a b c'),
    ('nbsp', 'a\xa0b\xa0\xa0c', 4000, 'a b c'),
    ('espaco_fino', 'a\u2009b\u3000c', 10, 'a b c'),
    ('espaco_fino', 'a\u2009b\u3000c', 50, 'a b c'),
    ('espaco_fino', 'a\u2009b\u3000c', 4000, 'a b c'),
    ('acao', 'a\xe7\xe3o', 10, 'a\xe7\xe3o'),
    ('acao', 'a\xe7\xe3o', 50, 'a\xe7\xe3o'),
    ('acao', 'a\xe7\xe3o', 4000, 'a\xe7\xe3o'),
    ('acao_decomposta', 'a\xe7a\u0303o', 10, 'a\xe7a\u0303o'),
    ('acao_decomposta', 'a\xe7a\u0303o', 50, 'a\xe7a\u0303o'),
    ('acao_decomposta', 'a\xe7a\u0303o', 4000, 'a\xe7a\u0303o'),
    ('a_til_decomposto', 'a\u0303 e e\u0301', 10, 'a\u0303 e e\u0301'),
    ('a_til_decomposto', 'a\u0303 e e\u0301', 50, 'a\u0303 e e\u0301'),
    ('a_til_decomposto', 'a\u0303 e e\u0301', 4000, 'a\u0303 e e\u0301'),
    ('vazio', '', 10, ''),
    ('vazio', '', 50, ''),
    ('vazio', '', 4000, ''),
    ('so_espacos', '   \t  ', 10, ''),
    ('so_espacos', '   \t  ', 50, ''),
    ('so_espacos', '   \t  ', 4000, ''),
    ('paragrafos', 'p1\n\n\n\np2\n  indentado\n- item\n\n', 10, 'p1\n\np2\nind'),
    ('paragrafos', 'p1\n\n\n\np2\n  indentado\n- item\n\n', 50, 'p1\n\np2\nindentado\n- item'),
    ('paragrafos', 'p1\n\n\n\np2\n  indentado\n- item\n\n', 4000, 'p1\n\np2\nindentado\n- item'),
    ('misto', 'In\xedcio \x1b[31mvermelho\x1b[0m\u200b\u202e fim\x07 do trecho.\x00\r\nlinha2', 10, 'In\xedcio ver'),
    ('misto', 'In\xedcio \x1b[31mvermelho\x1b[0m\u200b\u202e fim\x07 do trecho.\x00\r\nlinha2', 50, 'In\xedcio vermelho fim do trecho.\nlinha2'),
    ('misto', 'In\xedcio \x1b[31mvermelho\x1b[0m\u200b\u202e fim\x07 do trecho.\x00\r\nlinha2', 4000, 'In\xedcio vermelho fim do trecho.\nlinha2'),
    ('x_9_lim10', 'xxxxxxxxx', 10, 'xxxxxxxxx'),
    ('x_10_lim10', 'xxxxxxxxxx', 10, 'xxxxxxxxxx'),
    ('x_11_lim10', 'xxxxxxxxxxx', 10, 'xxxxxxxxxx'),
    ('x_20_lim10', 'xxxxxxxxxxxxxxxxxxxx', 10, 'xxxxxxxxxx'),
    ('x_25_lim10', 'xxxxxxxxxxxxxxxxxxxxxxxxx', 10, 'xxxxxxxxxx'),
    ('x_49_lim50', 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx', 50, 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'),
    ('x_50_lim50', 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx', 50, 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'),
    ('x_51_lim50', 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx', 50, 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'),
    ('x_100_lim50', 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx', 50, 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'),
    ('x_105_lim50', 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx', 50, 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'),
    ('corte_no_meio_do_escape', 'ab\x1b[31mcccccccccc', 4, 'abc'),
)

GOLDEN_PARA_MODELO = (
    ('csi_cor', 'a\x1b[31mb\x1b[0mc', 'a\x1b[31mb\x1b[0mc', 0),
    ('csi_limpar_tela', 'x\x1b[2Jy', 'x\x1b[2Jy', 0),
    ('csi_privado', 'x\x1b[?25ly\x1b[38;5;196mz', 'x\x1b[?25ly\x1b[38;5;196mz', 0),
    ('csi_intermediario', 'x\x1b[1 qy', 'x\x1b[1 qy', 0),
    ('osc_bel', 't\x1b]0;titulo falso\x07fim', 't\x1b]0;titulo falso\x07fim', 0),
    ('osc_st', 't\x1b]8;;http://x.test\x1b\\link\x1b]8;;\x1b\\fim', 't\x1b]8;;http://x.test\x1b\\link\x1b]8;;\x1b\\fim', 0),
    ('osc_sem_fim', 'antes \x1b]0;titulo sem terminador e sem fim', 'antes \x1b]0;titulo sem terminador e sem fim', 0),
    ('osc_sem_fim_com_esc', 'antes \x1b]0;abc\x1bdepois', 'antes \x1b]0;abc\x1bdepois', 0),
    ('esc_so_meio', 'a\x1bb', 'a\x1bb', 0),
    ('esc_so_fim', 'fim\x1b', 'fim\x1b', 0),
    ('csi_incompleto_fim', 'fim\x1b[31', 'fim\x1b[31', 0),
    ('nul', 'a\x00b', 'a\x00b', 0),
    ('tab', 'a\tb\tc', 'a\tb\tc', 0),
    ('crlf', 'l1\r\nl2\rl3\nl4', 'l1\r\nl2\rl3\nl4', 0),
    ('u2028_u2029', 'a\u2028b\u2029c', 'a\u2028b\u2029c', 0),
    ('zwsp', 'exa\u200bmple', 'example', 1),
    ('zwnj_zwj', 'a\u200cb\u200dc', 'abc', 2),
    ('mulher_cientista', '\U0001f469\u200d\U0001f52c', '\U0001f469\U0001f52c', 1),
    ('rlo', 'abc\u202edef', 'abcdef', 1),
    ('bom', '\ufeffinicio', 'inicio', 1),
    ('hifen_suave', 'co\xadoperar', 'cooperar', 1),
    ('seletor_variacao', '\u2764\ufe0f ok', '\u2764 ok', 1),
    ('seletor_variacao_sup', 'a\U000e0101b', 'ab', 1),
    ('tag_e0041', 'a\U000e0041b', 'ab', 1),
    ('uso_privado', 'a\ue000b', 'ab', 1),
    ('substituto_solto', 'a\ud800b', 'ab', 1),
    ('acentos_empilhados', 'a\u0301\u0301\u0301\u0301\u0301\u0301b', '\xe1\u0301\u0301b', 3),
    ('acentos_empilhados_dois', 'a\u0301\u0302b', '\xe1\u0302b', 0),
    ('letra_larga', '\uff21\uff22\uff23 \uff11\uff12', 'ABC 12', 0),
    ('ligadura', 'o \ufb01m', 'o fim', 0),
    ('nbsp', 'a\xa0b\xa0\xa0c', 'a b  c', 0),
    ('espaco_fino', 'a\u2009b\u3000c', 'a b c', 0),
    ('acao', 'a\xe7\xe3o', 'a\xe7\xe3o', 0),
    ('acao_decomposta', 'a\xe7a\u0303o', 'a\xe7\xe3o', 0),
    ('a_til_decomposto', 'a\u0303 e e\u0301', '\xe3 e \xe9', 0),
    ('vazio', '', '', 0),
    ('so_espacos', '   \t  ', '   \t  ', 0),
    ('paragrafos', 'p1\n\n\n\np2\n  indentado\n- item\n\n', 'p1\n\n\n\np2\n  indentado\n- item\n\n', 0),
    ('misto', 'In\xedcio \x1b[31mvermelho\x1b[0m\u200b\u202e fim\x07 do trecho.\x00\r\nlinha2', 'In\xedcio \x1b[31mvermelho\x1b[0m fim\x07 do trecho.\x00\r\nlinha2', 2),
    ('x_9_lim10', 'xxxxxxxxx', 'xxxxxxxxx', 0),
    ('x_10_lim10', 'xxxxxxxxxx', 'xxxxxxxxxx', 0),
    ('x_11_lim10', 'xxxxxxxxxxx', 'xxxxxxxxxxx', 0),
    ('x_20_lim10', 'xxxxxxxxxxxxxxxxxxxx', 'xxxxxxxxxxxxxxxxxxxx', 0),
    ('x_25_lim10', 'xxxxxxxxxxxxxxxxxxxxxxxxx', 'xxxxxxxxxxxxxxxxxxxxxxxxx', 0),
    ('x_49_lim50', 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx', 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx', 0),
    ('x_50_lim50', 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx', 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx', 0),
    ('x_51_lim50', 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx', 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx', 0),
    ('x_100_lim50', 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx', 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx', 0),
    ('x_105_lim50', 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx', 'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx', 0),
    ('corte_no_meio_do_escape', 'ab\x1b[31mcccccccccc', 'ab\x1b[31mcccccccccc', 0),
)

GOLDEN_PERIGOSO = (
    ('a', False),
    ('Z', False),
    ('0', False),
    (' ', False),
    ('\n', True),
    ('\r', True),
    ('\t', True),
    ('\x00', True),
    ('\x07', True),
    ('\x1b', True),
    ('\x7f', True),
    ('\x9f', True),
    ('\xa0', False),
    ('\xad', True),
    ('\xe9', False),
    ('\xe7', False),
    ('\xe3', False),
    ('\u0301', False),
    ('\u200b', True),
    ('\u200c', True),
    ('\u200d', True),
    ('\u200e', True),
    ('\u200f', True),
    ('\u2028', False),
    ('\u2029', False),
    ('\u202a', True),
    ('\u202e', True),
    ('\u2060', True),
    ('\u2066', True),
    ('\u2069', True),
    ('\ufeff', True),
    ('\ufe00', True),
    ('\ufe0f', True),
    ('\ufe10', False),
    ('\U000e0041', True),
    ('\U000e0100', True),
    ('\U000e01ef', True),
    ('\U000e01f0', False),
    ('\ue000', False),
    ('\ud800', False),
    ('\U0001f469', False),
    ('\uff21', False),
    ('\ufb01', False),
    ('\u2026', False),
    ('\u2014', False),
    ('\u3000', False),
)


class TestGoldenDoQueVaiAoModelo(unittest.TestCase):
    """O que chega à tela e ao modelo não mudou nem um byte."""

    def test_o_golden_nao_esta_vazio(self):
        self.assertGreaterEqual(len(GOLDEN_PARAGRAFOS), 100)
        self.assertGreaterEqual(len(GOLDEN_PARA_MODELO), 40)
        self.assertGreaterEqual(len(GOLDEN_PERIGOSO), 40)
        self.assertIn(True, {esperado for _, esperado in GOLDEN_PERIGOSO})
        self.assertIn(False, {esperado for _, esperado in GOLDEN_PERIGOSO})

    def test_limpar_paragrafos_igual_a_antiga(self):
        for nome, texto, limite, esperado in GOLDEN_PARAGRAFOS:
            with self.subTest(caso=nome, limite=limite):
                self.assertEqual(limpar_paragrafos(texto, limite), esperado)

    def test_limpar_para_modelo_igual_a_antiga(self):
        for nome, texto, esperado, removidos in GOLDEN_PARA_MODELO:
            with self.subTest(caso=nome):
                self.assertEqual(limpar_para_modelo(texto), (esperado, removidos))

    def test_caractere_perigoso_igual_a_antigo(self):
        for caractere, esperado in GOLDEN_PERIGOSO:
            with self.subTest(caractere=ascii(caractere)):
                self.assertIs(caractere_perigoso(caractere), esperado)

    def test_o_corpus_cobre_os_casos_hostis_do_desenho(self):
        # Se alguém apagar casos do golden, este teste avisa.
        nomes = {nome for nome, *_ in GOLDEN_PARAGRAFOS}
        obrigatorios = {
            "csi_cor", "osc_bel", "osc_st", "osc_sem_fim", "esc_so_meio",
            "nul", "tab", "crlf", "u2028_u2029", "zwsp", "mulher_cientista",
            "rlo", "bom", "hifen_suave", "seletor_variacao", "tag_e0041",
            "uso_privado", "substituto_solto", "acentos_empilhados",
            "letra_larga", "nbsp", "acao",
        }
        self.assertEqual(obrigatorios - nomes, set())
        self.assertTrue(any(n.startswith("x_") for n in nomes))  # limites


class TestLimparParaModelo(unittest.TestCase):
    """Os dois testes que eram do test_t21, agora no módulo novo."""

    def test_limpeza_remove_invisiveis_conta_e_limita_marcas_combinadas(self):
        texto = (
            "ｉｇｎｏｒｅ\u200b 9️\U000E0100"
            "á̈̀x́̈̀"
        )
        limpo, removidos = limpar_para_modelo(texto)
        self.assertEqual(limpo, "ignore 9á̈̀x́̈")
        self.assertEqual(removidos, 5)

    def test_limpeza_remove_surrogate_solto_sem_quebrar(self):
        limpo, removidos = limpar_para_modelo("a\ud800b")
        self.assertEqual(limpo, "ab")
        self.assertEqual(removidos, 1)

    def test_main_usa_a_funcao_do_modulo_novo(self):
        import main

        self.assertIs(main.limpar_para_modelo, limpar_para_modelo)


class TestLimparLinha(unittest.TestCase):
    def test_remove_sequencias_de_escape_inteiras(self):
        casos = {
            "a\x1b[31mb\x1b[0mc": "abc",
            "x\x1b[2Jy": "xy",
            "t\x1b]0;titulo falso\x07fim": "tfim",
            "t\x1b]8;;http://x.test\x1b\\link\x1b]8;;\x1b\\fim": "tlinkfim",
            "antes \x1b]0;titulo sem terminador": "antes",
        }
        for texto, esperado in casos.items():
            with self.subTest(texto=ascii(texto)):
                self.assertEqual(limpar_linha(texto, 200), esperado)

    def test_esc_solto_e_controles_viram_espaco(self):
        casos = {
            "a\x1bb": "a b",
            "a\x00b": "a b",
            "a\tb\tc": "a b c",
            "l1\r\nl2\rl3\nl4": "l1 l2 l3 l4",
            "a\u2028b\u2029c": "a b c",
        }
        for texto, esperado in casos.items():
            with self.subTest(texto=ascii(texto)):
                self.assertEqual(limpar_linha(texto, 200), esperado)

    def test_formatacao_invisivel_some_sem_colar_nem_separar(self):
        casos = {
            "exa\u200bmple": "example",  # ZWSP
            "abc\u202edef": "abcdef",  # RLO
            "\ufeffinicio": "inicio",  # BOM
            "co\u00adoperar": "cooperar",  # hífen suave
            "a\U000E0041b": "ab",  # caractere de tag
        }
        for texto, esperado in casos.items():
            with self.subTest(texto=ascii(texto)):
                self.assertEqual(limpar_linha(texto, 200), esperado)

    def test_juntores_ficam(self):
        self.assertEqual(limpeza_texto.JUNTORES, frozenset({"\u200c", "\u200d"}))
        mulher_cientista = "\U0001F469\u200d\U0001F52C"
        self.assertEqual(limpar_linha(mulher_cientista, 50), mulher_cientista)
        self.assertEqual(limpar_linha("a\u200cb\u200dc", 50), "a\u200cb\u200dc")

    def test_junta_espacos_e_tira_as_pontas(self):
        self.assertEqual(limpar_linha("  a   b  ", 50), "a b")
        self.assertEqual(limpar_linha("a b  c", 50), "a b c")
        self.assertEqual(limpar_linha("   \t  ", 50), "")
        self.assertEqual(limpar_linha("", 50), "")

    def test_nao_mexe_em_acentos_nem_em_texto_comum(self):
        self.assertEqual(limpar_linha("ação", 50), "ação")
        self.assertEqual(limpar_linha("ã e é", 50), "ã e é")

    def test_aceita_o_que_nao_e_texto(self):
        self.assertEqual(limpar_linha(12345, 50), "12345")
        self.assertEqual(limpar_linha(None, 50), "None")

    def test_corta_no_limite(self):
        for limite in (10, 50):
            with self.subTest(limite=limite):
                self.assertEqual(limpar_linha("x" * (limite - 1), limite), "x" * (limite - 1))
                self.assertEqual(limpar_linha("x" * limite, limite), "x" * limite)
                self.assertEqual(limpar_linha("x" * (limite + 1), limite), "x" * limite)
                self.assertEqual(limpar_linha("x" * 500, limite), "x" * limite)

    def test_le_so_o_dobro_do_limite(self):
        # O escape que começa depois de limite*2 caracteres nem é lido.
        texto = "a" * 20 + "\x1b[31m"
        self.assertEqual(limpar_linha(texto, 10), "a" * 10)

    def test_escape_cortado_pelo_limite_nao_deixa_esc(self):
        limpo = limpar_linha("ab\x1b[31m" + "c" * 10, 4)
        self.assertNotIn("\x1b", limpo)
        self.assertLessEqual(len(limpo), 4)

    def test_reticencias_so_quando_passa_do_limite(self):
        self.assertEqual(limpar_linha("x" * 9, 10, reticencias=True), "x" * 9)
        self.assertEqual(limpar_linha("x" * 10, 10, reticencias=True), "x" * 10)
        passou = limpar_linha("x" * 11, 10, reticencias=True)
        self.assertEqual(passou, "x" * 9 + "…")
        self.assertEqual(len(passou), 10)
        self.assertEqual(limpar_linha("x" * 500, 10, reticencias=True), "x" * 9 + "…")

    def test_sem_reticencias_por_padrao(self):
        self.assertNotIn("…", limpar_linha("x" * 500, 10))

    def test_saida_nunca_tem_esc_controle_ou_invisivel_fora_os_juntores(self):
        for nome, texto, *_ in GOLDEN_PARAGRAFOS:
            with self.subTest(caso=nome):
                limpo = limpar_linha(texto, 4000)
                for caractere in limpo:
                    self.assertNotEqual(caractere, "\x1b")
                    categoria = unicodedata.category(caractere)
                    if categoria in {"Cc", "Cf"}:
                        self.assertIn(caractere, limpeza_texto.JUNTORES)

    def test_e_idempotente(self):
        for nome, texto, *_ in GOLDEN_PARAGRAFOS:
            with self.subTest(caso=nome):
                uma_vez = limpar_linha(texto, 4000)
                self.assertEqual(limpar_linha(uma_vez, 4000), uma_vez)


class TestTemInvisiveis(unittest.TestCase):
    def test_detecta_controle_formatacao_e_espaco(self):
        for texto in (
            "exa\u200bmple",  # ZWSP (Cf)
            "a\u200db",  # juntor (Cf)
            "abc\u202edef",  # RLO (Cf)
            "\ufeffx",  # BOM (Cf)
            "a\u00adb",  # hífen suave (Cf)
            "a\x00b",  # NUL (Cc)
            "a\x1bb",  # ESC (Cc)
            "a\tb",  # TAB (Cc)
            "a\nb",  # quebra de linha (Cc)
            "a b",  # espaço
            "a b",  # NBSP
            "a\u2028b",  # separador de linha
            "a　b",  # espaço ideográfico
            " ",
        ):
            with self.subTest(texto=ascii(texto)):
                self.assertTrue(tem_invisiveis(texto))

    def test_texto_limpo_passa(self):
        for texto in (
            "",
            "https://exemplo.test/a?b=1#c",
            "ação",
            "á",
            "\U0001F469",
            "x" * 3000,
        ):
            with self.subTest(texto=ascii(texto)[:40]):
                self.assertFalse(tem_invisiveis(texto))

    def test_aceita_o_que_nao_e_texto(self):
        self.assertFalse(tem_invisiveis(12345))


class TestLinks(unittest.TestCase):
    """Link com invisível é RECUSADO, nunca "consertado" e aceito."""

    def test_link_normal_e_devolvido_exatamente_como_veio(self):
        for url in (
            "https://x.test/a",
            "http://x.test",
            "https://exemplo.test/a?b=1&c=%C3%A7#f",
            "HTTPS://Exemplo.test/B",
        ):
            with self.subTest(url=url):
                self.assertEqual(web_search._url_http_segura(url), url)

    def test_aparar_as_pontas_e_aceito(self):
        self.assertEqual(
            web_search._url_http_segura(" https://x.test/a "), "https://x.test/a"
        )
        self.assertEqual(
            web_search._url_http_segura("\thttps://x.test/a\n"), "https://x.test/a"
        )

    def test_host_com_zwsp_e_recusado(self):
        self.assertIsNone(web_search._url_http_segura("https://exa\u200bmple.com/"))
        self.assertIsNone(web_search._url_http_segura("https://\u200bexample.com/"))

    def test_caminho_com_zwsp_e_recusado(self):
        self.assertIsNone(web_search._url_http_segura("https://x.test/a\u200bb"))
        self.assertIsNone(web_search._url_http_segura("https://x.test/a?b=1\u200b"))

    def test_outros_invisiveis_e_controles_no_link_sao_recusados(self):
        for url in (
            "https://x.test/\u202eabc",  # RLO
            "https://x.test/a\u00adb",  # hífen suave
            "https://x.test/a\ufeffb",  # BOM
            "https://x.test/a\u200db",  # juntor
            "https://x.test/\x1b[31m",  # escape de terminal
            "https://x.test/a\x00b",  # NUL
            "https://x.test/a\tb",  # TAB no meio
            "https://x.test/a b",  # espaço no meio
            "https://x.test/a b",  # NBSP no meio
            "https://x.test/a\u2028b",  # separador de linha
            "https://x.test\u200b",  # invisível no fim (não é "ponta" aparável)
        ):
            with self.subTest(url=ascii(url)):
                self.assertIsNone(web_search._url_http_segura(url))

    def test_esquema_e_formato_continuam_checados(self):
        for url in (
            None,
            123,
            "",
            "   ",
            "ftp://x.test/a",
            "javascript:alert(1)",
            "https://",
            "https:///a",
            "x.test/a",
            "https://x.test/" + "a" * 2100,
        ):
            with self.subTest(url=ascii(url)[:40]):
                self.assertIsNone(web_search._url_http_segura(url))

    def test_leitor_recusa_link_com_invisivel(self):
        for url in (
            "https://exa\u200bmple.com/",
            "https://x.test/a\u200bb",
            "https://x.test/\u202eabc",
        ):
            with self.subTest(url=ascii(url)):
                link, erro = leitor_paginas.validar_link(url)
                self.assertIsNone(link)
                self.assertIn("Link inválido", erro)

    def test_leitor_aceita_link_normal(self):
        link, erro = leitor_paginas.validar_link("https://x.test/a")
        self.assertEqual(link, "https://x.test/a")
        self.assertIsNone(erro)

    def test_pesquisa_tavily_descarta_link_disfarcado_e_apara_as_pontas(self):
        resultados = [
            {"title": "Host", "url": "https://exa\u200bmple.com/a", "content": "a"},
            {"title": "Caminho", "url": "https://exemplo.test/a\u200bb", "content": "b"},
            {"title": "Bidi", "url": "https://exemplo.test/\u202eabc", "content": "c"},
            {"title": "Espaço", "url": "https://exemplo.test/a b", "content": "d"},
            {
                "title": "\x1b]0;falso\x07Título\u200b limpo",
                "url": " https://exemplo.test/ok ",
                "content": "e",
            },
        ]
        resposta = Mock()
        resposta.status_code = 200
        resposta.json.return_value = {"answer": "x", "results": resultados}
        post = Mock(return_value=resposta)
        with patch.dict(os.environ, {"TAVILY_API_KEY": "tvly-CHAVE-FALSA-DE-TESTE"}):
            resultado = web_search.pesquisar_web(Mock(), "pergunta", post=post)

        self.assertEqual(
            resultado["sources"],
            [{"url": "https://exemplo.test/ok", "title": "Título limpo"}],
        )


class TestMudancasVisiveisSoComTextoHostil(unittest.TestCase):
    """Texto comum sai igual; só o hostil muda (desenho da T23, item 6)."""

    def test_nome_de_processo_comum_nao_muda(self):
        self.assertEqual(percepcao._nome_limpo("ollama.exe"), "ollama.exe")
        self.assertEqual(percepcao._nome_limpo("Code - Insiders"), "Code - Insiders")

    def test_nome_de_processo_sem_escape_inteiro(self):
        self.assertEqual(percepcao._nome_limpo("\x1b[31mvermelho\x1b[0m"), "vermelho")
        self.assertEqual(percepcao._nome_limpo("a\x1b]0;falso\x07b"), "ab")

    def test_nome_de_processo_vazio_ou_so_invisivel_vira_interrogacao(self):
        for nome in (None, "", "   ", "\u200b\u200b", "\x1b[31m"):
            with self.subTest(nome=ascii(nome)):
                self.assertEqual(percepcao._nome_limpo(nome), "?")

    def test_nome_de_processo_respeita_o_limite_e_preserva_juntor(self):
        self.assertEqual(
            len(percepcao._nome_limpo("x" * 500)), percepcao.MAX_TAMANHO_NOME
        )
        self.assertEqual(
            percepcao._nome_limpo("\U0001F469\u200d\U0001F52C"),
            "\U0001F469\u200d\U0001F52C",
        )

    def test_experiencia_sem_escape_inteiro_e_com_reticencias(self):
        self.assertEqual(
            experiencias._texto_seguro("a\x1b[31mb\x1b[0mc"), "abc"
        )
        self.assertEqual(experiencias._texto_seguro("a\u200bb"), "ab")
        self.assertEqual(
            experiencias._texto_seguro("\U0001F469\u200d\U0001F52C"),
            "\U0001F469\u200d\U0001F52C",
        )
        longo = experiencias._texto_seguro("x" * 5000)
        self.assertEqual(len(longo), experiencias.MAX_TAMANHO_CAMPO)
        self.assertTrue(longo.endswith("…"))
        self.assertEqual(experiencias._texto_seguro("x" * 20, 20), "x" * 20)

    def test_experiencia_mascara_antes_de_limpar(self):
        with patch.dict(os.environ, {"GROQ_API_KEY": "gsk_chave_falsa_de_teste_123"}):
            texto = experiencias.mascarar_texto(
                "\x1b[31musei GROQ_API_KEY=gsk_chave_falsa_de_teste_123"
            )
            seguro = experiencias._texto_seguro(texto)
        self.assertEqual(seguro, "usei GROQ_API_KEY=***")

    def test_verificador_nao_cola_palavras(self):
        self.assertEqual(verifier._sanitizar_campo("Aviso\x1b[31m vermelho\n\u202efim"), "Aviso vermelho fim")
        self.assertEqual(verifier._sanitizar_campo("x\x07y"), "x y")
        self.assertEqual(verifier._sanitizar_campo("c\r\nf"), "c f")
        self.assertEqual(verifier._sanitizar_campo("e\x1b[2Jf"), "ef")

    def test_verificador_mantem_texto_comum_e_o_limite(self):
        self.assertEqual(verifier._sanitizar_campo("Isto está correto."), "Isto está correto.")
        self.assertEqual(
            len(verifier._sanitizar_campo("r" * 100_000)), verifier._LIMITE_CAMPO_TEXTO
        )

    def test_titulo_da_pesquisa_web_usa_a_mesma_limpeza(self):
        self.assertEqual(
            limpar_linha("\x1b[2JTítulo\x1b]8;;http://x\x07", web_search.MAX_SOURCE_TITLE_LENGTH),
            "Título",
        )


def _arquivos_da_raiz():
    return sorted(RAIZ.glob("*.py"))


def _ler(caminho):
    # utf-8-sig: o main.py começa com BOM
    return caminho.read_text(encoding="utf-8-sig")


def _modulos_importados(caminho):
    modulos = set()
    for no in ast.walk(ast.parse(_ler(caminho))):
        if isinstance(no, ast.Import):
            modulos.update(alias.name.split(".")[0] for alias in no.names)
        elif isinstance(no, ast.ImportFrom) and no.module:
            modulos.add(no.module.split(".")[0])
    return modulos


# Os dois únicos arquivos que podem ter a regra de limpeza escrita neles:
# o módulo compartilhado e o portão (cópia própria de propósito).
COM_COPIA_PROPRIA = {"limpeza_texto.py", "autorizacao.py"}


def _copia_da_limpeza(codigo_fonte):
    """Motivo (ou None) se o código tem uma cópia da limpeza de terminal/Cc+Cf.

    Procura (1) texto de escape de terminal (`\\x1b`) escrito em qualquer
    constante de texto e (2) um conjunto, tupla ou lista com "Cc" e "Cf"
    juntos. Conjuntos como {"Cf", "Co", "Cn", "Cs"} (usados pelo
    `compreensao.py` em outra regra) não contam.
    """
    for no in ast.walk(ast.parse(codigo_fonte)):
        if isinstance(no, ast.Constant) and isinstance(no.value, str):
            if "\x1b" in no.value or "\\x1b" in no.value:
                return "tem escape de terminal (\\x1b) escrito no código"
        if isinstance(no, (ast.Set, ast.Tuple, ast.List)):
            valores = {
                item.value
                for item in no.elts
                if isinstance(item, ast.Constant) and isinstance(item.value, str)
            }
            if {"Cc", "Cf"} <= valores:
                return 'tem um conjunto com "Cc" e "Cf"'
    return None


class TestLimparRespostaChat(unittest.TestCase):
    """Limpeza da resposta do modelo antes de ir à tela (sem achatar recuo)."""

    CODIGO = (
        "Veja:\n\n"
        "```python\n"
        "def f(x):\n"
        "    if x:\n"
        "        return 1\n"
        "\treturn 2\n"
        "```\n\n"
        "- item um\n"
        "  - subitem com recuo\n"
        "    - sub-subitem\n"
        "\n\n"
        "Fim  com  dois  espaços.  \n"
    )

    def test_texto_limpo_sai_identico_sem_achatar_nada(self):
        self.assertEqual(limpar_resposta_chat(self.CODIGO), self.CODIGO)

    def test_as_outras_funcoes_achatam_e_esta_nao(self):
        # Prova de que a função nova é necessária: as antigas estragam o recuo.
        self.assertNotEqual(limpar_paragrafos(self.CODIGO, 10000), self.CODIGO)
        self.assertNotEqual(limpar_linha(self.CODIGO, 10000), self.CODIGO)
        self.assertEqual(limpar_resposta_chat(self.CODIGO), self.CODIGO)

    def test_acentos_emoji_composto_e_simbolos_continuam(self):
        texto = "Ação: São Paulo ✓ ⚠ 𝛼 👨\u200d👩\u200d👧 ❤\ufe0f e نشانه\u200cها"
        self.assertEqual(limpar_resposta_chat(texto), texto)

    def test_escapes_de_terminal_somem_inteiros(self):
        casos = {
            "csi_cor": ("a\x1b[31mb\x1b[0mc", "abc"),
            "csi_limpar_tela": ("x\x1b[2J\x1b[Hy", "xy"),
            "osc_bel": ("a\x1b]0;titulo falso\x07b", "ab"),
            "osc_st": ("a\x1b]8;;http://x.example\x1b\\link\x1b]8;;\x1b\\b", "alinkb"),
            "dcs": ("a\x1bPq#0;2;0\x1b\\b", "ab"),
            "apc": ("a\x1b_dados\x1b\\b", "ab"),
            "esc_solto": ("a\x1bb", "ab"),
        }
        for nome, (entrada, esperado) in casos.items():
            with self.subTest(caso=nome):
                saida = limpar_resposta_chat(entrada)
                self.assertEqual(saida, esperado)
                self.assertNotIn("\x1b", saida)

    def test_osc_sem_terminador_nao_engole_as_linhas_seguintes(self):
        saida = limpar_resposta_chat("antes\x1b]0;titulo sem fim\nlinha dois\n    linha tres")
        self.assertEqual(saida, "antes\nlinha dois\n    linha tres")

    def test_controles_somem_e_so_quebra_de_linha_e_tab_ficam(self):
        entrada = "a\x00b\x07c\x08d\x7fe\x80f\x8dg\tj\nk"
        self.assertEqual(limpar_resposta_chat(entrada), "abcdefg\tj\nk")

    def test_retorno_de_carro_vira_quebra_de_linha(self):
        # Um \r sozinho faria o terminal reescrever a linha (texto falso).
        self.assertEqual(limpar_resposta_chat("ok\rfalso\r\nfim"), "ok\nfalso\nfim")
        self.assertEqual(limpar_resposta_chat("a\u2028b\u2029c"), "a\nb\nc")

    def test_invisiveis_e_controles_de_direcao_somem(self):
        entrada = "a\u200bb\ufeffc\u202ed\u2066e\u2069f\u00adg"
        self.assertEqual(limpar_resposta_chat(entrada), "abcdefg")

    def test_nao_corta_o_tamanho_e_aceita_nao_texto(self):
        longo = "linha de código\n" * 5000
        self.assertEqual(limpar_resposta_chat(longo), longo)
        self.assertEqual(limpar_resposta_chat(123), "123")
        self.assertEqual(limpar_resposta_chat(""), "")

    def test_nada_de_controle_sobra_numa_entrada_hostil(self):
        entrada = "".join(chr(c) for c in range(0x20)) + "".join(
            chr(c) for c in range(0x7F, 0xA0)
        ) + "\x1b[31mtexto\x1b]0;x\x07"
        saida = limpar_resposta_chat(entrada)
        for caractere in saida:
            if caractere in "\n\t":
                continue
            self.assertNotEqual(unicodedata.category(caractere), "Cc", repr(caractere))
        self.assertIn("texto", saida)

    def test_escapes_de_8_bits_somem_inteiros(self):
        casos = {
            "csi_8bits": ("a\x9b31mb", "ab"),
            "osc_8bits_com_st_8bits": ("a\x9d0;tit\x9cb", "ab"),
            "osc_st_8bits_nao_apaga_o_resto": (
                "texto \x1b]8;;http://x\x9clink\x1b]8;;\x9c resto",
                "texto link resto",
            ),
        }
        for nome, (entrada, esperado) in casos.items():
            with self.subTest(caso=nome):
                self.assertEqual(limpar_resposta_chat(entrada), esperado)

    def test_surrogate_solto_e_uso_privado_somem_e_o_print_nao_quebra(self):
        # Um surrogate solto (ex.: "\\ud800" vindo de um JSON) derruba o print.
        for entrada in ("a\ud800b", "a\udfffb", "a\ue000b", "a\U000f0000b"):
            with self.subTest(entrada=entrada):
                saida = limpar_resposta_chat(entrada)
                self.assertEqual(saida, "ab")
                saida.encode("utf-8")  # não pode levantar UnicodeEncodeError

    def test_separadores_de_linha_viram_quebra_e_nao_colam_palavras(self):
        self.assertEqual(limpar_resposta_chat("a\x85b\x0bc\x0cd"), "a\nb\nc\nd")

    def test_nada_de_controle_nem_invisivel_sobra_numa_entrada_hostil_ampla(self):
        entrada = "".join(chr(c) for c in range(0x110000) if c < 0x3000 or c > 0xD7FF)
        saida = limpar_resposta_chat(entrada)
        for caractere in saida:
            if caractere in "\n\t" or caractere in limpeza_texto.JUNTORES:
                continue
            self.assertNotIn(
                unicodedata.category(caractere), {"Cc", "Cf", "Cs", "Co", "Cn"},
                hex(ord(caractere)),
            )
        saida.encode("utf-8")


class TestSemCopiasDaLimpeza(unittest.TestCase):
    def test_limpeza_texto_importa_so_re_e_unicodedata(self):
        self.assertEqual(
            _modulos_importados(RAIZ / "limpeza_texto.py"), {"re", "unicodedata"}
        )

    def test_autorizacao_nao_importa_limpeza_texto(self):
        modulos = _modulos_importados(RAIZ / "autorizacao.py")
        self.assertNotIn("limpeza_texto", modulos)

    def test_autorizacao_mantem_a_copia_propria(self):
        # A cópia é de propósito: o portão não depende de outro módulo.
        self.assertIsNotNone(_copia_da_limpeza(_ler(RAIZ / "autorizacao.py")))

    def test_nenhum_outro_arquivo_da_raiz_tem_copia(self):
        arquivos = _arquivos_da_raiz()
        self.assertGreater(len(arquivos), 10)  # a varredura achou os arquivos
        for caminho in arquivos:
            if caminho.name in COM_COPIA_PROPRIA:
                continue
            with self.subTest(arquivo=caminho.name):
                self.assertIsNone(
                    _copia_da_limpeza(_ler(caminho)),
                    f"{caminho.name} tem uma cópia da limpeza: importe "
                    "de limpeza_texto.py em vez de copiar.",
                )

    def test_a_varredura_enxerga_os_modulos_que_usam_a_limpeza(self):
        nomes = {c.name for c in _arquivos_da_raiz()}
        self.assertTrue(
            {"web_search.py", "compreensao.py", "verifier.py", "percepcao.py",
             "experiencias.py", "fontes_cientificas.py", "leitor_paginas.py",
             "main.py"} <= nomes
        )

    def test_o_guarda_reconhece_copias_e_nao_da_falso_positivo(self):
        # Controles: o guarda não pode ser um teste que nunca falha.
        com_copia = (
            'import re\nP = re.compile(r"\\x1b\\[[0-?]*[ -/]*[@-~]")\n',
            'import re\nP = re.compile("\\x1b\\\\[")\n',
            'X = {"Cc", "Cf"}\n',
            'X = ("Cf", "Cc")\n',
            'import unicodedata\nok = unicodedata.category(c) in {"Cc", "Cf", "Zs"}\n',
        )
        for codigo in com_copia:
            with self.subTest(codigo=codigo):
                self.assertIsNotNone(_copia_da_limpeza(codigo))
        sem_copia = (
            'X = {"Cf", "Co", "Cn", "Cs"}\n',
            'X = {"Cc"}\n',
            'texto = "Cc e Cf são categorias"\n',
            "import re\nP = re.compile(r'\\bpip\\s+install\\b')\n",
        )
        for codigo in sem_copia:
            with self.subTest(codigo=codigo):
                self.assertIsNone(_copia_da_limpeza(codigo))

    def test_modulos_que_usam_a_limpeza_importam_de_limpeza_texto(self):
        esperados = {
            "web_search.py": {"limpar_linha", "limpar_paragrafos", "tem_invisiveis"},
            "fontes_cientificas.py": {"limpar_linha", "limpar_paragrafos"},
            "leitor_paginas.py": {"limpar_paragrafos"},
            "verifier.py": {"limpar_linha"},
            "percepcao.py": {"limpar_linha"},
            "experiencias.py": {"limpar_linha"},
            "compreensao.py": {"PADRAO_ESCAPE_TERMINAL", "caractere_perigoso"},
            "main.py": {"limpar_linha", "limpar_para_modelo", "limpar_resposta_chat", "tem_invisiveis"},
        }
        for nome, funcoes in esperados.items():
            with self.subTest(arquivo=nome):
                importados = set()
                for no in ast.walk(ast.parse(_ler(RAIZ / nome))):
                    if isinstance(no, ast.ImportFrom) and no.module == "limpeza_texto":
                        importados.update(alias.name for alias in no.names)
                self.assertEqual(importados, funcoes)


if __name__ == "__main__":
    unittest.main()
