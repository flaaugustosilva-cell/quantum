"""P9 (02.3/02.4): delegação por categoria no guardião e auditoria encadeada por hash."""

import datetime
import json
import os
import tempfile
import threading
import unittest
from unittest import mock

from guardiao import auditoria as A
from guardiao import delegacao as D
from guardiao import servidor as S

UTC = datetime.timezone.utc


def sim(_tipo, _dados):
    """Auditoria que grava (as que falham têm teste próprio)."""
    return True


class Relogio:
    def __init__(self):
        self.agora = datetime.datetime(2026, 12, 20, 12, 0, tzinfo=UTC)

    def __call__(self):
        return self.agora


class TestDelegacoes(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.relogio = Relogio()
        self.eventos = []
        self.d = D.Delegacoes(self.tmp.name, agora=self.relogio)

    def tearDown(self):
        self.tmp.cleanup()

    def test_sem_delegacao_nada_passa(self):
        self.assertIsNone(self.d.usar("criar_nota"))

    def test_delegacao_valida_gasta_o_teto(self):
        self.d.conceder("notas.criar", 7, 2, sim)
        self.assertEqual(self.d.usar("criar_nota"), "notas.criar")
        self.assertEqual(self.d.usar("criar_nota"), "notas.criar")
        self.assertIsNone(self.d.usar("criar_nota"))
        self.assertEqual(self.d.listar()[0]["usadas"], 2)

    def test_outra_ferramenta_nao_passa(self):
        self.d.conceder("notas.criar", 7, 5, sim)
        self.assertIsNone(self.d.usar("apagar_nota"))
        self.assertIsNone(self.d.usar("desfazer"))

    def test_expirada_e_relogio_para_tras(self):
        self.d.conceder("notas.criar", 1, 5, sim)
        self.relogio.agora += datetime.timedelta(days=1, seconds=1)
        self.assertIsNone(self.d.usar("criar_nota"))
        self.relogio.agora -= datetime.timedelta(days=3)
        self.assertIsNone(self.d.usar("criar_nota"))

    def test_revogar(self):
        self.d.conceder("notas.criar", 7, 5, sim)
        self.assertEqual(self.d.revogar("notas.criar"), 1)
        self.assertIsNone(self.d.usar("criar_nota"))
        self.d.conceder("notas.criar", 7, 5, sim)
        self.assertEqual(self.d.revogar(), 1)
        self.assertIsNone(self.d.usar("criar_nota"))

    def test_categorias_proibidas_e_limites(self):
        for categoria in ("seguranca", "guardiao.x", "manifesto", "verificador", "contas", "rede", "desfazer"):
            with self.subTest(categoria=categoria):
                with self.assertRaises(D.ErroDelegacao):
                    self.d.conceder(categoria, 1, 1, sim)
        for dias, teto in ((0, 1), (31, 1), (1, 0), (1, 101), (True, 1)):
            with self.subTest(dias=dias, teto=teto):
                with self.assertRaises(D.ErroDelegacao):
                    self.d.conceder("notas.criar", dias, teto, sim)
        with self.assertRaises(D.ErroDelegacao):
            self.d.conceder("x.y", 1, 1, sim)

    def test_arquivo_adulterado_falha_fechado(self):
        self.d.conceder("notas.criar", 7, 5, sim)
        caminho = os.path.join(self.tmp.name, D.ARQUIVO)
        casos = [
            "nao e json",
            json.dumps({"versao": 1, "itens": [{"categoria": "notas.criar"}]}),
            json.dumps({"versao": 1, "itens": [{"categoria": "seguranca", "concedida": "2026-12-20T00:00:00Z",
                                                "expira": "2026-12-21T00:00:00Z", "teto": 1, "usadas": 0}]}),
            json.dumps({"versao": 1, "itens": [{"categoria": "notas.criar", "concedida": "2026-12-20T00:00:00Z",
                                                "expira": "2027-12-21T00:00:00Z", "teto": 1, "usadas": 0}]}),
            json.dumps({"versao": 1, "itens": [{"categoria": "notas.criar", "concedida": "2026-12-20T00:00:00Z",
                                                "expira": "2026-12-21T00:00:00Z", "teto": 1000, "usadas": 0}]}),
            json.dumps({"versao": 2, "itens": []}),
        ]
        for texto in casos:
            with self.subTest(texto=texto[:40]):
                with open(caminho, "w", encoding="utf-8") as f:
                    f.write(texto)
                self.assertIsNone(self.d.usar("criar_nota"))

    def anotar(self, tipo, dados):
        self.eventos.append((tipo, dados))
        return True

    def comando(self, linha, registrar=None):
        return D.interpretar_comando(linha, self.d, registrar or self.anotar)

    def test_comandos_do_terminal(self):
        self.assertIn("Delegado", self.comando("delegar notas.criar 7 3"))
        self.assertIn("0/3", self.comando("delegacoes"))
        self.assertIn("Recusado", self.comando("delegar seguranca 7 3"))
        self.assertIn("Uso", self.comando("delegar notas.criar sete 3"))
        self.assertEqual(self.comando("revogar segredo-digitado"), "Revogadas: 0.")
        self.assertEqual(self.comando("revogar tudo"), "Revogadas: 1.")
        self.assertIsNone(self.comando("outra coisa"))
        # M5 (22c): a origem da permissão fica registrada; pedido recusado não vira concessão.
        self.assertEqual(self.eventos, [
            ("delegacao_concedida", {"categoria": "notas.criar", "expira": "2026-12-27T12:00:00Z", "teto": 3}),
            ("delegacao_revogada", {"categoria": "desconhecida", "quantas": 0}),
            ("delegacao_revogada", {"categoria": "tudo", "quantas": 1})])

    def test_sem_auditoria_nao_concede_mas_revoga(self):
        def falha(tipo, dados):
            return False
        self.assertIn("nada foi delegado", self.comando("delegar notas.criar 7 3", falha))
        self.assertIsNone(self.d.usar("criar_nota"))
        self.comando("delegar notas.criar 7 3")
        self.assertIn("não consegui registrar", self.comando("revogar tudo", falha))
        self.assertIsNone(self.d.usar("criar_nota"))

    def test_concessao_que_nao_grava_fica_registrada_como_tal(self):
        with mock.patch.object(self.d, "_gravar", side_effect=OSError("disco")):
            self.assertIn("nada mudou", self.comando("delegar notas.criar 7 3"))
        self.assertEqual([tipo for tipo, _ in self.eventos], ["delegacao_concedida", "delegacao_nao_gravada"])

    def test_concorrencia_nao_passa_do_teto(self):
        self.d.conceder("notas.criar", 7, 10, sim)
        usos = []
        fios = [threading.Thread(target=lambda: usos.append(self.d.usar("criar_nota"))) for _ in range(30)]
        for f in fios:
            f.start()
        for f in fios:
            f.join()
        self.assertEqual(sum(1 for u in usos if u), 10)


class TestExecutorUsaDelegacao(unittest.TestCase):
    """O guardião responde "sim" sozinho só no caminho `propor` (ele executa), dentro da delegação, e audita."""

    def _executor(self, pasta):
        import iniciar_guardiao as IG
        ex = IG.Executor.__new__(IG.Executor)
        ex._local = threading.local()
        ex.delegacoes = None
        ex._freio_guardiao = None
        ex._tempo_pergunta = 1
        escritas = []

        class Terminal:
            def escrever(self, texto):
                escritas.append(texto)

            def perguntar(self, texto, cancelado, tempo=None):
                escritas.append("PERGUNTOU")
                return "nao"
        ex._terminal = Terminal()
        eventos = []
        d = D.Delegacoes(pasta)
        ex.ligar_delegacoes(d, lambda tipo, dados: eventos.append((tipo, dados)), threading.Event())
        return ex, d, eventos, escritas

    def test_delegacao_responde_sim_uma_vez(self):
        with tempfile.TemporaryDirectory() as tmp:
            ex, d, eventos, escritas = self._executor(tmp)
            d.conceder("notas.criar", 1, 1, sim)
            ex._local.delegavel = ("criar_nota", "a" * 64)
            self.assertEqual(ex._ler("Criar a nota? s/n"), "sim")
            self.assertEqual(ex._ler("Outra pergunta?"), "nao")          # vale para uma pergunta só
            self.assertEqual(eventos, [("delegacao_usada", {"ferramenta": "criar_nota", "categoria": "notas.criar",
                                                            "codigo": "a" * 64})])
            self.assertIsNone(ex._delegada("criar_nota", "b" * 64))      # teto esgotado

    def test_freio_enquanto_a_delegacao_e_gravada_recusa(self):
        with tempfile.TemporaryDirectory() as tmp:
            ex, d, _, _ = self._executor(tmp)
            d.conceder("notas.criar", 1, 1, sim)
            ex._registrar_guardiao = lambda tipo, dados: ex._freio_guardiao.set()
            ex._local.delegavel = ("criar_nota", "a" * 64)
            self.assertEqual(ex._ler("Criar a nota? s/n"), "")

    def test_pedido_cancelado_nao_usa_a_delegacao(self):
        with tempfile.TemporaryDirectory() as tmp:
            ex, d, eventos, _ = self._executor(tmp)
            d.conceder("notas.criar", 1, 1, sim)
            ex._local.delegavel, ex._local.cancelado = ("criar_nota", "a" * 64), threading.Event()
            ex._local.cancelado.set()
            self.assertEqual(ex._ler("Criar a nota? s/n"), "nao")
            self.assertEqual((eventos, d.listar()[0]["usadas"]), ([], 0))

    def test_freio_e_ferramenta_fora(self):
        with tempfile.TemporaryDirectory() as tmp:
            ex, d, eventos, _ = self._executor(tmp)
            d.conceder("notas.criar", 1, 5, sim)
            self.assertIsNone(ex._delegada("ler_arquivo", "a" * 64))
            ex._freio_guardiao.set()
            self.assertIsNone(ex._delegada("criar_nota", "a" * 64))
            self.assertEqual(eventos, [])

    def test_aprovar_do_agente_nunca_usa_delegacao(self):
        texto = open(os.path.join(os.path.dirname(S.__file__), "servidor.py"), encoding="utf-8").read()
        self.assertNotIn("delegac", texto)

    def test_erro_na_delegacao_falha_fechado(self):
        class Quebrada:
            def usar(self, ferramenta):
                raise RuntimeError("x")
        with tempfile.TemporaryDirectory() as tmp:
            ex, _, _, _ = self._executor(tmp)
            ex.delegacoes = Quebrada()
            self.assertIsNone(ex._delegada("criar_nota", "a" * 64))


class TestAuditoriaEncadeada(unittest.TestCase):
    def test_cadeia_integra_e_adulterada(self):
        with tempfile.TemporaryDirectory() as tmp:
            aud = A.Auditoria(tmp)
            for i in range(4):
                aud.registrar("teste", {"n": i})
            info = A.conferir_somente_leitura(tmp)
            self.assertEqual(info["cadeia_quebrada"], [])
            caminho = os.path.join(tmp, A.ARQUIVO)
            with open(caminho, "rb") as f:
                linhas = f.read().split(b"\n")
            self.assertIn(b'"anterior": "' + A.GENESE.encode(), linhas[0])
            linhas[1] = linhas[1].replace(b'"n": 1', b'"n": 9')
            with open(caminho, "wb") as f:
                f.write(b"\n".join(linhas))
            self.assertEqual(A.conferir_somente_leitura(tmp)["cadeia_quebrada"], [3])
            reaberta = A.Auditoria(tmp)
            self.assertTrue(any("encadeamento" in a for a in reaberta.avisos))

    def test_apagar_linha_do_meio_quebra(self):
        with tempfile.TemporaryDirectory() as tmp:
            aud = A.Auditoria(tmp)
            for i in range(3):
                aud.registrar("teste", {"n": i})
            caminho = os.path.join(tmp, A.ARQUIVO)
            with open(caminho, "rb") as f:
                linhas = f.read().split(b"\n")
            del linhas[1]
            with open(caminho, "wb") as f:
                f.write(b"\n".join(linhas))
            self.assertTrue(A.conferir_somente_leitura(tmp)["cadeia_quebrada"])

    def test_reabrir_continua_a_cadeia(self):
        with tempfile.TemporaryDirectory() as tmp:
            A.Auditoria(tmp).registrar("teste", {"n": 1})
            A.Auditoria(tmp).registrar("teste", {"n": 2})
            self.assertEqual(A.conferir_somente_leitura(tmp)["cadeia_quebrada"], [])

    def test_fim_apagado_so_o_guardiao_aberto_percebe(self):
        """M6 (22c): apagar as últimas linhas não quebra a cadeia; quem gravou sabe onde ela terminava."""
        with tempfile.TemporaryDirectory() as tmp:
            aud = A.Auditoria(tmp)
            for i in range(3):
                aud.registrar("teste", {"n": i})
            self.assertIn("Nenhuma alteração", A.texto_da_conferencia(aud.conferir()))
            caminho = os.path.join(tmp, A.ARQUIVO)
            with open(caminho, "rb") as f:
                linhas = f.read().split(b"\n")
            with open(caminho, "wb") as f:
                f.write(linhas[0] + b"\n")
            self.assertIn("PROBLEMA: o fim do registro", A.texto_da_conferencia(aud.conferir()))
            de_fora = A.texto_da_conferencia(A.conferir_somente_leitura(tmp))
            self.assertNotIn("PROBLEMA", de_fora)
            self.assertIn("confira também na janela do guardião", de_fora)
            os.remove(caminho)
            self.assertIn("PROBLEMA", A.texto_da_conferencia(aud.conferir()))

    def test_texto_diz_cada_problema(self):
        base = {"linhas": 4, "cadeia_quebrada": [], "buracos": [], "repetidos": [], "invalidas": 0,
                "linha_final_incompleta": False, "quarentenas": []}
        for campo, valor, trecho in (("cadeia_quebrada", [3], "encadeamento quebrado"), ("buracos", [(2, 3)], "faltam"),
                                     ("repetidos", [2], "repetido"), ("invalidas", 1, "não são eventos")):
            with self.subTest(campo=campo):
                texto = A.texto_da_conferencia(dict(base, **{campo: valor}))
                self.assertIn(trecho, texto)
                self.assertNotIn("Nenhuma alteração", texto)
        self.assertIn("vazio ou não encontrado", A.texto_da_conferencia(dict(base, linhas=0)))

    def test_campo_anterior_reservado(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(A.ErroAuditoria):
                A.Auditoria(tmp).registrar("teste", {"anterior": "x"})


if __name__ == "__main__":
    unittest.main()


class TestIsolamento023(unittest.TestCase):
    """02.3: ctypes só em guardiao/dacl.py, do jeito estreito; o agente recusa canal de outro dono."""

    def test_dacl_fora_do_windows_nao_faz_nada(self):
        from guardiao import dacl
        if dacl.disponivel():
            self.skipTest("só fora do Windows")
        self.assertIsNone(dacl.sid_da_conta())
        self.assertIsNone(dacl.dono(0))
        self.assertFalse(dacl.liberar_pipe(r"\\.\pipe\x", "S-1-5-21-1-2-3-1001"))
        self.assertIsNone(dacl.pid_do_servidor(0))

    def test_sddl_so_aceita_sid(self):
        from guardiao import dacl
        self.assertIn("S-1-5-21-1-2-3-1001", dacl.sddl_pipe("S-1-5-21-1-2-3-1001"))
        self.assertIn("(D;;GA;;;NU)", dacl.sddl_pipe("S-1-5-21-1-2-3-1001"))
        for ruim in ("", "WD", "S-1-5-21)(A;;GA;;;WD", "S-1-x", None, "S-1-" + "1" * 300):
            with self.subTest(ruim=ruim):
                with self.assertRaises(ValueError):
                    dacl.sddl_pipe(ruim)

    def test_ler_sid_cliente(self):
        from guardiao import dacl
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(dacl.ler_sid_cliente(tmp))
            with open(os.path.join(tmp, dacl.ARQUIVO_CLIENTE), "w", encoding="utf-8") as f:
                f.write("S-1-5-21-1-2-3-1001\n")
            self.assertEqual(dacl.ler_sid_cliente(tmp), "S-1-5-21-1-2-3-1001")
            with open(os.path.join(tmp, dacl.ARQUIVO_CLIENTE), "w", encoding="utf-8") as f:
                f.write("(A;;GA;;;WD)")
            self.assertIsNone(dacl.ler_sid_cliente(tmp))

    def test_funcoes_da_lista_fechada(self):
        import auditoria_codigo as AC
        from guardiao import dacl
        self.assertEqual(dacl.FUNCOES_USADAS, AC._CTYPES_FUNCOES_WINDOWS)
        texto = open(os.path.join(os.path.dirname(dacl.__file__), "dacl.py"), encoding="utf-8").read()
        self.assertTrue(AC._so_ctypes_estreito(texto, None, "guardiao/dacl.py"))

    def test_ctypes_largo_e_recusado(self):
        import auditoria_codigo as AC
        casos = [
            "import ctypes\nctypes.CDLL('x')\n",
            "import ctypes\nctypes.memmove(1, 2, 3)\n",
            "import ctypes as c\n",
            "from ctypes import cast\n",
            "import ctypes\nk = ctypes.WinDLL('kernel32')\nk.CreateProcessW()\n",
            "import ctypes\nk = ctypes.WinDLL('user32')\n",
        ]
        for texto in casos:
            with self.subTest(texto=texto):
                self.assertFalse(AC._so_ctypes_estreito(texto, None, "guardiao/dacl.py"))

    def test_dono_do_canal(self):
        import porta_guardiao as PG

        class Con:
            def fileno(self):
                return 7
        self.assertTrue(PG.dono_confere(Con(), "S-1-5-21-9", ler_dono=lambda h: "S-1-5-21-9"))
        self.assertFalse(PG.dono_confere(Con(), "S-1-5-21-9", ler_dono=lambda h: "S-1-5-21-1"))
        self.assertFalse(PG.dono_confere(Con(), "S-1-5-21-9", ler_dono=lambda h: None))

        def quebra(h):
            raise OSError("x")
        self.assertFalse(PG.dono_confere(Con(), "S-1-5-21-9", ler_dono=quebra))

    def test_ctypes_em_outro_arquivo_continua_proibido(self):
        import auditoria_codigo as AC
        # P12: a lista fechada ganhou só `entrada_tela.py` (user32, mouse e teclado).
        # Etapa 1 da tela: `botoes_tela.py`, só com as funções que leem os nomes dos botões.
        self.assertEqual(set(AC._CTYPES_PERMITIDO), {"guardiao/dacl.py", "entrada_tela.py", "botoes_tela.py",
                                                    "guardiao/janela_windows.py"})
        self.assertFalse(AC._so_ctypes_estreito("import ctypes\n", None, "outro.py"))


class TestCtypesContornos(unittest.TestCase):
    def test_contornos_da_revisao(self):
        import auditoria_codigo as AC
        casos = [
            "import ctypes\nc = ctypes\nc.CDLL('x')\n",
            "import ctypes\ngetattr(ctypes, 'CDLL')\n",
            "import ctypes\nclass A:\n    def f(self):\n        self.lib = ctypes.WinDLL('kernel32')\n",
            "import ctypes\nctypes.WinDLL('kernel32').CreateProcessW()\n",
            "import ctypes\nkernel32 = outra\nkernel32.CreateProcessW()\n",
            "import ctypes\ndef f(ctypes):\n    return ctypes.CDLL\n",
            "import ctypes\nx = ctypes.__dict__\n",
        ]
        for texto in casos:
            with self.subTest(texto=texto):
                self.assertFalse(AC._so_ctypes_estreito(texto, None, "guardiao/dacl.py"))


class TestCadeiaSemAnterior(unittest.TestCase):
    def test_linha_sem_anterior_depois_da_cadeia(self):
        with tempfile.TemporaryDirectory() as tmp:
            A.Auditoria(tmp).registrar("teste", {"n": 1})
            with open(os.path.join(tmp, A.ARQUIVO), "ab") as f:
                f.write(b'{"seq": 2, "quando": "x", "tipo": "teste"}\n')
            self.assertEqual(A.conferir_somente_leitura(tmp)["cadeia_quebrada"], [2])


class TestEnderecoIsolado(unittest.TestCase):
    def test_nome_fixo_para_a_pasta_isolada_no_windows(self):
        from unittest import mock
        with mock.patch.object(S.os, "name", "nt"), mock.patch.dict(S.os.environ, {"USERNAME": "flavi"}):
            self.assertEqual(S.endereco_padrao(A.PASTA_ISOLADA), r"\\.\pipe\quantum-guardiao-isolado")
            self.assertEqual(S.endereco_padrao("/outra/pasta"), r"\\.\pipe\quantum-guardiao-flavi")


class TestDonoSoNoCanalIsolado(unittest.TestCase):
    def test_nome_do_canal(self):
        import porta_guardiao as PG
        self.assertEqual(PG.ENDERECO_ISOLADO, r"\\.\pipe\quantum-guardiao-isolado")
        texto = open(PG.__file__, encoding="utf-8").read()


class TestServidorDoCanal(unittest.TestCase):
    def test_pid_do_guardiao_na_auditoria(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(A.pid_do_guardiao(tmp))
            aud = A.Auditoria(tmp)
            aud.registrar("guardiao_inicio", {"versao": "qg/2", "pid": 111})
            aud.registrar("guardiao_inicio", {"versao": "qg/2", "pid": 222})
            aud.registrar("desconexao")
            self.assertEqual(A.pid_do_guardiao(tmp), 222)
            aud.registrar("guardiao_inicio", {"versao": "qg/2", "pid": True})
            self.assertIsNone(A.pid_do_guardiao(tmp))

    def test_servidor_confere(self):
        import porta_guardiao as PG

        class Con:
            def fileno(self):
                return 7
        self.assertTrue(PG.servidor_confere(Con(), 222, ler_pid=lambda h: 222))
        self.assertFalse(PG.servidor_confere(Con(), 222, ler_pid=lambda h: 333))
        self.assertFalse(PG.servidor_confere(Con(), 222, ler_pid=lambda h: None))

    def test_porta_confere_os_dois_no_canal_isolado(self):
        import porta_guardiao as PG
        texto = open(PG.__file__, encoding="utf-8").read()
        self.assertIn("if endereco == ENDERECO_ISOLADO and not (dono_confere(con) and servidor_confere(con)):", texto)

    def test_inicio_registra_o_pid(self):
        texto = open(os.path.join(os.path.dirname(S.__file__), "servidor.py"), encoding="utf-8").read()
        self.assertIn('"pid": os.getpid()', texto)
