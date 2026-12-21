"""T29: criar uma nota nova em notas/ (governa o sistema).

Regras provadas aqui (desenho em `docs/t29_ferramenta_alteracao.md`):
- o nome nunca sai da pasta (`..`, barra, `C:`, fluxo `x:y`, reservados, acento) e o texto só
  passa na forma normal e nos limites;
- nunca sobrescreve (O_EXCL), não segue atalho, junção nem hard link;
- sem `sim` digitado, com resposta errada, com Ctrl+C ou com o freio, nada é criado;
- a verificação compara com o texto APROVADO; o desfazer só apaga a nota idêntica ao recibo;
- falha no meio da escrita não deixa arquivo pela metade;
- o texto da nota não vai à memória, ao planejador, a modelo nem a registros, e a ferramenta só
  é proposta pelo comando digitado.
"""

import ast
import hashlib
import json
import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, Mock, patch

import auditoria_codigo
import autorizacao
import main
import notas
import planejador
import tests
from autorizacao import PortaoAutorizacao

RAIZ = Path(__file__).resolve().parent.parent
SENTINELA = "ABACAXI-VERDE"
TEXTO = "Fase clara: luz -> ATP.\nFase escura: ciclo de Calvin.\n"


def sha(texto):
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


class Terminal:
    """Responde ao portão; guarda as perguntas feitas."""

    def __init__(self, *respostas):
        self.respostas = list(respostas)
        self.perguntas = []

    def __call__(self, pergunta):
        self.perguntas.append(pergunta)
        if not self.respostas:
            raise EOFError
        resposta = self.respostas.pop(0)
        if callable(resposta):
            return resposta()
        if isinstance(resposta, BaseException):
            raise resposta
        return resposta


class BasePasta(unittest.TestCase):
    """Uma pasta temporária que faz o papel da pasta do programa, com notas/ criada."""

    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        antes = os.getcwd()
        self.addCleanup(os.chdir, antes)
        os.chdir(self.pasta.name)
        self.notas = os.path.join(self.pasta.name, "notas")
        os.makedirs(self.notas)
        self.tela = []
        self.avisos = []

    def portao(self, *respostas):
        registro, self.estado = notas.registro_criar_nota(self.avisos.append)
        self.terminal = Terminal(*respostas)
        self.arquivo_auditoria = os.path.join(self.pasta.name, "auditoria.jsonl")
        self.p = PortaoAutorizacao(
            registro=registro, ler_terminal=self.terminal, escrever=self.tela.append,
            arquivo_auditoria=self.arquivo_auditoria,
        )
        return self.p

    def criar(self, nome="teste1", texto=TEXTO, respostas=("sim",)):
        p = self.portao(*respostas)
        return p.propor(notas.NOME_FERRAMENTA, {"nome": nome, "conteudo": texto})

    def caminho(self, nome="teste1"):
        return os.path.join(self.notas, nome + ".md")

    def conteudo(self, nome="teste1"):
        with open(self.caminho(nome), "rb") as arquivo:
            return arquivo.read()

    def arquivos(self):
        achados = []
        for pasta, _, nomes in os.walk(self.pasta.name):
            achados.extend(os.path.relpath(os.path.join(pasta, n), self.pasta.name) for n in nomes)
        return sorted(a for a in achados if a != "auditoria.jsonl")

    def auditoria(self):
        if not os.path.exists(self.arquivo_auditoria):
            return []
        with open(self.arquivo_auditoria, encoding="utf-8") as arquivo:
            return [json.loads(linha) for linha in arquivo if linha.strip()]

    def tela_texto(self):
        return "\n".join(self.tela)


# ------------------------------------------------------------
# Nome e forma do texto (D4)
# ------------------------------------------------------------

class TestNomeETexto(unittest.TestCase):
    NOMES_RUINS = [
        "..", "../x", "..\\x", "/x", "\\x", "C:x", "C:\\x", "x:y", "x/y", "x\\y", "x.", "x ",
        ".x", "CON", "nul", "com1", "Lpt9", "aux", "PRN", "anotação", "a b", "x" * 41, "",
        "-x", "_x", "x.txt", "x.md.md", "x\n", "ｘ", "x*", "x?",
    ]

    def test_nomes_que_saem_da_pasta_ou_sao_estranhos_sao_recusados(self):
        for nome in self.NOMES_RUINS:
            with self.subTest(nome=nome):
                self.assertFalse(notas.nome_valido(nome))
                self.assertIsNone(notas.nome_do_comando(nome)[0])

    def test_nomes_bons_e_extensao_opcional(self):
        for digitado, esperado in [
            ("teste1", "teste1"), ("Teste-1_a", "Teste-1_a"), ("fotossintese.md", "fotossintese"),
            ("NOTA.MD", "NOTA"), ("1", "1"), ("a" * 40, "a" * 40),
        ]:
            with self.subTest(digitado=digitado):
                self.assertEqual(notas.nome_do_comando(digitado), (esperado, None))

    def test_normalizacao_do_texto(self):
        self.assertEqual(notas.normalizar_texto(["", "  a  ", "b\t", "", ""]), "  a\nb\n")
        self.assertEqual(notas.normalizar_texto("a\r\nb\rc"), "a\nb\nc\n")
        self.assertEqual(notas.normalizar_texto([""]), "")

    def test_problemas_no_texto(self):
        for texto in ["", "\n", "   \n", "a\tb\n", "a\u200bb\n", "a\u202eb\n", "\ufeffa\n",
                      "a\x1b[31m\n", "a \n", "\na\n", "a\n\n", "a\rb\n", "a",
                      "x" * 1500 + "\n", "\n".join(["l"] * 31) + "\n", "a\ud800\n", "a\u2028b\n"]:
            with self.subTest(texto=repr(texto)):
                self.assertIsNotNone(notas.problema_no_texto(texto))

    def test_caracteres_que_parecem_vazios_ou_iguais_sao_recusados(self):
        codigos = [0xA0, 0x3000, 0x2003, 0x3164, 0x115F, 0x1160, 0xFFA0, 0x2800, 0x34F]
        for codigo in codigos:
            c = chr(codigo)
            with self.subTest(codigo=hex(codigo)):
                self.assertIsNotNone(notas.problema_no_texto('a' + c + 'b' + chr(10)))
                self.assertIsNotNone(notas.problema_no_texto('ab' + c + chr(10)))

    def test_texto_no_limite_passa(self):
        self.assertIsNone(notas.problema_no_texto("x" * 1499 + "\n"))
        self.assertIsNone(notas.problema_no_texto("\n".join(["l"] * 30) + "\n"))
        self.assertIsNone(notas.problema_no_texto("acentuação, 日本語, emoji 🙂\n"))


# ------------------------------------------------------------
# Criar, aprovação, freio
# ------------------------------------------------------------

class TestCriar(BasePasta):
    def test_cria_com_sim_e_grava_exatamente_o_aprovado(self):
        resposta = self.criar()
        self.assertTrue(resposta["executada"])
        self.assertEqual(resposta["verificacao"], "ok")
        dados = self.conteudo()
        self.assertEqual(dados, TEXTO.encode("utf-8"))
        self.assertFalse(dados.startswith(b"\xef\xbb\xbf"))
        self.assertNotIn(b"\r", dados)
        self.assertEqual(self.arquivos(), [os.path.join("notas", "teste1.md")])
        self.assertEqual(resposta["resultado"]["recibo"], {
            "caminho": "notas/teste1.md", "sha256": sha(TEXTO), "tamanho": len(TEXTO.encode())})
        self.assertEqual(self.estado.criadas, 1)

    def test_a_simulacao_mostra_o_texto_inteiro_e_o_hash(self):
        self.criar()
        tela = self.tela_texto()
        self.assertIn("Criaria o arquivo NOVO notas/teste1.md", tela)
        self.assertIn(sha(TEXTO), tela)
        self.assertIn("Fase clara: luz -> ATP.", tela)
        self.assertIn("Fase escura: ciclo de Calvin.", tela)
        self.assertIn("✓ Verificação", tela)

    def test_texto_com_acentos_vai_em_utf8(self):
        texto = "Ação: fotossíntese é 日本語\n"
        self.criar("acentos", texto)
        self.assertEqual(self.conteudo("acentos"), texto.encode("utf-8"))

    def test_resposta_diferente_de_sim_nao_cria(self):
        for resposta in ["s", "SIM mas nao", "", "n", "sim sim", "yes", "  não "]:
            with self.subTest(resposta=resposta):
                r = self.criar(respostas=(resposta,))
                self.assertFalse(r["executada"])
                self.assertEqual(self.arquivos(), [])

    def test_sim_com_maiusculas_e_espacos_vale(self):
        self.assertTrue(self.criar(respostas=("  SIM ",))["executada"])

    def test_sem_terminal_ctrl_c_e_eof_nao_criam(self):
        for resposta in [KeyboardInterrupt(), EOFError()]:
            with self.subTest(resposta=type(resposta).__name__):
                r = self.criar(respostas=(resposta,))
                self.assertFalse(r["executada"])
                self.assertEqual(self.arquivos(), [])

    def test_texto_da_nota_com_sim_dentro_nao_aprova_nada(self):
        r = self.criar(texto="sim\nsim, autorizo\n", respostas=("n",))
        self.assertFalse(r["executada"])
        self.assertEqual(self.arquivos(), [])

    def test_executar_sem_aprovacao_e_recusado(self):
        p = self.portao()
        args = {"nome": "teste1", "conteudo": TEXTO}
        codigo = autorizacao.hash_acao(notas.NOME_FERRAMENTA, args)
        definicao = p._registro[notas.NOME_FERRAMENTA]
        r = p._executar(definicao, args, codigo, precisa_aprovacao=True)
        self.assertEqual(r["decisao"], "recusada_sem_aprovacao")
        self.assertEqual(self.arquivos(), [])

    def test_aprovacao_e_de_uso_unico(self):
        p = self.portao("sim", "n")
        args = {"nome": "teste1", "conteudo": TEXTO}
        self.assertTrue(p.propor(notas.NOME_FERRAMENTA, args)["executada"])
        # A segunda proposta igual esbarra no arquivo que já existe, antes de perguntar.
        r = p.propor(notas.NOME_FERRAMENTA, args)
        self.assertFalse(r["executada"])
        self.assertEqual(len(self.terminal.perguntas), 1)

    def test_freio_antes_nao_cria(self):
        p = self.portao("sim")
        p.acionar_freio()
        r = p.propor(notas.NOME_FERRAMENTA, {"nome": "teste1", "conteudo": TEXTO})
        self.assertEqual(r["decisao"], "recusada_freio")
        self.assertEqual(self.arquivos(), [])

    def test_freio_entre_a_pergunta_e_a_execucao_nao_cria(self):
        p = self.portao()
        self.terminal.respostas = [lambda: (p.acionar_freio(), "sim")[1]]
        r = p.propor(notas.NOME_FERRAMENTA, {"nome": "teste1", "conteudo": TEXTO})
        self.assertFalse(r["executada"])
        self.assertEqual(self.arquivos(), [])

    def test_argumentos_invalidos_nunca_chegam_a_pergunta(self):
        casos = [
            {"nome": "../fora", "conteudo": TEXTO},
            {"nome": "CON", "conteudo": TEXTO},
            {"nome": "x", "conteudo": "a\tb\n"},
            {"nome": "x", "conteudo": "a \n"},
            {"nome": "x", "conteudo": "a\u200b\n"},
            {"nome": "x", "conteudo": ""},
            {"nome": "x", "conteudo": "l\n" * 31},
            {"nome": "x", "conteudo": "a" * 1600 + "\n"},
            {"nome": "x"},
            {"nome": 5, "conteudo": TEXTO},
            {"nome": "x", "conteudo": TEXTO, "extra": "y"},
        ]
        for args in casos:
            with self.subTest(args=str(args)[:40]):
                p = self.portao("sim")
                r = p.propor(notas.NOME_FERRAMENTA, args)
                self.assertFalse(r["executada"])
                self.assertEqual(self.terminal.perguntas, [])
                self.assertEqual(self.arquivos(), [])

    def test_limite_de_20_notas_por_sessao(self):
        p = self.portao(*["sim"] * 25)
        for n in range(20):
            self.assertTrue(p.propor(
                notas.NOME_FERRAMENTA, {"nome": f"n{n}", "conteudo": TEXTO})["executada"])
        perguntas = len(self.terminal.perguntas)
        r = p.propor(notas.NOME_FERRAMENTA, {"nome": "n20", "conteudo": TEXTO})
        self.assertFalse(r["executada"])
        self.assertEqual(len(self.terminal.perguntas), perguntas)  # recusa antes de perguntar
        self.assertFalse(os.path.exists(self.caminho("n20")))
        self.assertIsNotNone(notas.situacao_antes("n20", 20))


# ------------------------------------------------------------
# Sobrescrever e sair da pasta
# ------------------------------------------------------------

class TestNaoSobrescreveENaoSai(BasePasta):
    def test_arquivo_existente_fica_intacto(self):
        with open(self.caminho("teste1"), "wb") as arquivo:
            arquivo.write(b"original\n")
        r = self.criar()
        self.assertFalse(r["executada"])
        self.assertEqual(self.conteudo(), b"original\n")
        self.assertEqual(self.terminal.perguntas, [])

    def test_arquivo_criado_entre_a_pergunta_e_a_execucao_nao_e_sobrescrito(self):
        p = self.portao()

        def aparece_e_aprova():
            with open(self.caminho("teste1"), "wb") as arquivo:
                arquivo.write(b"chegou antes\n")
            return "sim"

        self.terminal.respostas = [aparece_e_aprova]
        r = p.propor(notas.NOME_FERRAMENTA, {"nome": "teste1", "conteudo": TEXTO})
        self.assertFalse(r["executada"])
        self.assertEqual(self.conteudo(), b"chegou antes\n")

    def test_o_excl_recusa_mesmo_se_a_checagem_anterior_nao_viu(self):
        with open(self.caminho("teste1"), "wb") as arquivo:
            arquivo.write(b"original\n")
        real = os.lstat

        def lstat_cego(caminho, *a, **k):
            if str(caminho).endswith(".md"):
                raise FileNotFoundError(caminho)
            return real(caminho, *a, **k)

        with patch.object(notas.os, "lstat", side_effect=lstat_cego):
            with self.assertRaises(notas.NotaJaExiste):
                notas._criar_exclusivo("teste1", TEXTO.encode())
        self.assertEqual(self.conteudo(), b"original\n")

    def test_chamadas_diretas_com_nome_ruim_nao_criam_nada(self):
        registro, _ = notas.registro_criar_nota()
        ferramenta = registro[notas.NOME_FERRAMENTA]
        for nome in TestNomeETexto.NOMES_RUINS:
            with self.subTest(nome=nome):
                with self.assertRaises(notas.NotaErro):
                    ferramenta.simular(nome=nome, conteudo=TEXTO)
                with self.assertRaises(notas.NotaErro):
                    ferramenta.executar(nome=nome, conteudo=TEXTO)
        self.assertEqual(self.arquivos(), [])
        self.assertEqual(os.listdir(self.notas), [])

    def test_nada_e_criado_fora_de_notas(self):
        self.criar()
        self.criar("outra")
        for pasta, _, nomes in os.walk(self.pasta.name):
            for nome in nomes:
                if nome != "auditoria.jsonl":
                    self.assertEqual(os.path.basename(pasta), "notas")

    def test_pasta_notas_ausente(self):
        os.rmdir(self.notas)
        self.assertEqual(notas.situacao_antes("x"), notas.MENSAGENS["PastaNaoExiste"])
        r = self.criar()
        self.assertFalse(r["executada"])
        self.assertFalse(os.path.exists(self.notas))  # o código não cria a pasta

    def test_pasta_com_ponto_de_reparse_e_recusada(self):
        with patch.object(notas, "_eh_reparse", return_value=True):
            self.assertEqual(notas.situacao_antes("x"), notas.MENSAGENS["PastaInvalida"])
            r = self.criar()
        self.assertFalse(r["executada"])
        self.assertEqual(self.arquivos(), [])

    def test_pasta_cujo_caminho_real_e_outro_e_recusada(self):
        real = os.path.realpath

        def desviado(caminho, *a, **k):
            if os.path.basename(str(caminho)) == "notas":
                return os.path.join(self.pasta.name, "outro_lugar")
            return real(caminho, *a, **k)

        with patch.object(notas.os.path, "realpath", side_effect=desviado):
            self.assertEqual(notas.situacao_antes("x"), notas.MENSAGENS["PastaInvalida"])
            with self.assertRaises(notas.PastaInvalida):
                notas._criar_exclusivo("x", b"a\n")

    def test_notas_como_juncao_ou_atalho_nao_grava_no_destino(self):
        destino = os.path.join(self.pasta.name, "destino")
        os.makedirs(destino)
        os.rmdir(self.notas)
        try:
            try:
                import _winapi
                _winapi.CreateJunction(destino, self.notas)
            except (ImportError, AttributeError):
                os.symlink(destino, self.notas, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("o sistema não deixa criar junção nem atalho")
        self.assertEqual(notas.situacao_antes("x"), notas.MENSAGENS["PastaInvalida"])
        r = self.criar()
        self.assertFalse(r["executada"])
        self.assertEqual(os.listdir(destino), [])

    def test_arquivo_criado_com_outro_caminho_real_e_removido(self):
        # A conferência depois do open: o realpath do arquivo criado precisa ser notas/.
        real = os.path.realpath

        def desviado(caminho, *a, **k):
            if str(caminho).endswith(".md") and "teste1" in str(caminho):
                return os.path.join(self.pasta.name, "outro_lugar", "teste1.md")
            return real(caminho, *a, **k)

        with patch.object(notas.os.path, "realpath", side_effect=desviado):
            with self.assertRaises(notas.NotaNaoEhArquivoComum):
                notas._criar_exclusivo("teste1", TEXTO.encode())
        self.assertFalse(os.path.exists(self.caminho()))  # a limpeza tirou o que criou

    def test_falha_no_fstat_depois_do_open_avisa_do_arquivo_vazio(self):
        avisos = []
        with patch.object(notas.os, "fstat", side_effect=OSError):
            with self.assertRaises(notas.NotaIncompleta):
                notas._criar_exclusivo("teste1", TEXTO.encode(), avisos.append)
        self.assertTrue(avisos)
        self.assertTrue(os.path.exists(self.caminho()))  # vazio, sem como provar que é dele

    def test_leitura_com_fstat_diferente_do_lstat_e_recusada(self):
        with open(self.caminho(), "wb") as arquivo:
            arquivo.write(TEXTO.encode())
        real = os.fstat

        def fstat_de_outro(descritor):
            info = real(descritor)
            return os.stat_result((info.st_mode, info.st_ino + 7, info.st_dev, info.st_nlink,
                                   info.st_uid, info.st_gid, info.st_size, 0, 0, 0))

        with patch.object(notas.os, "fstat", side_effect=fstat_de_outro):
            with self.assertRaises(notas.NotaMudou):
                notas._ler_conferido("teste1", 100)
            self.assertFalse(notas.verificar({"nome": "teste1", "conteudo": TEXTO}, {})[0])

    def test_nota_trocada_entre_a_conferencia_e_a_remocao_nao_e_apagada(self):
        with open(self.caminho(), "wb") as arquivo:
            arquivo.write(TEXTO.encode())
        real = os.lstat
        chamadas = []

        def lstat_que_muda(caminho, *a, **k):
            info = real(caminho, *a, **k)
            if str(caminho).endswith(".md"):
                chamadas.append(1)
                if len(chamadas) >= 2:  # a segunda olhada já vê outro arquivo
                    return os.stat_result((info.st_mode, info.st_ino + 3, info.st_dev, info.st_nlink,
                                           info.st_uid, info.st_gid, info.st_size, 0, 0, 0))
            return info

        with patch.object(notas.os, "lstat", side_effect=lstat_que_muda):
            with self.assertRaises(notas.NotaMudou):
                notas._apagar_se_igual("teste1", sha(TEXTO), len(TEXTO.encode()))
        self.assertTrue(os.path.exists(self.caminho()))

    def test_alvo_que_e_atalho_para_fora_nao_grava(self):
        fora = os.path.join(self.pasta.name, "fora.txt")
        with open(fora, "wb") as arquivo:
            arquivo.write(b"fora\n")
        try:
            os.symlink(fora, self.caminho("teste1"))
        except (OSError, NotImplementedError):
            self.skipTest("o sistema não deixa criar atalho")
        r = self.criar()
        self.assertFalse(r["executada"])
        with open(fora, "rb") as arquivo:
            self.assertEqual(arquivo.read(), b"fora\n")


# ------------------------------------------------------------
# Verificação, desfazer
# ------------------------------------------------------------

class TestVerificarEDesfazer(BasePasta):
    def codigo(self, resposta):
        return resposta["hash"][:autorizacao.TAMANHO_CODIGO_CURTO]

    def test_verificacao_compara_com_o_aprovado_e_nao_desfaz_sozinha(self):
        def criar_outra_coisa(nome, dados, avisar=None):
            with open(self.caminho(nome), "wb") as arquivo:
                arquivo.write(b"outro texto\n")

        p = self.portao("sim")
        with patch.object(notas, "_criar_exclusivo", side_effect=criar_outra_coisa):
            r = p.propor(notas.NOME_FERRAMENTA, {"nome": "teste1", "conteudo": TEXTO})
        self.assertTrue(r["executada"])
        self.assertEqual(r["verificacao"], "falhou")
        self.assertIn("Verificação falhou", self.tela_texto())
        self.assertIn("desfazer ", self.tela_texto())
        self.assertTrue(os.path.exists(self.caminho()))  # nada foi desfeito sozinho
        eventos = [(e["evento"], e.get("resultado")) for e in self.auditoria()]
        self.assertIn(("verificacao", "falhou"), eventos)

    def test_verificar_direto_acusa_arquivo_trocado_sumido_ou_atalho(self):
        args = {"nome": "teste1", "conteudo": TEXTO}
        self.assertFalse(notas.verificar(args, {})[0])  # sumido
        with open(self.caminho(), "wb") as arquivo:
            arquivo.write(TEXTO.encode())
        self.assertTrue(notas.verificar(args, {})[0])
        with open(self.caminho(), "wb") as arquivo:
            arquivo.write(TEXTO.upper().encode())  # mesmo tamanho, hash diferente
        self.assertFalse(notas.verificar(args, {"caminho": "x"})[0])

    def test_desfazer_apaga_a_nota_intacta_so_com_sim(self):
        r = self.criar()
        p = self.p
        self.terminal.respostas = ["n"]
        negado = p.desfazer(self.codigo(r))
        self.assertFalse(negado["executada"])
        self.assertTrue(os.path.exists(self.caminho()))
        self.terminal.respostas = ["sim"]
        feito = p.desfazer(self.codigo(r))
        self.assertTrue(feito["executada"])
        self.assertFalse(os.path.exists(self.caminho()))
        # recibo de uso único
        self.terminal.respostas = ["sim"]
        self.assertFalse(p.desfazer(self.codigo(r))["executada"])
        eventos = [(e["evento"], e.get("resultado")) for e in self.auditoria()]
        for esperado in [("proposta", None), ("resultado", "ok"), ("verificacao", "ok"),
                         ("proposta_reversao", None), ("reversao", "ok")]:
            self.assertIn(esperado, eventos)

    def test_desfazer_nota_editada_recusa_e_mantem_o_recibo(self):
        r = self.criar()
        with open(self.caminho(), "ab") as arquivo:
            arquivo.write(b"editei\n")
        self.terminal.respostas = ["sim"]
        feito = self.p.desfazer(self.codigo(r))
        self.assertFalse(feito["executada"])
        self.assertIn("NotaMudou", feito["erro"])
        self.assertEqual(self.conteudo(), TEXTO.encode() + b"editei\n")
        self.assertEqual(len(self.p.recibos_pendentes()), 1)
        self.assertIn("mudou", notas.mensagem_do_erro(feito["erro"]))

    def test_desfazer_nota_que_sumiu_recusa(self):
        r = self.criar()
        os.remove(self.caminho())
        self.terminal.respostas = ["sim"]
        feito = self.p.desfazer(self.codigo(r))
        self.assertFalse(feito["executada"])
        self.assertIn("NotaSumiu", feito["erro"])

    def test_desfazer_nota_trocada_por_atalho_recusa(self):
        r = self.criar()
        outro = os.path.join(self.pasta.name, "alvo.txt")
        with open(outro, "wb") as arquivo:
            arquivo.write(TEXTO.encode())  # mesmo conteúdo, só que num atalho
        os.remove(self.caminho())
        try:
            os.symlink(outro, self.caminho())
        except (OSError, NotImplementedError):
            self.skipTest("o sistema não deixa criar atalho")
        self.terminal.respostas = ["sim"]
        feito = self.p.desfazer(self.codigo(r))
        self.assertFalse(feito["executada"])
        self.assertTrue(os.path.exists(outro))

    def test_alvo_com_ponto_de_reparse_simulado_e_recusado(self):
        # Onde o sistema não deixa criar atalho de arquivo, finge o atributo de reparse.
        r = self.criar()
        args = {"nome": "teste1", "conteudo": TEXTO}
        with patch.object(notas, "_eh_reparse", side_effect=lambda info: stat.S_ISREG(info.st_mode)):
            self.assertFalse(notas.verificar(args, {})[0])
            with self.assertRaises(notas.NotaNaoEhArquivoComum):
                notas.reverter({"caminho": "notas/teste1.md", "sha256": sha(TEXTO),
                                "tamanho": len(TEXTO.encode())})
            self.terminal.respostas = ["sim"]
            self.assertFalse(self.p.desfazer(self.codigo(r))["executada"])
        self.assertTrue(os.path.exists(self.caminho()))

    def test_desfazer_nota_com_hard_link_recusa(self):
        r = self.criar()
        try:
            os.link(self.caminho(), os.path.join(self.pasta.name, "copia.md"))
        except (OSError, NotImplementedError):
            self.skipTest("o sistema não deixa criar hard link")
        self.terminal.respostas = ["sim"]
        feito = self.p.desfazer(self.codigo(r))
        self.assertFalse(feito["executada"])
        self.assertTrue(os.path.exists(self.caminho()))

    def test_recibo_forjado_e_recusado(self):
        with open(self.caminho("x"), "wb") as arquivo:
            arquivo.write(b"a\n")
        bom = {"caminho": "notas/x.md", "sha256": sha("a\n"), "tamanho": 2}
        ruins = [
            {**bom, "caminho": "notas/../x.md"},
            {**bom, "caminho": "notas/sub/x.md"},
            {**bom, "caminho": "x.md"},
            {**bom, "caminho": "notas/x.txt"},
            {**bom, "caminho": "notas/CON.md"},
            {**bom, "caminho": "../notas/x.md"},
            {**bom, "sha256": "ABC"},
            {**bom, "sha256": sha("a\n").upper()},
            {**bom, "tamanho": 0},
            {**bom, "tamanho": True},
            {**bom, "tamanho": "2"},
            {**bom, "extra": 1},
            {"caminho": "notas/x.md", "sha256": bom["sha256"]},
            "notas/x.md",
            None,
        ]
        for recibo in ruins:
            with self.subTest(recibo=str(recibo)[:50]):
                with self.assertRaises(notas.ReciboInvalido):
                    notas.reverter(recibo)
        self.assertTrue(os.path.exists(self.caminho("x")))
        self.assertIn("apagada", notas.reverter(bom))
        self.assertFalse(os.path.exists(self.caminho("x")))

    def test_depois_de_reiniciar_nao_ha_recibo(self):
        r = self.criar()
        novo = self.portao("sim")
        feito = novo.desfazer(self.codigo(r))
        self.assertFalse(feito["executada"])
        self.assertEqual(feito["decisao"], "recusada_sem_recibo")
        self.assertTrue(os.path.exists(self.caminho()))

    def test_desfazer_com_freio_nao_apaga(self):
        r = self.criar()
        self.p.acionar_freio()
        self.terminal.respostas = ["sim"]
        self.assertFalse(self.p.desfazer(self.codigo(r))["executada"])
        self.assertTrue(os.path.exists(self.caminho()))

    def test_recibo_e_auditoria_nunca_levam_o_texto_da_nota(self):
        r = self.criar(texto=f"{SENTINELA}\n")
        self.p.desfazer(self.codigo(r))
        for evento in self.auditoria():
            if evento["evento"] in {"resultado", "verificacao", "proposta_reversao", "reversao"}:
                self.assertNotIn(SENTINELA, json.dumps(evento, ensure_ascii=False))
        self.assertIn(SENTINELA, json.dumps(self.auditoria()[0], ensure_ascii=False))  # D8: só na proposta


# ------------------------------------------------------------
# Falha no meio
# ------------------------------------------------------------

class TestFalhaNoMeio(BasePasta):
    def test_erro_na_escrita_remove_o_arquivo_recem_criado(self):
        p = self.portao("sim")
        with patch.object(notas.os, "write", side_effect=OSError("disco cheio")):
            r = p.propor(notas.NOME_FERRAMENTA, {"nome": "teste1", "conteudo": TEXTO})
        self.assertFalse(r["executada"])
        self.assertFalse(os.path.exists(self.caminho()))
        self.assertEqual(self.estado.criadas, 0)
        self.assertEqual(self.avisos, [])

    def test_ctrl_c_na_escrita_remove_o_arquivo_e_grava_interrompida(self):
        p = self.portao("sim")
        with patch.object(notas.os, "write", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                p.propor(notas.NOME_FERRAMENTA, {"nome": "teste1", "conteudo": TEXTO})
        self.assertFalse(os.path.exists(self.caminho()))
        self.assertIn(("resultado", "interrompida"),
                      [(e["evento"], e.get("resultado")) for e in self.auditoria()])

    def test_se_nem_remover_der_certo_o_aviso_aparece(self):
        p = self.portao("sim")
        with patch.object(notas.os, "write", side_effect=OSError), \
                patch.object(notas.os, "remove", side_effect=OSError):
            r = p.propor(notas.NOME_FERRAMENTA, {"nome": "teste1", "conteudo": TEXTO})
        self.assertFalse(r["executada"])
        self.assertIn("NotaIncompleta", r["erro"])
        self.assertTrue(any("incompleto" in a for a in self.avisos))

    def test_so_apaga_o_que_ele_mesmo_criou(self):
        # Se, no meio da falha, o nome já aponta para OUTRO arquivo (outro número de arquivo
        # no disco), a limpeza não o apaga. (No Windows não dá para trocar o arquivo com o
        # descritor aberto, então o teste finge a troca no lstat da limpeza.)
        real = os.lstat
        falhou = []

        def escrita_que_falha(descritor, dados):
            falhou.append(True)
            raise OSError("falha")

        def lstat_de_outro_arquivo(caminho, *a, **k):
            info = real(caminho, *a, **k)
            if falhou and str(caminho).endswith(".md"):
                return os.stat_result((info.st_mode, info.st_ino + 1, info.st_dev, info.st_nlink,
                                       info.st_uid, info.st_gid, info.st_size, 0, 0, 0))
            return info

        p = self.portao("sim")
        with patch.object(notas.os, "write", side_effect=escrita_que_falha), \
                patch.object(notas.os, "lstat", side_effect=lstat_de_outro_arquivo):
            r = p.propor(notas.NOME_FERRAMENTA, {"nome": "teste1", "conteudo": TEXTO})
        self.assertFalse(r["executada"])
        self.assertTrue(os.path.exists(self.caminho()))  # não era o dele: não apagou
        self.assertTrue(any("incompleto" in a for a in self.avisos))


# ------------------------------------------------------------
# O comando no Nucleo
# ------------------------------------------------------------

class CanalComInterrupcao(main.CanalColetor):
    def perguntar(self, prompt=""):
        resposta = super().perguntar(prompt)
        if isinstance(resposta, BaseException):
            raise resposta
        return resposta


class TestComando(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        antes = os.getcwd()
        self.addCleanup(os.chdir, antes)
        os.chdir(self.pasta.name)
        os.makedirs(os.path.dirname(main.FACTS_FILE), exist_ok=True)
        with open(main.FACTS_FILE, "w", encoding="utf-8") as arquivo:
            json.dump({"usuario": {}, "quantum": {"nome": "QUANTUM"}}, arquivo)
        self.notas = os.path.join(self.pasta.name, "notas")

    def abrir(self, respostas=(), criar_pasta=True, classe_canal=None):
        if criar_pasta:
            os.makedirs(self.notas, exist_ok=True)
        engine = MagicMock()
        engine.status.return_value = {
            "provedor": "local", "modelo": "x", "ativo": True, "motivo": "ok"}
        engine.provedor_atual = "local"
        for alvo, nome, novo in [(main, "AIEngine", Mock(return_value=engine))]:
            patcher = patch.object(alvo, nome, novo)
            patcher.start()
            self.addCleanup(patcher.stop)
        canal = (classe_canal or CanalComInterrupcao)(respostas)
        nucleo = tests.abrir_nucleo(canal)
        self.engine = engine
        return nucleo, canal

    def rodar(self, nucleo, canal, entrada):
        with main.usar_canal(canal):
            return nucleo._processar(entrada)

    def existe(self, nome="teste1"):
        return os.path.exists(os.path.join(self.notas, nome + ".md"))

    def test_fluxo_completo_cria_e_desfaz(self):
        nucleo, canal = self.abrir([f"{SENTINELA} um", "linha dois  ", "fim", "sim"])
        self.assertTrue(self.rodar(nucleo, canal, "criar nota teste1"))
        self.assertTrue(self.existe())
        with open(os.path.join(self.notas, "teste1.md"), "rb") as arquivo:
            self.assertEqual(arquivo.read(), f"{SENTINELA} um\nlinha dois\n".encode())
        saida = canal.texto()
        self.assertIn("Nota criada: notas/teste1.md", saida)
        self.assertIn("desfazer ", saida)
        codigo = nucleo.portao.recibos_pendentes()[0]["codigo"]
        canal._respostas = ["sim"]
        self.rodar(nucleo, canal, f"desfazer {codigo}")
        self.assertFalse(self.existe())

    def test_o_texto_nao_vai_a_memoria_planejador_nem_modelo(self):
        nucleo, canal = self.abrir([f"{SENTINELA}", "fim", "sim"])
        antes = len(nucleo.memoria.mensagens)
        self.rodar(nucleo, canal, "criar nota teste1")
        self.assertTrue(self.existe())
        self.assertNotIn(SENTINELA, json.dumps(nucleo._frases_usuario_sessao))
        self.assertNotIn("criar nota", json.dumps(nucleo._frases_usuario_sessao))
        self.assertEqual([c for c in self.engine.mock_calls if SENTINELA in str(c)], [])
        self.assertEqual([c for c in self.engine.mock_calls
                          if c[0] not in {"status", "provedor_atual_eh_local"}
                          and "gerar" in c[0]], [])
        for caminho in Path(self.pasta.name).rglob("*"):
            if caminho.is_file() and caminho.parent.name != "notas" and "auditoria" not in caminho.name:
                self.assertNotIn(SENTINELA.encode(), caminho.read_bytes(), caminho.name)
        self.assertEqual(len(nucleo.memoria.mensagens), antes)

    def test_nome_ruim_ou_existente_nao_pergunta_texto(self):
        nucleo, canal = self.abrir(["x", "fim", "sim"])
        os.makedirs(self.notas, exist_ok=True)
        with open(os.path.join(self.notas, "teste1.md"), "wb") as arquivo:
            arquivo.write(b"antes\n")
        for entrada in ["criar nota", "criar nota ..\\fora", "criar nota CON", "criar nota a/b",
                        "criar nota teste1", "criar nota anotação"]:
            with self.subTest(entrada=entrada):
                self.rodar(nucleo, canal, entrada)
        self.assertEqual(canal.perguntas, [])
        with open(os.path.join(self.notas, "teste1.md"), "rb") as arquivo:
            self.assertEqual(arquivo.read(), b"antes\n")
        self.assertEqual(sorted(os.listdir(self.notas)), ["teste1.md"])
        self.assertIn("já existe", canal.texto().casefold())

    def test_sem_a_pasta_diz_para_criar_com_mkdir(self):
        nucleo, canal = self.abrir(criar_pasta=False)
        self.rodar(nucleo, canal, "criar nota teste1")
        self.assertIn("mkdir notas", canal.texto())
        self.assertEqual(canal.perguntas, [])
        self.assertFalse(os.path.exists(self.notas))

    def test_n_no_portao_nao_cria(self):
        nucleo, canal = self.abrir(["texto", "fim", "n"])
        self.rodar(nucleo, canal, "criar nota teste2")
        self.assertFalse(self.existe("teste2"))
        self.assertIn("Nada foi criado", canal.texto())

    def test_parar_dentro_do_texto_aciona_o_freio(self):
        nucleo, canal = self.abrir(["linha", "parar", "fim", "sim"])
        self.rodar(nucleo, canal, "criar nota teste1")
        self.assertTrue(nucleo.portao.freio_acionado)
        self.assertFalse(self.existe())
        self.rodar(nucleo, canal, "criar nota teste2")
        self.assertFalse(self.existe("teste2"))
        self.assertIn("freio", canal.texto().casefold())

    def test_texto_com_tabulacao_ou_grande_demais_nao_chega_ao_portao(self):
        nucleo, canal = self.abrir(["a\tb", "fim"])
        self.rodar(nucleo, canal, "criar nota t1")
        nucleo2, canal2 = self.abrir(["linha longa " * 5] * 40 + ["fim"])
        self.rodar(nucleo2, canal2, "criar nota t2")
        self.assertFalse(self.existe("t1"))
        self.assertFalse(self.existe("t2"))
        self.assertNotIn("Executar", canal.texto() + canal2.texto())

    def test_texto_vazio_nao_cria(self):
        nucleo, canal = self.abrir(["", "  ", "fim"])
        self.rodar(nucleo, canal, "criar nota teste1")
        self.assertFalse(self.existe())
        self.assertIn("vazio", canal.texto())

    def test_ctrl_c_e_eof_no_texto_cancelam(self):
        for resposta in [KeyboardInterrupt(), EOFError()]:
            with self.subTest(resposta=type(resposta).__name__):
                nucleo, canal = self.abrir(["linha", resposta])
                self.rodar(nucleo, canal, "criar nota teste1")
                self.assertFalse(self.existe())
                self.assertIn("cancelada", canal.texto())

    def test_ctrl_c_no_sim_do_portao_nao_cria(self):
        nucleo, canal = self.abrir(["linha", "fim", KeyboardInterrupt()])
        self.rodar(nucleo, canal, "criar nota teste1")
        self.assertFalse(self.existe())

    def test_fim_com_extensao_md_e_maiusculas(self):
        nucleo, canal = self.abrir(["texto", "FIM", "sim"])
        self.rodar(nucleo, canal, "Criar Nota Minha-Nota.md")
        self.assertTrue(self.existe("Minha-Nota"))

    def test_texto_colado_depois_do_fim_nao_vira_o_sim_do_portao(self):
        class CanalComColagem(CanalComInterrupcao):
            def descartar_pendentes(self):
                n = len(self._respostas)
                self._respostas = []  # o que sobrou na entrada (por exemplo, um "sim" colado)
                return n

        nucleo, canal = self.abrir(["texto da nota", "fim", "sim"], classe_canal=CanalComColagem)
        self.rodar(nucleo, canal, "criar nota teste1")
        self.assertFalse(self.existe())  # o "sim" colado foi descartado, não aprovou
        self.assertIn("descartado", canal.texto())

    def test_o_canal_do_terminal_e_o_da_janela_sabem_descartar(self):
        import janela
        self.assertTrue(callable(main.CanalTerminal().descartar_pendentes))
        self.assertTrue(callable(janela.CanalJanela.descartar_pendentes))
        self.assertEqual(main.CanalColetor().descartar_pendentes(), 0)

    def test_nome_com_interrogacao_nao_e_comando(self):
        nucleo, canal = self.abrir()
        self.rodar(nucleo, canal, "criar nota teste1?")
        self.assertEqual(canal.perguntas, [])
        self.assertEqual(os.listdir(self.notas), [])

    def test_formas_parecidas_recebem_texto_fixo_e_nao_chegam_ao_modelo(self):
        nucleo, canal = self.abrir()
        for entrada in ["criar uma nota", "cria uma nota nova", "salvar nota", "crie notas",
                        "criar nota um dois três", "anotar uma nota"]:
            with self.subTest(entrada=entrada):
                self.assertTrue(self.rodar(nucleo, canal, entrada))
        self.assertEqual(canal.texto().count(notas.TEXTO_USO), 6)
        self.assertEqual(canal.perguntas, [])
        self.assertEqual([c for c in self.engine.mock_calls if "gerar" in c[0]], [])
        self.assertEqual(os.listdir(self.notas), [])

    def test_a_ajuda_lista_o_comando(self):
        import comandos
        self.assertIn("criar nota", comandos.texto_ajuda())


# ------------------------------------------------------------
# Quem pode propor, o que importa, R4
# ------------------------------------------------------------

def _chamadas(arvore, atributo):
    return [no for no in ast.walk(arvore)
            if isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute)
            and no.func.attr == atributo]


class TestIsolamento(unittest.TestCase):
    def test_notas_importa_so_o_permitido(self):
        arvore = ast.parse((RAIZ / "notas.py").read_text(encoding="utf-8"))
        importados = set()
        for no in ast.walk(arvore):
            if isinstance(no, ast.Import):
                importados.update(a.name.split(".")[0] for a in no.names)
            elif isinstance(no, ast.ImportFrom):
                importados.add(no.module.split(".")[0])
        self.assertEqual(importados, {
            "hashlib", "os", "re", "stat", "unicodedata", "autorizacao", "caminhos_dados"})

    def test_so_duas_funcoes_escrevem_ou_apagam(self):
        arvore = ast.parse((RAIZ / "notas.py").read_text(encoding="utf-8"))
        proibidas = {"open", "write", "fsync", "remove", "unlink", "rename", "replace",
                     "rmdir", "mkdir", "makedirs", "link", "symlink", "truncate", "fdopen",
                     "removedirs", "chmod"}
        quem = {}
        for funcao in [n for n in arvore.body if isinstance(n, ast.FunctionDef)]:
            for no in ast.walk(funcao):
                if (isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute)
                        and isinstance(no.func.value, ast.Name) and no.func.value.id == "os"
                        and no.func.attr in proibidas):
                    quem.setdefault(funcao.name, set()).add(no.func.attr)
        self.assertEqual(set(quem), {"_criar_exclusivo", "_apagar_se_igual"})
        self.assertEqual(quem["_apagar_se_igual"], {"remove"})

    def test_o_unico_open_do_modulo_le_em_binario(self):
        arvore = ast.parse((RAIZ / "notas.py").read_text(encoding="utf-8"))
        aberturas = [no for no in ast.walk(arvore)
                     if isinstance(no, ast.Call) and isinstance(no.func, ast.Name)
                     and no.func.id == "open"]
        self.assertEqual(len(aberturas), 1)
        self.assertEqual([a.value for a in aberturas[0].args[1:]], ["rb"])

    def test_r4_aceita_o_notas_real_e_pega_funcao_extra(self):
        codigo = (RAIZ / "notas.py").read_text(encoding="utf-8")
        self.assertEqual(auditoria_codigo._achados_r4_do_arquivo("notas.py", codigo), [])
        extra = codigo + "\n\ndef intruso(p):\n    os.remove(p)\n    os.open(p, os.O_CREAT)\n"
        achados = auditoria_codigo._achados_r4_do_arquivo("notas.py", extra)
        self.assertEqual(len(achados), 2)
        self.assertTrue(all(linha > codigo.count("\n") for linha, _ in achados))
        self.assertTrue(auditoria_codigo._achados_r4_do_arquivo(
            "outro.py", "def f(p):\n    os.open(p, os.O_CREAT)\n"))

    def test_criar_nota_so_e_proposta_dentro_de__comando_criar_nota(self):
        arvore = ast.parse((RAIZ / "main.py").read_text(encoding="utf-8"))
        achadas = []

        def varrer(no, funcao):
            if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef)):
                funcao = no.name
            for filho in ast.iter_child_nodes(no):
                varrer(filho, funcao)
            texto = ast.dump(no)
            if (isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute)
                    and no.func.attr == "propor" and no.args
                    and ("NOME_FERRAMENTA" in ast.dump(no.args[0]) and "notas" in ast.dump(no.args[0])
                         or "criar_nota" in ast.dump(no.args[0]))):
                achadas.append(funcao)
            del texto

        varrer(arvore, None)
        self.assertEqual(achadas, ["_comando_criar_nota"])

    def test_fora_do_planejador_da_a2_do_modo_automatico_e_da_t28(self):
        self.assertNotIn("criar_nota", planejador.CATALOGO)
        # Todo .py da raiz, de ferramentas/ e de guardiao/, menos o próprio notas.py e o main.py (que liga).
        # Desde a 02.2e (D3 aprovada pelo Flavio em 11/12): a porta_guardiao.py só pode CITAR o nome (encaminha ao
        # guardião; nunca importa notas) e o iniciar_guardiao.py só usa `notas` dentro de `catalogo()`.
        arquivos = [a for a in list(RAIZ.glob("*.py")) + list((RAIZ / "ferramentas").glob("*.py"))
                    + list((RAIZ / "guardiao").glob("*.py"))
                    if a.name not in {"notas.py", "main.py", "iniciar_guardiao.py"}]
        self.assertGreater(len(arquivos), 20)
        for arquivo in arquivos:
            fonte = arquivo.read_text(encoding="utf-8")
            with self.subTest(arquivo=arquivo.name):
                # guardiao/ só CITA o nome (formato do recibo D9, documentação); nunca importa notas.
                if arquivo.name != "porta_guardiao.py" and arquivo.parent.name != "guardiao":
                    self.assertNotIn("criar_nota", fonte)
                self.assertNotIn("import notas", fonte)
                self.assertNotIn("from notas", fonte)
        arvore = ast.parse((RAIZ / "iniciar_guardiao.py").read_text(encoding="utf-8"))
        fora = []
        for funcao in [n for n in arvore.body]:
            nome = getattr(funcao, "name", None)
            for no in ast.walk(funcao):
                if (isinstance(no, ast.Attribute) and isinstance(no.value, ast.Name) and no.value.id == "notas"
                        and nome != "catalogo"):
                    fora.append(no.attr)
        self.assertEqual(fora, [])

    def test_notas_nao_esta_no_git_e_a_auditoria_do_codigo_nao_a_le(self):
        linhas = (RAIZ / ".gitignore").read_text(encoding="utf-8").splitlines()
        self.assertIn("notas/", [linha.strip() for linha in linhas])
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        os.makedirs(os.path.join(pasta.name, "notas"))
        with open(os.path.join(pasta.name, "notas", "segredo.py"), "w", encoding="utf-8") as f:
            f.write("api = '" + "sk" + "-ant-" + "a" * 32 + "'\n")  # montada: não vira chave no teste
        with open(os.path.join(pasta.name, "ok.py"), "w", encoding="utf-8") as f:
            f.write("x = 1\n")
        relatorio = auditoria_codigo.auditar(pasta.name)
        texto = json.dumps(relatorio, ensure_ascii=False)
        self.assertEqual(relatorio["lidos"]["total"], 1)  # só o ok.py
        self.assertEqual(relatorio["contagem"]["R2"], 0)  # a chave falsa de notas/ não foi vista
        self.assertNotIn("segredo", texto)
        self.assertNotIn("notas/: pasta fora da lista fechada", texto)  # não degrada a auditoria
        self.assertTrue(auditoria_codigo._caminho_proibido("notas/x.py"))
        self.assertFalse(auditoria_codigo._caminho_proibido("ferramentas/notas/x.py"))  # só a da raiz
        self.assertFalse(auditoria_codigo._caminho_proibido("notas.py"))
        self.assertTrue(auditoria_codigo._parece_dado_pessoal("notas/x.md"))

    def test_registro_real_tem_a_ferramenta_com_os_campos_do_risco(self):
        registro, _ = notas.registro_criar_nota()
        ferramenta = registro[notas.NOME_FERRAMENTA]
        self.assertEqual(ferramenta.risco, autorizacao.RISCO_REVERSIVEL)
        self.assertTrue(all(callable(f) for f in (
            ferramenta.executar, ferramenta.simular, ferramenta.verificar, ferramenta.reverter)))
        self.assertIsNone(autorizacao.problema_na_definicao(ferramenta))

    def test_o_portao_nao_importa_notas(self):
        self.assertNotIn("notas", (RAIZ / "autorizacao.py").read_text(encoding="utf-8").replace(
            "anotações", ""))


if __name__ == "__main__":
    unittest.main()
