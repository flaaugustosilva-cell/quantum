"""T32 — QUANTUM sempre disponível (`python janela.py --sempre`), desenho em docs/t32_sempre_disponivel.md.

Provas: só o ramo main inicia (D11); uma instância só e a trava nunca escreve (D6);
sem console, a saída vai para a janela e `input()` vira "sem resposta" (D5); nada
roda sozinho (D4); nenhuma porta (D7); nenhum modelo na abertura (D8); depois de
60 min parado a tela é limpa e o modo só VOLTA ao local (D9, D10); X minimiza e a
pergunta traz a janela de volta (D1, D12). A lógica roda sem tela; os testes com o
Tk de verdade são pulados sem tela.
"""

import gc
import ast
import builtins
import contextlib
import hashlib
import io
import os
import queue
import socket
import tempfile
import threading
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import janela
import main
import sempre_disponivel as sd
from tests import abrir_nucleo
from tests import test_t30_janela as t30
from tests import test_t30a_nucleo as t30a

PASTA_DO_PROJETO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ler_fonte(modulo):
    with open(modulo.__file__, encoding="utf-8") as arquivo:
        return arquivo.read()


def esvaziar(fila):
    itens = []
    while not fila.empty():
        itens.append(fila.get_nowait())
    return itens


def texto_da(itens):
    return "".join(item[1] for item in itens if item[0] == "texto")


@contextlib.contextmanager
def pasta_com_head(conteudo):
    with tempfile.TemporaryDirectory() as pasta:
        if conteudo is not None:
            os.makedirs(os.path.join(pasta, ".git"))
            with open(os.path.join(pasta, ".git", "HEAD"), "wb") as arquivo:
                arquivo.write(conteudo)
        yield pasta


# ---------------------------------------------------------------------------
# D11 — só o ramo main inicia sozinho
# ---------------------------------------------------------------------------

class TestConferirRamo(unittest.TestCase):
    def test_main_libera(self):
        with pasta_com_head(b"ref: refs/heads/main\n") as pasta:
            self.assertEqual(sd.conferir_ramo(pasta), (True, ""))

    def test_outro_ramo_recusa_e_diz_qual(self):
        with pasta_com_head(b"ref: refs/heads/t32-sempre-disponivel\n") as pasta:
            liberado, mensagem = sd.conferir_ramo(pasta)
        self.assertFalse(liberado)
        self.assertIn("só roda no ramo main", mensagem)
        self.assertIn("t32-sempre-disponivel", mensagem)
        self.assertIn("Nada foi carregado", mensagem)

    def test_ramo_que_comeca_com_main_mas_nao_e_main_recusa(self):
        for nome in (b"main2", b"main/teste", b"mainx", b"Main"):
            with pasta_com_head(b"ref: refs/heads/" + nome + b"\n") as pasta:
                self.assertFalse(sd.conferir_ramo(pasta)[0], nome)

    def test_head_solto_ausente_vazio_grande_ou_estranho_recusam(self):
        casos = [
            b"0123456789abcdef0123456789abcdef01234567\n",  # HEAD solto (hash)
            None,                                           # sem .git/HEAD
            b"",
            b"   \n",
            b"ref: refs/heads/" + b"a" * 400 + b"\n",       # grande demais
            b"\xff\xfe\x00",                                 # não é UTF-8
            b"gitdir: ../outro\n",                           # worktree/submódulo
        ]
        for conteudo in casos:
            with pasta_com_head(conteudo) as pasta:
                liberado, mensagem = sd.conferir_ramo(pasta)
            self.assertFalse(liberado, conteudo)
            self.assertIn("Nada foi carregado", mensagem)

    def test_nome_do_ramo_e_limpo_e_cortado(self):
        sujo = b"ref: refs/heads/a\x1b[31mb\xe2\x80\x8bc" + b"z" * 100 + b"\n"
        with pasta_com_head(sujo) as pasta:
            _, mensagem = sd.conferir_ramo(pasta)
        self.assertTrue(mensagem.isprintable(), repr(mensagem))
        self.assertNotIn("\x1b", mensagem)
        self.assertNotIn("​", mensagem)
        self.assertLess(len(mensagem), 260)
        self.assertIn("…", mensagem)

    def test_so_le_texto_nunca_roda_o_git_e_nunca_abre_para_escrita(self):
        modos = []
        aberto = builtins.open

        def espiao(arquivo, modo="r", *args, **kwargs):
            modos.append(modo)
            return aberto(arquivo, modo, *args, **kwargs)

        with pasta_com_head(b"ref: refs/heads/main\n") as pasta, \
                patch("builtins.open", espiao):
            sd.conferir_ramo(pasta)
        self.assertEqual(modos, ["rb"])

    def test_o_ramo_do_projeto_e_lido_sem_erro(self):
        liberado, mensagem = sd.conferir_ramo()
        self.assertIsInstance(liberado, bool)
        self.assertIsInstance(mensagem, str)


# ---------------------------------------------------------------------------
# D6 — uma instância só
# ---------------------------------------------------------------------------

@unittest.skipIf(sd.msvcrt is None, "a trava de instância usa o msvcrt (Windows)")
class TestTrava(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.addCleanup(sd.liberar_trava)  # roda ANTES de apagar a pasta (o Windows não apaga arquivo travado)
        self.pasta = pasta.name
        os.makedirs(os.path.join(self.pasta, "ferramentas"))
        self.arquivo = os.path.join(self.pasta, sd.ARQUIVO_TRAVA)
        with open(self.arquivo, "wb"):
            pass

    def test_pega_e_a_segunda_falha_ate_soltar(self):
        arquivo, motivo = sd.pegar_trava(self.pasta)
        self.assertIsNone(motivo)
        self.assertIsNotNone(arquivo)
        # Outra cópia (outro processo ou outro handle) não consegue a mesma trava.
        with open(self.arquivo, "rb") as outro:
            with self.assertRaises(OSError):
                sd.msvcrt.locking(outro.fileno(), sd.msvcrt.LK_NBLCK, 1)
        self.assertEqual(sd.pegar_trava(self.pasta), (None, sd.TRAVA_OCUPADA))
        sd.liberar_trava()
        with open(self.arquivo, "rb") as outro:
            sd.msvcrt.locking(outro.fileno(), sd.msvcrt.LK_NBLCK, 1)  # agora livre
            sd.msvcrt.locking(outro.fileno(), sd.msvcrt.LK_UNLCK, 1)
        arquivo2, motivo2 = sd.pegar_trava(self.pasta)
        self.assertIsNone(motivo2)
        self.assertIsNotNone(arquivo2)

    def test_arquivo_ausente_e_indisponivel_e_nao_e_criado(self):
        os.remove(self.arquivo)
        self.assertEqual(sd.pegar_trava(self.pasta), (None, sd.TRAVA_INDISPONIVEL))
        self.assertFalse(os.path.exists(self.arquivo))

    def test_nunca_abre_para_escrita_nem_cria_arquivo(self):
        modos = []
        aberto = builtins.open
        abertos_os = []

        def espiao(arquivo, modo="r", *args, **kwargs):
            modos.append(modo)
            return aberto(arquivo, modo, *args, **kwargs)

        antes = sorted(os.listdir(os.path.join(self.pasta, "ferramentas")))
        with patch("builtins.open", espiao), \
                patch("os.open", side_effect=lambda *a, **k: abertos_os.append(a)):
            sd.pegar_trava(self.pasta)
            sd.liberar_trava()
        self.assertEqual(set(modos), {"rb"})
        self.assertEqual(abertos_os, [])
        self.assertEqual(sorted(os.listdir(os.path.join(self.pasta, "ferramentas"))), antes)
        self.assertEqual(os.path.getsize(self.arquivo), 0)

    def test_o_arquivo_de_trava_do_projeto_existe_e_esta_vazio(self):
        caminho = os.path.join(PASTA_DO_PROJETO, sd.ARQUIVO_TRAVA)
        self.assertTrue(os.path.isfile(caminho))
        self.assertEqual(os.path.getsize(caminho), 0)

    def test_a_trava_nao_prende_arquivo_de_codigo(self):
        arquivo, _ = sd.pegar_trava(self.pasta)
        self.assertEqual(os.path.basename(arquivo.name), "trava_instancia.txt")
        # O código do projeto continua livre para o Git e para os agentes.
        with open(os.path.join(PASTA_DO_PROJETO, "main.py"), "rb") as codigo:
            self.assertTrue(codigo.read(10))


class TestTravaForaDoWindows(unittest.TestCase):
    def test_sem_msvcrt_nao_garante(self):
        with patch.object(sd, "msvcrt", None):
            self.assertEqual(sd.pegar_trava(), (None, sd.TRAVA_INDISPONIVEL))


class TestEntradasPegamATrava(unittest.TestCase):
    def test_main_nao_pega_a_trava_mas_iniciar_terminal_sim(self):
        arvore = ast.parse(ler_fonte(main))
        funcoes = {no.name: no for no in arvore.body if isinstance(no, ast.FunctionDef)}

        def chamadas(no):
            return {n.attr for n in ast.walk(no) if isinstance(n, ast.Attribute)}

        self.assertNotIn("pegar_trava", chamadas(funcoes["main"]))
        self.assertIn("pegar_trava", chamadas(funcoes["iniciar_terminal"]))
        self.assertIn("liberar_trava", chamadas(funcoes["iniciar_terminal"]))
        # O bloco `if __name__ == "__main__":` chama a função com a trava.
        bloco = [no for no in arvore.body if isinstance(no, ast.If)][-1]
        self.assertEqual(
            [n.func.id for n in ast.walk(bloco) if isinstance(n, ast.Call)],
            ["iniciar_terminal"],
        )

    def test_terminal_com_trava_ocupada_nao_abre_o_nucleo(self):
        canal = Mock()
        with patch.object(sd, "pegar_trava", return_value=(None, sd.TRAVA_OCUPADA)), \
                patch.object(main, "CanalTerminal", return_value=canal), \
                patch.object(main, "main") as principal, \
                patch.object(sd, "liberar_trava") as soltar:
            main.iniciar_terminal()
        principal.assert_not_called()
        canal.escrever.assert_called_once_with(sd.MSG_JA_ABERTO_TERMINAL)
        soltar.assert_not_called()

    def test_terminal_com_trava_livre_roda_e_solta_mesmo_com_erro(self):
        with patch.object(sd, "pegar_trava", return_value=(object(), None)), \
                patch.object(main, "main", side_effect=RuntimeError("x")) as principal, \
                patch.object(sd, "liberar_trava") as soltar:
            with self.assertRaises(RuntimeError):
                main.iniciar_terminal()
        principal.assert_called_once()
        soltar.assert_called_once()

    def test_terminal_sem_como_garantir_avisa_e_abre(self):
        canal = Mock()
        with patch.object(sd, "pegar_trava", return_value=(None, sd.TRAVA_INDISPONIVEL)), \
                patch.object(main, "CanalTerminal", return_value=canal), \
                patch.object(main, "main") as principal, \
                patch.object(sd, "liberar_trava"):
            main.iniciar_terminal()
        principal.assert_called_once()
        canal.escrever.assert_called_once_with(sd.MSG_SEM_TRAVA_AVISO)


# ---------------------------------------------------------------------------
# Argumentos e a ordem do --sempre: ramo -> trava -> saída -> janela
# ---------------------------------------------------------------------------

class TestIniciar(unittest.TestCase):
    def setUp(self):
        pilha = contextlib.ExitStack()
        self.addCleanup(pilha.close)
        self.ramo = pilha.enter_context(patch.object(sd, "conferir_ramo", return_value=(True, "")))
        self.trava = pilha.enter_context(
            patch.object(sd, "pegar_trava", return_value=(object(), None)))
        self.soltar = pilha.enter_context(patch.object(sd, "liberar_trava"))
        self.saida = pilha.enter_context(patch.object(sd, "instalar_saida_na_janela"))
        self.aviso = pilha.enter_context(patch.object(janela, "_janela_de_aviso"))
        self.abrir = pilha.enter_context(patch.object(janela, "abrir_janela"))
        self.controlador = pilha.enter_context(patch.object(janela, "Controlador"))

    def test_argumentos_validos_e_invalidos(self):
        for argumentos in (["--sempre", "--terminal"], ["--terminal", "--sempre"],
                           ["--outro"], ["--sempre", "x"], ["sempre"], ["--visivel"], ["--visivel", "--sempre"]):
            with self.assertRaises(SystemExit, msg=argumentos):
                janela.iniciar(argumentos)
        self.abrir.assert_not_called()
        self.controlador.assert_not_called()

    def test_ramo_recusado_nao_cria_nucleo_nem_pega_trava_e_mostra_aviso(self):
        self.ramo.return_value = (False, "só roda no ramo main (teste)")
        self.assertEqual(janela.iniciar(["--sempre"]), 1)
        self.aviso.assert_called_once_with("só roda no ramo main (teste)")
        self.trava.assert_not_called()
        self.controlador.assert_not_called()  # o núcleo é criado pelo Controlador.iniciar
        self.saida.assert_not_called()
        self.abrir.assert_not_called()

    def test_trava_ocupada_no_sempre_diz_para_usar_a_barra_de_tarefas(self):
        self.trava.return_value = (None, sd.TRAVA_OCUPADA)
        self.assertEqual(janela.iniciar(["--sempre"]), 1)
        self.aviso.assert_called_once_with(sd.MSG_JA_ABERTO_JANELA)
        self.controlador.assert_not_called()
        self.abrir.assert_not_called()

    def test_trava_indisponivel_no_sempre_recusa(self):
        self.trava.return_value = (None, sd.TRAVA_INDISPONIVEL)
        self.assertEqual(janela.iniciar(["--sempre"]), 1)
        self.aviso.assert_called_once_with(sd.MSG_SEM_TRAVA_SEMPRE)
        self.abrir.assert_not_called()

    def test_caminho_feliz_do_sempre(self):
        self.assertEqual(janela.iniciar(["--sempre"]), 0)
        self.ramo.assert_called_once()
        _, argumentos = self.controlador.call_args
        self.assertTrue(argumentos["perguntas_na_janela"])
        self.assertIsInstance(argumentos["relogio"], sd.RelogioInatividade)
        self.saida.assert_called_once()
        self.assertIs(self.saida.call_args.args[2], self.controlador.return_value.saida)
        self.abrir.assert_called_once_with(self.controlador.return_value, sempre=True, visivel=False)
        self.soltar.assert_called_once()

    def test_visivel_so_muda_como_a_janela_nasce(self):
        self.assertEqual(janela.iniciar(["--sempre", "--visivel"]), 0)
        self.ramo.assert_called_once()
        self.abrir.assert_called_once_with(self.controlador.return_value, sempre=True, visivel=True)
        self.ramo.return_value = (False, "só roda no ramo main (teste)")
        self.assertEqual(janela.iniciar(["--sempre", "--visivel"]), 1)
        self.abrir.assert_called_once()

    def test_a_trava_e_solta_mesmo_se_a_janela_quebrar(self):
        self.abrir.side_effect = RuntimeError("x")
        with self.assertRaises(RuntimeError):
            janela.iniciar(["--sempre"])
        self.soltar.assert_called_once()

    def test_janela_comum_nao_confere_ramo_nem_usa_relogio(self):
        self.assertEqual(janela.iniciar([]), 0)
        self.ramo.assert_not_called()
        self.saida.assert_not_called()
        _, argumentos = self.controlador.call_args
        self.assertTrue(argumentos["perguntas_na_janela"])
        self.assertNotIn("relogio", argumentos)
        self.abrir.assert_called_once_with(self.controlador.return_value)

    def test_terminal_da_fase_1_continua_igual(self):
        self.assertEqual(janela.iniciar(["--terminal"]), 0)
        _, argumentos = self.controlador.call_args
        self.assertFalse(argumentos["perguntas_na_janela"])
        self.abrir.assert_called_once_with(self.controlador.return_value)

    def test_janela_comum_com_trava_ocupada_avisa_e_nao_abre(self):
        self.trava.return_value = (None, sd.TRAVA_OCUPADA)
        self.assertEqual(janela.iniciar([]), 1)
        self.aviso.assert_called_once_with(sd.MSG_JA_ABERTO_TERMINAL)
        self.abrir.assert_not_called()

    def test_terminal_da_fase_1_com_trava_ocupada_avisa_no_terminal(self):
        self.trava.return_value = (None, sd.TRAVA_OCUPADA)
        canal = Mock()
        with patch.object(main, "CanalTerminal", return_value=canal):
            self.assertEqual(janela.iniciar(["--terminal"]), 1)
        canal.escrever.assert_called_once_with(sd.MSG_JA_ABERTO_TERMINAL)
        self.abrir.assert_not_called()

    def test_janela_comum_sem_garantia_avisa_e_abre(self):
        self.trava.return_value = (None, sd.TRAVA_INDISPONIVEL)
        self.assertEqual(janela.iniciar([]), 0)
        self.abrir.assert_called_once()
        colocado = self.controlador.return_value.saida.put.call_args.args[0]
        self.assertEqual(colocado[0], "texto")
        self.assertIn("uma só instância", colocado[1])


# ---------------------------------------------------------------------------
# D5 — sem console
# ---------------------------------------------------------------------------

class TestSemConsole(unittest.TestCase):
    def instalar(self):
        fila = queue.Queue()
        falso_sys = SimpleNamespace(stdout=None, stderr=None, stdin=None)
        falso_threading = SimpleNamespace(excepthook=None)
        restaurar = sd.instalar_saida_na_janela(falso_sys, falso_threading, fila)
        return fila, falso_sys, falso_threading, restaurar

    def test_print_vai_para_a_fila_da_janela(self):
        fila, falso_sys, _, _ = self.instalar()
        with contextlib.redirect_stdout(falso_sys.stdout):
            print("aviso do memory", "x")
        self.assertEqual(texto_da(esvaziar(fila)), "aviso do memory x\n")

    def test_stderr_tambem_vai_para_a_janela(self):
        fila, falso_sys, _, _ = self.instalar()
        with contextlib.redirect_stderr(falso_sys.stderr):
            print("erro", file=falso_sys.stderr)
        self.assertEqual(texto_da(esvaziar(fila)), "erro\n")

    def test_input_vira_fim_de_arquivo_nunca_resposta(self):
        _, falso_sys, _, _ = self.instalar()
        with patch("sys.stdin", falso_sys.stdin), patch("sys.stdout", falso_sys.stdout):
            with self.assertRaises(EOFError):
                input("Executar? (s/n) ")
        self.assertEqual(falso_sys.stdin.read(), "")
        self.assertEqual(falso_sys.stdin.readline(), "")

    def test_canal_do_terminal_sem_console_recusa_em_vez_de_aprovar(self):
        _, falso_sys, _, _ = self.instalar()
        with patch("sys.stdin", falso_sys.stdin), patch("sys.stdout", falso_sys.stdout):
            with self.assertRaises(EOFError):
                main.CanalTerminal().perguntar("sim? ")

    def test_erro_em_fio_mostra_so_o_tipo_nunca_a_mensagem(self):
        fila, _, falso_threading, _ = self.instalar()
        falso_threading.excepthook(SimpleNamespace(
            exc_type=ValueError, exc_value=ValueError("segredo-digitado"),
            exc_traceback=None, thread=None))
        texto = texto_da(esvaziar(fila))
        self.assertIn("ValueError", texto)
        self.assertIn("Reinicie o QUANTUM", texto)
        self.assertNotIn("segredo-digitado", texto)

    def test_restaurar_devolve_tudo(self):
        fila = queue.Queue()
        original = (object(), object(), object(), object())
        falso_sys = SimpleNamespace(stdout=original[0], stderr=original[1], stdin=original[2])
        falso_threading = SimpleNamespace(excepthook=original[3])
        restaurar = sd.instalar_saida_na_janela(falso_sys, falso_threading, fila)
        self.assertIsNot(falso_sys.stdout, original[0])
        restaurar()
        self.assertEqual(
            (falso_sys.stdout, falso_sys.stderr, falso_sys.stdin, falso_threading.excepthook),
            original,
        )

    def test_nada_e_aberto_para_escrita_nem_vai_a_disco(self):
        with patch("builtins.open", side_effect=AssertionError("abriu arquivo")), \
                patch("os.open", side_effect=AssertionError("os.open")):
            fila, falso_sys, falso_threading, restaurar = self.instalar()
            with contextlib.redirect_stdout(falso_sys.stdout):
                print("x")
            falso_threading.excepthook(SimpleNamespace(exc_type=KeyError))
            restaurar()

    def test_saida_aceita_o_que_o_print_manda(self):
        fila = queue.Queue()
        saida = sd.SaidaParaJanela(fila)
        self.assertEqual(saida.write(123), 3)
        self.assertEqual(saida.write(""), 0)
        self.assertIsNone(saida.flush())
        self.assertFalse(saida.isatty())
        self.assertEqual(texto_da(esvaziar(fila)), "123")

    def test_erro_do_tk_mostra_so_o_tipo(self):
        texto = sd.aviso_de_erro(KeyError)
        self.assertIn("KeyError", texto)
        self.assertNotIn("segredo", texto)


# ---------------------------------------------------------------------------
# D9 e D10 — tempo parado
# ---------------------------------------------------------------------------

class Caixa:
    def __init__(self, agora=1000.0):
        self.agora = agora

    def __call__(self):
        return self.agora


class TestRelogio(unittest.TestCase):
    def test_59_minutos_nao_e_parado_e_60_e(self):
        caixa = Caixa()
        relogio = sd.RelogioInatividade(agora=caixa, limite_s=3600)
        caixa.agora += 3599
        self.assertFalse(relogio.parado())
        caixa.agora += 1
        self.assertTrue(relogio.parado())

    def test_marcar_recomeca_a_contagem(self):
        caixa = Caixa()
        relogio = sd.RelogioInatividade(agora=caixa)
        caixa.agora += 5000
        relogio.marcar()
        caixa.agora += 3599
        self.assertFalse(relogio.parado())

    def test_relogio_que_andou_para_tras_conta_como_parado(self):
        caixa = Caixa()
        relogio = sd.RelogioInatividade(agora=caixa)
        caixa.agora -= 10
        self.assertTrue(relogio.parado())

    def test_o_limite_padrao_e_60_minutos_e_usa_a_hora_do_relogio(self):
        self.assertEqual(sd.LIMITE_PARADO_S, 3600)
        import time
        relogio = sd.RelogioInatividade()
        self.assertIs(relogio._agora, time.time)  # o monotonic pode não contar o sono do notebook


class NucleoDeRegistro:
    """Núcleo falso: guarda a ordem em que as coisas chegaram."""

    registro = []
    perguntas = []

    def __init__(self, canal):
        self.canal = canal

    def descricao_modo(self):
        return "nuvem"

    def voltar_ao_local(self):
        NucleoDeRegistro.registro.append("voltar")

    def processar(self, texto):
        NucleoDeRegistro.registro.append("processar:" + texto)
        if texto == "pedir":
            try:
                NucleoDeRegistro.perguntas.append(self.canal.perguntar_aprovacao("Digite sim: "))
            except EOFError:
                NucleoDeRegistro.perguntas.append("EOF")
        return texto != "sair"


class TestControladorSempre(unittest.TestCase):
    def setUp(self):
        NucleoDeRegistro.registro = []
        NucleoDeRegistro.perguntas = []

    def abrir(self, caixa, **extra):
        relogio = sd.RelogioInatividade(agora=caixa)
        controlador = janela.Controlador(
            main.CanalColetor(), criar_nucleo=NucleoDeRegistro,
            perguntas_na_janela=True, relogio=relogio, **extra)
        controlador.iniciar()
        self.assertTrue(t30.esperar(controlador))
        return controlador

    def enviar(self, controlador, texto):
        self.assertTrue(controlador.enviar(texto))
        self.assertTrue(t30.esperar(controlador))

    def test_voltar_ao_local_so_depois_de_60_minutos_e_antes_do_texto(self):
        caixa = Caixa(0.0)
        controlador = self.abrir(caixa)
        caixa.agora = 3540  # 59 min
        self.enviar(controlador, "a")
        caixa.agora += 3600  # mais 60 min sem mensagem
        self.enviar(controlador, "b")
        caixa.agora += 10
        self.enviar(controlador, "c")
        self.assertEqual(NucleoDeRegistro.registro,
                         ["processar:a", "voltar", "processar:b", "processar:c"])

    def test_se_voltar_ao_local_falhar_a_proxima_mensagem_tenta_de_novo(self):
        tentativas = []

        class NucleoQueFalha(NucleoDeRegistro):
            def voltar_ao_local(self):
                tentativas.append("voltar")
                if len(tentativas) == 1:
                    raise RuntimeError("falhou")

        caixa = Caixa(0.0)
        controlador = janela.Controlador(
            main.CanalColetor(), criar_nucleo=NucleoQueFalha, perguntas_na_janela=True,
            relogio=sd.RelogioInatividade(agora=caixa))
        controlador.iniciar()
        self.assertTrue(t30.esperar(controlador))
        caixa.agora = 4000
        self.assertTrue(controlador.enviar("a"))
        self.assertTrue(t30.esperar(controlador))
        self.assertTrue(controlador.enviar("b"))
        self.assertTrue(t30.esperar(controlador))
        self.assertEqual(tentativas, ["voltar", "voltar"])

    def test_a_tela_so_e_considerada_parada_depois_de_60_minutos(self):
        caixa = Caixa(0.0)
        controlador = self.abrir(caixa)
        caixa.agora = 3599
        self.assertFalse(controlador.parado_ha_muito())
        caixa.agora = 3600
        self.assertTrue(controlador.parado_ha_muito())
        self.assertEqual(controlador.modo_atual(), "nuvem")

    def test_sem_relogio_nunca_volta_ao_local_nem_esta_parado(self):
        controlador = janela.Controlador(main.CanalColetor(), criar_nucleo=NucleoDeRegistro)
        controlador.iniciar()
        self.assertTrue(t30.esperar(controlador))
        self.enviar(controlador, "a")
        self.assertEqual(NucleoDeRegistro.registro, ["processar:a"])
        self.assertFalse(controlador.parado_ha_muito())

    def test_pergunta_do_portao_continua_recusada_pelo_parar_e_pelo_prazo(self):
        controlador = self.abrir(Caixa(0.0), prazo=0.05)
        self.assertTrue(controlador.enviar("pedir"))
        self.assertTrue(t30.esperar(controlador, 5))
        self.assertEqual(NucleoDeRegistro.perguntas, ["EOF"])  # prazo sem resposta = recusa

    def test_falha_ao_iniciar_no_sempre_nao_duplica_no_terminal(self):
        def quebra(_canal):
            raise RuntimeError("segredo")

        terminal = main.CanalColetor()
        controlador = janela.Controlador(
            terminal, criar_nucleo=quebra, perguntas_na_janela=True,
            relogio=sd.RelogioInatividade())
        controlador.iniciar()
        controlador.aguardar_fim(5)
        self.assertTrue(controlador.falha_ao_iniciar)
        texto = texto_da(esvaziar(controlador.saida))
        self.assertIn("RuntimeError", texto)
        self.assertNotIn("segredo", texto)
        self.assertEqual(terminal.saida, [])  # sem terminal no modo --sempre


# ---------------------------------------------------------------------------
# D10 — o núcleo volta ao local e só nesse sentido
# ---------------------------------------------------------------------------

class TestVoltarAoLocal(t30a.BaseT30a):
    def abrir(self):
        canal = main.CanalColetor()
        with self.sem_terminal():
            nucleo = abrir_nucleo(canal)
        return nucleo, canal

    def modo(self, nucleo):
        return (nucleo.engine.provedor_atual, nucleo.estado_automatico.ligado,
                nucleo.modelo_local_fixo)

    def test_de_cada_modo_o_resultado_e_o_local(self):
        for preparar in (
            lambda n: n.engine.selecionar_provedor("ollama_nuvem"),
            lambda n: n.engine.selecionar_provedor("groq"),
            lambda n: setattr(n.estado_automatico, "ligado", True),
            lambda n: setattr(n, "modelo_local_fixo", True),
        ):
            nucleo, canal = self.abrir()
            preparar(nucleo)
            with self.sem_terminal():
                self.assertTrue(nucleo.voltar_ao_local())
            self.assertEqual(self.modo(nucleo), ("local", False, False))
            self.assertIn("↩ Voltei ao modo local", canal.texto())

    def test_ja_no_local_nada_muda_nem_escreve(self):
        nucleo, canal = self.abrir()
        antes = canal.texto()
        with self.sem_terminal():
            self.assertFalse(nucleo.voltar_ao_local())
        self.assertEqual(self.modo(nucleo), ("local", False, False))
        self.assertEqual(canal.texto(), antes)

    def test_nunca_liga_nuvem_groq_nem_automatico(self):
        nucleo, _ = self.abrir()
        for _ in range(3):
            with self.sem_terminal():
                nucleo.voltar_ao_local()
            self.assertEqual(self.modo(nucleo), ("local", False, False))

    def test_e_o_mesmo_caminho_do_usar_local(self):
        a, canal_a = self.abrir()
        b, canal_b = self.abrir()
        a.engine.selecionar_provedor("groq")
        b.engine.selecionar_provedor("groq")
        with self.sem_terminal():
            a.processar("usar local")
            b.voltar_ao_local()
        self.assertEqual(self.modo(a), self.modo(b))
        self.assertTrue(canal_b.texto().startswith(canal_a.texto()))

    def test_descricao_do_modo(self):
        nucleo, _ = self.abrir()
        self.assertEqual(nucleo.descricao_modo(), "local")
        nucleo.engine.selecionar_provedor("ollama_nuvem")
        self.assertEqual(nucleo.descricao_modo(), "nuvem")
        nucleo.engine.selecionar_provedor("groq")
        self.assertEqual(nucleo.descricao_modo(), "groq")
        nucleo.estado_automatico.ligado = True
        self.assertEqual(nucleo.descricao_modo(), "automático")


# ---------------------------------------------------------------------------
# D4, D7, D8 — nada roda sozinho, nenhuma porta, nenhum modelo na abertura
# ---------------------------------------------------------------------------

class TestNadaRodaSozinho(t30a.BaseT30a):
    def test_abrir_o_sempre_nao_chama_modelo_nem_abre_porta(self):
        portas = []

        def porta(nome):
            def espiao(*args, **kwargs):
                portas.append(nome)
                raise OSError("porta proibida")
            return espiao

        chamadas_de_modelo = Mock(side_effect=ConnectionError("simulado"))
        with patch.object(t30a.ClienteOllamaLocalFalho, "chat", chamadas_de_modelo), \
                patch.object(socket.socket, "bind", porta("bind")), \
                patch.object(socket.socket, "listen", porta("listen")), \
                patch.object(socket.socket, "accept", porta("accept")):
            controlador = janela.Controlador(
                main.CanalColetor(), perguntas_na_janela=True,
                relogio=sd.RelogioInatividade())
            with self.sem_terminal():
                controlador.iniciar()
                self.assertTrue(t30.esperar(controlador, 30))
                # Fica parado um instante: nada deve acontecer sozinho.
                threading.Event().wait(0.3)
        self.assertEqual(portas, [])
        chamadas_de_modelo.assert_not_called()
        self.assertEqual(self.tentativas_de_rede, [])
        controlador.encerrar()

    def test_a_abertura_no_sempre_nao_cria_arquivos_alem_do_terminal(self):
        def listar():
            achados = set()
            for pasta, _, arquivos in os.walk("."):
                achados.update(os.path.join(pasta, a) for a in arquivos)
            return achados

        referencia = main.CanalColetor()
        with self.sem_terminal():
            abrir_nucleo(referencia)
        esperado = listar()
        with tempfile.TemporaryDirectory() as outra:
            os.chdir(outra)
            try:
                self.semear_fatos()
                controlador = janela.Controlador(
                    main.CanalColetor(), perguntas_na_janela=True,
                    relogio=sd.RelogioInatividade())
                with self.sem_terminal():
                    controlador.iniciar()
                    self.assertTrue(t30.esperar(controlador, 30))
                self.assertEqual(listar(), esperado)
                controlador.encerrar()
            finally:
                os.chdir(self._pasta_anterior)

    def setUp(self):
        super().setUp()
        self._pasta_anterior = os.getcwd()


class TestCodigoDoSempre(unittest.TestCase):
    PROIBIDOS = {
        "socket", "socketserver", "http", "urllib", "httpx", "requests", "subprocess",
        "webbrowser", "ssl", "ftplib", "smtplib", "asyncio", "sched", "ctypes",
        "keyboard", "pynput", "multiprocessing", "winreg", "pickle",
    }

    def importados(self, modulo):
        achados = set()
        for no in ast.walk(ast.parse(ler_fonte(modulo))):
            if isinstance(no, ast.Import):
                achados.update(a.name.split(".")[0] for a in no.names)
            elif isinstance(no, ast.ImportFrom) and no.module:
                achados.add(no.module.split(".")[0])
        return achados

    def test_janela_e_sempre_disponivel_nao_importam_o_que_nao_devem(self):
        self.assertEqual(self.importados(janela) & self.PROIBIDOS, set())
        self.assertEqual(self.importados(sd) & self.PROIBIDOS, set())

    def test_nenhum_temporizador_de_fio_nem_execucao_dinamica(self):
        for modulo in (janela, sd):
            nomes = set()
            for no in ast.walk(ast.parse(ler_fonte(modulo))):
                if isinstance(no, ast.Name):
                    nomes.add(no.id)
                elif isinstance(no, ast.Attribute):
                    nomes.add(no.attr)
            self.assertEqual(
                nomes & {"Timer", "eval", "exec", "system", "popen", "__import__",
                         "RegisterHotKey", "event_generate", "winfo_interps", "clipboard_get",
                         "listen", "bind_all_hotkey", "accept"},
                set(), modulo.__name__)

    def test_so_o_trabalhador_chama_processar_e_voltar_ao_local(self):
        arvore = ast.parse(ler_fonte(janela))
        donos = {}

        def visitar(no, atual=None):
            if isinstance(no, ast.FunctionDef):
                atual = no.name
            if isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute):
                donos.setdefault(no.func.attr, set()).add(atual)
            for filho in ast.iter_child_nodes(no):
                visitar(filho, atual)

        visitar(arvore)
        self.assertEqual(donos["processar"], {"_trabalhar"})
        self.assertEqual(donos["voltar_ao_local"], {"_trabalhar"})

    def test_so_enviar_e_parar_entregam_texto_ao_nucleo_na_janela(self):
        arvore = ast.parse(ler_fonte(janela))
        donos = {}

        def visitar(no, atual=None):
            if isinstance(no, ast.FunctionDef):
                atual = no.name
            if isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute):
                if isinstance(no.func.value, ast.Name) and no.func.value.id == "controlador":
                    donos.setdefault(no.func.attr, set()).add(atual)
            for filho in ast.iter_child_nodes(no):
                visitar(filho, atual)

        visitar(arvore)
        # o botão Enviar e o Enter; P10: "Ver a tela" entrega só o texto fixo "tela"
        # comando de voz: `enviar_falado` só entrega pedido novo, depois do clique em Falar ou da chamada (tests/test_voz.py)
        self.assertEqual(donos["enviar_pedido_novo"], {"enviar_falado"})
        # 26/12/2026: `pedir_ao_quantum` serve ao Enviar e ao clique num item do menu, e a mais ninguém.
        self.assertEqual(donos["enviar"], {"pedir_ao_quantum", "pedir_tela"})
        chamam = {f.name for f in ast.walk(arvore) if isinstance(f, ast.FunctionDef) and f.name != "abrir_janela"
                  and any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                          and n.func.id == "pedir_ao_quantum" for n in ast.walk(f))}
        self.assertEqual(chamam, {"enviar", "escolher_item", "confirmar_item"})
        self.assertEqual(donos["parar"], {"parar"})
        # Fechar, X, prazo e Parar só entregam RECUSA.
        for nome in ("recusar_pendente", "encerrar"):
            self.assertTrue(donos.get(nome, set()) <= {"pedir_fechar", "fechar", "tratar",
                                                              "responder_com_botao", "responder_falando"}, nome)  # "Desistir da nota" e o "não" falado: só recusam

    def test_o_x_minimiza_e_so_o_sair_encerra(self):
        fonte = ler_fonte(janela)
        self.assertIn("raiz.iconify()", fonte)
        self.assertIn('estado["sempre"]', fonte)

    def test_nenhum_codigo_novo_toca_em_dados_ou_chaves(self):
        for modulo in (sd,):
            texto = ler_fonte(modulo)
            for proibido in ("dados", "quantum_memory", "quantum_facts", "API_KEY", "environ"):
                self.assertNotIn(proibido, texto, proibido)

    def test_o_autorizacao_nao_mudou(self):
        # O mesmo hash que a T30 fase 2 confere (arquivo que governa o sistema).
        from tests.test_t30f2_aprovacao import SHA256_AUTORIZACAO
        import autorizacao
        with open(autorizacao.__file__, "rb") as arquivo:
            conteudo = arquivo.read().replace(b"\r\n", b"\n")
        self.assertEqual(hashlib.sha256(conteudo).hexdigest(), SHA256_AUTORIZACAO)


# ---------------------------------------------------------------------------
# D1, D9, D12 — a janela de verdade (pulado sem tela)
# ---------------------------------------------------------------------------

@unittest.skipUnless(t30.tela_disponivel(), "sem tela ou sem Tk utilizável")
class TestJanelaSempreTkDeVerdade(unittest.TestCase):
    def setUp(self):
        NucleoDeRegistro.registro = []
        NucleoDeRegistro.perguntas = []

    def rodar(self, roteiro, caixa=None, visivel=False):
        caixa = caixa or Caixa(0.0)
        controlador = janela.Controlador(
            main.CanalColetor(), criar_nucleo=NucleoDeRegistro, perguntas_na_janela=True,
            relogio=sd.RelogioInatividade(agora=caixa))
        registro = {"erro": None}

        def ao_iniciar(w):
            def esperar_ate(condicao, depois, tentativas=500):
                def tick(n=tentativas):
                    try:
                        if condicao():
                            depois()
                        elif n <= 0:
                            registro["erro"] = "tempo esgotado"
                            w.raiz.destroy()
                        else:
                            w.raiz.after(10, tick, n - 1)
                    except Exception as erro:  # noqa: BLE001
                        registro["erro"] = repr(erro)
                        w.raiz.destroy()
                tick()
            try:
                roteiro(w, esperar_ate, registro, caixa)
            except Exception as erro:  # noqa: BLE001
                registro["erro"] = repr(erro)
                w.raiz.destroy()

        self.addCleanup(gc.collect)  # o Tk só pode ser recolhido no fio que o criou
        janela.abrir_janela(controlador, atraso_ms=10, ao_iniciar=ao_iniciar,
                            atraso_armar_ms=20, sempre=True, visivel=visivel)
        self.assertIsNone(registro["erro"])
        return registro

    def test_visivel_abre_na_tela_e_o_x_minimiza(self):
        def roteiro(w, esperar_ate, registro, caixa):
            registro["estado_inicial"] = w.raiz.state()

            def fechar():
                w.pedir_fechar()
                esperar_ate(lambda: w.raiz.state() == "iconic", terminou)

            def terminou():
                registro["depois_do_x"] = w.raiz.state()
                w.raiz.destroy()

            esperar_ate(lambda: w.raiz.winfo_viewable() and str(w.enviar["state"]) == "normal", fechar)

        registro = self.rodar(roteiro, visivel=True)
        self.assertEqual((registro["estado_inicial"], registro["depois_do_x"]), ("normal", "iconic"))

    def test_abertura_sem_textos_tecnicos_mas_com_os_avisos(self):
        import queue
        fila = queue.Queue()
        canal = janela.CanalJanela(fila, canal_terminal=main.CanalColetor(), na_janela=True)
        canal.abrindo = True
        for linha in ("=" * 50, "QUANTUM v2.0.0 - Assistente científico", "✓ Histórico JSONL carregado: 0 registros",
                      "✓ AI Engine carregado.", "", "\nDigite 'sair' para encerrar.", "Comandos: sair, ajuda",
                      main.porta_guardiao.AVISO_SEM_GUARDIAO):
            canal.escrever(linha)
        self.assertTrue(fila.empty())
        canal.escrever("⚠️ Não consegui criar a pasta dados/")      # aviso nunca é escondido
        self.assertIn("pasta dados", fila.get_nowait()[1])
        canal.abrindo = False
        canal.escrever("✓ Feito")                                     # depois de abrir, tudo aparece
        self.assertEqual(fila.get_nowait()[1], "✓ Feito\n")

    def test_abre_minimizada_x_minimiza_e_sair_encerra(self):
        def roteiro(w, esperar_ate, registro, caixa):
            registro["estado_inicial"] = w.raiz.state()
            w.raiz.deiconify()
            w.raiz.update()
            w.pedir_fechar()
            w.raiz.update()
            registro["depois_do_x"] = w.raiz.state()

            def pronto():
                return str(w.enviar["state"]) == "normal"

            def sair():
                w.campo.insert(0, "sair")
                w.enviar.invoke()

            esperar_ate(pronto, sair)

        registro = self.rodar(roteiro)
        self.assertEqual(registro["estado_inicial"], "iconic")
        self.assertEqual(registro["depois_do_x"], "iconic")  # o processo segue vivo
        self.assertEqual(NucleoDeRegistro.registro[-1], "processar:sair")

    def test_pergunta_traz_a_janela_de_volta_e_x_com_pergunta_recusa_e_minimiza(self):
        def roteiro(w, esperar_ate, registro, caixa):
            def pronto():
                return str(w.enviar["state"]) == "normal"

            def pedir():
                registro["antes"] = w.raiz.state()
                w.campo.insert(0, "pedir")
                w.enviar.invoke()
                esperar_ate(lambda: w.aprovacao() is not None, com_pedido)

            def com_pedido():
                registro["com_pedido"] = w.raiz.state()
                w.pedir_fechar()  # X com pergunta esperando: recusa e minimiza
                # A recusa chega antes de a tela se redesenhar: espera também a janela de autorização fechar.
                esperar_ate(lambda: NucleoDeRegistro.perguntas == ["EOF"] and w.aprovacao() is None, depois_da_recusa)

            def depois_da_recusa():
                w.raiz.update()
                registro["depois"] = w.raiz.state()
                registro["janela_de_autorizacao"] = w.aprovacao()
                esperar_ate(pronto, sair)

            def sair():
                w.campo.insert(0, "sair")
                w.enviar.invoke()

            esperar_ate(pronto, pedir)

        registro = self.rodar(roteiro)
        self.assertEqual(registro["antes"], "iconic")
        self.assertEqual(registro["com_pedido"], "normal")  # D12
        self.assertEqual(registro["depois"], "iconic")
        self.assertIsNone(registro["janela_de_autorizacao"])
        self.assertEqual(NucleoDeRegistro.perguntas, ["EOF"])

    def test_ao_voltar_depois_de_60_minutos_limpa_a_tela_e_diz_o_modo(self):
        def roteiro(w, esperar_ate, registro, caixa):
            def pronto():
                return str(w.enviar["state"]) == "normal"

            def testar():
                w.mostrar("conversa antiga\n")
                # 59 minutos: nada muda.
                caixa.agora = 3599
                w.ao_voltar(SimpleNamespace(widget=w.raiz))
                registro["aos_59"] = w.tela.get("1.0", "end-1c")
                # 60 minutos: a tela é limpa e diz o modo.
                caixa.agora = 3600
                w.ao_voltar(SimpleNamespace(widget=w.raiz))
                registro["aos_60"] = w.tela.get("1.0", "end-1c")
                # Evento de outro widget não conta.
                w.mostrar("depois\n")
                w.ao_voltar(SimpleNamespace(widget=w.tela))
                registro["outro_widget"] = w.tela.get("1.0", "end-1c")
                w.campo.insert(0, "sair")
                w.enviar.invoke()

            esperar_ate(pronto, testar)

        registro = self.rodar(roteiro)
        self.assertIn("conversa antiga", registro["aos_59"])
        self.assertNotIn("conversa antiga", registro["aos_60"])
        self.assertIn("Escondi a conversa anterior, porque fiquei 60 min sem uso. Modo atual: nuvem.",
                      registro["aos_60"])
        self.assertIn("Volta ao local na próxima mensagem.", registro["aos_60"])
        self.assertIn("depois", registro["outro_widget"])
        # Limpar a tela não mexe no núcleo; quem mexe é a primeira mensagem depois de 60 min,
        # que primeiro volta ao local (D10) e só então chega ao núcleo.
        self.assertEqual(NucleoDeRegistro.registro, ["voltar", "processar:sair"])

    def test_restaurar_a_janela_de_verdade_limpa_a_tela_e_o_foco_tambem(self):
        def roteiro(w, esperar_ate, registro, caixa):
            def pronto():
                return str(w.enviar["state"]) == "normal"

            def testar():
                registro["ligados"] = (w.raiz.bind("<Map>"), w.raiz.bind("<FocusIn>"))
                w.mostrar("conversa antiga\n")
                caixa.agora = 3600
                w.raiz.deiconify()  # volta de minimizada: o <Map> real do Tk
                w.raiz.update()
                registro["depois_do_map"] = w.tela.get("1.0", "end-1c")
                w.mostrar("outra linha\n")
                w.raiz.focus_force()
                w.raiz.update()
                registro["depois_do_foco"] = w.tela.get("1.0", "end-1c")
                # O erro dentro de um comando do Tk aparece na janela, só com o tipo.
                w.raiz.report_callback_exception(KeyError, KeyError("segredo-digitado"), None)
                registro["erro_tk"] = w.tela.get("1.0", "end-1c")
                w.campo.insert(0, "sair")
                w.enviar.invoke()

            esperar_ate(pronto, testar)

        registro = self.rodar(roteiro)
        self.assertTrue(all(registro["ligados"]))
        self.assertNotIn("conversa antiga", registro["depois_do_map"])
        self.assertIn("Escondi a conversa anterior", registro["depois_do_map"])
        self.assertIn("Escondi a conversa anterior", registro["depois_do_foco"])
        self.assertIn("KeyError", registro["erro_tk"])
        self.assertNotIn("segredo-digitado", registro["erro_tk"])

    def test_nao_limpa_a_tela_com_pergunta_do_portao_esperando(self):
        def roteiro(w, esperar_ate, registro, caixa):
            def pronto():
                return str(w.enviar["state"]) == "normal"

            def pedir():
                w.campo.insert(0, "pedir")
                w.enviar.invoke()
                esperar_ate(lambda: w.aprovacao() is not None, com_pedido)

            def com_pedido():
                caixa.agora = 99999
                w.mostrar("texto antes da pergunta\n")
                w.ao_voltar(SimpleNamespace(widget=w.raiz))
                registro["tela"] = w.tela.get("1.0", "end-1c")
                w.recusar_aprovacao()
                esperar_ate(pronto, sair)

            def sair():
                w.campo.insert(0, "sair")
                w.enviar.invoke()

            esperar_ate(pronto, pedir)

        registro = self.rodar(roteiro)
        self.assertIn("texto antes da pergunta", registro["tela"])

    def test_falha_ao_iniciar_no_sempre_mantem_a_janela_visivel_com_o_aviso(self):
        def quebra(_canal):
            raise RuntimeError("x")

        controlador = janela.Controlador(
            main.CanalColetor(), criar_nucleo=quebra, perguntas_na_janela=True,
            relogio=sd.RelogioInatividade())
        registro = {}

        def ao_iniciar(w):
            def olhar(n=300):
                if w.estado["falhou"] or n <= 0:
                    registro["falhou"] = w.estado["falhou"]
                    registro["estado"] = w.raiz.state()
                    registro["tela"] = w.tela.get("1.0", "end-1c")
                    w.pedir_fechar()  # com a falha, o X fecha de verdade
                else:
                    w.raiz.after(10, olhar, n - 1)
            olhar()

        self.addCleanup(gc.collect)  # o Tk só pode ser recolhido no fio que o criou
        janela.abrir_janela(controlador, atraso_ms=10, ao_iniciar=ao_iniciar,
                            atraso_armar_ms=20, sempre=True)
        self.assertTrue(registro["falhou"])
        self.assertEqual(registro["estado"], "normal")
        self.assertIn("Não foi possível iniciar: RuntimeError", registro["tela"])


if __name__ == "__main__":
    unittest.main()
