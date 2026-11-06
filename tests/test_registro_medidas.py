"""Soltos: registro local só de números (tempos e tokens), em arquivo temporário."""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main
import registro_medidas
from auditoria_codigo import _achados_r4_do_arquivo
from tests import test_lentidao_medicao as base_lentidao

RAIZ = Path(__file__).resolve().parent.parent

MEDICAO = {
    "carregar_s": 21.3,
    "contexto_s": 3.2,
    "contexto_tokens": 680,
    "gerar_s": 36.0,
    "tokens": 410,
}


def medida(**mudancas):
    base = {
        "versao": 1, "data_utc": "2026-11-06", "carregar_s": 1.5, "contexto_s": 2.0,
        "gerar_s": 10.0, "total_s": 13.5, "contexto_tokens": 100, "tokens": 50,
    }
    base.update(mudancas)
    return base


class Base(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        self.caminho = os.path.join(self.pasta.name, "quantum_casos_medidas.jsonl")
        alvo = patch("registro_medidas.ARQUIVO_MEDIDAS", self.caminho)
        alvo.start()
        self.addCleanup(alvo.stop)

    def linhas(self):
        with open(self.caminho, encoding="utf-8") as arquivo:
            return [json.loads(linha) for linha in arquivo]


class TestEsquema(unittest.TestCase):
    def test_aceita_medida_completa_e_parcial(self):
        self.assertEqual(registro_medidas.validar_medida(medida())["tokens"], 50)
        parcial = medida(carregar_s=None, contexto_s=None, gerar_s=None,
                         contexto_tokens=None, tokens=7)
        self.assertEqual(registro_medidas.validar_medida(parcial)["tokens"], 7)

    def test_recusa_campo_extra_ou_faltando(self):
        with self.assertRaises(ValueError):
            registro_medidas.validar_medida({**medida(), "texto": "pergunta"})
        faltando = medida()
        del faltando["tokens"]
        with self.assertRaises(ValueError):
            registro_medidas.validar_medida(faltando)

    def test_recusa_valores_que_nao_sao_numeros_de_verdade(self):
        for campo, ruim in (
            ("total_s", "3"), ("total_s", True), ("total_s", -1),
            ("total_s", float("nan")), ("total_s", float("inf")),
            ("total_s", 86_401), ("tokens", 1.5), ("tokens", True),
            ("tokens", -1), ("tokens", "50"), ("contexto_tokens", 10**8),
        ):
            with self.subTest(campo=campo, ruim=ruim):
                with self.assertRaises(ValueError):
                    registro_medidas.validar_medida(medida(**{campo: ruim}))

    def test_recusa_data_versao_e_medida_vazia(self):
        for mudanca in ({"data_utc": "06/11/2026"}, {"data_utc": 20261106},
                        {"versao": 2}, {"versao": True}):
            with self.subTest(mudanca=mudanca):
                with self.assertRaises(ValueError):
                    registro_medidas.validar_medida(medida(**mudanca))
        vazia = medida(carregar_s=None, contexto_s=None, gerar_s=None, total_s=None,
                       contexto_tokens=None, tokens=None)
        with self.assertRaises(ValueError):
            registro_medidas.validar_medida(vazia)

    def test_nao_ha_campo_de_texto_no_esquema(self):
        self.assertEqual(
            set(registro_medidas._CAMPOS),
            {"versao", "data_utc", "carregar_s", "contexto_s", "gerar_s", "total_s",
             "contexto_tokens", "tokens"},
        )


class TestMontar(unittest.TestCase):
    def test_copia_so_os_numeros_conhecidos(self):
        entrada = {**MEDICAO, "modelo": "gemma4:e2b", "texto": "resposta secreta"}
        montada = registro_medidas.montar_medida(13.456789, entrada)
        self.assertEqual(montada["total_s"], 13.457)
        self.assertEqual(montada["tokens"], 410)
        self.assertNotIn("modelo", montada)
        self.assertNotIn("resposta secreta", json.dumps(montada))

    def test_sem_medicao_ou_valor_ruim_devolve_none(self):
        self.assertIsNone(registro_medidas.montar_medida(1.0, None))
        self.assertIsNone(registro_medidas.montar_medida(1.0, "x"))
        self.assertIsNone(registro_medidas.montar_medida(1.0, {"tokens": "dez"}))
        self.assertIsNone(registro_medidas.montar_medida(None, {}))

    def test_contagem_float_inteiro_vira_int(self):
        montada = registro_medidas.montar_medida(1.0, {"tokens": 12.0})
        self.assertEqual(montada["tokens"], 12)
        self.assertIsInstance(montada["tokens"], int)


class TestGravar(Base):
    def test_acrescenta_uma_linha_por_medida(self):
        self.assertEqual(registro_medidas.registrar_medida(medida()),
                         registro_medidas.REGISTRO_GRAVADO)
        registro_medidas.registrar_medida(medida(tokens=51))
        linhas = self.linhas()
        self.assertEqual([l["tokens"] for l in linhas], [50, 51])
        self.assertEqual(set(linhas[0]), set(registro_medidas._CAMPOS))

    def test_invalida_nao_grava_nada(self):
        self.assertEqual(registro_medidas.registrar_medida({"texto": "x"}),
                         registro_medidas.REGISTRO_INVALIDO)
        self.assertEqual(registro_medidas.registrar_medida(None),
                         registro_medidas.REGISTRO_INVALIDO)
        self.assertFalse(os.path.exists(self.caminho))

    def test_limite_do_arquivo_pausa_sem_apagar(self):
        with open(self.caminho, "w", encoding="utf-8") as arquivo:
            arquivo.write("x" * (registro_medidas.LIMITE_ARQUIVO_BYTES - 10))
        antes = os.path.getsize(self.caminho)
        self.assertEqual(registro_medidas.registrar_medida(medida()),
                         registro_medidas.REGISTRO_LIMITE)
        self.assertEqual(os.path.getsize(self.caminho), antes)

    def test_erro_de_disco_vira_falhou(self):
        with patch("registro_medidas.open", side_effect=OSError("cheio"), create=True):
            self.assertEqual(registro_medidas.registrar_medida(medida()),
                             registro_medidas.REGISTRO_FALHOU)

    def test_nunca_le_o_arquivo_de_dados(self):
        with open(self.caminho, "w", encoding="utf-8") as arquivo:
            arquivo.write("lixo\n")
        modos = []
        real = open

        def espia(arquivo, modo="r", *a, **k):
            modos.append(modo)
            return real(arquivo, modo, *a, **k)

        with patch("registro_medidas.open", espia, create=True):
            registro_medidas.registrar_medida(medida())
        self.assertEqual(modos, ["a"])


class TestIntegracaoNoNucleo(Base):
    def nucleo_falso(self):
        class Falso:
            _avisos_registro_medidas = set()
            _gravar_medida = main.Nucleo._gravar_medida
        return Falso()

    def test_grava_depois_da_resposta_local(self):
        self.nucleo_falso()._gravar_medida(13.5, MEDICAO)
        linha = self.linhas()[0]
        self.assertEqual(linha["contexto_tokens"], 680)
        self.assertEqual(linha["total_s"], 13.5)

    def test_sem_medicao_nao_cria_arquivo(self):
        self.nucleo_falso()._gravar_medida(13.5, None)  # nuvem: sem medição
        self.assertFalse(os.path.exists(self.caminho))

    def test_falha_avisa_uma_vez_e_nao_quebra(self):
        nucleo = self.nucleo_falso()
        nucleo._avisos_registro_medidas = set()
        saidas = []
        with patch("registro_medidas.registrar_medida",
                   return_value=registro_medidas.REGISTRO_FALHOU), \
                patch.object(main, "escrever", lambda *a, **k: saidas.append(a)):
            nucleo._gravar_medida(1.0, MEDICAO)
            nucleo._gravar_medida(1.0, MEDICAO)
        self.assertEqual(len(saidas), 1)
        self.assertIn("a conversa não foi afetada", saidas[0][0])

    def test_so_o_main_chama_o_gravador_e_com_numeros(self):
        codigo = (RAIZ / "main.py").read_text(encoding="utf-8")
        self.assertEqual(codigo.count("registro_medidas.registrar_medida("), 1)
        self.assertEqual(codigo.count("registro_medidas.montar_medida("), 1)
        # Revisão (baixo 7): nenhum outro módulo da raiz ou de ferramentas/ grava.
        outros = [
            arquivo.name
            for pasta in (RAIZ, RAIZ / "ferramentas")
            if pasta.is_dir()
            for arquivo in pasta.glob("*.py*")
            if arquivo.suffix in (".py", ".pyw")
            and arquivo.name not in ("main.py", "registro_medidas.py")
            and "registrar_medida(" in arquivo.read_text(encoding="utf-8", errors="replace")
        ]
        self.assertEqual(outros, [])


class TestFluxoRealDoChat(base_lentidao.TestMedicaoNoMain):
    """Revisão (médio 1): o `Nucleo` real grava depois da resposta local, só números."""

    def setUp(self):
        super().setUp()
        self.pasta_medidas = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta_medidas.cleanup)
        self.arquivo = os.path.join(self.pasta_medidas.name, "quantum_casos_medidas.jsonl")
        alvo = patch("registro_medidas.ARQUIVO_MEDIDAS", self.arquivo)
        alvo.start()
        self.addCleanup(alvo.stop)

    def test_resposta_local_grava_uma_linha_so_de_numeros(self):
        self.rodar(["O que é um próton?"], [0.0, 58.0])
        with open(self.arquivo, encoding="utf-8") as f:
            linhas = [json.loads(l) for l in f]
        self.assertEqual(len(linhas), 1)
        self.assertEqual(set(linhas[0]), set(registro_medidas._CAMPOS))
        self.assertEqual(linhas[0]["total_s"], 58.0)
        self.assertEqual(linhas[0]["contexto_tokens"], 680)
        bruto = json.dumps(linhas[0])
        for proibido in ("próton", "Resposta local", "Ollama", "gemma"):
            self.assertNotIn(proibido, bruto)

    def test_nuvem_e_sem_medicao_nao_gravam(self):
        self.engine.provedor_atual = "ollama_nuvem"
        self.rodar(["O que é um próton?"], [0.0, 3.0])
        self.assertFalse(os.path.exists(self.arquivo))
        self.engine.provedor_atual = "local"
        self.local.ultima_medicao = None
        self.rodar(["O que é um próton?"], [0.0, 3.0])
        self.assertFalse(os.path.exists(self.arquivo))

    def test_falha_ao_gravar_nao_atrapalha_a_resposta(self):
        with patch("registro_medidas.registrar_medida",
                   return_value=registro_medidas.REGISTRO_FALHOU):
            saida = self.rodar(["O que é um próton?"], [0.0, 58.0])
        self.assertIn("QUANTUM: Resposta local.", saida)
        self.assertEqual(saida.count("Não foi possível registrar as medidas de tempo"), 1)
        self.assertTrue(any(m.get("content") == "Resposta local." for m in self.gravado()))


class TestGovernanca(unittest.TestCase):
    def test_r4_so_permite_gravar_dentro_de_registrar_medida(self):
        codigo = "\n".join([
            "def registrar_medida(m):",
            "    open('x', 'a')",
            "def outra(m):",
            "    open('x', 'a')",
        ])
        self.assertEqual(
            _achados_r4_do_arquivo("registro_medidas.py", codigo),
            [(4, "abre arquivo para escrita")],
        )

    def test_modulo_real_nao_gera_achado_r4(self):
        codigo = (RAIZ / "registro_medidas.py").read_text(encoding="utf-8")
        self.assertEqual(_achados_r4_do_arquivo("registro_medidas.py", codigo), [])

    def test_modulo_nao_usa_rede_modelo_nem_execucao(self):
        codigo = (RAIZ / "registro_medidas.py").read_text(encoding="utf-8")
        for proibido in ("httpx", "ollama", "subprocess", "eval(", "exec(", "os.system",
                         "import requests", "socket"):
            self.assertNotIn(proibido, codigo)

    def test_arquivo_fica_no_padrao_ignorado_pelo_git(self):
        self.assertTrue(registro_medidas.ARQUIVO_MEDIDAS.endswith(
            "quantum_casos_medidas.jsonl"))
        gitignore = (RAIZ / ".gitignore").read_text(encoding="utf-8")
        self.assertIn("quantum_casos*.jsonl", gitignore)

    def test_projeto_md_nomeia_a_gravacao(self):
        texto = (RAIZ / "PROJETO.md").read_text(encoding="utf-8")
        for nome in ("registro_medidas.py", "quantum_casos_medidas.jsonl", "registrar_medida"):
            self.assertIn(nome, texto)


if __name__ == "__main__":
    unittest.main()
