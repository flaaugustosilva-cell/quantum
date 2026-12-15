"""P3: envios à nuvem com linha na auditoria, filtro P1 na verificação cruzada e
função `verificar` nas 4 consultas externas (tudo simulado, sem rede).

Fecha os achados M1, M2, B2 e B4 de `docs/auditoria_marco.md` (ver
`docs/p3_envios_nuvem_auditoria.md`).
"""

import contextlib
import io
import json
import os
import socket
import tempfile
import unittest
from unittest.mock import MagicMock, Mock, patch

import autorizacao
import main
from tests import porta_de_envios
import modo_automatico
import privacidade
import tests  # noqa: F401 — garante isolamento de dados/
from ai_engine import AIEngine, ErroProvedor
from autorizacao import FRASE_CONFIRMACAO, hash_pergunta_nuvem
from memory import Memory
from modo_automatico import (
    DESTINO_SUBIDA,
    MODELO_LOCAL_INTELIGENTE,
    MODELO_NUVEM_AUTOMATICO,
    NOME_FERRAMENTA_SUBIDA,
)
from privacidade import (
    BLOQUEIO_APRESENTACAO,
    BLOQUEIO_DADO,
    MOTIVO_CONSULTA_CAMINHO,
    MOTIVO_CONSULTA_CHAVE,
    MOTIVO_CONSULTA_CPF,
    MOTIVO_CONSULTA_EMAIL,
    MOTIVO_CONSULTA_TELEFONE,
    TEXTO_VERIFICACAO_PULADA,
    bloqueia_verificacao_cruzada,
    motivo_bloqueio_verificacao_cruzada,
)
from tests.test_modo_automatico import BaseModoAutomatico
from tests.test_t11_plano_b import engine_falso
from tests.test_t18a_verificacao_cruzada import OK, rodar


def _ler_auditoria(caminho):
    if not os.path.exists(caminho):
        return []
    with open(caminho, encoding="utf-8") as arquivo:
        return [json.loads(linha) for linha in arquivo if linha.strip()]


def _ler_texto(caminho):
    with open(caminho, encoding="utf-8") as arquivo:
        return arquivo.read()


class TestSubidaModoAutomaticoNoPortao(BaseModoAutomatico):
    """M1 / D1: subida do modo automático vira ferramenta `leitura_externa` do portão."""

    def _auditoria(self):
        return _ler_auditoria(os.path.join("dados", "quantum_auditoria.jsonl"))

    def test_ferramenta_subir_registrada_com_destino_simulacao_e_verificar(self):
        nucleo, _ = self.criar_nucleo()
        definicao = nucleo.portao.ferramentas().get(NOME_FERRAMENTA_SUBIDA)
        self.assertIsNotNone(definicao)
        self.assertEqual(definicao.risco, "leitura_externa")
        self.assertEqual(definicao.destino, DESTINO_SUBIDA)
        self.assertTrue(callable(definicao.simular))
        self.assertTrue(callable(definicao.verificar))
        self.assertIsNone(definicao.reverter)

    def test_subida_aprovada_passa_pelo_portao_e_grava_so_hash_na_auditoria(self):
        nucleo, canal = self.criar_nucleo()
        self.ligar_modo_automatico(nucleo, canal)

        pergunta = "explique em detalhes a fotossíntese"
        hash_esperado = hash_pergunta_nuvem(pergunta)
        canal._respostas.append("s")
        nucleo.processar(pergunta)

        self.assertEqual(len(self.cliente_nuvem.chamadas), 1)
        eventos = [
            e for e in self._auditoria()
            if e.get("ferramenta") == NOME_FERRAMENTA_SUBIDA
        ]
        self.assertEqual(
            [e["evento"] for e in eventos],
            ["proposta", "resultado", "verificacao"],
        )
        self.assertEqual(eventos[0]["destino"], "Ollama Cloud")
        self.assertEqual(eventos[0]["argumentos"], {"hash_pergunta": hash_esperado})
        self.assertIn("Subida do modo automático", eventos[0]["motivo"])
        self.assertEqual(eventos[1]["resultado"], "ok")
        self.assertEqual(eventos[2]["resultado"], "ok")

        # Nem a pergunta nem a resposta aparecem em texto claro no arquivo de auditoria.
        bruto = _ler_texto(os.path.join("dados", "quantum_auditoria.jsonl"))
        self.assertNotIn("fotossíntese", bruto)
        self.assertNotIn("Resposta nuvem simulada", bruto)

    def test_subida_negada_grava_decisao_negada_sem_texto_claro_e_fica_no_local(self):
        nucleo, canal = self.criar_nucleo()
        self.ligar_modo_automatico(nucleo, canal)

        pergunta = "explique em detalhes a fotossíntese"
        hash_esperado = hash_pergunta_nuvem(pergunta)
        canal._respostas.append("n")
        nucleo.processar(pergunta)

        self.assertEqual(len(self.cliente_nuvem.chamadas), 0)
        self.assertGreater(len(self.cliente_local.chamadas), 0)
        eventos = [
            e for e in self._auditoria()
            if e.get("ferramenta") == NOME_FERRAMENTA_SUBIDA
        ]
        self.assertEqual([e["evento"] for e in eventos], ["proposta", "decisao"])
        self.assertEqual(eventos[0]["argumentos"], {"hash_pergunta": hash_esperado})
        self.assertEqual(eventos[1]["decisao"], "negada")
        bruto = _ler_texto(os.path.join("dados", "quantum_auditoria.jsonl"))
        self.assertNotIn("fotossíntese", bruto)

    def test_falha_do_provedor_na_subida_marca_verificacao_falhou_e_desce_ao_local(self):
        nucleo, canal = self.criar_nucleo()
        self.ligar_modo_automatico(nucleo, canal)
        self.cliente_nuvem.chat = Mock(side_effect=ErroProvedor("HTTP 503"))

        pergunta = "explique em detalhes a fotossíntese"
        canal._respostas.append("s")
        nucleo.processar(pergunta)

        self.assertTrue(nucleo.estado_automatico.subida_suspensa)
        self.assertGreater(len(self.cliente_local.chamadas), 0)
        eventos = [
            e for e in self._auditoria()
            if e.get("ferramenta") == NOME_FERRAMENTA_SUBIDA
        ]
        self.assertEqual(
            [e["evento"] for e in eventos],
            ["proposta", "resultado", "verificacao"],
        )
        self.assertEqual(eventos[2]["resultado"], "falhou")

    def test_resposta_vazia_na_subida_reprova_verificar_suspende_e_desce_ao_local(self):
        nucleo, canal = self.criar_nucleo()
        self.ligar_modo_automatico(nucleo, canal)
        self.cliente_nuvem.resposta_texto = "   "
        canal._respostas.append("s")

        nucleo.processar("explique em detalhes a fotossíntese")

        self.assertTrue(nucleo.estado_automatico.subida_suspensa)
        self.assertGreater(len(self.cliente_local.chamadas), 0)
        eventos = [
            e
            for e in self._auditoria()
            if e.get("ferramenta") == NOME_FERRAMENTA_SUBIDA
        ]
        self.assertEqual(eventos[-1]["evento"], "verificacao")
        self.assertEqual(eventos[-1]["resultado"], "falhou")

    def test_chamada_direta_com_texto_claro_em_hash_pergunta_recusa_e_mascara_na_auditoria(self):
        nucleo, canal = self.criar_nucleo()
        self.ligar_modo_automatico(nucleo, canal)
        canal.perguntas.clear()

        segredo = "pergunta secreta em texto claro"
        resposta = nucleo.portao.propor(
            NOME_FERRAMENTA_SUBIDA,
            {"hash_pergunta": segredo},
            motivo="tentativa direta com texto claro",
        )
        self.assertFalse(resposta["executada"])
        self.assertEqual(resposta["decisao"], "recusada_argumentos")
        self.assertEqual(canal.perguntas, [])
        bruto = _ler_texto(os.path.join("dados", "quantum_auditoria.jsonl"))
        self.assertNotIn(segredo, bruto)
        eventos = [
            e
            for e in self._auditoria()
            if e.get("ferramenta") == NOME_FERRAMENTA_SUBIDA
        ]
        self.assertEqual(len(eventos), 1)
        self.assertEqual(eventos[0]["argumentos"]["hash_pergunta"], "***")

    def test_chamada_direta_sem_pergunta_pendente_falha_na_simulacao_sem_perguntar(self):
        nucleo, canal = self.criar_nucleo()
        self.ligar_modo_automatico(nucleo, canal)
        canal.perguntas.clear()

        hash_avulso = hash_pergunta_nuvem("explique em detalhes a fotossíntese")
        resposta = nucleo.portao.propor(
            NOME_FERRAMENTA_SUBIDA,
            {"hash_pergunta": hash_avulso},
            motivo="tentativa direta",
        )
        self.assertFalse(resposta["executada"])
        self.assertEqual(resposta["decisao"], "negada")
        self.assertEqual(canal.perguntas, [])
        self.assertEqual(len(self.cliente_nuvem.chamadas), 0)

    def test_verificar_da_ferramenta_subir_modo_automatico(self):
        ferramenta = modo_automatico.criar_ferramenta_subir_modo_automatico()
        h = hash_pergunta_nuvem("explique em detalhes a fotossíntese")
        ok, _ = ferramenta.verificar(
            {"hash_pergunta": h},
            {
                "success": True,
                "answer": "Explicação.",
                "hash_pergunta": h,
                "modelo": MODELO_NUVEM_AUTOMATICO,
            },
        )
        self.assertTrue(ok)

        for invalido in (
            {"success": False, "answer": "x", "hash_pergunta": h, "modelo": MODELO_NUVEM_AUTOMATICO},
            {"success": True, "answer": "   ", "hash_pergunta": h, "modelo": MODELO_NUVEM_AUTOMATICO},
            {"success": True, "answer": "x", "hash_pergunta": "0" * 64, "modelo": MODELO_NUVEM_AUTOMATICO},
            {"success": True, "answer": "x", "hash_pergunta": h, "modelo": MODELO_LOCAL_INTELIGENTE},
        ):
            with self.subTest(invalido=invalido):
                ok_inv, _ = ferramenta.verificar({"hash_pergunta": h}, invalido)
                self.assertFalse(ok_inv)


def _envios_nuvem(caminho):
    """Só as linhas `envio_nuvem` (desde o 02.1 o portão também registra a proposta)."""
    return [r for r in _ler_auditoria(caminho) if r.get("evento") == "envio_nuvem"]


class TestAuditoriaPlanoBEVerificacaoCruzada(unittest.TestCase):
    """M2 / D2: verificação cruzada e Plano B gravam linha em `dados/quantum_auditoria.jsonl`."""

    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        self.arquivo_auditoria = os.path.join(self.pasta.name, "auditoria.jsonl")
        self.arquivo_memoria = os.path.join(self.pasta.name, "memoria.jsonl")

    def test_auditar_envio_nuvem_recusa_texto_claro_que_nao_seja_sha256(self):
        portao = autorizacao.PortaoAutorizacao(arquivo_auditoria=self.arquivo_auditoria)
        for invalido in (
            "Explique o próton.",
            "12345",
            "G" * 64,
            "A" * 64,  # maiúsculas não são hexdigest canônico
            "",
            None,
        ):
            with self.subTest(invalido=invalido):
                with self.assertRaises(ValueError):
                    autorizacao.auditar_envio_nuvem(
                        origem="plano_b",
                        destino="Groq",
                        hash_pergunta=invalido,
                        motivo="teste",
                        portao=portao,
                    )
        self.assertEqual(_ler_auditoria(self.arquivo_auditoria), [])

    def test_auditar_envio_nuvem_respeita_freio(self):
        portao = autorizacao.PortaoAutorizacao(arquivo_auditoria=self.arquivo_auditoria)
        portao.acionar_freio()
        with self.assertRaises(RuntimeError):
            autorizacao.auditar_envio_nuvem(
                origem="plano_b",
                destino="Groq",
                hash_pergunta=hash_pergunta_nuvem("Pergunta?"),
                motivo="teste",
                portao=portao,
            )

    def test_plano_b_grava_destino_hash_motivo_e_resultado_sem_texto_claro(self):
        engine = engine_falso("ollama_nuvem")
        portao, envios = porta_de_envios(engine, arquivo_auditoria=self.arquivo_auditoria)
        estado = main.EstadoVerificacao()
        memoria = Memory(self.arquivo_memoria)
        pergunta = "Como funciona o ciclo de Krebs?"
        hash_esperado = hash_pergunta_nuvem(pergunta)

        canal = main.CanalColetor()
        with main.usar_canal(canal):
            resposta = main.responder_pelo_plano_b(
                engine, "groq", pergunta, {"usuario": {}, "quantum": {}},
                memoria, estado, portao=portao, envios=envios,
            )
        self.assertEqual(resposta, "Resposta do Groq.")
        registros = _envios_nuvem(self.arquivo_auditoria)
        self.assertEqual(len(registros), 1)
        reg = registros[0]
        self.assertEqual(reg["evento"], "envio_nuvem")
        self.assertEqual(reg["origem"], "plano_b")
        self.assertEqual(reg["destino"], "Groq")
        self.assertEqual(reg["hash_pergunta"], hash_esperado)
        self.assertIn("Ollama Cloud", reg["motivo"])
        self.assertEqual(reg["resultado"], "ok")

        bruto = _ler_texto(self.arquivo_auditoria)
        self.assertNotIn("Krebs", bruto)
        self.assertNotIn("Resposta do Groq", bruto)

    def test_plano_b_quando_reserva_falha_grava_erro_provedor(self):
        engine = engine_falso("ollama_nuvem")
        engine.provedores["groq"].gerar_resposta.side_effect = ErroProvedor("HTTP 503")
        portao, envios = porta_de_envios(engine, arquivo_auditoria=self.arquivo_auditoria)
        estado = main.EstadoVerificacao()
        memoria = Memory(self.arquivo_memoria)

        canal = main.CanalColetor()
        with main.usar_canal(canal):
            resposta = main.responder_pelo_plano_b(
                engine, "groq", "Pergunta científica?", {"usuario": {}, "quantum": {}},
                memoria, estado, portao=portao, envios=envios,
            )
        self.assertIsNone(resposta)
        registros = _envios_nuvem(self.arquivo_auditoria)
        self.assertEqual(len(registros), 1)
        self.assertEqual(registros[0]["resultado"], "erro_provedor")

    def test_verificacao_cruzada_grava_destino_hash_motivo_e_resultado(self):
        engine = Mock()
        engine.provedor_atual = "groq"
        engine.verificar_com_outra_nuvem.return_value = OK
        estado = main.EstadoVerificacao()
        estado.avisados.add("groq")
        portao, envios = porta_de_envios(engine, arquivo_auditoria=self.arquivo_auditoria)

        pergunta = "Qual é a velocidade da luz no vácuo?"
        resposta_modelo = "Cerca de 299 792 458 m/s."
        status, _ = main.verificar_resposta(
            engine, pergunta, resposta_modelo, estado,
            {"usuario": {}, "quantum": {}}, portao=portao, envios=envios,
        )
        self.assertEqual(status, "ok")
        registros = _envios_nuvem(self.arquivo_auditoria)
        self.assertEqual(len(registros), 1)
        reg = registros[0]
        self.assertEqual(reg["evento"], "envio_nuvem")
        self.assertEqual(reg["origem"], "verificacao_cruzada")
        self.assertEqual(reg["destino"], "Ollama Cloud")
        self.assertEqual(reg["hash_pergunta"], hash_pergunta_nuvem(pergunta))
        self.assertIn("Groq", reg["motivo"])
        self.assertEqual(reg["resultado"], "ok")

        bruto = _ler_texto(self.arquivo_auditoria)
        self.assertNotIn("velocidade da luz", bruto)
        self.assertNotIn("299 792 458", bruto)

    def test_verificacao_cruzada_pulada_nao_grava_envio_nuvem(self):
        engine = Mock()
        engine.provedor_atual = "groq"
        estado = main.EstadoVerificacao()
        estado.avisados.add("groq")
        portao, envios = porta_de_envios(engine, arquivo_auditoria=self.arquivo_auditoria)

        status, _ = main.verificar_resposta(
            engine, "Meu CPF é 123.456.789-00. Explique o próton.", "Resposta.",
            estado, {"usuario": {}, "quantum": {}}, portao=portao, envios=envios,
        )
        self.assertEqual(status, "nao_verificada")
        engine.verificar_com_outra_nuvem.assert_not_called()
        self.assertEqual(_ler_auditoria(self.arquivo_auditoria), [])

    def test_falha_auditoria_aborta_plano_b_e_verificacao_antes_da_rede(self):
        caminho_invalido = self.pasta.name  # diretório em vez de arquivo -> OSError ao abrir
        engine = engine_falso("ollama_nuvem")
        portao, envios = porta_de_envios(engine, arquivo_auditoria=caminho_invalido)
        estado = main.EstadoVerificacao()
        estado.avisados.add("ollama_nuvem")
        memoria = Memory(self.arquivo_memoria)

        canal = main.CanalColetor()
        with main.usar_canal(canal):
            resp_plano_b = main.responder_pelo_plano_b(
                engine, "groq", "Pergunta científica?", {"usuario": {}, "quantum": {}},
                memoria, estado, portao=portao, envios=envios,
            )
            status_verif, detalhe_verif = main.verificar_resposta(
                engine, "Pergunta científica?", "Resposta.", estado,
                {"usuario": {}, "quantum": {}}, portao=portao, envios=envios,
            )
        self.assertIsNone(resp_plano_b)
        engine.provedores["groq"].gerar_resposta.assert_not_called()
        self.assertEqual(status_verif, "indisponivel")
        self.assertIn("auditoria", detalhe_verif)

    def test_ctrl_c_em_plano_b_e_verificacao_grava_interrompida_na_auditoria(self):
        engine = engine_falso("ollama_nuvem")
        portao, envios = porta_de_envios(engine, arquivo_auditoria=self.arquivo_auditoria)
        engine.provedores["groq"].gerar_resposta.side_effect = KeyboardInterrupt()
        estado = main.EstadoVerificacao()
        estado.avisados.add("ollama_nuvem")
        memoria = Memory(self.arquivo_memoria)

        canal = main.CanalColetor()
        with main.usar_canal(canal):
            with self.assertRaises(KeyboardInterrupt):
                main.responder_pelo_plano_b(
                    engine, "groq", "Pergunta 1?", {"usuario": {}, "quantum": {}},
                    memoria, estado, portao=portao, envios=envios,
                )

        engine_verif = Mock()
        engine_verif.provedor_atual = "groq"
        engine_verif.verificar_com_outra_nuvem.side_effect = KeyboardInterrupt()
        estado.avisados.add("groq")
        portao_verif, envios_verif = porta_de_envios(
            engine_verif, arquivo_auditoria=self.arquivo_auditoria)
        with self.assertRaises(KeyboardInterrupt):
            main.verificar_resposta(
                engine_verif, "Pergunta 2?", "Resposta.", estado,
                {"usuario": {}, "quantum": {}}, portao=portao_verif, envios=envios_verif,
            )

        registros = _envios_nuvem(self.arquivo_auditoria)
        self.assertEqual(len(registros), 2)
        self.assertEqual(registros[0]["origem"], "plano_b")
        self.assertEqual(registros[0]["resultado"], "interrompida")
        self.assertEqual(registros[1]["origem"], "verificacao_cruzada")
        self.assertEqual(registros[1]["resultado"], "interrompida")


class TestFiltroP1NaVerificacaoCruzada(unittest.TestCase):
    """B2 / D3: verificação cruzada aplica `motivo_bloqueio_consulta_externa` na pergunta e na resposta."""

    FATOS = {"usuario": {"nome": "Flávio Augusto Silva"}, "quantum": {"nome": "QUANTUM"}}
    SEM_FATOS = {"usuario": {}, "quantum": {"nome": "QUANTUM"}}

    def test_bloqueia_cpf_email_telefone_chave_e_caminho_na_pergunta_e_na_resposta(self):
        casos = (
            ("cpf", "Confira 123.456.789-00 na regra.", MOTIVO_CONSULTA_CPF),
            ("email", "Envie para cientista@universidade.br.", MOTIVO_CONSULTA_EMAIL),
            ("telefone", "Ligue para (11) 98765-4321.", MOTIVO_CONSULTA_TELEFONE),
            ("chave_prefixo", "Use a chave sk-" + "proj1234567890abcdef.", MOTIVO_CONSULTA_CHAVE),
            ("senha_explicita", "Minha senha do portal é Segredo#2026.", MOTIVO_CONSULTA_CHAVE),
            ("caminho_windows", r"Veja o arquivo C:\Users\teste\nota.txt.", MOTIVO_CONSULTA_CAMINHO),
            ("caminho_home", "Veja o arquivo ~/documentos/nota.txt.", MOTIVO_CONSULTA_CAMINHO),
        )
        for nome, trecho_sensivel, motivo_esperado in casos:
            with self.subTest(onde="pergunta", caso=nome):
                motivo = motivo_bloqueio_verificacao_cruzada(
                    self.SEM_FATOS, trecho_sensivel, "O próton tem carga +1."
                )
                self.assertEqual(motivo, motivo_esperado)
                self.assertTrue(
                    bloqueia_verificacao_cruzada(
                        self.SEM_FATOS, trecho_sensivel, "O próton tem carga +1."
                    )
                )
                self.assertIn(motivo, TEXTO_VERIFICACAO_PULADA)

            with self.subTest(onde="resposta", caso=nome):
                motivo = motivo_bloqueio_verificacao_cruzada(
                    self.SEM_FATOS, "Explique o próton.", f"O próton tem carga +1. {trecho_sensivel}"
                )
                self.assertEqual(motivo, motivo_esperado)
                self.assertTrue(
                    bloqueia_verificacao_cruzada(
                        self.SEM_FATOS, "Explique o próton.", f"O próton tem carga +1. {trecho_sensivel}"
                    )
                )

    def test_preserva_prioridades_da_b5_e_libera_numeros_cientificos(self):
        self.assertEqual(
            motivo_bloqueio_verificacao_cruzada(self.FATOS, "Explique para o Flavio."),
            BLOQUEIO_DADO,
        )
        self.assertEqual(
            motivo_bloqueio_verificacao_cruzada(self.SEM_FATOS, "Meu nome é Carlos. O que é luz?"),
            BLOQUEIO_APRESENTACAO,
        )
        for pergunta, resposta in (
            ("Qual é a constante de Avogadro?", "É aproximadamente 6,022e23 mol^-1."),
            ("Qual a velocidade da luz?", "É 299792458 m/s no vácuo."),
            ("Quando foi a Primeira Guerra?", "Entre 1914-1918."),
            ("Quanto vale pi?", "3,14159265358."),
        ):
            with self.subTest(pergunta=pergunta):
                self.assertIsNone(
                    motivo_bloqueio_verificacao_cruzada(self.FATOS, pergunta, resposta)
                )

    def test_ponta_a_ponta_pula_verificacao_e_mostra_motivo_na_tela(self):
        # 1. CPF na pergunta
        _, engine, saida = rodar(
            ["usar groq", "O número 123.456.789-00 parece um CPF?"]
        )
        engine.verificar_com_outra_nuvem.assert_not_called()
        self.assertIn(
            "Não pedi a conferência de outra nuvem: a pergunta ou a resposta parece ter "
            "um número com formato de CPF. Não mandei nada para lá.",
            saida,
        )

        # 2. E-mail na resposta do modelo
        _, engine2, saida2 = rodar(
            ["usar groq", "Explique o próton."],
            resposta="O próton tem carga +1. Contato: autor@exemplo.org.",
        )
        engine2.verificar_com_outra_nuvem.assert_not_called()
        self.assertIn(
            "Não pedi a conferência de outra nuvem: a pergunta ou a resposta parece ter "
            "um endereço de e-mail. Não mandei nada para lá.",
            saida2,
        )


class TestVerificarNasQuatroConsultasExternas(unittest.TestCase):
    """B4 / D4: `pesquisar_web`, `consultar_wikipedia`, `buscar_artigos` e `consultar_cve` têm `verificar`."""

    def test_verificar_aceita_resultado_valido_e_recusa_inconsistencias(self):
        nucleo = MagicMock()
        registro = main.registro_leituras_externas(nucleo)

        casos = (
            ("pesquisar_web", {"consulta": "efeito fotoelétrico"}, "efeito fotoelétrico"),
            ("consultar_wikipedia", {"termo": "átomo"}, "átomo"),
            ("buscar_artigos", {"termo": "fotossíntese"}, "fotossíntese"),
            ("consultar_cve", {"codigo": "CVE-2021-44228"}, "CVE-2021-44228"),
        )
        for nome, args, query in casos:
            ferramenta = registro[nome]
            with self.subTest(ferramenta=nome, caso="valido"):
                ok, texto = ferramenta.verificar(
                    args,
                    {"success": True, "answer": "Conteúdo.", "query": query},
                )
                self.assertTrue(ok)
                self.assertIn("resposta recebida", texto)

            with self.subTest(ferramenta=nome, caso="falha_servico"):
                ok, _ = ferramenta.verificar(
                    args,
                    {"success": False, "answer": "", "query": query, "error": "indisponível"},
                )
                self.assertFalse(ok)

            with self.subTest(ferramenta=nome, caso="resposta_vazia"):
                ok, _ = ferramenta.verificar(
                    args,
                    {"success": True, "answer": "   ", "query": query},
                )
                self.assertFalse(ok)

            with self.subTest(ferramenta=nome, caso="query_trocada"):
                ok, _ = ferramenta.verificar(
                    args,
                    {"success": True, "answer": "Conteúdo.", "query": "CVE-1999-0001" if nome == "consultar_cve" else "outro"},
                )
                self.assertFalse(ok)

        # Pesquisa web com relevância reprovada falha na verificação do portão.
        ok_irrel, msg_irrel = registro["pesquisar_web"].verificar(
            {"consulta": "efeito fotoelétrico"},
            {
                "success": True,
                "answer": "Conteúdo.",
                "query": "efeito fotoelétrico",
                "relevancia": {"ok": False, "motivo": "sem relação com a consulta"},
            },
        )
        self.assertFalse(ok_irrel)
        self.assertIn("sem relação", msg_irrel)


if __name__ == "__main__":
    unittest.main()
