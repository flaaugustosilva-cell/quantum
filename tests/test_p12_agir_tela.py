"""P12: agir na tela, uma ação por vez, pela porta única, com Esc, janela escolhida e lista de bloqueio."""

import json
import os
import tempfile
import unittest

from PIL import Image

import agir_tela as at
import auditoria_codigo as AC
import entrada_tela as et
import observar_tela as ot
import porta_acao
from autorizacao import FRASE_CONFIRMACAO
from guardiao import delegacao

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class EntradaFalsa:
    def __init__(self, janela=(42, "Sem título - Bloco de Notas"), caixa=(0, 0, 1920, 1080)):
        self.janela = janela
        self.caixa = caixa
        self.esc = False
        self.esc_depois = None  # aperta Esc depois de N teclas
        self.feito = []

    def janela_em_frente(self):
        porta_acao.exigir_autorizacao(et.NOME_FERRAMENTA, at.NOME_ESCOLHER)
        return self.janela

    def retangulo(self, janela):
        porta_acao.exigir_autorizacao(et.NOME_FERRAMENTA, at.NOME_ESCOLHER)
        return self.caixa

    def esc_apertado(self):
        porta_acao.exigir_autorizacao(et.NOME_FERRAMENTA)
        if self.esc_depois is not None and len(self.feito) >= self.esc_depois:
            return True
        return self.esc

    def clicar(self, x, y):
        porta_acao.exigir_autorizacao(et.NOME_FERRAMENTA)
        self.feito.append(("clicar", x, y))

    def codigo_da_letra(self, letra):
        if not letra.isascii():
            return None
        return ord(letra.upper()), letra.isupper()

    def apertar(self, vk, shift=False):
        porta_acao.exigir_autorizacao(et.NOME_FERRAMENTA)
        self.feito.append(("tecla", vk, shift))


class Base(unittest.TestCase):
    resposta_modelo = '{"acao": "clicar", "x": 512, "y": 288, "alvo": "menu Arquivo", "motivo": "abrir o menu"}'

    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.auditoria = os.path.join(pasta.name, "auditoria.jsonl")
        self.enviados = []

        def enviar(mensagens, imagem):
            self.enviados.append(mensagens[0]["texto"])
            return self.resposta_modelo

        self.caixas = []

        def capturar(caixa=None):
            self.caixas.append(caixa)
            return Image.new("RGB", (1920, 1080))
        self.obs = ot.ObservadorTela(capturar=capturar, enviar=enviar)
        self.entrada = EntradaFalsa()
        self.agente = at.AgenteTela(self.obs, entrada=self.entrada, dormir=lambda s: None)
        self.respostas = []
        self.saida = []

    def porta(self):
        registro = {}
        registro.update(self.obs.registro())
        registro.update(self.agente.registro())
        respostas = self.respostas

        def ler(pergunta):
            return respostas.pop(0) if respostas else "n"
        return porta_acao.PortaLocal(registro, ler_terminal=ler, escrever=self.saida.append,
                                     arquivo_auditoria=self.auditoria)

    def escolher(self, porta):
        return self.agente.escolher_janela(porta, self.saida.append)


class TestJanela(Base):
    def test_escolhe_a_janela_em_frente(self):
        texto = self.escolher(self.porta())
        self.assertIn("Bloco de Notas", texto)
        self.assertEqual(self.agente.janela["id"], 42)

    def test_janela_de_banco_e_recusada(self):
        self.entrada.janela = (7, "Itaú - Internet Banking")
        self.assertIn("não age", self.escolher(self.porta()))
        self.assertIsNone(self.agente.janela)

    def test_sem_janela_escolhida_nao_age(self):
        self.assertIn("agir janela", self.agente.agir(self.porta(), "salvar o arquivo"))
        self.assertEqual(self.enviados, [])

    def test_terminal_e_recusado(self):
        self.entrada.janela = (8, "Windows PowerShell")
        self.assertIn("terminal", self.escolher(self.porta()))
        self.assertIsNone(self.agente.janela)

    def test_titulo_mudou_depois_da_aprovacao_nada_e_feito(self):
        porta = self.porta()
        self.escolher(porta)
        self.entrada.janela = (42, "Banco - Login")
        self.respostas[:] = ["s", FRASE_CONFIRMACAO]
        texto = self.agente.agir(porta, "abrir o menu arquivo")
        self.assertIn("título", texto)
        self.assertEqual(self.entrada.feito, [])

    def test_fim_esquece(self):
        self.escolher(self.porta())
        self.agente.esquecer()
        self.assertIsNone(self.agente.janela)


class TestAcao(Base):
    def test_clique_aprovado_com_a_frase_vira_ponto_real(self):
        porta = self.porta()
        self.escolher(porta)
        self.respostas[:] = ["s", FRASE_CONFIRMACAO]
        texto = self.agente.agir(porta, "abrir o menu arquivo")
        self.assertIn("Feito", texto)
        self.assertEqual(self.entrada.feito, [("clicar", 960, 540)])
        self.assertIn("Bloco de Notas", self.enviados[0])
        # P12c: só a janela é capturada, e o modelo sabe o tamanho real da imagem.
        self.assertEqual(self.caixas, [(0, 0, 1920, 1080)])
        self.assertIn("1024x576", self.enviados[0])
        self.assertNotIn("{largura}", self.enviados[0])

    def test_janela_deslocada_mapeia_para_dentro_dela(self):
        self.entrada.caixa = (100, 200, 612, 488)  # 512x288: a captura não é reduzida
        porta = self.porta()
        self.escolher(porta)
        self.respostas[:] = ["s", FRASE_CONFIRMACAO]
        self.obs._capturar = lambda caixa=None: Image.new("RGB", (512, 288))
        type(self).resposta_modelo  # mesmo JSON: ponto (512, 288) fica fora de 512x288
        texto = self.agente.agir(porta, "abrir o menu arquivo")
        self.assertIn("fora da captura", texto)
        self.assertEqual(self.entrada.feito, [])

    def test_sem_a_frase_nada_e_feito(self):
        porta = self.porta()
        self.escolher(porta)
        self.respostas[:] = ["s", "sim"]
        texto = self.agente.agir(porta, "abrir o menu arquivo")
        self.assertIn("Nada foi feito", texto)
        self.assertEqual(self.entrada.feito, [])

    def test_recusar_o_envio_da_captura_nao_age(self):
        porta = self.porta()
        self.escolher(porta)
        self.respostas[:] = ["n"]
        self.agente.agir(porta, "abrir o menu arquivo")
        self.assertEqual(self.enviados, [])
        self.assertEqual(self.entrada.feito, [])

    def test_esc_antes_cancela_sem_efeito(self):
        porta = self.porta()
        self.escolher(porta)
        self.entrada.esc = True
        self.respostas[:] = ["s", FRASE_CONFIRMACAO]
        texto = self.agente.agir(porta, "abrir o menu arquivo")
        self.assertIn("Nada foi feito", texto)
        self.assertIn("Esc", texto)
        self.assertEqual(self.entrada.feito, [])

    def test_outra_janela_em_frente_nao_age(self):
        porta = self.porta()
        self.escolher(porta)
        self.entrada.janela = (99, "Outra coisa")
        relogio = iter(range(100))
        self.agente._relogio = lambda: next(relogio)
        self.respostas[:] = ["s", FRASE_CONFIRMACAO]
        texto = self.agente.agir(porta, "abrir o menu arquivo")
        self.assertIn("não voltou", texto)
        self.assertEqual(self.entrada.feito, [])

    def test_freio_recusa(self):
        porta = self.porta()
        self.escolher(porta)
        porta.acionar_freio()
        self.assertIn("Freio", self.agente.agir(porta, "abrir o menu arquivo"))
        self.assertEqual(self.enviados, [])

    def test_pedido_de_compra_bloqueado_antes_de_capturar(self):
        porta = self.porta()
        self.escolher(porta)
        self.assertIn("Bloqueado", self.agente.agir(porta, "finalizar a compra no carrinho"))
        self.assertEqual(self.enviados, [])


class TestDigitar(Base):
    resposta_modelo = json.dumps({"acao": "digitar", "texto": "Ola Mundo", "alvo": "texto", "motivo": "escrever"})

    def test_digita_letra_por_letra(self):
        porta = self.porta()
        self.escolher(porta)
        self.respostas[:] = ["s", FRASE_CONFIRMACAO]
        self.assertIn("Feito", self.agente.agir(porta, "escrever ola mundo"))
        self.assertEqual(len(self.entrada.feito), 9)

    def test_esc_no_meio_para_e_avisa_parcial(self):
        porta = self.porta()
        self.escolher(porta)
        self.entrada.esc_depois = 3
        self.respostas[:] = ["s", FRASE_CONFIRMACAO]
        texto = self.agente.agir(porta, "escrever ola mundo")
        self.assertIn("começou e não terminou", texto)
        self.assertEqual(len(self.entrada.feito), 3)


class TestValidar(unittest.TestCase):
    janela = {"id": 1, "titulo": "Bloco de Notas", "retangulo": (0, 0, 960, 1080)}

    def validar(self, proposta):
        return at.validar(proposta, self.janela, (512, 576), self.janela["retangulo"])

    def test_ponto_fora_da_janela(self):
        with self.assertRaises(at.AcaoInvalida):
            self.validar({"acao": "clicar", "x": 600, "y": 10})

    def test_ponto_mapeado_dentro_da_janela_deslocada(self):
        janela = {"id": 1, "titulo": "Bloco de Notas"}
        args = at.validar({"acao": "clicar", "x": 256, "y": 144}, janela, (512, 288), (100, 200, 612, 488))
        self.assertEqual((args["x"], args["y"]), ("356", "344"))
        args = at.validar({"acao": "clicar", "x": 512, "y": 288}, janela, (1024, 576), (100, 200, 2148, 1352))
        self.assertEqual((args["x"], args["y"]), ("1124", "776"))

    def test_regua_nao_muda_o_tamanho(self):
        self.assertEqual(at.desenhar_regua(Image.new("RGB", (2048, 1152)), (1024, 576)).size, (1024, 576))

    def test_tecla_de_sistema_recusada(self):
        for tecla in ("alt+f4", "win", "ctrl"):
            with self.subTest(tecla=tecla), self.assertRaises(at.AcaoInvalida):
                self.validar({"acao": "tecla", "tecla": tecla})

    def test_texto_com_senha_ou_quebra_recusado(self):
        for texto in ("minha senha é 123", "linha\nnova", "x" * 201, ""):
            with self.subTest(texto=texto), self.assertRaises(at.AcaoInvalida):
                self.validar({"acao": "digitar", "texto": texto})

    def test_alvo_de_pagamento_recusado(self):
        with self.assertRaises(at.AcaoInvalida):
            self.validar({"acao": "clicar", "x": 10, "y": 10, "alvo": "Botão Pagar com PIX"})

    def test_resposta_fora_do_formato(self):
        for texto in ("clique em salvar", "[1,2]", "{quebrado"):
            with self.subTest(texto=texto), self.assertRaises(at.AcaoInvalida):
                at.extrair_proposta(texto)

    def test_bloqueio_por_palavra_inteira(self):
        self.assertIsNone(at.bloqueado("Cardápio da semana"))  # "card" só como palavra
        self.assertEqual(at.bloqueado("Cartão de crédito"), "cartao")
        for texto in ("s3nha", "senha123", "s e n h a"):
            self.assertEqual(at.bloqueado(texto), "senha")


class TestFronteiras(unittest.TestCase):
    def test_entrada_recusa_fora_da_porta(self):
        e = et.EntradaWindows()
        for chamada in (lambda: e.clicar(1, 1), lambda: e.apertar(13), e.esc_apertado,
                        e.janela_em_frente, lambda: e.codigo_da_letra("a")):
            with self.assertRaises(porta_acao.AcaoNaoAutorizada):
                chamada()

    def test_ctypes_estreito_aceita_entrada_tela_e_recusa_o_resto(self):
        texto = open(os.path.join(RAIZ, "entrada_tela.py"), encoding="utf-8").read()
        self.assertTrue(AC._so_ctypes_estreito(texto, None, "entrada_tela.py"))
        self.assertFalse(AC._so_ctypes_estreito(texto, None, "guardiao/dacl.py"))
        ruim = texto.replace("user32.SetCursorPos(", "user32.SendInput(")
        self.assertFalse(AC._so_ctypes_estreito(ruim, None, "entrada_tela.py"))
        gancho = texto.replace("user32.GetAsyncKeyState(", "user32.SetWindowsHookExW(")
        self.assertFalse(AC._so_ctypes_estreito(gancho, None, "entrada_tela.py"))

    def test_tela_nunca_delegavel(self):
        self.assertIn("tela", delegacao.NUNCA_DELEGAVEIS)
        for ferramentas in delegacao.CATEGORIAS.values():
            self.assertNotIn(et.NOME_FERRAMENTA, ferramentas)

    def test_acao_e_irreversivel(self):
        agente = at.AgenteTela(None, entrada=EntradaFalsa())
        self.assertEqual(agente.registro()[et.NOME_FERRAMENTA].risco, "irreversivel_ou_rede")


if __name__ == "__main__":
    unittest.main()
