"""P5: gravação local somente de metadados de casos, em arquivo temporário."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main
from caso_recente import (
    ANALISE_BLOQUEADA,
    ANALISE_FEITA,
    SITUACAO_FALHOU,
    SITUACAO_IRRELEVANTE,
    SITUACAO_OK,
    Caso,
    com_analise,
)
from registro_casos import (
    LIMITE_ARQUIVO_BYTES,
    LIMITE_LINHA_BYTES,
    REGISTRO_FALHOU,
    REGISTRO_GRAVADO,
    REGISTRO_INVALIDO,
    REGISTRO_LIMITE,
    montar_evento,
    registrar_evento,
    validar_evento,
)


class TestProjecaoDeMetadados(unittest.TestCase):
    def test_consulta_nao_copia_textos_urls_ou_hash(self):
        caso = Caso(
            "pesquisar", "CONSULTA_PRIVADA_SENTINELA", SITUACAO_OK,
            motivo="ERRO_PRIVADO_SENTINELA",
            dominios=(
                "DOMINIO_PRIVADO.test", "dominio_privado.TEST.", "outro.test",
            ),
            fonte_sha="HASH_PRIVADO_SENTINELA",
        )
        evento = montar_evento(caso, "consulta")
        serializado = json.dumps(evento, ensure_ascii=False)
        for sentinela in (
            "CONSULTA_PRIVADA_SENTINELA", "ERRO_PRIVADO_SENTINELA",
            "DOMINIO_PRIVADO.test", "HASH_PRIVADO_SENTINELA",
        ):
            with self.subTest(sentinela=sentinela):
                self.assertNotIn(sentinela, serializado)
        self.assertEqual(evento["dominios_distintos"], 2)
        self.assertEqual(evento["teste"], "pesquisar")

    def test_analise_preserva_o_id_e_grava_so_contagens(self):
        caso = Caso("wikipedia", "TEXTO_PRIVADO", SITUACAO_OK)
        analisado = com_analise(caso, ANALISE_FEITA, 2, 1)
        evento = montar_evento(analisado, "analise")
        self.assertEqual(evento["caso_id"], caso.caso_id)
        self.assertEqual(evento["teste"], "analisar_fonte")
        self.assertEqual(evento["afirmacoes_conferidas"], 2)
        self.assertEqual(evento["hipoteses_conferidas"], 1)
        self.assertEqual(evento["hipotese"], "presente")
        self.assertNotIn("TEXTO_PRIVADO", json.dumps(evento))

    def test_analise_bloqueada_nao_grava_motivo(self):
        caso = com_analise(
            Caso("pesquisar", "PERGUNTA_PRIVADA", SITUACAO_OK),
            ANALISE_BLOQUEADA,
        )
        evento = montar_evento(caso, "analise")
        self.assertEqual(evento["problema"], "analise_bloqueada")
        self.assertEqual(evento["resultado"], "bloqueado")
        self.assertEqual(evento["efeito"], "nenhum")
        self.assertNotIn("PERGUNTA_PRIVADA", json.dumps(evento))

    def test_contagem_fora_do_limite_nao_vira_falsa_ausencia_de_evidencia(self):
        caso = com_analise(
            Caso("pesquisar", "x", SITUACAO_OK), ANALISE_FEITA, 0, 10001,
        )
        self.assertIsNone(montar_evento(caso, "analise"))

    def test_consulta_irrelevante_e_falha_sao_categorias_fechadas(self):
        irrelevante = montar_evento(
            Caso("pesquisar", "x", SITUACAO_IRRELEVANTE, "texto privado"), "consulta"
        )
        falhou = montar_evento(
            Caso("pesquisar", "x", SITUACAO_FALHOU, "texto privado"), "consulta"
        )
        self.assertEqual(irrelevante["problema"], "resultado_irrelevante")
        self.assertEqual(irrelevante["resultado"], "irrelevante")
        self.assertEqual(falhou["problema"], "falha_consulta")
        self.assertEqual(falhou["resultado"], "falhou")

    def test_sintese_tem_id_proprio_e_contagem_de_cenarios(self):
        caso = com_analise(
            Caso("sintese", "CONSULTA_NAO_GRAVADA", SITUACAO_OK),
            ANALISE_FEITA, 3, 2,
        )
        evento = montar_evento(caso, "sintese")
        self.assertEqual(evento["caso_id"], caso.caso_id)
        self.assertEqual(evento["cenarios"], 2)
        self.assertEqual(evento["afirmacoes_conferidas"], 3)
        self.assertEqual(evento["hipoteses_conferidas"], 0)
        self.assertNotIn("CONSULTA_NAO_GRAVADA", json.dumps(evento))

    def test_tipo_sem_caso_estruturado_nao_e_inferido(self):
        self.assertIsNone(montar_evento(Caso("cve", "CVE-2026-1234", SITUACAO_OK), "consulta"))
        self.assertIsNone(montar_evento(Caso("pesquisar", "x", SITUACAO_OK), "fase_livre"))
        self.assertIsNone(montar_evento(Caso("pesquisar", "x", SITUACAO_OK), []))


class TestGravacaoJsonl(unittest.TestCase):
    def evento(self):
        return montar_evento(Caso("pesquisar", "x", SITUACAO_OK), "consulta")

    def gravar(self, evento, arquivo):
        with patch("registro_casos.ARQUIVO_CASOS", arquivo):
            return registrar_evento(evento)

    def test_acrescenta_linhas_jsonl_sem_truncar_as_anteriores(self):
        with tempfile.TemporaryDirectory() as temporario:
            arquivo = Path(temporario) / "quantum_casos.jsonl"
            self.assertEqual(self.gravar(self.evento(), arquivo), REGISTRO_GRAVADO)
            primeira = arquivo.read_text(encoding="utf-8")
            self.assertEqual(self.gravar(self.evento(), arquivo), REGISTRO_GRAVADO)
            linhas = arquivo.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(linhas), 2)
            self.assertEqual(linhas[0], primeira.rstrip("\n"))
            self.assertTrue(all(isinstance(json.loads(linha), dict) for linha in linhas))

    def test_rejeita_campo_extra_texto_livre_e_contagem_invalida(self):
        evento = self.evento()
        with self.assertRaises(ValueError):
            validar_evento({**evento, "consulta": "TEXTO_PRIVADO"})
        with self.assertRaises(ValueError):
            validar_evento({**evento, "teste": "TEXTO_PRIVADO"})
        with self.assertRaises(ValueError):
            validar_evento({**evento, "cenarios": True})
        with self.assertRaises(ValueError):
            validar_evento({**evento, "dominios_distintos": 6})

    def test_registro_invalido_nao_cria_arquivo(self):
        with tempfile.TemporaryDirectory() as temporario:
            arquivo = Path(temporario) / "quantum_casos.jsonl"
            evento = {**self.evento(), "consulta": "TEXTO_PRIVADO"}
            self.assertEqual(self.gravar(evento, arquivo), REGISTRO_INVALIDO)
            self.assertFalse(arquivo.exists())

    def test_respeita_limite_de_arquivo_sem_truncar(self):
        with tempfile.TemporaryDirectory() as temporario:
            arquivo = Path(temporario) / "quantum_casos.jsonl"
            conteudo = b"x" * LIMITE_ARQUIVO_BYTES
            arquivo.write_bytes(conteudo)
            self.assertEqual(self.gravar(self.evento(), arquivo), REGISTRO_LIMITE)
            self.assertEqual(arquivo.read_bytes(), conteudo)

    def test_respeita_limite_de_linha(self):
        with tempfile.TemporaryDirectory() as temporario:
            arquivo = Path(temporario) / "quantum_casos.jsonl"
            with patch("registro_casos.LIMITE_LINHA_BYTES", 1):
                self.assertEqual(self.gravar(self.evento(), arquivo), REGISTRO_INVALIDO)
            self.assertFalse(arquivo.exists())

    def test_falha_de_disco_retorna_estado_fixo(self):
        with tempfile.TemporaryDirectory() as temporario:
            arquivo = Path(temporario) / "pasta_inexistente" / "eventos.jsonl"
            self.assertEqual(self.gravar(self.evento(), arquivo), REGISTRO_FALHOU)


class TestFalhaDeRegistroNaoInterrompeResultado(unittest.TestCase):
    def test_consulta_e_analise_do_mesmo_caso_compartilham_id_sem_texto(self):
        nucleo = main.Nucleo.__new__(main.Nucleo)
        nucleo.ultima_fonte = {"sha256": "HASH_PRIVADO_SENTINELA"}
        nucleo.ultimo_caso = None
        nucleo._caso_da_fonte = None
        nucleo._avisos_registro_casos = set()
        eventos = []

        def capturar(evento):
            eventos.append(evento)
            return REGISTRO_GRAVADO

        with patch.object(main, "registrar_evento", side_effect=capturar):
            nucleo._registrar_caso(
                "pesquisar", "CONSULTA_PRIVADA_SENTINELA", SITUACAO_OK,
                "ERRO_PRIVADO_SENTINELA",
                fontes=[{"url": "https://DOMINIO_PRIVADO.test/pagina"}],
            )
            nucleo._registrar_analise(ANALISE_FEITA, [], [])

        self.assertEqual([evento["etapa"] for evento in eventos], ["consulta", "analise"])
        self.assertEqual(eventos[0]["caso_id"], eventos[1]["caso_id"])
        conteudo = json.dumps(eventos, ensure_ascii=False)
        for sentinela in (
            "CONSULTA_PRIVADA_SENTINELA", "ERRO_PRIVADO_SENTINELA",
            "DOMINIO_PRIVADO.test", "HASH_PRIVADO_SENTINELA",
        ):
            self.assertNotIn(sentinela, conteudo)

    def test_mostra_aviso_generico_uma_vez_e_continua(self):
        nucleo = main.Nucleo.__new__(main.Nucleo)
        nucleo.ultimo_caso = Caso("pesquisar", "x", SITUACAO_OK)
        nucleo._avisos_registro_casos = set()
        with patch.object(main, "registrar_evento", return_value=REGISTRO_FALHOU), \
                patch.object(main, "escrever") as escrever:
            nucleo._gravar_evento_caso("consulta")
            nucleo._gravar_evento_caso("consulta")
        self.assertEqual(escrever.call_count, 1)
        mensagem = escrever.call_args.args[0]
        self.assertIn("o resultado não foi afetado", mensagem)
        self.assertNotIn("TEXTO_PRIVADO", mensagem)
        self.assertNotIn("pasta_inexistente", mensagem)


if __name__ == "__main__":
    unittest.main()
