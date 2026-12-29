"""P12: agir na tela, uma ação por vez, pela porta única, com Esc, janela escolhida e lista de bloqueio."""

import json
import os
import tempfile
import types
import unittest
from unittest import mock

from PIL import Image

import agir_tela as at
import auditoria_codigo as AC
import entrada_tela as et
import observar_tela as ot
import porta_acao
import porta_guardiao
from autorizacao import FRASE_CONFIRMACAO
from guardiao import delegacao

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class EntradaFalsa:
    def __init__(self, janela=(42, "Sem título - Bloco de Notas"), caixa=(0, 0, 1920, 1080)):
        self.janela = janela
        self.caixa = caixa
        self.dono = {"programa": "Notepad.exe", "processo": 900, "classe": "Notepad"}
        self.esc = False
        self.esc_depois = None  # aperta Esc depois de N teclas
        self.feito = []

    def janela_em_frente(self):
        porta_acao.exigir_autorizacao(et.NOME_FERRAMENTA, et.NOME_TAREFA, et.NOME_ABRIR, *et.LEITURAS_DA_JANELA)
        return self.janela

    def retangulo(self, janela):
        porta_acao.exigir_autorizacao(et.NOME_FERRAMENTA, *et.LEITURAS_DA_JANELA)
        return self.caixa

    def programa_da_janela(self, janela):
        porta_acao.exigir_autorizacao(et.NOME_FERRAMENTA, et.NOME_TAREFA, et.NOME_ABRIR, et.NOME_BARRA, et.NOME_LER, *et.LEITURAS_DA_JANELA)
        return self.dono

    def esc_apertado(self):
        porta_acao.exigir_autorizacao(et.NOME_FERRAMENTA, et.NOME_TAREFA, et.NOME_ABRIR)
        if self.esc_depois is not None and len(self.feito) >= self.esc_depois:
            return True
        return self.esc

    ao_mover = staticmethod(lambda: None)  # roda com o mouse no ponto, antes da última conferência

    def clicar(self, x, y, conferir=None):
        porta_acao.exigir_autorizacao(et.NOME_FERRAMENTA, et.NOME_TAREFA, et.NOME_ABRIR)
        self.ao_mover()
        if conferir is not None:
            conferir()
        self.feito.append(("clicar", x, y))

    def codigo_da_letra(self, letra):
        if not letra.isascii():
            return None
        return ord(letra.upper()), letra.isupper()

    def apertar(self, vk, shift=False):
        porta_acao.exigir_autorizacao(et.NOME_FERRAMENTA, et.NOME_TAREFA)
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
        self.ao_responder = {}  # resposta -> função chamada na hora em que o Flavio a digita

    def porta(self):
        registro = {}
        registro.update(self.obs.registro())
        registro.update(self.agente.registro())
        respostas = self.respostas

        def ler(pergunta):
            resposta = respostas.pop(0) if respostas else "n"
            self.ao_responder.get(resposta, lambda: None)()
            return resposta
        return porta_acao.PortaLocal(registro, ler_terminal=ler, escrever=self.saida.append,
                                     arquivo_auditoria=self.auditoria)

    def agir(self, porta, objetivo="abrir o menu arquivo"):
        return self.agente.agir(porta, objetivo, self.saida.append)

    def passar_o_tempo(self):
        """Relógio falso: cada leitura avança 1 s, para a espera acabar sem demora."""
        relogio = iter(range(1000))
        self.agente._relogio = lambda: next(relogio)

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
        self.assertIn("agir janela", self.agir(self.porta(), "salvar o arquivo"))
        self.assertEqual(self.enviados, [])

    def test_terminal_e_recusado(self):
        self.entrada.janela = (8, "Windows PowerShell")
        self.assertIn("terminal", self.escolher(self.porta()))
        self.assertIsNone(self.agente.janela)

    def test_titulos_que_a_auditoria_viu_passar(self):
        """M4 (22b): terminais, editores com terminal, o guardião e gerenciadores de senha."""
        for titulo in ("main.py - QUANTUM - Visual Studio Code", "MINGW64:/c/Users/flavi", "flavi@PC: ~", "Ubuntu",
                       "cmd /k C:\\QuantumExec\\iniciar.cmd (em execução como PC\\quantum-exec)",
                       "Administrador: C:\\WINDOWS\\system32\\cmd.exe", "C:\\QuantumExec\\iniciar.cmd", "python",
                       "C:\\Python314\\python.exe", "D:\\ferramentas\\limpar.bat", "Selecionar C:\\x\\y.exe",
                       "Selecionar Administrador: C:\\Python314\\python.exe", "Python 3.14 (64-bit)", "IDLE Shell 3.14.0",
                       "Ubuntu 24.04.1 LTS", "main.py - quantum - Cursor", "x" * 255):
            with self.subTest(titulo=titulo):
                self.entrada.janela = (8, titulo)
                self.assertIn("terminal", self.escolher(self.porta()))
                self.assertIsNone(self.agente.janela)
        for titulo in ("Bitwarden", "Banco.kdbx - KeePassXC", "1Password", "gov.br - Acesse sua conta"):
            with self.subTest(titulo=titulo):
                self.entrada.janela = (8, titulo)
                self.assertIn("não age", self.escolher(self.porta()))
                self.assertIsNone(self.agente.janela)

    def test_janelas_comuns_continuam_aceitas(self):
        for titulo in ("Sem título - Bloco de Notas", "Calculadora", "QUANTUM", "Aula de Python - Google Chrome",
                       "Como instalar o Ubuntu - YouTube", "Hello Kitty - Google Chrome", "ana@exemplo.com: assunto - Outlook",
                       "Cursor do mouse - Configurações", "relatorio.docx - Word", "Documentos", "Contato: ana@exemplo.com - Outlook"):
            with self.subTest(titulo=titulo):
                self.assertIsNone(at.janela_proibida(titulo))
                self.assertIsNone(at.bloqueado(titulo))

    def test_titulo_mudou_depois_da_aprovacao_nada_e_feito(self):
        porta = self.porta()
        self.escolher(porta)
        self.ao_responder[FRASE_CONFIRMACAO] = lambda: setattr(self.entrada, "janela", (42, "Banco - Login"))
        self.respostas[:] = ["s", FRASE_CONFIRMACAO]
        texto = self.agir(porta, "abrir o menu arquivo")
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
        texto = self.agir(porta, "abrir o menu arquivo")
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
        texto = self.agir(porta, "abrir o menu arquivo")
        self.assertIn("fora da captura", texto)
        self.assertEqual(self.entrada.feito, [])

    def test_sem_a_frase_nada_e_feito(self):
        porta = self.porta()
        self.escolher(porta)
        self.respostas[:] = ["s", "sim"]
        texto = self.agir(porta, "abrir o menu arquivo")
        self.assertIn("Nada foi feito", texto)
        self.assertEqual(self.entrada.feito, [])

    def test_recusar_o_envio_da_captura_nao_age(self):
        porta = self.porta()
        self.escolher(porta)
        self.respostas[:] = ["n"]
        self.agir(porta, "abrir o menu arquivo")
        self.assertEqual(self.enviados, [])
        self.assertEqual(self.entrada.feito, [])

    def test_esc_antes_cancela_sem_efeito(self):
        porta = self.porta()
        self.escolher(porta)
        self.entrada.esc = True
        self.respostas[:] = ["s", FRASE_CONFIRMACAO]
        texto = self.agir(porta, "abrir o menu arquivo")
        self.assertIn("Nada foi feito", texto)
        self.assertIn("Esc", texto)
        self.assertEqual(self.entrada.feito, [])

    def test_outra_janela_em_frente_nao_age(self):
        porta = self.porta()
        self.escolher(porta)
        self.ao_responder[FRASE_CONFIRMACAO] = lambda: setattr(self.entrada, "janela", (99, "Outra coisa"))
        self.passar_o_tempo()
        self.respostas[:] = ["s", FRASE_CONFIRMACAO]
        texto = self.agir(porta, "abrir o menu arquivo")
        self.assertIn("não voltou", texto)
        self.assertEqual(self.entrada.feito, [])

    def test_freio_recusa(self):
        porta = self.porta()
        self.escolher(porta)
        porta.acionar_freio()
        self.assertIn("Freio", self.agir(porta, "abrir o menu arquivo"))
        self.assertEqual(self.enviados, [])

    def test_pedido_de_compra_bloqueado_antes_de_capturar(self):
        porta = self.porta()
        self.escolher(porta)
        self.assertIn("Bloqueado", self.agir(porta, "finalizar a compra no carrinho"))
        self.assertEqual(self.enviados, [])


class TestDigitar(Base):
    resposta_modelo = json.dumps({"acao": "digitar", "texto": "Ola Mundo", "alvo": "texto", "motivo": "escrever"})

    def test_digita_letra_por_letra(self):
        porta = self.porta()
        self.escolher(porta)
        self.respostas[:] = ["s", FRASE_CONFIRMACAO]
        self.assertIn("Feito", self.agir(porta, "escrever ola mundo"))
        self.assertEqual(len(self.entrada.feito), 9)

    def test_esc_no_meio_para_e_avisa_parcial(self):
        porta = self.porta()
        self.escolher(porta)
        self.entrada.esc_depois = 3
        self.respostas[:] = ["s", FRASE_CONFIRMACAO]
        texto = self.agir(porta, "escrever ola mundo")
        self.assertIn("começou e não terminou", texto)
        self.assertEqual(len(self.entrada.feito), 3)


    def test_freio_no_meio_para_na_letra_seguinte(self):
        porta = self.porta()
        self.escolher(porta)
        apertar = self.entrada.apertar

        def apertar_e_frear(vk, shift=False):
            apertar(vk, shift)
            if len(self.entrada.feito) == 3:
                porta.acionar_freio()
        self.entrada.apertar = apertar_e_frear
        self.respostas[:] = ["s", FRASE_CONFIRMACAO]
        texto = self.agir(porta, "escrever ola mundo")
        self.assertIn("começou e não terminou", texto)
        self.assertEqual(len(self.entrada.feito), 3)


class TestTecla(Base):
    resposta_modelo = json.dumps({"acao": "tecla", "tecla": "enter", "alvo": "texto", "motivo": "nova linha"})

    def test_freio_na_espera_impede_a_tecla(self):
        porta = self.porta()
        self.escolher(porta)
        self.entrada.esc_apertado = lambda: porta.acionar_freio() or False
        self.respostas[:] = ["s", FRASE_CONFIRMACAO]
        self.assertIn("Freio", self.agir(porta))
        self.assertEqual(self.entrada.feito, [])


    def test_freio_logo_antes_da_tecla(self):
        porta = self.porta()
        self.escolher(porta)
        frear_na_conferencia_do_titulo(self.agente, porta)
        self.respostas[:] = ["s", FRASE_CONFIRMACAO]
        self.assertIn("Freio", self.agir(porta))
        self.assertEqual(self.entrada.feito, [])


def frear_na_conferencia_do_titulo(agente, porta):
    """Aciona o freio DEPOIS da espera da ação: só a última conferência, colada ao clique ou à tecla, o vê."""
    conferir = agente._conferir_frente

    def conferir_e_frear(ident, dono, titulo=None):
        conferir(ident, dono, titulo)
        if porta_acao.acao_em_curso() == et.NOME_FERRAMENTA:
            porta.acionar_freio()
    agente._conferir_frente = conferir_e_frear


class TestProgramaDaJanela(Base):
    """22b, parte 2: o título não engana; vale também o programa dono da janela."""

    def dono(self, programa, classe="Janela", processo=900):
        return {"programa": programa, "processo": processo, "classe": classe}

    def test_programa_proibido_com_titulo_inocente(self):
        for dono in (self.dono("cmd.exe"), self.dono("Code.exe"), self.dono("KeePassXC.exe"), self.dono("regedit.exe"), self.dono("Claude.exe"), self.dono("SearchHost.exe"),
                     self.dono("pythonw3.14.exe"), self.dono("WindowsTerminal.exe"), self.dono("ubuntu2404.exe"),
                     self.dono("jogo.exe", classe="ConsoleWindowClass"), self.dono("x.exe", "CASCADIA_HOSTING_WINDOW_CLASS"),
                     None, {}, self.dono(""), self.dono("Notepad.exe", processo=0), self.dono("Notepad.exe", classe="")):
            with self.subTest(dono=dono):
                self.entrada.janela, self.entrada.dono = (8, "Notas"), dono
                self.assertIn("recusada", self.escolher(self.porta()))
                self.assertIsNone(self.agente.janela)

    def test_programas_comuns_sao_aceitos(self):
        for programa in ("Notepad.exe", "chrome.exe", "msedge.exe", "WINWORD.EXE", "EXCEL.EXE", "explorer.exe",
                         "ApplicationFrameHost.exe", "CalculatorApp.exe", "mspaint.exe"):
            with self.subTest(programa=programa):
                self.assertIsNone(at.programa_proibido(self.dono(programa)))

    def test_programa_aparece_no_pedido_e_nao_vai_a_nuvem(self):
        porta = self.porta()
        self.assertIn("Notepad.exe", self.escolher(porta))
        self.respostas[:] = ["s", FRASE_CONFIRMACAO]
        self.assertIn("Feito", self.agir(porta))
        self.assertIn("programa Notepad.exe", "\n".join(self.saida))
        self.assertNotIn("Notepad.exe", "\n".join(self.enviados))

    def test_programa_trocado_depois_da_frase_nada_e_feito(self):
        for novo in (self.dono("outro.exe"), self.dono("Notepad.exe", processo=901), self.dono("cmd.exe"), None):
            with self.subTest(novo=novo):
                self.entrada.dono = self.dono("Notepad.exe")
                porta = self.porta()
                self.escolher(porta)
                self.ao_responder[FRASE_CONFIRMACAO] = lambda: setattr(self.entrada, "dono", novo)
                self.respostas[:] = ["s", FRASE_CONFIRMACAO]
                self.assertIn("Nada foi feito", self.agir(porta))
                self.assertEqual(self.entrada.feito, [])

    def test_programa_trocado_antes_da_captura_nada_sai(self):
        porta = self.porta()
        self.escolher(porta)
        self.entrada.dono = self.dono("Notepad.exe", processo=901)
        self.assertIn("Nada foi enviado", self.agir(porta))
        self.assertEqual((self.caixas, self.enviados), ([], []))


class TestFreioNoClique(Base):
    """M1 (22a): o freio vale também depois da frase, enquanto a ação espera."""

    def test_freio_na_espera_impede_o_clique(self):
        porta = self.porta()
        self.escolher(porta)
        self.entrada.esc_apertado = lambda: porta.acionar_freio() or False
        self.respostas[:] = ["s", FRASE_CONFIRMACAO]
        texto = self.agir(porta)
        self.assertIn("Nada foi feito. Freio", texto)
        self.assertEqual(self.entrada.feito, [])

    def test_freio_logo_antes_do_clique(self):
        porta = self.porta()
        self.escolher(porta)
        frear_na_conferencia_do_titulo(self.agente, porta)
        self.respostas[:] = ["s", FRASE_CONFIRMACAO]
        self.assertIn("Freio", self.agir(porta))
        self.assertEqual(self.entrada.feito, [])

    def test_guardiao_que_cai_depois_da_frase_impede_o_clique(self):
        porta = self.porta()
        aberto = [True]
        porta.guardiao_aberto = lambda: aberto[0]  # a porta do guardião tem este método; a local, não
        self.escolher(porta)
        self.ao_responder[FRASE_CONFIRMACAO] = lambda: aberto.__setitem__(0, False)
        self.respostas[:] = ["s", FRASE_CONFIRMACAO]
        self.assertIn("contato com o guardião", self.agir(porta))
        self.assertEqual(self.entrada.feito, [])

    def test_a_porta_real_tem_o_metodo_conferido(self):
        self.assertTrue(callable(porta_guardiao.PortaGuardiao.guardiao_aberto))

    def test_freio_que_nao_da_para_ler_vale_como_acionado(self):
        class PortaRuim:
            @property
            def freio_acionado(self):
                raise OSError("canal caiu")
        for porta in (None, PortaRuim(), object()):
            with self.subTest(porta=porta), self.assertRaises(et.Cancelada):
                self.agente._porta = porta
                self.agente._conferir_freio()


class TestPosicaoDoClique(Base):
    """M2 (22a): o clique só vale na posição em que a janela estava na captura."""

    def mudar_depois_da_frase(self, caixa):
        porta = self.porta()
        self.escolher(porta)
        self.ao_responder[FRASE_CONFIRMACAO] = lambda: setattr(self.entrada, "caixa", caixa)
        self.respostas[:] = ["s", FRASE_CONFIRMACAO]
        return self.agir(porta)

    def test_janela_movida_ou_redimensionada_recusa(self):
        for caixa in ((-100, -100, 1820, 980), (0, 0, 1900, 1080), None):
            with self.subTest(caixa=caixa):
                self.entrada.caixa = (0, 0, 1920, 1080)
                self.assertIn("mudou de lugar", self.mudar_depois_da_frase(caixa))
                self.assertEqual(self.entrada.feito, [])

    def test_mover_entre_escolher_e_agir_usa_a_posicao_nova(self):
        porta = self.porta()
        self.escolher(porta)
        self.entrada.caixa = (100, 50, 2020, 1130)
        self.respostas[:] = ["s", FRASE_CONFIRMACAO]
        self.assertIn("Feito", self.agir(porta))
        self.assertEqual(self.caixas, [(100, 50, 2020, 1130)])
        self.assertEqual(self.entrada.feito, [("clicar", 1060, 590)])

    def test_acao_sem_posicao_aprovada_nao_clica(self):
        porta = self.porta()
        self.agente._porta = porta
        self.respostas[:] = [FRASE_CONFIRMACAO]
        resposta = porta.propor(et.NOME_FERRAMENTA, {
            "tipo": "clicar", "janela": self.entrada.janela[1], "identificador": "42", "x": "5", "y": "5"})
        self.assertEqual(resposta["resultado"]["feito"], "nada")
        self.assertEqual(self.entrada.feito, [])


class TestCapturaSoDaJanela(Base):
    """M3 (22a): sem a janela escolhida em frente, igual e parada, nada é enviado e nada fica na memória."""

    def conferir_que_nada_saiu(self, texto, trecho):
        self.assertIn(trecho, texto)
        self.assertEqual(self.enviados, [])
        self.assertFalse(self.obs.tem_captura())
        self.assertEqual(self.entrada.feito, [])

    def durante_a_captura(self, mudar):
        capturar = self.obs._capturar

        def capturar_e_mudar(caixa=None):
            imagem = capturar(caixa)
            mudar()
            return imagem
        self.obs._capturar = capturar_e_mudar

    def test_outra_janela_em_frente_nem_captura(self):
        porta = self.porta()
        self.escolher(porta)
        self.entrada.janela = (9, "Conversa particular")
        self.passar_o_tempo()
        self.conferir_que_nada_saiu(self.agir(porta), "não voltou")
        self.assertEqual(self.caixas, [])

    def test_mesma_janela_com_outro_titulo_nem_captura(self):
        porta = self.porta()
        self.escolher(porta)
        self.entrada.janela = (42, "Outra aba do navegador")
        self.conferir_que_nada_saiu(self.agir(porta), "título")
        self.assertEqual(self.caixas, [])

    def test_janela_minimizada_nem_captura(self):
        porta = self.porta()
        self.escolher(porta)
        self.entrada.caixa = (0, 0, 0, 0)
        self.conferir_que_nada_saiu(self.agir(porta), "minimizada")
        self.assertEqual(self.caixas, [])

    def test_mudanca_durante_a_captura_apaga_a_imagem(self):
        mudancas = {
            "saiu da frente": ("janela", (9, "Conversa particular")),
            "título": ("janela", (42, "Outra aba do navegador")),
            "se moveu": ("caixa", (10, 0, 1930, 1080)),
        }
        for trecho, (campo, valor) in mudancas.items():
            with self.subTest(trecho=trecho):
                self.setUp()
                porta = self.porta()
                self.escolher(porta)
                self.durante_a_captura(lambda: setattr(self.entrada, campo, valor))
                self.conferir_que_nada_saiu(self.agir(porta), trecho)
                self.assertEqual(len(self.caixas), 1)

    def test_freio_durante_a_captura_apaga_a_imagem(self):
        porta = self.porta()
        self.escolher(porta)
        self.durante_a_captura(porta.acionar_freio)
        self.conferir_que_nada_saiu(self.agir(porta), "Freio")

    def test_falha_da_captura_e_explicada(self):
        porta = self.porta()
        self.escolher(porta)

        def quebra(caixa=None):
            raise OSError("sem tela")
        self.obs._capturar = quebra
        self.conferir_que_nada_saiu(self.agir(porta), "Não consegui capturar")

    def test_titulo_nao_vai_para_a_auditoria_sem_pedido_de_envio(self):
        porta = self.porta()
        self.escolher(porta)
        self.entrada.caixa = (0, 0, 0, 0)
        self.agir(porta)
        with open(self.auditoria, encoding="utf-8") as arquivo:
            texto = arquivo.read()
        self.assertIn(et.NOME_CAPTURAR, texto)
        self.assertNotIn("Bloco de Notas", texto)

    def test_ctrl_c_na_espera_so_desiste_do_pedido(self):
        porta = self.porta()
        self.escolher(porta)

        def interrompe(_s):
            raise KeyboardInterrupt
        self.agente._dormir = interrompe
        self.conferir_que_nada_saiu(self.agir(porta), "Interrompido")

    def test_interrupcao_entre_a_captura_e_o_envio_apaga_a_imagem(self):
        porta = self.porta()
        self.escolher(porta)

        def interrompe():
            raise KeyboardInterrupt
        self.obs.enviar_captura = lambda *a, **k: interrompe()
        with self.assertRaises(KeyboardInterrupt):
            self.agir(porta)
        self.assertFalse(self.obs.tem_captura())


class TestTituloEnviado(Base):
    """B1 (22a): o título da janela sai do PC, então aparece no pedido de envio."""

    def test_o_pedido_mostra_o_titulo_que_sai(self):
        porta = self.porta()
        self.escolher(porta)
        self.respostas[:] = ["n"]
        self.agir(porta)
        pedido = [linha for linha in self.saida if str(linha).startswith("  pergunta:")]
        self.assertEqual(pedido, ["  pergunta: «Objetivo: abrir o menu arquivo | "
                                  "Janela: «Sem título - Bloco de Notas»»"])

    def test_so_a_pergunta_leva_o_titulo(self):
        porta = self.porta()
        self.escolher(porta)
        self.respostas[:] = ["s"]
        self.agir(porta)
        instrucao, pergunta = self.enviados[0].split("Minha pergunta: ")
        self.assertNotIn("Bloco de Notas", instrucao)
        self.assertIn("Bloco de Notas", pergunta)

    def test_titulo_com_invisiveis_e_longo_cabe_no_portao(self):
        # O Edge põe um espaço de largura zero no próprio nome.
        self.entrada.janela = (42, "Página «x» - Microsoft\u200b Edge " + "a" * 200)
        porta = self.porta()
        self.escolher(porta)
        self.respostas[:] = ["s"]
        self.agir(porta, "o" * 400)
        self.assertEqual(len(self.enviados), 1)
        self.assertLessEqual(len(at.titulo_para_envio(self.entrada.janela[1])), at.MAX_TITULO_ENVIADO)


class TestValidar(unittest.TestCase):
    janela = {"id": 1, "titulo": "Bloco de Notas", "programa": "Notepad.exe", "processo": 900, "retangulo": (0, 0, 960, 1080)}

    def validar(self, proposta):
        return at.validar(proposta, self.janela, (512, 576), self.janela["retangulo"])

    def test_ponto_fora_da_janela(self):
        with self.assertRaises(at.AcaoInvalida):
            self.validar({"acao": "clicar", "x": 600, "y": 10})

    def test_ponto_mapeado_dentro_da_janela_deslocada(self):
        janela = {"id": 1, "titulo": "Bloco de Notas", "programa": "Notepad.exe", "processo": 900}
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
                        e.janela_em_frente, lambda: e.retangulo(1), lambda: e.codigo_da_letra("a"),
                        lambda: e.programa_da_janela(1)):
            with self.assertRaises(porta_acao.AcaoNaoAutorizada):
                chamada()

    def test_leituras_da_janela_nao_alcancam_mouse_teclas_nem_esc(self):
        e = et.EntradaWindows()
        for nome in et.LEITURAS_DA_JANELA:
            for chamada in (lambda: e.clicar(1, 1), lambda: e.apertar(13), e.esc_apertado,
                            lambda: e.codigo_da_letra("a")):
                with self.subTest(nome=nome), self.assertRaises(porta_acao.AcaoNaoAutorizada):
                    porta_acao._dentro_da_autorizacao(nome, chamada)()

    def test_ctypes_estreito_aceita_entrada_tela_e_recusa_o_resto(self):
        texto = open(os.path.join(RAIZ, "entrada_tela.py"), encoding="utf-8").read()
        self.assertTrue(AC._so_ctypes_estreito(texto, None, "entrada_tela.py"))
        self.assertFalse(AC._so_ctypes_estreito(texto, None, "guardiao/dacl.py"))
        ruim = texto.replace("user32.SetCursorPos(", "user32.SendMessageW(")
        self.assertFalse(AC._so_ctypes_estreito(ruim, None, "entrada_tela.py"))
        gancho = texto.replace("user32.GetAsyncKeyState(", "user32.SetWindowsHookExW(")
        self.assertFalse(AC._so_ctypes_estreito(gancho, None, "entrada_tela.py"))

    def test_ctypes_da_consulta_do_programa_so_com_acesso_limitado(self):
        """22b: trocar o acesso, guardar a função ou usar outra função do processo derruba a exceção."""
        texto = open(os.path.join(RAIZ, "entrada_tela.py"), encoding="utf-8").read()
        chamada = "kernel32.OpenProcess(0x1000, False, numero.value)"
        self.assertEqual(texto.count(chamada), 1)
        for ruim in ("kernel32.OpenProcess(0x1F0FFF, False, numero.value)", "kernel32.OpenProcess(0x1010, False, numero.value)",
                     "kernel32.OpenProcess(acesso, False, numero.value)", "kernel32.OpenProcess(0x1000 | 1, False, numero.value)",
                     "kernel32.OpenProcess", "kernel32.TerminateProcess(0x1000, False, numero.value)",
                     "kernel32.ReadProcessMemory(0x1000, False, numero.value)", "user32.OpenProcess(0x1000, False, numero.value)",
                     "kernel32.OpenProcess(*[0x1F0FFF, False, numero.value])",
                     "_bibliotecas()[3].TerminateProcess(1, 0)", '_bibliotecas()[3]["OpenProcess"](0x1F0FFF, False, 1)',
                     "_bibliotecas()", "_bibliotecas"):
            with self.subTest(ruim=ruim):
                self.assertFalse(AC._so_ctypes_estreito(texto.replace(chamada, ruim), None, "entrada_tela.py"))

        desempacotar = "ctypes, wintypes, user32, kernel32 = _bibliotecas()"
        for ruim in ("ctypes, wintypes, user32, k = _bibliotecas()", "ctypes, wintypes, kernel32, user32 = _bibliotecas()",
                     "tudo = _bibliotecas()", "ctypes, wintypes, user32, *kernel32 = _bibliotecas()"):
            with self.subTest(ruim=ruim):
                self.assertFalse(AC._so_ctypes_estreito(texto.replace(desempacotar, ruim, 1), None, "entrada_tela.py"))

    def test_leitura_do_programa_falha_fechada_e_fecha_a_consulta(self):
        """Caminho real de `programa_da_janela`, com um Windows falso."""
        for falha, esperado in ((None, {"programa": "Notepad.exe", "processo": 900, "classe": "Notepad"}),
                                ("GetClassNameW", None), ("GetWindowThreadProcessId", None), ("OpenProcess", None),
                                ("QueryFullProcessImageNameW", None)):
            with self.subTest(falha=falha):
                feitas = []

                class Buffer:
                    value = ""

                class Numero:
                    def __init__(self, valor=0):
                        self.value = valor

                def funcao(nome, efeito=lambda *a: None, volta=1):
                    def chamar(*args):
                        feitas.append((nome, args))
                        if nome == falha:
                            return 0
                        efeito(*args)
                        return volta
                    return chamar
                c = types.SimpleNamespace(create_unicode_buffer=lambda n: Buffer(), byref=lambda x: x)
                w = types.SimpleNamespace(DWORD=Numero, HANDLE=lambda h: ("H", h))
                u = types.SimpleNamespace(
                    GetClassNameW=funcao("GetClassNameW", lambda j, b, n: setattr(b, "value", "Notepad")),
                    GetWindowThreadProcessId=funcao("GetWindowThreadProcessId", lambda j, n: setattr(n, "value", 900)))
                k = types.SimpleNamespace(
                    OpenProcess=funcao("OpenProcess", volta=77), CloseHandle=funcao("CloseHandle"),
                    QueryFullProcessImageNameW=funcao("QueryFullProcessImageNameW", lambda h, f, b, t: setattr(
                        b, "value", "C:\\Users\\alguem\\Notepad.exe")))
                with mock.patch.object(et, "_bibliotecas", return_value=(c, w, u, k)):
                    lido = porta_acao._dentro_da_autorizacao(et.NOME_ESCOLHER, et.EntradaWindows().programa_da_janela)(5)
                self.assertEqual(lido, esperado)
                abriu = any(n == "OpenProcess" for n, _a in feitas) and falha != "OpenProcess"
                self.assertEqual([a for n, a in feitas if n == "CloseHandle"], [(("H", 77),)] if abriu else [])

    def test_tela_nunca_delegavel(self):
        self.assertIn("tela", delegacao.NUNCA_DELEGAVEIS)
        for ferramentas in delegacao.CATEGORIAS.values():
            self.assertNotIn(et.NOME_FERRAMENTA, ferramentas)

    def test_acao_e_irreversivel(self):
        agente = at.AgenteTela(None, entrada=EntradaFalsa())
        self.assertEqual(agente.registro()[et.NOME_FERRAMENTA].risco, "irreversivel_ou_rede")


if __name__ == "__main__":
    unittest.main()
