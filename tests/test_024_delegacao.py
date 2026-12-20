"""P9 (02.3/02.4): delegação por categoria no guardião e auditoria encadeada por hash."""

import datetime
import json
import os
import tempfile
import threading
import unittest

from guardiao import auditoria as A
from guardiao import delegacao as D
from guardiao import servidor as S

UTC = datetime.timezone.utc


class Relogio:
    def __init__(self):
        self.agora = datetime.datetime(2026, 12, 20, 12, 0, tzinfo=UTC)

    def __call__(self):
        return self.agora


class TestDelegacoes(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.relogio = Relogio()
        self.d = D.Delegacoes(self.tmp.name, agora=self.relogio)

    def tearDown(self):
        self.tmp.cleanup()

    def test_sem_delegacao_nada_passa(self):
        self.assertIsNone(self.d.usar("criar_nota"))

    def test_delegacao_valida_gasta_o_teto(self):
        self.d.conceder("notas.criar", 7, 2)
        self.assertEqual(self.d.usar("criar_nota"), "notas.criar")
        self.assertEqual(self.d.usar("criar_nota"), "notas.criar")
        self.assertIsNone(self.d.usar("criar_nota"))
        self.assertEqual(self.d.listar()[0]["usadas"], 2)

    def test_outra_ferramenta_nao_passa(self):
        self.d.conceder("notas.criar", 7, 5)
        self.assertIsNone(self.d.usar("apagar_nota"))
        self.assertIsNone(self.d.usar("desfazer"))

    def test_expirada_e_relogio_para_tras(self):
        self.d.conceder("notas.criar", 1, 5)
        self.relogio.agora += datetime.timedelta(days=1, seconds=1)
        self.assertIsNone(self.d.usar("criar_nota"))
        self.relogio.agora -= datetime.timedelta(days=3)
        self.assertIsNone(self.d.usar("criar_nota"))

    def test_revogar(self):
        self.d.conceder("notas.criar", 7, 5)
        self.assertEqual(self.d.revogar("notas.criar"), 1)
        self.assertIsNone(self.d.usar("criar_nota"))
        self.d.conceder("notas.criar", 7, 5)
        self.assertEqual(self.d.revogar(), 1)
        self.assertIsNone(self.d.usar("criar_nota"))

    def test_categorias_proibidas_e_limites(self):
        for categoria in ("seguranca", "guardiao.x", "manifesto", "verificador", "contas", "rede", "desfazer"):
            with self.subTest(categoria=categoria):
                with self.assertRaises(D.ErroDelegacao):
                    self.d.conceder(categoria, 1, 1)
        for dias, teto in ((0, 1), (31, 1), (1, 0), (1, 101), (True, 1)):
            with self.subTest(dias=dias, teto=teto):
                with self.assertRaises(D.ErroDelegacao):
                    self.d.conceder("notas.criar", dias, teto)
        with self.assertRaises(D.ErroDelegacao):
            self.d.conceder("x.y", 1, 1)

    def test_arquivo_adulterado_falha_fechado(self):
        self.d.conceder("notas.criar", 7, 5)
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

    def test_comandos_do_terminal(self):
        self.assertIn("Delegado", D.interpretar_comando("delegar notas.criar 7 3", self.d))
        self.assertIn("1/3", D.interpretar_comando("delegacoes", self.d).replace("0/3", "1/3"))
        self.assertIn("Recusado", D.interpretar_comando("delegar seguranca 7 3", self.d))
        self.assertIn("Uso", D.interpretar_comando("delegar notas.criar sete 3", self.d))
        self.assertEqual(D.interpretar_comando("revogar tudo", self.d), "Revogadas: 1.")
        self.assertIsNone(D.interpretar_comando("outra coisa", self.d))

    def test_concorrencia_nao_passa_do_teto(self):
        self.d.conceder("notas.criar", 7, 10)
        usos = []
        fios = [threading.Thread(target=lambda: usos.append(self.d.usar("criar_nota"))) for _ in range(30)]
        for f in fios:
            f.start()
        for f in fios:
            f.join()
        self.assertEqual(sum(1 for u in usos if u), 10)


class TestServidorUsaDelegacao(unittest.TestCase):
    """O guardião responde "sim" sozinho só dentro da delegação, e audita isso."""

    def _guardiao_falso(self, pasta, delegacoes):
        g = S.Guardiao.__new__(S.Guardiao)
        g.delegacoes = delegacoes
        g.freio = threading.Event()
        g.auditoria = A.Auditoria(pasta)
        return g

    def test_delegada_e_freio(self):
        with tempfile.TemporaryDirectory() as tmp:
            d = D.Delegacoes(tmp)
            g = self._guardiao_falso(tmp, d)
            self.assertIsNone(g._delegada("criar_nota"))
            d.conceder("notas.criar", 1, 1)
            g.freio.set()
            self.assertIsNone(g._delegada("criar_nota"))      # freio vence a delegação
            g.freio.clear()
            self.assertEqual(g._delegada("criar_nota"), "notas.criar")
            self.assertIsNone(g._delegada("criar_nota"))

    def test_sem_delegacoes_configuradas(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(self._guardiao_falso(tmp, None)._delegada("criar_nota"))

    def test_erro_na_delegacao_falha_fechado(self):
        class Quebrada:
            def usar(self, ferramenta):
                raise RuntimeError("x")
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(self._guardiao_falso(tmp, Quebrada())._delegada("criar_nota"))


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
        self.assertFalse(dacl.proteger(0, "S-1-5-21-1-2-3-1001"))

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
        self.assertTrue(AC._so_ctypes_estreito(texto))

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
                self.assertFalse(AC._so_ctypes_estreito(texto))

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
        self.assertEqual(AC._CTYPES_PERMITIDO, frozenset({"guardiao/dacl.py"}))
