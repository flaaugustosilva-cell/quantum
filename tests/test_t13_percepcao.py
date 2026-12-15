"""T13: percepção do computador, somente leitura. psutil simulado, sem ler o PC real."""

import json
import os
import tempfile
import unittest
from collections import namedtuple
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import Mock, patch

import psutil

import autorizacao
import main
import porta_acao
import percepcao
from tests.test_t18a_verificacao_cruzada import rodar

Memoria = namedtuple("Memoria", "total available percent")
Disco = namedtuple("Disco", "total used free percent")
InfoMem = namedtuple("InfoMem", "rss")

GB = 1024 ** 3
MB = 1024 ** 2


def _processo(pid, nome, rss_mb, permitido=True):
    p = Mock()
    p.info = {
        "pid": pid,
        "name": nome,
        "memory_info": InfoMem(rss_mb * MB) if permitido else None,
    }
    return p


PROCESSOS = [
    _processo(1, "chrome.exe", 900),
    _processo(2, "ollama.exe", 300),
    _processo(3, "code.exe", 600),
    _processo(4, "ollama_llama_server.exe", 1200),
    _processo(5, "system", 0, permitido=False),
    _processo(6, "python.exe", 100),
    _processo(7, "calc.exe", 50),
]


Conexao = namedtuple("Conexao", "laddr status pid")
PORTAS = [
    Conexao(("0.0.0.0", 445), psutil.CONN_LISTEN, 4),
    Conexao(("127.0.0.1", 11434), psutil.CONN_LISTEN, 2),
    Conexao(("127.0.0.1", 11434), psutil.CONN_LISTEN, 2),  # repetida
    Conexao(("::", 445), psutil.CONN_LISTEN, 4),
    Conexao(("127.0.0.1", 50000), psutil.CONN_ESTABLISHED, 1),  # não é LISTEN
    Conexao((), psutil.CONN_LISTEN, 3),  # sem endereço local
    Conexao(("0.0.0.0", 135), psutil.CONN_LISTEN, None),  # processo desconhecido
]


def _processo_com_nome(pid):
    falso = Mock()
    falso.name.return_value = f"proc{pid}.exe"
    return falso


def com_psutil_falso(processos=PROCESSOS, portas=PORTAS):
    pilha = ExitStack()
    pilha.enter_context(patch.object(
        psutil, "net_connections", return_value=list(portas)))
    pilha.enter_context(patch.object(
        psutil, "Process", side_effect=_processo_com_nome))
    pilha.enter_context(patch.object(
        psutil, "virtual_memory", return_value=Memoria(8 * GB, 3 * GB, 62.5)))
    pilha.enter_context(patch.object(
        psutil, "disk_usage",
        return_value=Disco(200 * GB, 150 * GB, 50 * GB, 75.0)))
    pilha.enter_context(patch.object(psutil, "cpu_percent", return_value=23.456))
    pilha.enter_context(patch.object(
        psutil, "process_iter", return_value=iter(processos)))
    return pilha


class TestEstadoSistema(unittest.TestCase):
    def test_consulta_valida_sem_portas_e_distinta_de_falha(self):
        with com_psutil_falso(portas=[]):
            self.assertEqual(percepcao.estado_sistema()["portas"],
                             {"permissao": True, "total": 0, "lista": []})

    def test_tabela_windows_indisponivel_preserva_o_resto(self):
        for mensagem in ("GetExtendedTcpTable failed", "GetExtendedUdpTable failed"):
            with self.subTest(mensagem=mensagem), com_psutil_falso():
                with patch.object(psutil, "net_connections", side_effect=RuntimeError(mensagem)):
                    estado = percepcao.estado_sistema()
                self.assertIsNone(estado["portas"]["permissao"])
                self.assertIsNone(estado["portas"]["total"])
                self.assertEqual(estado["portas"]["lista"], [])
                self.assertTrue(estado["processos"])

    def test_outro_erro_de_programacao_nao_e_ocultado(self):
        with patch.object(psutil, "net_connections", side_effect=RuntimeError("outro")):
            with self.assertRaisesRegex(RuntimeError, "outro"):
                percepcao._portas_em_escuta()

    def test_formato_da_saida(self):
        with com_psutil_falso():
            estado = percepcao.estado_sistema()
        self.assertEqual(estado["origem"], "sistema")
        self.assertEqual(estado["cpu_percent"], 23.5)
        self.assertEqual(estado["ram"]["total_mb"], 8192.0)
        self.assertEqual(estado["ram"]["livre_mb"], 3072.0)
        self.assertEqual(estado["ram"]["usada_mb"], 5120.0)
        self.assertEqual(estado["disco"]["total_gb"], 200.0)
        self.assertEqual(estado["disco"]["livre_gb"], 50.0)
        primeiro = estado["processos"][0]
        self.assertEqual(set(primeiro), {"nome", "pid", "ram_mb"})
        self.assertEqual(primeiro["nome"], "ollama_llama_server.exe")

    def test_disco_e_o_da_unidade_do_projeto(self):
        with com_psutil_falso():
            with patch.object(psutil, "disk_usage",
                              return_value=Disco(GB, GB, 0, 100.0)) as du:
                percepcao.estado_sistema()
        du.assert_called_once_with(
            os.path.dirname(os.path.abspath(percepcao.__file__)))

    def test_limite_de_processos(self):
        with com_psutil_falso():
            self.assertEqual(len(percepcao.estado_sistema(3)["processos"]), 3)
        with com_psutil_falso():
            self.assertEqual(len(percepcao.estado_sistema()["processos"]),
                             percepcao.PADRAO_PROCESSOS)
        muitos = [_processo(i, f"p{i}.exe", i) for i in range(1, 100)]
        with com_psutil_falso(muitos):
            self.assertEqual(len(percepcao.estado_sistema(500)["processos"]),
                             percepcao.MAX_PROCESSOS)
        with com_psutil_falso():
            self.assertEqual(len(percepcao.estado_sistema(0)["processos"]), 1)
        with com_psutil_falso():
            self.assertEqual(len(percepcao.estado_sistema("abc")["processos"]),
                             percepcao.PADRAO_PROCESSOS)

    def test_ordenado_por_ram_e_pula_processo_sem_permissao(self):
        with com_psutil_falso():
            nomes = [p["nome"] for p in percepcao.estado_sistema(20)["processos"]]
        self.assertEqual(nomes[:3],
                         ["ollama_llama_server.exe", "chrome.exe", "code.exe"])
        self.assertNotIn("system", nomes)

    def test_sem_linha_de_comando(self):
        with com_psutil_falso():
            texto = percepcao.estado_sistema_json(20)
        self.assertNotIn("cmdline", texto.casefold())
        # O psutil nunca é pedido para ler a linha de comando.
        with com_psutil_falso():
            percepcao.estado_sistema()
            atributos = psutil.process_iter.call_args.args[0]
        self.assertNotIn("cmdline", atributos)
        self.assertEqual(set(atributos), {"pid", "name", "memory_info"})

    def test_ollama_soma_todos_os_processos_mesmo_fora_do_top(self):
        with com_psutil_falso():
            estado = percepcao.estado_sistema(1)
        self.assertEqual(estado["ollama"],
                         {"presente": True, "processos": 2, "ram_mb": 1500.0})

    def test_ollama_ausente(self):
        with com_psutil_falso([_processo(1, "chrome.exe", 10)]):
            estado = percepcao.estado_sistema()
        self.assertEqual(estado["ollama"],
                         {"presente": False, "processos": 0, "ram_mb": 0.0})

    def test_nome_de_processo_perigoso_e_limpo(self):
        sujo = _processo(9, "\x1b[31mvermelho\x1b[0m" + "x" * 500, 5)
        with com_psutil_falso([sujo]):
            nome = percepcao.estado_sistema()["processos"][0]["nome"]
        self.assertNotIn("\x1b", nome)
        self.assertLessEqual(len(nome), percepcao.MAX_TAMANHO_NOME)

    def test_json_com_limite_de_tamanho(self):
        nomes_longos = [_processo(i, "n" * 60, i) for i in range(1, 100)]
        with com_psutil_falso(nomes_longos), \
                patch.object(percepcao, "MAX_TAMANHO_JSON", 700):
            texto = percepcao.estado_sistema_json(20)
        self.assertLessEqual(len(texto), 700)
        dados = json.loads(texto)
        self.assertEqual(dados["origem"], "sistema")
        self.assertTrue(dados["cortado"])

    def test_erro_do_psutil_vira_mensagem_clara(self):
        for erro in (psutil.Error("segredo interno"), OSError("x")):
            with patch.object(psutil, "virtual_memory", side_effect=erro):
                with self.assertRaises(percepcao.ErroPercepcao) as ctx:
                    percepcao.estado_sistema()
            self.assertIn("Não consegui ler o estado do computador",
                          str(ctx.exception))
            self.assertNotIn("segredo interno", str(ctx.exception))


class TestPortao(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        self.auditoria = os.path.join(self.pasta.name, "auditoria.jsonl")

    def _portao(self):
        return autorizacao.PortaoAutorizacao(
            registro=percepcao.REGISTRO_PERCEPCAO,
            ler_terminal=Mock(side_effect=AssertionError("não deve perguntar")),
            escrever=lambda *_: None,
            arquivo_auditoria=self.auditoria,
        )

    def test_ferramenta_registrada_como_leitura(self):
        ferramenta = percepcao.REGISTRO_PERCEPCAO["estado_sistema"]
        self.assertEqual(ferramenta.risco, autorizacao.RISCO_LEITURA)

    def test_passa_pelo_portao_sem_perguntar_e_fica_auditada(self):
        with com_psutil_falso():
            r = self._portao().propor("estado_sistema", {}, motivo="teste")
        self.assertTrue(r["executada"])
        self.assertEqual(json.loads(r["resultado"])["origem"], "sistema")
        with open(self.auditoria, encoding="utf-8") as a:
            eventos = [json.loads(linha)["evento"] for linha in a]
        self.assertEqual(eventos, ["proposta", "resultado"])

    def test_freio_bloqueia_a_percepcao(self):
        portao = self._portao()
        portao.acionar_freio()
        with com_psutil_falso():
            r = portao.propor("estado_sistema", {})
        self.assertFalse(r["executada"])

    def test_risco_falso_e_recusado(self):
        r = self._portao().propor(
            "estado_sistema", {}, risco="alteracao_reversivel")
        self.assertFalse(r["executada"])

    def test_erro_do_psutil_pelo_portao_nao_derruba(self):
        with patch.object(psutil, "virtual_memory", side_effect=psutil.Error("x")):
            r = self._portao().propor("estado_sistema", {})
        self.assertFalse(r["executada"])
        self.assertEqual(r["decisao"], "erro_execucao")

    def test_autorizacao_nao_importa_percepcao(self):
        with open(Path(__file__).resolve().parent.parent / "autorizacao.py", encoding="utf-8") as f:
            self.assertNotIn("percepcao", f.read())

    def test_percepcao_sem_execucao_dinamica_nem_rede(self):
        with open(Path(__file__).resolve().parent.parent / "percepcao.py", encoding="utf-8") as f:
            codigo = f.read()
        for proibido in ("subprocess", "os.system", "eval(", "exec(", "httpx",
                         "requests", "ai_engine", "import memory"):
            self.assertNotIn(proibido, codigo, proibido)


class TestComandoSistema(unittest.TestCase):
    def _rodar(self, entradas, **extra):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        arquivo = os.path.join(pasta.name, "auditoria.jsonl")
        original = autorizacao.PortaoAutorizacao

        def portao_de_teste(*args, **kwargs):
            kwargs["arquivo_auditoria"] = arquivo
            return original(*args, **kwargs)

        with patch.object(porta_acao, "PortaoAutorizacao", side_effect=portao_de_teste), \
                com_psutil_falso():
            return rodar(entradas, **extra)

    def test_mostra_o_estado_com_destaque_do_ollama(self):
        _, _, saida = self._rodar(["sistema"])
        self.assertIn("Estado do computador", saida)
        self.assertIn("CPU: 23.5%", saida)
        self.assertIn("Ollama: 1500.0 MB de RAM (2 processo(s))", saida)
        self.assertIn("ollama_llama_server.exe (PID 4): 1200.0 MB", saida)

    def test_comando_sistema_mostra_as_portas(self):
        _, _, saida = self._rodar(["sistema"])
        self.assertIn("Portas em escuta (4):", saida)
        self.assertIn("127.0.0.1:11434 — proc2.exe (PID 2)", saida)

    def test_comando_sistema_sem_tabela_windows(self):
        with patch.object(percepcao, "_portas_em_escuta",
                          return_value={"permissao": None, "total": None, "lista": []}):
            _, _, saida = self._rodar(["sistema"])
        self.assertIn("Portas em escuta: consulta indisponível no Windows", saida)
        self.assertIn("CPU: 23.5%", saida)
        self.assertNotIn("Portas em escuta (0)", saida)

    def test_comando_sistema_sem_permissao_nas_portas(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        arquivo = os.path.join(pasta.name, "auditoria.jsonl")
        original = autorizacao.PortaoAutorizacao

        def portao_de_teste(*args, **kwargs):
            kwargs["arquivo_auditoria"] = arquivo
            return original(*args, **kwargs)

        with patch.object(porta_acao, "PortaoAutorizacao", side_effect=portao_de_teste),                 com_psutil_falso(),                 patch.object(psutil, "net_connections",
                             side_effect=psutil.AccessDenied()):
            _, _, saida = rodar(["sistema"])
        self.assertIn("Portas em escuta: sem permissão para ler", saida)
        self.assertIn("CPU: 23.5%", saida)

    def test_nada_vai_a_modelo_nem_a_memoria(self):
        for provedor in ("local", "ollama_nuvem", "groq"):
            memoria, engine, _ = self._rodar(
                ["sistema"], provedor_inicial=provedor)
            engine.gerar_resposta.assert_not_called()
            engine.verificar_com_outra_nuvem.assert_not_called()
            self.assertEqual(memoria.mensagens, [])

    def test_pergunta_com_a_palavra_sistema_continua_indo_ao_modelo(self):
        _, engine, saida = self._rodar(["sistema solar?", "sistema operacional"])
        self.assertEqual(engine.gerar_resposta.call_count, 2)
        self.assertNotIn("Estado do computador", saida)

    def test_depois_do_parar_o_comando_e_recusado(self):
        _, _, saida = self._rodar(["parar", "sistema"])
        self.assertNotIn("Estado do computador", saida)
        self.assertIn("Freio", saida)

    def test_erro_do_psutil_mostra_mensagem_e_o_programa_continua(self):
        with patch.object(psutil, "virtual_memory", side_effect=psutil.Error("x")):
            pasta = tempfile.TemporaryDirectory()
            self.addCleanup(pasta.cleanup)
            arquivo = os.path.join(pasta.name, "a.jsonl")
            original = autorizacao.PortaoAutorizacao
            with patch.object(
                porta_acao, "PortaoAutorizacao",
                side_effect=lambda *a, **k: original(
                    *a, **{**k, "arquivo_auditoria": arquivo}),
            ):
                _, _, saida = rodar(["sistema", "Pergunta?"])
        self.assertIn("Não consegui ler o estado do computador agora", saida)
        self.assertIn("QUANTUM: Resposta do modelo.", saida)

    def test_comando_aparece_na_lista_de_comandos(self):
        _, _, saida = self._rodar([])
        self.assertIn("sistema", saida.split("Comandos:")[1])


if __name__ == "__main__":
    unittest.main()


class TestPortasEmEscuta(unittest.TestCase):
    def test_so_listen_sem_repeticao_e_em_ordem_de_porta(self):
        with com_psutil_falso():
            portas = percepcao.estado_sistema()["portas"]
        self.assertTrue(portas["permissao"])
        self.assertEqual(
            [(q["endereco"], q["porta"]) for q in portas["lista"]],
            [("0.0.0.0", 135), ("0.0.0.0", 445), ("::", 445), ("127.0.0.1", 11434)])
        self.assertEqual(portas["total"], 4)

    def test_campos_e_nome_do_processo(self):
        with com_psutil_falso():
            lista = percepcao.estado_sistema()["portas"]["lista"]
        for q in lista:
            self.assertEqual(set(q), {"endereco", "porta", "pid", "nome"})
        por_porta = {q["porta"]: q for q in lista}
        self.assertEqual(por_porta[11434]["nome"], "proc2.exe")
        self.assertEqual(por_porta[135]["nome"], "?")  # pid desconhecido

    def test_so_pede_conexoes_de_rede_inet_e_nao_a_linha_de_comando(self):
        with com_psutil_falso():
            texto = percepcao.estado_sistema_json()
            psutil.net_connections.assert_called_with(kind="inet")
        self.assertNotIn("cmdline", texto.casefold())

    def test_sem_permissao_segue_com_aviso(self):
        with com_psutil_falso():
            with patch.object(psutil, "net_connections",
                              side_effect=psutil.AccessDenied()):
                estado = percepcao.estado_sistema()
        self.assertEqual(estado["portas"],
                         {"permissao": False, "total": 0, "lista": []})
        self.assertTrue(estado["processos"])  # o resto do estado continua

    def test_sem_permissao_para_um_processo_so_perde_o_nome(self):
        with com_psutil_falso():
            with patch.object(psutil, "Process",
                              side_effect=psutil.AccessDenied()):
                lista = percepcao.estado_sistema()["portas"]["lista"]
        self.assertEqual({q["nome"] for q in lista}, {"?"})
        self.assertEqual(len(lista), 4)

    def test_erro_inesperado_vira_erro_de_percepcao_sem_detalhes(self):
        with com_psutil_falso():
            with patch.object(psutil, "net_connections",
                              side_effect=OSError("segredo interno")):
                with self.assertRaises(percepcao.ErroPercepcao) as ctx:
                    percepcao.estado_sistema()
        self.assertNotIn("segredo", str(ctx.exception))

    def test_nome_perigoso_e_limpo(self):
        porta = [Conexao(("0.0.0.0", 80), psutil.CONN_LISTEN, 9)]
        with com_psutil_falso(portas=porta):
            sujo = Mock()
            sujo.name.return_value = "[31mx[0m" + "y" * 500
            with patch.object(psutil, "Process", return_value=sujo):
                nome = percepcao.estado_sistema()["portas"]["lista"][0]["nome"]
        self.assertNotIn("", nome)
        self.assertLessEqual(len(nome), percepcao.MAX_TAMANHO_NOME)

    def test_limite_de_portas(self):
        muitas = [Conexao(("0.0.0.0", 1000 + i), psutil.CONN_LISTEN, 1)
                  for i in range(100)]
        with com_psutil_falso(portas=muitas):
            portas = percepcao.estado_sistema()["portas"]
        self.assertEqual(portas["total"], 100)
        self.assertEqual(len(portas["lista"]), percepcao.MAX_PORTAS)

    def test_json_cortado_corta_primeiro_as_portas(self):
        muitas = [Conexao(("0.0.0.0", 1000 + i), psutil.CONN_LISTEN, 1)
                  for i in range(100)]
        with com_psutil_falso(portas=muitas),                 patch.object(percepcao, "MAX_TAMANHO_JSON", 900):
            dados = json.loads(percepcao.estado_sistema_json(5))
        self.assertTrue(dados["cortado"])
        self.assertLess(len(dados["portas"]["lista"]), percepcao.MAX_PORTAS)
        self.assertEqual(len(dados["processos"]), 5)

    def test_nao_ha_rede_nem_execucao_no_modulo(self):
        import ast
        arvore = ast.parse(Path(percepcao.__file__).read_text(encoding="utf-8"))
        importados = set()
        for no in ast.walk(arvore):
            if isinstance(no, ast.Import):
                importados |= {a.name.split(".")[0] for a in no.names}
            elif isinstance(no, ast.ImportFrom):
                importados.add((no.module or "").split(".")[0])
        self.assertFalse(importados & {"socket", "subprocess", "http", "urllib",
                                       "httpx", "requests"})
