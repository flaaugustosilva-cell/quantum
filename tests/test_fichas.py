"""Referência calculada na 150c6bd antes de mover as tabelas. Sem chamar modelos."""
import hashlib
import unittest

import botoes_janela
import comandos
import main
import planejador
import sugestao_frase


def resumo(texto):
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def referencias():
    pedido = "Pesquise sobre a água e a Lua."
    return {
        "planejador": resumo(planejador.montar_prompt(pedido)),
        "melhorar": resumo(sugestao_frase.montar_prompt(pedido)),
        "catalogo": resumo(repr(tuple(planejador.CATALOGO.items()))),
        "comandos": resumo(repr(comandos.COMANDOS)),
        "menu": resumo(repr(botoes_janela.MENU)),
        "fora": resumo(repr(sorted(botoes_janela.FORA_DO_MENU.items()))),
        "ajuda": resumo(comandos.texto_ajuda()),
        "secoes": resumo(repr(comandos._secoes_ajuda())),
    }


class TestReferencia(unittest.TestCase):
    def test_mesmos_prompts_e_tabelas_da_002(self):
        self.assertEqual(referencias(), ANTES)


# Rodada 008: o comando `ensaio fontes` entrou em comandos, menu, ajuda e seções. Rodada 010: `agir programas` e
# `agir programa <nome>` (PR 32) entraram nos mesmos quatro. Prompts, catálogo do planejador e comandos fora do
# menu continuam com os resumos da 002.
ANTES = {'secoes': '9e03816524b84309191c07863cb036573eba45bb8cdf084dbda9e1b61b518446',
         'ajuda': 'ada0d7ab39d874ad7fe4f0ad308dd1fc4b81402970d2c1b981ea239d9ee907e4',
 'catalogo': '6ab8e86a3804b75778af11fe59f3cd0bd12d0d72eee56617086fd6953b9dcd88',
 'comandos': '257cd805b5ef462524bbd9164aebb4df7000899b54922e4ae903d64e0ce816e5',
 'fora': '33c7a2b72fda9600eda7e667343b55d527c41859a04509201e85442cf67a44b0',
 'melhorar': 'f50b803b7ec1505e8e2a2c24bc580e0f74a27adc84d10b13bba4761562713514',
 'menu': '5249b8b704c58d5f51928e64985b4707630fe9c8333d4588053d8699cb29359a',
 'planejador': '96d40af212c1b261c164e2a130db625326637e7e7307fb8bffb5ddd411af612b'}


class TestFichas(unittest.TestCase):
    def test_cobertura_sem_colisoes(self):
        self.assertEqual(len(comandos.COMANDOS), len(dict(comandos.COMANDOS)))
        self.assertEqual(len(comandos.ENTRADAS_PLANO), len(planejador.CATALOGO))
        ordens = []
        for ficha in comandos.FICHAS:
            if ficha.plano:
                ordens.append(ficha.ordem_plano)
            if ficha.comando:
                self.assertTrue(ficha.ajuda)
                self.assertNotEqual(bool(ficha.itens), bool(ficha.fora))
            if ficha.itens:
                self.assertIn(ficha.secao, comandos.SECOES)
                self.assertLess(ficha.inicio_legendas, len(ficha.itens))
        self.assertEqual(sorted(ordens), list(range(1, len(ordens) + 1)))

    def test_ensaio_nao_declara_execucao(self):
        ficha = next(f for f in comandos.FICHAS if f.comando.startswith("agir ensaio "))
        self.assertFalse(ficha.acoes)
        self.assertEqual(ficha.compartilhadas, ("ler_botoes_tela", "enviar_nomes_tela"))

    def test_risco_nao_e_nivel_do_plano(self):
        self.assertEqual(planejador.CATALOGO["ler"].nivel, 2)
        self.assertEqual(planejador.CATALOGO["pesquisar"].nivel, 2)
        self.assertEqual(main.RISCOS_POR_ACAO["ler_pagina"], "irreversivel_ou_rede")
        self.assertEqual(main.RISCOS_POR_ACAO["pesquisar_web"], "leitura_externa")
        with self.assertRaises(TypeError):
            main.RISCOS_POR_ACAO["ler_pagina"] = "leitura"

    def test_rejeita_duplicata_e_referencia_sem_ficha(self):
        ficha = comandos.Ficha(acoes=(("a", "leitura"),))
        with self.assertRaises(ValueError):
            comandos.riscos_das_fichas((ficha, ficha))
        with self.assertRaises(ValueError):
            comandos.riscos_das_fichas((comandos.Ficha(compartilhadas=("a",)),))

    def test_porta_nao_abre_com_registro_divergente(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        from tests.test_item11b2_ligacao import REGISTRO_GOLDEN

        registro = {n: SimpleNamespace(nome=n, risco=d[0]) for n, d in REGISTRO_GOLDEN.items()}
        comandos.conferir_registro(registro, main.RISCOS_POR_ACAO)
        with patch.object(main.porta_guardiao, "PORTA_DOS_TESTES") as fabrica:
            for alterado in (
                {},
                dict(registro, extra=registro["criar_nota"]),
                dict(registro, criar_nota=SimpleNamespace(nome="criar_nota", risco="leitura")),
                dict(registro, ler_pagina=registro["analisar_nuvem"]),
            ):
                with self.assertRaises(ValueError):
                    main._montar_porta(alterado, None, None, riscos_esperados=main.RISCOS_POR_ACAO)
            fabrica.assert_not_called()

    def test_nucleo_exige_o_registro_completo(self):
        from unittest.mock import patch
        from tests import abrir_nucleo
        from contextlib import chdir
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as pasta, chdir(pasta), patch.object(main, "REGISTRO_PERCEPCAO", {}):
            with self.assertRaisesRegex(ValueError, "não correspondem às fichas"):
                abrir_nucleo(main.CanalColetor())
