"""Etapa 1 da tela: `agir botoes` lê os nomes dos botões da janela escolhida, sem clicar, enviar nem gravar."""

import os
import struct
import types
import unittest
from unittest import mock

import auditoria_codigo as AC
import botoes_tela as bt
import entrada_tela as et
import porta_acao
from tests import test_p12_agir_tela as p12
from tests.test_caso_recente import BaseNucleo


def elemento(tipo, nome, **mudancas):
    return {"tipo": tipo, "nome": nome, "ativo": True, "fora_da_tela": False, "controle": True, "senha": False, **mudancas}


JANELA = elemento(50032, "Sem título - Bloco de Notas")


class LeitorFalso:
    def __init__(self, elementos):
        self.elementos = elementos
        self.lidos = []

    def ler(self, janela):
        porta_acao.exigir_autorizacao(bt.NOME_LER)
        self.lidos.append(janela)
        if isinstance(self.elementos, Exception):
            raise self.elementos
        return self.elementos


class BaseBotoes(p12.Base):
    def setUp(self):
        super().setUp()
        self.leitor = LeitorFalso([JANELA, elemento(50000, "Salvar"), elemento(50004, "Nome")])
        self.agente._leitor = self.leitor
        self.p = self.porta()

    def ler(self, *elementos):
        if elementos:
            self.leitor.elementos = [JANELA, *elementos]
        self.escolher(self.p)
        return self.agente.botoes(self.p)


class TestLer(BaseBotoes):
    def test_mostra_os_nomes_e_nao_faz_nada(self):
        texto = self.ler()
        self.assertIn("botão: Salvar", texto)
        self.assertIn("campo de texto: Nome", texto)
        self.assertIn("nada foi clicado", texto)
        self.assertEqual((self.entrada.feito, self.enviados, self.caixas), ([], [], []))

    def test_sem_janela_escolhida_nao_le(self):
        self.assertIn("agir janela", self.agente.botoes(self.p))
        self.assertEqual(self.leitor.lidos, [])

    def test_le_mesmo_com_a_janela_atras(self):
        self.escolher(self.p)
        self.entrada.janela = (99, "Outra")
        self.assertIn("Salvar", self.agente.botoes(self.p))
        self.assertEqual(self.leitor.lidos, [42])

    def test_nomes_nao_vao_para_a_auditoria(self):
        self.ler(elemento(50000, "Conversa com Fulana"))
        with open(self.auditoria, encoding="utf-8") as arquivo:
            registro = arquivo.read()
        self.assertIn(bt.NOME_LER, registro)
        self.assertNotIn("Fulana", registro)

    def test_freio_impede_a_leitura(self):
        self.escolher(self.p)
        self.p.acionar_freio()
        self.assertIn("Nada foi lido", self.agente.botoes(self.p))
        self.assertEqual(self.leitor.lidos, [])

    def test_programa_trocado_ou_proibido_nao_le(self):
        self.escolher(self.p)
        for programa in ("Outro.exe", "cmd.exe"):
            self.entrada.dono = {"programa": programa, "processo": 900, "classe": "X"}
            with self.subTest(programa=programa):
                self.assertIn("Nada foi lido", self.agente.botoes(self.p))
        self.assertEqual(self.leitor.lidos, [])

    def test_programa_trocado_durante_a_leitura_nao_mostra(self):
        self.escolher(self.p)
        ler = self.leitor.ler

        def trocar(janela):
            self.entrada.dono = {"programa": "Outro.exe", "processo": 1, "classe": "X"}
            return ler(janela)
        self.leitor.ler = trocar
        self.assertNotIn("Salvar", self.agente.botoes(self.p))

    def test_a_mesma_janela_agora_no_banco_nao_mostra(self):
        self.escolher(self.p)
        for titulo in ("Itaú - Internet Banking", "Windows PowerShell", "", None):
            self.leitor.elementos = [elemento(50032, titulo), elemento(50000, "Entrar")]
            with self.subTest(titulo=titulo):
                texto = self.agente.botoes(self.p)
                self.assertIn("Nada foi lido", texto)
                self.assertNotIn("Entrar", texto)

    def test_falha_do_windows_vira_aviso(self):
        self.escolher(self.p)
        for erro in (bt.ErroLeitura("O Windows não deixou."), OSError("x"), AttributeError("x")):
            self.leitor.elementos = erro
            with self.subTest(erro=erro):
                self.assertIn("Nada foi lido", self.agente.botoes(self.p))


    def test_titulo_cortado_e_pagina_de_banco_dentro_da_janela(self):
        self.assertGreaterEqual(bt.MAX_LETRAS, p12.at.MAX_TITULO_LIDO)
        self.escolher(self.p)
        for elementos in ([elemento(50032, "x" * bt.MAX_LETRAS)], [JANELA, elemento(50030, "Itaú")]):
            self.leitor.elementos = [*elementos, elemento(50000, "Entrar")]
            with self.subTest(elementos=elementos):
                texto = self.agente.botoes(self.p)
                self.assertIn("Nada foi lido", texto)
                self.assertNotIn("Entrar", texto)

    def test_freio_durante_a_leitura_nao_mostra(self):
        self.escolher(self.p)
        ler = self.leitor.ler
        self.leitor.ler = lambda janela: (self.p.acionar_freio(), ler(janela))[1]
        self.assertNotIn("Salvar", self.agente.botoes(self.p))


class TestComando(BaseNucleo):
    def test_o_comando_chama_a_leitura_e_nunca_a_acao(self):
        nucleo, _ = self.abrir()
        for frase in ("agir botoes", "agir botões", "AGIR Botões.", "agir ler botões"):
            with self.subTest(frase=frase), mock.patch.object(nucleo.agente_tela, "botoes", return_value="lista") as ler, \
                    mock.patch.object(nucleo.agente_tela, "agir", return_value="") as agir:
                nucleo.processar(frase)
                ler.assert_called_once()
                agir.assert_not_called()


class TestOrganizar(BaseBotoes):
    def test_senha_e_pagamento_so_sao_contados(self):
        texto = self.ler(elemento(50004, "Digite aqui", senha=True), elemento(50000, "Pagar agora"), elemento(50000, "Ok"),
                         elemento(50004, "Sem certeza", senha=None), elemento(50000, "p\u200bix"))
        self.assertIn("compra): 4", texto)
        self.assertNotIn("Digite aqui", texto)
        self.assertNotIn("Pagar agora", texto)

    def test_repetidos_desativados_escondidos_e_sem_nome(self):
        texto = self.ler(elemento(50000, "Abrir"), elemento(50000, "Abrir"), elemento(50000, "Refazer", ativo=False),
                         elemento(50000, "Longe", fora_da_tela=True), elemento(50000, "  "), elemento(50020, "um texto solto"),
                         elemento(50000, "Moldura", controle=False))
        self.assertIn("botão: Abrir (aparece 2 vezes)", texto)
        self.assertIn("botão: Refazer (desativado)", texto)
        self.assertIn("Sem nome, não daria para escolher: 1", texto)
        self.assertIn("Fora da parte visível da janela: 1", texto)
        for nome in ("Longe", "texto solto", "Moldura"):
            self.assertNotIn(nome, texto)

    def test_nome_com_controle_de_terminal_vira_uma_linha(self):
        self.assertIn("botão: Sal [2J var\n", self.ler(elemento(50000, "Sal\x1b[2J\nvar\u202e")))

    def test_navegador_sem_a_pagina_pede_para_repetir(self):
        self.entrada.dono = {"programa": "msedge.exe", "processo": 900, "classe": "Chrome_WidgetWin_1"}
        self.assertIn("repita agir botoes", self.ler(elemento(50000, "Voltar"), elemento(50030, "")))
        self.assertNotIn("repita agir botoes", self.ler(elemento(50000, "Voltar"), elemento(50030, "Página")))

    def test_lista_longa_e_cortada_na_tela(self):
        texto = self.ler(*(elemento(50000, f"b{n}") for n in range(bt.MAX_MOSTRADOS + 5)))
        self.assertIn("… e mais 5.", texto)


class Alca:
    value = None


CTYPES_FALSO = types.SimpleNamespace(c_void_p=Alca, byref=lambda alca: types.SimpleNamespace(_obj=alca), addressof=lambda _: 0, create_string_buffer=bytearray)


class WindowsFalso:
    """Imita as funções usadas por `selecao_em_foco`: cada trecho é a distância entre o começo e o fim dele. Conta o que foi aberto e solto."""
    def __init__(self, trechos, falha=""):
        self.trechos, self.falha, self.abertos, self.chamadas = trechos, falha, [], []

    def __getattr__(self, nome):
        if nome.startswith("f_"):
            raise AttributeError(nome)

        def chamar(*args):
            self.chamadas.append(nome)
            return -1 if nome == self.falha else getattr(self, "f_" + nome, lambda *_: 0)(*args)
        return chamar

    def abrir(self, ponteiro, valor):
        ponteiro._obj.value = valor
        self.abertos.append(valor)
        return 0

    def soltar(self, alca):
        self.abertos.remove(alca.value)
        return 0

    def f_UiaNodeFromFocus(self, pedido, tabela, arvore):
        assert struct.unpack("@PiPiPii", bytes(pedido))[-1] == 1
        self.abrir(arvore, 2)
        return self.abrir(tabela, 1)

    def f_SafeArrayGetDim(self, tabela):
        return 2 if tabela.value == 1 else 1

    def f_SafeArrayGetUBound(self, tabela, dimensao, numero):
        struct.pack_into("@i", numero, 0, len(self.trechos) - 1)
        return 0

    def f_SafeArrayGetElement(self, tabela, posicao, variante):
        struct.pack_into("@i", variante, 8, 0 if tabela.value == 1 else struct.unpack_from("@i", posicao)[0])
        return 0

    def f_UiaHUiaNodeFromVariant(self, variante, no):
        return self.abrir(no, 3)

    def f_UiaGetPatternProvider(self, no, padrao, saida):
        assert padrao == 10014
        return self.abrir(saida, 4)

    def f_TextPattern_GetSelection(self, padrao, saida):
        return self.abrir(saida, 5)

    def f_UiaHTextRangeFromVariant(self, variante, saida):
        return self.abrir(saida, 100 + struct.unpack_from("@i", variante, 8)[0])

    def f_TextRange_CompareEndpoints(self, trecho, ponta, outro, outra_ponta, numero):
        struct.pack_into("@i", numero, 0, self.trechos[trecho.value - 100])
        return 0

    f_SafeArrayDestroy = f_SysFreeString = f_UiaPatternRelease = f_UiaNodeRelease = f_UiaTextRangeRelease = soltar


class TestSelecaoNoWindows(unittest.TestCase):
    def ler(self, falso):
        with mock.patch.object(bt, "_bibliotecas", lambda: (CTYPES_FALSO, falso, falso, falso)), \
                mock.patch.object(bt.porta_acao, "exigir_autorizacao"):
            return bt.LeitorBotoesWindows().selecao_em_foco()

    def test_diz_se_ha_selecao_e_solta_tudo(self):
        for trechos, esperado in (([0], False), ([-1], True), ([0, -5], True), ([], None)):
            falso = WindowsFalso(trechos)
            with self.subTest(trechos=trechos):
                self.assertIs(self.ler(falso), esperado)
                self.assertEqual(falso.abertos, [])

    def test_qualquer_falha_vira_nao_sei_e_solta_tudo(self):
        for falha in ("UiaNodeFromFocus", "UiaHUiaNodeFromVariant", "UiaGetPatternProvider", "TextPattern_GetSelection",
                      "SafeArrayGetElement", "SafeArrayGetUBound", "UiaHTextRangeFromVariant", "TextRange_CompareEndpoints"):
            falso = WindowsFalso([-1], falha)
            with self.subTest(falha=falha):
                self.assertIsNone(self.ler(falso))
                self.assertEqual(falso.abertos, [])
                self.assertEqual(falso.chamadas.count(falha), 1)


class TestFronteiras(unittest.TestCase):
    def test_leitura_so_pela_porta(self):
        with self.assertRaises(porta_acao.AcaoNaoAutorizada):
            bt.LeitorBotoesWindows().ler(1)
        with self.assertRaises(porta_acao.AcaoNaoAutorizada):
            porta_acao._dentro_da_autorizacao(et.NOME_FERRAMENTA, lambda: bt.LeitorBotoesWindows().ler(1))()

    def test_ler_os_nomes_nao_alcanca_mouse_teclas_nem_captura(self):
        e = et.EntradaWindows()
        for chamada in (lambda: e.clicar(1, 1), lambda: e.apertar(13), e.esc_apertado, lambda: e.retangulo(1),
                        e.janela_em_frente):
            with self.assertRaises(porta_acao.AcaoNaoAutorizada):
                porta_acao._dentro_da_autorizacao(bt.NOME_LER, chamada)()

    def test_a_auditoria_so_aceita_as_funcoes_que_leem(self):
        with open(os.path.join(p12.RAIZ, "botoes_tela.py"), encoding="utf-8") as arquivo:
            texto = arquivo.read()
        self.assertTrue(AC._so_ctypes_estreito(texto, None, "botoes_tela.py"))
        for certo, ruim in (("uiautomationcore.UiaNodeRelease(", "uiautomationcore.InvokePattern_Invoke("),
                            ("uiautomationcore.UiaNodeRelease(", "uiautomationcore.ValuePattern_SetValue("),
                            ("uiautomationcore.UiaNodeRelease(", "uiautomationcore.UiaSetFocus("),
                            ("uiautomationcore.UiaNodeRelease(", "uiautomationcore.TextRange_GetText("),
                            ("uiautomationcore.UiaNodeRelease(", "uiautomationcore.TextRange_Select("),
                            ("kernel32.lstrcpynW(", "kernel32.WriteProcessMemory("),
                            ("ctypes.addressof(todos)", "ctypes.string_at(todos)"),
                            ("ctypes.addressof(todos)", "ctypes.c_void_p.from_address(9).value")):
            with self.subTest(ruim=ruim):
                self.assertIn(certo, texto)
                self.assertFalse(AC._so_ctypes_estreito(texto.replace(certo, ruim), None, "botoes_tela.py"))
        entrada = "import ctypes\nx = ctypes.addressof(1)\n"
        self.assertFalse(AC._so_ctypes_estreito(entrada, None, "entrada_tela.py"))


if __name__ == "__main__":
    unittest.main()
