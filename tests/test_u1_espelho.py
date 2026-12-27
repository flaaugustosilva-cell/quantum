"""U1 (12/12/2026): espelho verificável da Universidade e barreira contra vazamento."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from ferramentas import espelho_universidade as espelho
from ferramentas import verificar_vazamento as vazamento

RAIZ = Path(__file__).resolve().parent.parent


def _escrever(pasta, arquivos):
    for relativo, conteudo in arquivos.items():
        alvo = Path(pasta) / relativo
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_bytes(conteudo if isinstance(conteudo, bytes) else conteudo.encode("utf-8"))


PUBLICO_FICTICIO = {
    "index.html": '<script src="dados/curriculo.js?v=1"></script>',
    "sw.js": 'const ASSETS = ["./dados/curriculo.js"];',
    "app/nucleo.js": "// grava os dados do estudante\n",
    "dados/curriculo.js": 'window.C = {"conteudo": "Física"};  // ver dados/unidades\n',
    "dados/unidades/M01.U01.js": "window.U = 1;\n",
    "fonte/build_app.py": "x = root / 'dados' / 'unidades'\n",
    "fonte/build.py": "import subprocess\n",
    "icon-192.png": b"\x89PNG\r\n\x1a\n\x00\xff",
}


class TestEspelho(unittest.TestCase):
    def test_ida_e_volta_identica(self):
        with TemporaryDirectory() as pub, TemporaryDirectory() as priv, TemporaryDirectory() as raiz:
            _escrever(pub, PUBLICO_FICTICIO)
            registro = espelho.importar(pub, "abc123", priv)
            self.assertTrue((Path(priv) / "conteudo/curriculo.js").exists())
            self.assertFalse((Path(priv) / "dados").exists())
            self.assertFalse((Path(priv) / "fonte/build.py").exists())  # só no público (subprocesso)
            self.assertIn("root / 'conteudo' / 'unidades'", (Path(priv) / "fonte/build_app.py").read_text(encoding="utf-8"))
            # A chave JSON "conteudo" do currículo não é confundida com a pasta.
            self.assertIn('"conteudo": "Física"', (Path(priv) / "conteudo/curriculo.js").read_text(encoding="utf-8"))
            self.assertNotIn("index.html", registro["privado"])
            destino = Path(raiz) / "saida"
            espelho.exportar(destino, pub, priv)
            for relativo, conteudo in PUBLICO_FICTICIO.items():
                esperado = conteudo if isinstance(conteudo, bytes) else conteudo.encode("utf-8")
                self.assertEqual((destino / relativo).read_bytes(), esperado, relativo)
            self.assertEqual(sorted(espelho.listar(destino)), sorted(PUBLICO_FICTICIO))

    def test_recusa_troca_nao_reversivel_sem_gravar_nada(self):
        with TemporaryDirectory() as pub, TemporaryDirectory() as priv:
            _escrever(pub, dict(PUBLICO_FICTICIO, **{"app/x.js": "// já fala de conteudo/ aqui\n"}))
            with self.assertRaises(espelho.ErroEspelho):
                espelho.importar(pub, "abc", priv)
            self.assertEqual(list(Path(priv).iterdir()), [])

    def test_recusa_pasta_que_nao_e_o_app(self):
        with TemporaryDirectory() as pub, TemporaryDirectory() as priv:
            _escrever(pub, {"leia.md": "oi"})
            with self.assertRaises(espelho.ErroEspelho):
                espelho.importar(pub, "abc", priv)

    def test_mudanca_no_privado_precisa_ser_declarada(self):
        with TemporaryDirectory() as pub, TemporaryDirectory() as priv:
            _escrever(pub, PUBLICO_FICTICIO)
            espelho.importar(pub, "abc", priv)
            self.assertEqual(espelho.conferir(priv), [])
            _escrever(priv, {"app/nucleo.js": "// mudou\n"})
            problemas = espelho.conferir(priv)
            self.assertEqual(len(problemas), 1)
            self.assertIn("app/nucleo.js", problemas[0])
            self.assertEqual(espelho.declarar_pendentes(priv), ["app/nucleo.js"])
            self.assertEqual(espelho.conferir(priv), [])

    def test_publico_alterado_por_fora(self):
        with TemporaryDirectory() as pub, TemporaryDirectory() as priv:
            _escrever(pub, PUBLICO_FICTICIO)
            espelho.importar(pub, "abc", priv)
            self.assertEqual(espelho.conferir(priv, pub), [])
            _escrever(pub, {"app/nucleo.js": "// editado direto no público\n"})
            problemas = espelho.conferir(priv, pub)
            self.assertTrue(any("o público mudou" in p for p in problemas))

    def test_reimportar_remove_arquivo_apagado_no_publico(self):
        with TemporaryDirectory() as pub, TemporaryDirectory() as priv:
            _escrever(pub, PUBLICO_FICTICIO)
            espelho.importar(pub, "abc", priv)
            (Path(pub) / "dados/unidades/M01.U01.js").unlink()
            espelho.importar(pub, "def", priv)
            self.assertFalse((Path(priv) / "conteudo/unidades/M01.U01.js").exists())

    def test_exportar_exige_destino_vazio(self):
        with TemporaryDirectory() as pub, TemporaryDirectory() as priv, TemporaryDirectory() as destino:
            _escrever(pub, PUBLICO_FICTICIO)
            espelho.importar(pub, "abc", priv)
            _escrever(destino, {"sobra.txt": "x"})
            with self.assertRaises(espelho.ErroEspelho):
                espelho.exportar(destino, pub, priv)


class TestEspelhoReal(unittest.TestCase):
    """O espelho de verdade, em universidade/, precisa estar coerente (fonte única)."""

    def test_registro_real_coerente(self):
        registro = json.loads((RAIZ / "universidade" / "ESPELHO.json").read_text(encoding="utf-8"))
        self.assertEqual(registro["origem"]["repositorio"], "flaaugustosilva-cell/universidade-pessoal-app")
        self.assertRegex(registro["origem"]["commit"], r"^[0-9a-f]{40}$")
        self.assertEqual(espelho.conferir(), [])

    def test_hash_igual_com_crlf_do_windows(self):
        # Git no Windows entrega texto com CRLF: o espelho não pode acusar o app inteiro como mudado.
        self.assertEqual(espelho._hash(b"a\r\nb\r\n"), espelho._hash(b"a\nb\n"))
        # Binário (com byte nulo) fica como está.
        self.assertNotEqual(espelho._hash(b"\0a\r\n"), espelho._hash(b"\0a\n"))

    def test_exportacao_real_nao_vaza(self):
        with TemporaryDirectory() as vazio, TemporaryDirectory() as raiz:
            destino = Path(raiz) / "pub"
            espelho.exportar(destino, vazio)
            self.assertEqual(vazamento.verificar(destino), [])
            self.assertFalse((destino / "portatil.py").exists())
            self.assertFalse((destino / "ESPELHO.json").exists())
            self.assertFalse((destino / "conteudo").exists())


class TestVazamento(unittest.TestCase):
    def _problemas(self, arquivos):
        with TemporaryDirectory() as pasta:
            _escrever(pasta, arquivos)
            return vazamento.verificar(pasta)

    def test_limpo_passa(self):
        self.assertEqual(self._problemas({"app/a.js": "const QUANTUM = 'Q';\n", "README.md": "Universidade\n"}), [])

    def test_bloqueia_chaves_sem_mostrar_o_segredo(self):
        segredo = "gsk_" + "A1b2C3d4" * 5
        problemas = self._problemas({"app/a.js": f"const k = '{segredo}';\n"})
        self.assertEqual(len(problemas), 1)
        self.assertIn("chave da Groq", problemas[0])
        self.assertNotIn(segredo, problemas[0])
        for texto in ("-----BEGIN RSA " + "PRIVATE KEY-----", "const t = 'ghp_" + "x" * 36 + "'",
                      "GROQ_API_KEY", "token qp1_abcdefghijklmnop12"):
            self.assertTrue(self._problemas({"app/a.js": texto}), texto)

    def test_bloqueia_email_link_privado_e_ponte(self):
        for texto in ("fale com alguem@exemplo.com", "https://github.com/flaaugustosilva-cell/quantum",
                      "github.com/flaaugustosilva-cell/universidade-pessoal/", "https://github.dev/x/y",
                      "https://ponte-q.alguem.workers.dev/v1"):
            self.assertTrue(self._problemas({"docs/a.md": texto}), texto)
        self.assertEqual(self._problemas({"docs/a.md": "flaaugustosilva-cell/universidade-pessoal-app"}), [])

    def test_bloqueia_caminho_fora_da_lista_e_arquivo_do_nucleo(self):
        self.assertTrue(self._problemas({"TRANSICAO-QUANTUM.md": "doc interno"}))
        self.assertTrue(self._problemas({"app/main.py": "x = 1"}))
        self.assertTrue(self._problemas({"app/.env": "X=1"}))

    def test_bloqueia_arquivo_grande(self):
        self.assertTrue(self._problemas({"vendor/grande.bin": b"\x00" * (2 * 1024 * 1024 + 1)}))


if __name__ == "__main__":
    unittest.main()


class TestArquivoNovo(unittest.TestCase):
    def test_arquivo_novo_no_privado_precisa_ser_declarado_e_e_exportado(self):
        with TemporaryDirectory() as pub, TemporaryDirectory() as priv, TemporaryDirectory() as raiz:
            _escrever(pub, PUBLICO_FICTICIO)
            espelho.importar(pub, "abc", priv)
            _escrever(priv, {"testes/novo.test.js": "// ver conteudo/ do app\n", "portatil.py": "x = 1\n"})
            self.assertTrue(any("testes/novo.test.js" in p for p in espelho.conferir(priv)))
            self.assertEqual(espelho.declarar_pendentes(priv), ["testes/novo.test.js"])  # portatil.py é só do privado
            destino = Path(raiz) / "saida"
            espelho.exportar(destino, pub, priv)
            self.assertEqual((destino / "testes/novo.test.js").read_text(encoding="utf-8"), "// ver dados/ do app\n")
            self.assertFalse((destino / "portatil.py").exists())


class TestRevisaoU1(unittest.TestCase):
    """Achados da revisão independente de 12/12/2026 (A2, M2, B6)."""

    def _base(self, pub, priv):
        _escrever(pub, PUBLICO_FICTICIO)
        espelho.importar(pub, "abc", priv)
        return json.loads((Path(priv) / "ESPELHO.json").read_text(encoding="utf-8"))

    def test_registro_adulterado_nao_sai_da_pasta(self):
        for ruim in ("../x.py", "/etc/passwd", "conteudo/../../x", "a\\\\b", "c:/x", "app/.env", "dados/x.js",
                     "app/notas/x.md", "app/biblioteca/x", "app//x"):
            with TemporaryDirectory() as pub, TemporaryDirectory() as priv, TemporaryDirectory() as raiz:
                registro = self._base(pub, priv)
                registro["privado"][ruim] = "0" * 64
                (Path(priv) / "ESPELHO.json").write_text(json.dumps(registro), encoding="utf-8")
                with self.assertRaises(espelho.ErroEspelho, msg=ruim):
                    espelho.conferir(priv)
                with self.assertRaises(espelho.ErroEspelho, msg=ruim):
                    espelho.exportar(Path(raiz) / "saida", pub, priv)
                with self.assertRaises(espelho.ErroEspelho, msg=ruim):
                    espelho.importar(pub, "def", priv, forcar=True)

    def test_listas_fixas_nao_podem_ser_trocadas_no_registro(self):
        with TemporaryDirectory() as pub, TemporaryDirectory() as priv:
            registro = self._base(pub, priv)
            registro["somente_publico"] = ["../../segredo"]
            (Path(priv) / "ESPELHO.json").write_text(json.dumps(registro), encoding="utf-8")
            with self.assertRaises(espelho.ErroEspelho):
                espelho.conferir(priv)

    def test_volta_nao_reversivel_e_recusada(self):
        with TemporaryDirectory() as pub, TemporaryDirectory() as priv, TemporaryDirectory() as raiz:
            self._base(pub, priv)
            _escrever(priv, {"app/nucleo.js": "// os dados/ do estudante ficam no aparelho\\n"})
            espelho.declarar_pendentes(priv)
            with self.assertRaises(espelho.ErroEspelho):
                espelho.exportar(Path(raiz) / "saida", pub, priv)

    def test_importar_nao_apaga_mudanca_pendente_sem_forcar(self):
        with TemporaryDirectory() as pub, TemporaryDirectory() as priv:
            self._base(pub, priv)
            _escrever(priv, {"app/nucleo.js": "// mudança local\\n"})
            with self.assertRaises(espelho.ErroEspelho):
                espelho.importar(pub, "def", priv)
            self.assertEqual((Path(priv) / "app/nucleo.js").read_text(encoding="utf-8"), "// mudança local\\n")
            espelho.importar(pub, "def", priv, forcar=True)
            self.assertEqual(espelho.conferir(priv), [])


class TestRevisaoVazamento(unittest.TestCase):
    def _problemas(self, arquivos):
        with TemporaryDirectory() as pasta:
            _escrever(pasta, arquivos)
            return vazamento.verificar(pasta)

    def test_novos_padroes(self):
        for texto in ("tvly-" + "a" * 20, "eyJ" + "a" * 12 + "." + "b" * 12 + ".c",
                      "Authorization: Bearer " + "z" * 30, "C:\\Users\\fulano\\x", "/Users/fulano/x"):
            self.assertTrue(self._problemas({"app/a.js": texto}), texto)

    def test_env_em_maiusculas_e_binario_desconhecido(self):
        self.assertTrue(self._problemas({"app/.ENV": "X=1"}))
        self.assertTrue(self._problemas({"app/x.bin": b"\xff\xfe\x00\x01"}))
        self.assertEqual(self._problemas({"icon-192.png": b"\x89PNG\xff\x00"}), [])


class TestR2NomeDeArmazenamento(unittest.TestCase):
    """Decisão do Flavio (15/12/2026): a R2 não confunde nome de chave do localStorage do app com segredo."""

    def test_nome_do_app_nao_e_achado(self):
        import auditoria_codigo
        for valor in ("trilingua_state_v2", "up_idiomas_v2", "trilingua_teste_state_v1"):
            self.assertFalse(auditoria_codigo._valor_parece_segredo(valor), valor)

    def test_segredo_continua_sendo_achado(self):
        import auditoria_codigo
        for valor in ("up_Ab3kZ9qLmN", "trilingua_state_v2x9k3", "up_" + "a1" * 20, "abc123" + "valorx9",
                      "trilingua-state-v2", "up_idiomas_v123", "up_x9_v2", "sk_live_v2"):
            self.assertTrue(auditoria_codigo._valor_parece_segredo(valor), valor)

    def test_auditoria_continua_acusando_chave_real_no_app(self):
        import auditoria_codigo
        nome = "API_K" + "EY"  # montado aqui para a auditoria do repositório não acusar o próprio teste
        valor = "up" + "_9f8a7b6c5d4e3f2a1b0c"
        achados, _ = auditoria_codigo._achados_r2(nome + " = '" + valor + "'\n")
        self.assertTrue(achados)
