"""Testes da auditoria própria do guardião e dos recibos do desfazer (Etapa 02.2, pacote 02.2b, D9).

Tudo roda numa pasta temporária: nenhum teste toca `dados/`, `dados_guardiao/` real nem rede.
"""

import hashlib
import json
import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from guardiao import auditoria as A

RAIZ = Path(__file__).resolve().parent.parent


def recibo(**troca):
    base = {
        "codigo": "a1b2c3d4e5f6",
        "ferramenta": "criar_nota",
        "caminho": "notas/aula-3.md",
        "tamanho": 120,
        "sha256": "0" * 64,
        "estado": "ativo",
    }
    base.update(troca)
    return base


class BaseTemp(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.pasta = os.path.join(self._tmp.name, "dados_guardiao")

    def tearDown(self):
        self._tmp.cleanup()

    def linhas(self):
        with open(os.path.join(self.pasta, A.ARQUIVO), "rb") as f:
            return f.read().split(b"\n")


class TestAuditoriaGravacao(BaseTemp):
    def test_seq_sequencial_e_uma_linha_json_por_evento(self):
        aud = A.Auditoria(self.pasta)
        self.assertEqual(aud.registrar("inicio"), 1)
        self.assertEqual(aud.registrar("pedido", {"ferramenta": "criar_nota"}), 2)
        linhas = self.linhas()
        self.assertEqual(linhas[-1], b"")
        eventos = [json.loads(l) for l in linhas[:-1]]
        self.assertEqual([e["seq"] for e in eventos], [1, 2])
        self.assertEqual(eventos[1]["ferramenta"], "criar_nota")
        self.assertTrue(all("quando" in e and "tipo" in e for e in eventos))

    def test_reabrir_continua_o_seq(self):
        A.Auditoria(self.pasta).registrar("inicio")
        aud = A.Auditoria(self.pasta)
        self.assertEqual(aud.registrar("fim"), 2)
        self.assertEqual(aud.avisos, [])

    def test_fsync_a_cada_linha(self):
        aud = A.Auditoria(self.pasta)
        aud.registrar("inicio")  # cria o arquivo (fsync da pasta só na criação)
        for _ in range(3):
            with mock.patch.object(A.os, "fsync", wraps=os.fsync) as espiao:
                aud.registrar("evento")
            self.assertEqual(espiao.call_count, 1)

    def test_recusa_tipo_dados_e_tamanho_invalidos(self):
        aud = A.Auditoria(self.pasta)
        for tipo in ("", "Maiuscula", "com espaço", "x" * 41, None, "a\nb"):
            with self.subTest(tipo=tipo), self.assertRaises(A.ErroAuditoria):
                aud.registrar(tipo)
        for dados in ([1], {"seq": 9}, {"quando": "x"}, {"tipo": "y"}, {"objeto": object()}, {"n": float("nan")}):
            with self.subTest(dados=dados), self.assertRaises(A.ErroAuditoria):
                aud.registrar("evento", dados)
        with self.assertRaises(A.ErroAuditoria):
            aud.registrar("evento", {"texto": "x" * (A.LINHA_MAXIMA + 1)})
        self.assertFalse(os.path.exists(os.path.join(self.pasta, A.ARQUIVO)))

    def test_falha_de_disco_vira_erro_de_auditoria(self):
        aud = A.Auditoria(self.pasta)
        with mock.patch.object(A.os, "open", side_effect=OSError("disco cheio")):
            with self.assertRaises(A.ErroAuditoria):
                aud.registrar("inicio")
        self.assertEqual(A.Auditoria(self.pasta).registrar("inicio"), 1)  # reaberta: o seq não avançou na falha

    def test_depois_de_falha_a_instancia_recusa_ate_reabrir(self):
        aud = A.Auditoria(self.pasta)
        aud.registrar("inicio")
        with mock.patch.object(A.os, "fsync", side_effect=OSError("falha no meio")):
            with self.assertRaises(A.ErroAuditoria):
                aud.registrar("pedido")  # a linha foi escrita, mas sem garantia
        with self.assertRaises(A.ErroAuditoria):
            aud.registrar("seguinte")  # não grava depois de um possível pedaço nem repete seq
        info = aud.conferir()
        self.assertEqual((info["gravacao_falhou"], info["fim_alterado"]), (True, False))   # não acusa adulteração
        nova = A.Auditoria(self.pasta)
        self.assertEqual(nova.registrar("seguinte"), 3)
        self.assertEqual(nova.conferir()["repetidos"], [])

    def test_pedaco_de_gravacao_parcial_vai_para_quarentena_ao_reabrir(self):
        aud = A.Auditoria(self.pasta)
        aud.registrar("inicio")
        original = A.os.fdopen

        def fdopen_parcial(fd, modo):
            arquivo = original(fd, modo)
            escrever = arquivo.write
            arquivo.write = lambda b: escrever(b[: len(b) // 2])
            return arquivo

        with mock.patch.object(A.os, "fdopen", side_effect=fdopen_parcial):
            with self.assertRaises(A.ErroAuditoria):
                aud.registrar("pedido")
        nova = A.Auditoria(self.pasta)
        info = nova.conferir()
        self.assertEqual(len(info["quarentenas"]), 1)
        self.assertEqual(info["invalidas"], 0)
        self.assertFalse(info["linha_final_incompleta"])

    def test_formatos_fechados_nao_aceitam_quebra_de_linha_no_fim(self):
        aud = A.Auditoria(self.pasta)
        with self.assertRaises(A.ErroAuditoria):
            aud.registrar("inicio\n")
        r = A.Recibos(self.pasta)
        for ruim in (recibo(caminho="notas/a.md\n"), recibo(codigo="a1b2c3d4e5f6\n"), recibo(sha256="0" * 64 + "\n")):
            with self.subTest(recibo=ruim), self.assertRaises(A.ErroAuditoria):
                r.guardar(ruim)

    def test_pasta_padrao_fica_na_pasta_do_programa(self):
        self.assertEqual(os.path.dirname(A.PASTA_PADRAO), str(RAIZ))
        self.assertEqual(os.path.basename(A.PASTA_PADRAO), "dados_guardiao")

    def test_dois_fios_nao_repetem_seq(self):
        import threading
        aud = A.Auditoria(self.pasta)
        fios = [threading.Thread(target=lambda: [aud.registrar("evento") for _ in range(20)]) for _ in range(4)]
        for f in fios:
            f.start()
        for f in fios:
            f.join()
        info = aud.conferir()
        self.assertEqual((info["ultimo_seq"], info["repetidos"], info["buracos"], info["invalidas"]), (80, [], [], 0))

    @unittest.skipIf(os.name == "nt", "permissões POSIX")
    def test_permissoes_so_do_dono(self):
        A.Auditoria(self.pasta).registrar("inicio")
        self.assertEqual(stat.S_IMODE(os.stat(self.pasta).st_mode), 0o700)
        self.assertEqual(stat.S_IMODE(os.stat(os.path.join(self.pasta, A.ARQUIVO)).st_mode), 0o600)

    def test_recusa_pasta_dentro_de_guardiao(self):
        for pasta in (str(RAIZ / "guardiao"), str(RAIZ / "guardiao" / "dados"), str(RAIZ / "guardiao" / "x" / "..")):
            with self.subTest(pasta=pasta), self.assertRaises(A.ErroAuditoria):
                A.Auditoria(pasta)
        # Outra pasta que por acaso se chama "guardiao" (ex.: um clone) não é o pacote: é aceita.
        A.Auditoria(os.path.join(self._tmp.name, "guardiao", "dados_guardiao")).registrar("inicio")


class TestAuditoriaRecuperacao(BaseTemp):
    def escrever(self, conteudo):
        os.makedirs(self.pasta, exist_ok=True)
        with open(os.path.join(self.pasta, A.ARQUIVO), "wb") as f:
            f.write(conteudo)

    def test_linha_cortada_vai_para_quarentena_e_registra_recuperacao(self):
        boa = b'{"quando":"t","seq":1,"tipo":"inicio"}\n'
        cortada = b'{"quando":"t","seq":2,"tipo":"ped'
        self.escrever(boa + cortada)
        aud = A.Auditoria(self.pasta)
        info = aud.conferir()
        self.assertEqual(len(info["quarentenas"]), 1)
        with open(os.path.join(self.pasta, info["quarentenas"][0]), "rb") as f:
            self.assertEqual(f.read(), cortada)
        linhas = self.linhas()
        self.assertEqual(linhas[0] + b"\n", boa)
        recuperacao = json.loads(linhas[1])
        self.assertEqual(recuperacao["tipo"], "recuperacao")
        self.assertEqual(recuperacao["seq"], 2)
        self.assertEqual(recuperacao["quarentena"], info["quarentenas"][0])
        self.assertEqual(info["buracos"], [])
        self.assertTrue(any("cortada" in a for a in aud.avisos))
        self.assertEqual(aud.registrar("seguinte"), 3)

    def test_evento_inteiro_sem_quebra_de_linha_nao_tem_seq_reaproveitado(self):
        self.escrever(b'{"quando":"t","seq":1,"tipo":"inicio"}\n{"quando":"t","seq":2,"tipo":"pedido"}')
        aud = A.Auditoria(self.pasta)
        recuperacao = json.loads(self.linhas()[1])
        self.assertEqual((recuperacao["seq"], recuperacao["evento_inteiro_seq"]), (3, 2))
        self.assertTrue(any("evento inteiro" in a for a in aud.avisos))
        self.assertEqual(aud.conferir()["buracos"], [])          # explicado pela linha `recuperacao`
        self.assertEqual(A.Auditoria(self.pasta).avisos, [])     # e não vira alarme em toda abertura

    def test_quarentena_sem_registro_ganha_linha_de_recuperacao(self):
        self.escrever(b'{"quando":"t","seq":1,"tipo":"inicio"}\n')
        with open(os.path.join(self.pasta, "quarentena_20261219T000000000000Z.jsonl"), "wb") as f:
            f.write(b'{"seq":2')
        A.Auditoria(self.pasta)
        ev = json.loads(self.linhas()[1])
        self.assertEqual((ev["tipo"], ev["motivo"]), ("recuperacao", "quarentena_sem_registro"))
        A.Auditoria(self.pasta)  # reabrir não registra de novo
        self.assertEqual(len([l for l in self.linhas() if l]), 2)

    def test_conferir_somente_leitura_nao_mexe_em_linha_sendo_gravada(self):
        conteudo = b'{"quando":"t","seq":1,"tipo":"inicio"}\n{"seq":2,"ti'
        self.escrever(conteudo)
        info = A.conferir_somente_leitura(self.pasta)
        self.assertTrue(info["linha_final_incompleta"])
        with open(os.path.join(self.pasta, A.ARQUIVO), "rb") as f:
            self.assertEqual(f.read(), conteudo)
        self.assertEqual(info["quarentenas"], [])

    def test_quarentena_que_nao_confere_nao_altera_o_arquivo(self):
        conteudo = b'{"quando":"t","seq":1,"tipo":"inicio"}\n{"seq":2'
        self.escrever(conteudo)
        with mock.patch.object(A, "_sha256_arquivo", return_value="f" * 64):
            with self.assertRaises(A.ErroAuditoria):
                A.Auditoria(self.pasta)
        with open(os.path.join(self.pasta, A.ARQUIVO), "rb") as f:
            self.assertEqual(f.read(), conteudo)

    def test_buraco_repeticao_e_invalida_sao_avisados_sem_apagar(self):
        conteudo = (b'{"seq":1,"tipo":"a"}\n{"seq":3,"tipo":"b"}\n{"seq":3,"tipo":"c"}\n'
                    b'isto nao e json\n["lista"]\n{"seq":4,"tipo":"d"}\n')
        self.escrever(conteudo)
        aud = A.Auditoria(self.pasta)
        info = aud.conferir()
        self.assertEqual(info["buracos"], [(2, 3)])
        self.assertEqual(info["repetidos"], [3])
        self.assertEqual(info["invalidas"], 2)
        self.assertEqual(info["ultimo_seq"], 4)
        self.assertEqual(len(aud.avisos), 1)
        with open(os.path.join(self.pasta, A.ARQUIVO), "rb") as f:
            self.assertEqual(f.read(), conteudo)  # nada apagado nem acrescentado
        self.assertEqual(aud.registrar("e"), 5)


class TestAncorarHistorico(BaseTemp):
    def setUp(self):
        super().setUp()
        self.origem = os.path.join(self._tmp.name, "quantum_auditoria.jsonl")
        with open(self.origem, "wb") as f:
            f.write(b'{"evento":"antigo"}\n' * 50)
        with open(self.origem, "rb") as f:
            self.sha = hashlib.sha256(f.read()).hexdigest()

    def test_ancora_so_le_e_nao_copia(self):
        antes = os.stat(self.origem)
        aud = A.Auditoria(self.pasta)
        self.assertEqual(aud.ancorar_historico(self.origem), self.sha)
        with open(self.origem, "rb") as f:
            self.assertEqual(hashlib.sha256(f.read()).hexdigest(), self.sha)
        self.assertEqual(os.stat(self.origem).st_mtime_ns, antes.st_mtime_ns)
        self.assertEqual(os.listdir(self.pasta), [A.ARQUIVO])  # nenhuma cópia de dado pessoal
        evento = json.loads(self.linhas()[0])
        self.assertEqual((evento["tipo"], evento["estado"], evento["sha256"]), ("historico_anterior", "ancorado", self.sha))
        self.assertEqual(evento["arquivo"], "quantum_auditoria.jsonl")
        self.assertNotIn(self._tmp.name, json.dumps(evento))  # sem caminho pessoal

    def test_ancora_so_uma_vez_mesmo_depois_de_reabrir(self):
        A.Auditoria(self.pasta).ancorar_historico(self.origem)
        self.assertIsNone(A.Auditoria(self.pasta).ancorar_historico(self.origem))
        self.assertEqual(A.conferir_somente_leitura(self.pasta)["ultimo_seq"], 1)

    def test_origem_ausente_e_registrada(self):
        aud = A.Auditoria(self.pasta)
        self.assertIsNone(aud.ancorar_historico(os.path.join(self._tmp.name, "nao_existe.jsonl")))
        self.assertEqual(json.loads(self.linhas()[0])["estado"], "ausente")

    def test_historico_que_muda_durante_a_leitura_nao_e_ancorado(self):
        aud = A.Auditoria(self.pasta)
        with mock.patch.object(A, "_sha256_arquivo", side_effect=[self.sha, "e" * 64]):
            with self.assertRaises(A.ErroAuditoria):
                aud.ancorar_historico(self.origem)
        self.assertFalse(os.path.exists(os.path.join(self.pasta, A.ARQUIVO)))


class TestRecibos(BaseTemp):
    def test_guardar_obter_marcar_e_pendentes(self):
        r = A.Recibos(self.pasta)
        r.guardar(recibo())
        r.guardar(recibo(codigo="b" * 12))
        self.assertEqual(r.obter("a1b2c3d4e5f6")["caminho"], "notas/aula-3.md")
        r.marcar("a1b2c3d4e5f6", "desfeito")
        self.assertEqual(r.pendentes(), [{"codigo": "b" * 12, "ferramenta": "criar_nota"}])
        with self.assertRaises(A.ErroAuditoria):
            r.marcar("a1b2c3d4e5f6", "expirado")  # só sai de "ativo"
        with self.assertRaises(A.ErroAuditoria):
            r.marcar("c" * 12, "desfeito")
        self.assertIsNone(r.obter("d" * 12))

    def test_codigo_repetido_fica_so_com_o_recibo_novo(self):
        """B6 (22c): a nota do recibo ativo foi apagada à mão e recriada igual."""
        r = A.Recibos(self.pasta)
        r.guardar(recibo())
        r.guardar(recibo())
        self.assertEqual(len(r.pendentes()), 1)

    def test_nota_recriada_depois_de_desfeita_ganha_recibo(self):
        """B6 (22c): a mesma nota tem o mesmo código; o recibo já usado dá lugar ao novo."""
        r = A.Recibos(self.pasta)
        r.guardar(recibo())
        r.marcar(recibo()["codigo"], "desfeito")
        r.guardar(recibo())
        self.assertEqual([p["codigo"] for p in r.pendentes()], [recibo()["codigo"]])

    def test_validacao_fechada(self):
        ruins = [
            recibo(caminho="/home/x/notas/a.md"),
            recibo(caminho="C:\\notas\\a.md"),
            recibo(caminho="notas/../dados/a.md"),
            recibo(caminho="notas/sub/a.md"),
            recibo(caminho="notas/a.txt"),
            recibo(caminho="notas/aula 3.md"),
            recibo(caminho="notas/a.b.md"),
            recibo(caminho="notas/CON.md"),
            recibo(caminho="notas/nul.md"),
            recibo(caminho="notas/com1.md"),
            recibo(caminho="notas/" + "a" * 41 + ".md"),
            recibo(caminho="notas/açaí.md"),
            recibo(codigo="XYZ"),
            recibo(codigo="ab"),
            recibo(sha256="z" * 64),
            recibo(estado="apagado"),
            recibo(ferramenta="apagar_tudo"),
            recibo(tamanho=-1),
            recibo(tamanho=True),
            recibo(tamanho="10"),
            dict(recibo(), conteudo="texto da nota"),
            {k: v for k, v in recibo().items() if k != "sha256"},
            "não é dicionário",
        ]
        r = A.Recibos(self.pasta)
        for ruim in ruins:
            with self.subTest(recibo=ruim), self.assertRaises(A.ErroAuditoria):
                r.guardar(ruim)
        self.assertFalse(os.path.exists(os.path.join(self.pasta, A.RECIBOS)))

    def test_arquivo_corrompido_falha_fechado_sem_sobrescrever(self):
        r = A.Recibos(self.pasta)
        for corrompido in (b"{nao e json", b'{"versao":2,"recibos":[]}', b'{"versao":1,"recibos":[{"codigo":"x"}]}',
                           b"\xff\xfe"):
            with self.subTest(conteudo=corrompido):
                with open(os.path.join(self.pasta, A.RECIBOS), "wb") as f:
                    f.write(corrompido)
                for chamada in (lambda: r.guardar(recibo()), lambda: r.pendentes(), lambda: r.obter("a1b2c3d4e5f6"),
                                lambda: r.marcar("a1b2c3d4e5f6", "desfeito")):
                    with self.assertRaises(A.ErroAuditoria):
                        chamada()
                with open(os.path.join(self.pasta, A.RECIBOS), "rb") as f:
                    self.assertEqual(f.read(), corrompido)

    def test_limite_de_recibos_tira_primeiro_os_inativos(self):
        r = A.Recibos(self.pasta)
        with mock.patch.object(A, "RECIBOS_MAXIMOS", 3):
            perdidos = [r.guardar(recibo(codigo="%012x" % i)) for i in range(3)]
            r.marcar("%012x" % 1, "desfeito")
            perdidos.append(r.guardar(recibo(codigo="%012x" % 3)))  # sai o desfeito
            perdidos.append(r.guardar(recibo(codigo="%012x" % 4)))  # todos ativos: sai o mais antigo e é contado
        self.assertEqual(perdidos, [0, 0, 0, 0, 1])
        self.assertEqual([p["codigo"] for p in r.pendentes()], ["%012x" % i for i in (2, 3, 4)])

    def test_falha_de_disco_nos_recibos_vira_erro_e_preserva_o_anterior(self):
        r = A.Recibos(self.pasta)
        r.guardar(recibo())
        with open(os.path.join(self.pasta, A.RECIBOS), "rb") as f:
            antes = f.read()
        with mock.patch.object(A.os, "replace", side_effect=PermissionError("arquivo em uso")):
            with self.assertRaises(A.ErroAuditoria):
                r.guardar(recibo(codigo="b" * 12))
        with open(os.path.join(self.pasta, A.RECIBOS), "rb") as f:
            self.assertEqual(f.read(), antes)
        with mock.patch("builtins.open", side_effect=PermissionError("antivírus")):
            with self.assertRaises(A.ErroAuditoria):
                r.pendentes()

    def test_gravacao_atomica_sem_temporario_sobrando(self):
        r = A.Recibos(self.pasta)
        r.guardar(recibo())
        r.guardar(recibo(codigo="b" * 12))
        self.assertEqual(sorted(os.listdir(self.pasta)), [A.RECIBOS])
        if os.name != "nt":
            self.assertEqual(stat.S_IMODE(os.stat(os.path.join(self.pasta, A.RECIBOS)).st_mode), 0o600)

    def test_recibo_guarda_so_metadados(self):
        r = A.Recibos(self.pasta)
        r.guardar(recibo())
        with open(os.path.join(self.pasta, A.RECIBOS), encoding="utf-8") as f:
            dados = json.load(f)
        self.assertEqual(set(dados), {"versao", "recibos"})
        self.assertEqual(set(dados["recibos"][0]), set(A.CAMPOS_RECIBO))


class TestFronteiras(unittest.TestCase):
    def test_pasta_de_dados_do_guardiao_e_ignorada_pelo_git(self):
        linhas = (RAIZ / ".gitignore").read_text(encoding="utf-8").splitlines()
        self.assertIn("dados_guardiao/", linhas)
        self.assertEqual(os.path.basename(A.PASTA_PADRAO), "dados_guardiao")

    def test_so_a_auditoria_grava_em_disco_no_guardiao(self):
        """A R4 ainda não olha guardiao/: este teste faz o papel dela até a 02.2c (lista fechada por função)."""
        import ast
        gravam = {"os.open", "os.replace", "os.remove", "os.unlink", "os.rename", "os.makedirs", "os.mkdir",
                  "os.chmod", "os.fdopen", "shutil"}
        achadas = 0
        permitidas = {"_criar_novo", "preparar_pasta", "_quarentena", "registrar", "_gravar", "_fsync_pasta",
                      "gravar_chave"}
        for caminho in sorted((RAIZ / "guardiao").glob("*.py")):
            arvore = ast.parse(caminho.read_text(encoding="utf-8"))
            for func in [n for n in ast.walk(arvore) if isinstance(n, ast.FunctionDef)] + [arvore]:
                corpo = func.body if func is not arvore else [n for n in arvore.body if not isinstance(n, (ast.FunctionDef, ast.ClassDef))]
                for no in [x for b in corpo for x in ast.walk(b)]:
                    nome = ast.unparse(no.func) if isinstance(no, ast.Call) else None
                    escrita = (nome in gravam or (nome == "open" and any(
                        isinstance(a, ast.Constant) and isinstance(a.value, str) and set(a.value) & set("wax+")
                        for a in no.args[1:2])))
                    if escrita:
                        achadas += 1
                        with self.subTest(arquivo=caminho.name, funcao=getattr(func, "name", "<módulo>"), chamada=nome):
                            if caminho.name == "delegacao.py":   # P9/02.4: só o arquivo de delegações
                                self.assertEqual(getattr(func, "name", ""), "_gravar")
                                continue
                            self.assertEqual(caminho.name, "auditoria.py")
                            self.assertIn(getattr(func, "name", ""), permitidas)
        self.assertGreater(achadas, 5)  # o teste enxerga as gravações que existem

    def test_modulo_nao_le_dados_do_quantum_por_conta_propria(self):
        texto = (RAIZ / "guardiao" / "auditoria.py").read_text(encoding="utf-8")
        codigo = texto.split('"""', 2)[2]  # depois da docstring
        self.assertNotIn("dados/", codigo)
        self.assertNotIn("quantum_memory", codigo)
        self.assertNotIn("quantum_facts", codigo)


if __name__ == "__main__":
    unittest.main()
