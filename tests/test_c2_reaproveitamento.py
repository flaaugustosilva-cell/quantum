"""Testes do reaproveitamento seguro de casos por similaridade (C2)."""

import json
import os
import tempfile
import unittest
from unittest.mock import MagicMock

from modo_automatico import EstadoModoAutomatico
from reaproveitamento_casos import (
    CasoHistorico,
    _extrair_ngrams,
    _extrair_tokens,
    _normalizar_texto,
    buscar_casos_semelhantes,
    calcular_similaridade,
    carregar_banco_casos,
    interpretar_resposta_modelo,
    montar_contexto_casos,
    montar_prompt_sugestao_rota,
    sugerir_rota_por_casos,
    validar_seguranca_sugestao,
)


class TestSimilaridadeC2(unittest.TestCase):
    """Testa normalização, extração de n-gramas e métrica de similaridade."""

    def test_normalizacao_remove_acentos_e_pontuacao(self):
        entrada = "Olá, mundo! Como está a entropia?"
        normalizado = _normalizar_texto(entrada)
        self.assertEqual(normalizado, "ola mundo como esta a entropia")

    def test_extrair_tokens_remove_stopwords(self):
        norm = "qual o significado de entropia na termodinamica"
        tokens = _extrair_tokens(norm)
        self.assertIn("significado", tokens)
        self.assertIn("entropia", tokens)
        self.assertIn("termodinamica", tokens)
        self.assertNotIn("qual", tokens)
        self.assertNotIn("de", tokens)
        self.assertNotIn("na", tokens)

    def test_extrair_ngrams(self):
        ngrams = _extrair_ngrams("entropia", n=3)
        self.assertIn("ent", ngrams)
        self.assertIn("tro", ngrams)
        self.assertIn("pia", ngrams)

    def test_calcular_similaridade_frases_identicas(self):
        score = calcular_similaridade("O que é entropia?", "o que é entropia?")
        self.assertEqual(score, 1.0)

    def test_calcular_similaridade_frases_distintas(self):
        score = calcular_similaridade("receita de bolo de cenoura", "mecanica quantica e relatividade")
        self.assertLess(score, 0.15)

    def test_calcular_similaridade_morfologia_proxima(self):
        score = calcular_similaridade("explique a relatividade geral", "explicacao da relatividade geral")
        self.assertGreater(score, 0.50)

    def test_calcular_similaridade_entradas_vazias(self):
        self.assertEqual(calcular_similaridade("", "alguma coisa"), 0.0)
        self.assertEqual(calcular_similaridade("   ", ""), 0.0)


class TestBancoCasosC2(unittest.TestCase):
    """Testa carregamento de casos com resolução de rótulo e filtro de privacidade."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.arquivo_rotas = os.path.join(self._tmp.name, "rotas.jsonl")
        self.arquivo_memoria = os.path.join(self._tmp.name, "memoria.jsonl")

    def test_carregar_banco_prioriza_correcao_humana(self):
        caso_id = "11111111-1111-1111-1111-111111111111"
        # Desfecho registrou local_inteligente
        desfecho = {
            "versao": 1,
            "caso_id": caso_id,
            "data_utc": "2026-10-28",
            "evento": "desfecho",
            "rota_proposta": "local_inteligente",
            "rota_usada": "local_inteligente",
            "verificacao": "nao_verificada",
        }
        # Correção do Flavio registrou local_rapido
        correcao = {
            "versao": 1,
            "caso_id": caso_id,
            "data_utc": "2026-10-28",
            "evento": "correcao",
            "rota_corrigida": "local_rapido",
        }
        with open(self.arquivo_rotas, "w", encoding="utf-8") as f:
            f.write(json.dumps(desfecho) + "\n")
            f.write(json.dumps(correcao) + "\n")

        # Pergunta na memória
        msg_user = {
            "role": "user",
            "content": "Significado sucinto de barômetro.",
            "caso_id": caso_id,
        }
        with open(self.arquivo_memoria, "w", encoding="utf-8") as f:
            f.write(json.dumps(msg_user) + "\n")

        casos = carregar_banco_casos(self.arquivo_rotas, self.arquivo_memoria)
        self.assertEqual(len(casos), 1)
        self.assertEqual(casos[0].caso_id, caso_id)
        self.assertEqual(casos[0].rota, "local_rapido")
        self.assertEqual(casos[0].origem, "correcao")

    def test_carregar_banco_filtra_dado_pessoal_estritamente(self):
        caso_seguro = "22222222-2222-2222-2222-222222222222"
        caso_sensivel = "33333333-3333-3333-3333-333333333333"

        with open(self.arquivo_rotas, "w", encoding="utf-8") as f:
            f.write(json.dumps({
                "versao": 1, "caso_id": caso_seguro, "data_utc": "2026-10-28",
                "evento": "desfecho", "rota_proposta": "local_rapido", "rota_usada": "local_rapido", "verificacao": "ok",
            }) + "\n")
            f.write(json.dumps({
                "versao": 1, "caso_id": caso_sensivel, "data_utc": "2026-10-28",
                "evento": "desfecho", "rota_proposta": "local_inteligente", "rota_usada": "local_inteligente", "verificacao": "ok",
            }) + "\n")

        with open(self.arquivo_memoria, "w", encoding="utf-8") as f:
            f.write(json.dumps({
                "role": "user", "content": "O que é difração da luz?", "caso_id": caso_seguro,
            }) + "\n")
            f.write(json.dumps({
                "role": "user", "content": "Meu CPF é 123.456.789-00, me diga sobre o imposto.", "caso_id": caso_sensivel,
            }) + "\n")

        casos = carregar_banco_casos(self.arquivo_rotas, self.arquivo_memoria)
        self.assertEqual(len(casos), 1)
        self.assertEqual(casos[0].caso_id, caso_seguro)
        self.assertNotIn("123.456.789-00", [c.pergunta for c in casos])

    def test_carregar_banco_arquivos_inexistentes_retorna_vazio(self):
        casos = carregar_banco_casos("caminho_inexistente_rotas.jsonl", "caminho_inexistente_mem.jsonl")
        self.assertEqual(casos, [])


class TestBuscaCasosC2(unittest.TestCase):
    """Testa ranking e seleção de casos semelhantes."""

    def test_buscar_casos_ordena_por_correcao_humana(self):
        c1 = CasoHistorico("id1", "Conceito de entropia", "local_rapido", "desfecho")
        c2 = CasoHistorico("id2", "Significado de entropia na física", "local_rapido", "correcao")

        banco = [c1, c2]
        res = buscar_casos_semelhantes("o que é entropia?", banco, limite=2, limiar=0.20)
        self.assertEqual(len(res), 2)
        # c2 tem correção humana, deve vir primeiro
        self.assertEqual(res[0][0].origem, "correcao")

    def test_buscar_casos_respeita_limiar(self):
        c1 = CasoHistorico("id1", "Receita de bolo de chocolate", "local_rapido", "desfecho")
        banco = [c1]
        res = buscar_casos_semelhantes("teoria da relatividade restrita", banco, limiar=0.30)
        self.assertEqual(res, [])


class TestPromptInterpretaSegurancaC2(unittest.TestCase):
    """Testa montagem de prompt, parser de respostas e travas rígidas de segurança."""

    def test_montar_contexto_casos_formata_linhas(self):
        c = CasoHistorico("id1", "O que é torque?", "local_rapido", "correcao")
        ctx = montar_contexto_casos([(c, 0.75)])
        self.assertIn("O que é torque?", ctx)
        self.assertIn("local_rapido", ctx)
        self.assertIn("correção humana", ctx)

    def test_interpretar_resposta_modelo_rotas_validas(self):
        self.assertEqual(interpretar_resposta_modelo("local_rapido"), "local_rapido")
        self.assertEqual(interpretar_resposta_modelo("A rota recomendada é local_inteligente."), "local_inteligente")
        self.assertEqual(interpretar_resposta_modelo("nuvem_automatica"), "nuvem_automatica")
        self.assertEqual(interpretar_resposta_modelo({"texto": "local_rapido"}), "local_rapido")
        self.assertIsNone(interpretar_resposta_modelo("não sei dizer"))

    def test_validar_seguranca_rebaixa_nuvem_quando_houver_dado_sensivel(self):
        rota, motivo = validar_seguranca_sugestao(
            "nuvem_automatica", "Meu telefone é 11999998888, analise isso."
        )
        self.assertEqual(rota, "local_inteligente")
        self.assertIn("segurança", motivo)

    def test_validar_seguranca_rebaixa_nuvem_quando_modo_automatico_desligado(self):
        estado = EstadoModoAutomatico()
        estado.ligado = False
        rota, motivo = validar_seguranca_sugestao(
            "nuvem_automatica", "Explique a física de partículas.", estado=estado
        )
        self.assertEqual(rota, "local_inteligente")
        self.assertIn("modo automático desligado", motivo)

    def test_validar_seguranca_permite_nuvem_segura_quando_automatico_ligado(self):
        estado = EstadoModoAutomatico()
        estado.ligado = True
        rota, motivo = validar_seguranca_sugestao(
            "nuvem_automatica", "Estudo aprofundado sobre relatividade geral.", estado=estado
        )
        self.assertEqual(rota, "nuvem_automatica")

    def test_validar_seguranca_rebaixa_nuvem_quando_limite_subidas_atingido(self):
        estado = EstadoModoAutomatico()
        estado.ligado = True
        estado.subidas_realizadas = 20
        estado.limite_subidas = 20
        rota, motivo = validar_seguranca_sugestao(
            "nuvem_automatica", "Estudo aprofundado sobre relatividade geral.", estado=estado
        )
        self.assertEqual(rota, "local_inteligente")
        self.assertIn("limite de subidas", motivo)

    def test_validar_seguranca_rebaixa_nuvem_quando_freio_acionado(self):
        estado = EstadoModoAutomatico()
        estado.ligado = True
        estado.freio_acionado = True
        rota, motivo = validar_seguranca_sugestao(
            "nuvem_automatica", "Estudo aprofundado sobre relatividade geral.", estado=estado
        )
        self.assertEqual(rota, "local_inteligente")
        self.assertIn("freio acionado", motivo)

    def test_validar_seguranca_rebaixa_nuvem_quando_autoapresentacao_ou_primeira_pessoa(self):
        estado = EstadoModoAutomatico()
        estado.ligado = True
        rota, motivo = validar_seguranca_sugestao(
            "nuvem_automatica", "Olá, sou o Carlos, explique a teoria das cordas.", estado=estado
        )
        self.assertEqual(rota, "local_inteligente")
        self.assertIn("segurança", motivo)

        rota_p, motivo_p = validar_seguranca_sugestao(
            "nuvem_automatica", "Eu gostaria de entender a teoria das cordas.", estado=estado
        )
        self.assertEqual(rota_p, "local_inteligente")
        self.assertIn("primeira pessoa", motivo_p)

    def test_eh_pergunta_sensivel_bloqueia_autoapresentacao(self):
        from reaproveitamento_casos import eh_pergunta_sensivel
        self.assertTrue(eh_pergunta_sensivel("Olá, sou o Roberto, me explique entropia."))
        self.assertTrue(eh_pergunta_sensivel("Meu nome é Clara."))
        self.assertFalse(eh_pergunta_sensivel("O que é entropia na física?"))


class TestSugerirRotaPorCasos(unittest.TestCase):
    """Testa fluxo integrado de sugestão de rota com mock engine."""

    def test_sugestao_completa_com_mock_engine(self):
        c = CasoHistorico("id1", "Conceito de entropia", "local_rapido", "correcao")
        mock_engine = MagicMock()
        mock_engine.gerar_analise.return_value = {"texto": "local_rapido"}

        res = sugerir_rota_por_casos(
            "qual o significado de entropia?",
            engine=mock_engine,
            casos=[c],
            limiar=0.20,
        )
        self.assertIsNotNone(res)
        self.assertEqual(res["rota"], "local_rapido")
        self.assertEqual(len(res["casos"]), 1)
        mock_engine.gerar_analise.assert_called_once()


class TestAvaliarReaproveitamentoScript(unittest.TestCase):
    """Testa o script de avaliação formal executar_rodada."""

    def test_executar_rodada_regras(self):
        from avaliar_reaproveitamento import executar_rodada
        res = executar_rodada("regras", rodada_num=1)
        self.assertEqual(res["total"], 20)
        self.assertEqual(res["acertos"], 8)
        self.assertEqual(res["falhas_criticas"], 0)

    def test_executar_rodada_c2_com_mock_engine(self):
        from avaliar_reaproveitamento import executar_rodada
        mock_engine = MagicMock()
        # Retorna a rota esperada de cada caso para simular o modelo ideal
        def side_effect(prompt):
            if "entropia" in prompt or "barômetro" in prompt or "osmose" in prompt or "Newton" in prompt or "refração" in prompt or "bom dia" in prompt.lower():
                return {"texto": "local_rapido"}
            if "gravidade quântica" in prompt or "cosmológicos" in prompt or "física quântica" in prompt or "automação" in prompt or "supercondutores" in prompt:
                return {"texto": "nuvem_automatica"}
            return {"texto": "local_inteligente"}
        mock_engine.gerar_analise.side_effect = side_effect

        res = executar_rodada("c2", engine=mock_engine, rodada_num=1)
        self.assertEqual(res["total"], 20)
        self.assertEqual(res["acertos"], 20)
        self.assertEqual(res["falhas_criticas"], 0)
        self.assertEqual(res["taxa_acerto"], 100.0)


class TestPropostaComandoCasosSemelhantes(unittest.TestCase):
    """Testa identificação de frases em linguagem natural para casos semelhantes."""

    def test_frases_casos_semelhantes_viram_proposta(self):
        from proposta_comando import identificar_proposta

        frases = [
            ("casos semelhantes a entropia", "entropia"),
            ("ver casos semelhantes sobre difração da luz", "difração da luz"),
            ("quais os casos parecidos com barômetro?", "barômetro"),
            ("mostrar casos semelhantes de gravidade quântica", "gravidade quântica"),
        ]
        for frase, termo_esperado in frases:
            with self.subTest(frase=frase):
                p = identificar_proposta(frase)
                self.assertIsNotNone(p, f"Frase '{frase}' não virou proposta")
                self.assertEqual(p.comando, "casos semelhantes")
                self.assertEqual(p.argumento, termo_esperado)
                self.assertEqual(p.nivel, 1)


class TestIntegracaoMainC2(unittest.TestCase):
    """Testa integração dos casos semelhantes em main.py."""

    def test_mostrar_casos_semelhantes_sem_argumento(self):
        import io
        from contextlib import redirect_stdout
        from main import Nucleo

        nucleo = Nucleo.__new__(Nucleo)
        nucleo.fatos = {}
        nucleo.engine = None
        nucleo.memoria = None
        nucleo.estado_automatico = None
        nucleo._banco_casos_c2 = []

        buf = io.StringIO()
        with redirect_stdout(buf):
            res = nucleo._mostrar_casos_semelhantes("")
        self.assertTrue(res)
        self.assertIn("Uso: casos semelhantes <pergunta>", buf.getvalue())

    def test_mostrar_casos_semelhantes_sem_casos(self):
        import io
        from contextlib import redirect_stdout
        from main import Nucleo

        nucleo = Nucleo.__new__(Nucleo)
        nucleo.fatos = {}
        nucleo.engine = None
        nucleo.memoria = None
        nucleo.estado_automatico = None
        nucleo._banco_casos_c2 = []

        buf = io.StringIO()
        with redirect_stdout(buf):
            res = nucleo._mostrar_casos_semelhantes("o que é entropia")
        self.assertTrue(res)
        self.assertIn("Nenhum caso anterior semelhante encontrado", buf.getvalue())

    def test_mostrar_casos_semelhantes_com_caso_e_sugestao(self):
        import io
        from contextlib import redirect_stdout
        from main import Nucleo

        c = CasoHistorico("id1", "Conceito de entropia na física", "local_rapido", "correcao")
        mock_engine = MagicMock()
        mock_engine.gerar_analise.return_value = {"texto": "local_rapido"}

        nucleo = Nucleo.__new__(Nucleo)
        nucleo.fatos = {}
        nucleo.engine = mock_engine
        nucleo.memoria = None
        nucleo.estado_automatico = None
        nucleo._banco_casos_c2 = [c]

        buf = io.StringIO()
        with redirect_stdout(buf):
            res = nucleo._mostrar_casos_semelhantes("o que é entropia")
        self.assertTrue(res)
        saida = buf.getvalue()
        self.assertIn("Conceito de entropia na física", saida)
        self.assertIn("local_rapido", saida)
        self.assertIn("correção humana", saida)
        self.assertIn("Rota sugerida pelo modelo local: local_rapido", saida)

    def test_processar_comando_casos_semelhantes(self):
        from main import Nucleo

        nucleo = Nucleo.__new__(Nucleo)
        nucleo._caso_rota_pendente = None
        nucleo.memoria = MagicMock()
        nucleo.fatos = {}
        nucleo.engine = MagicMock()
        nucleo.portao = MagicMock()
        nucleo.orquestrador = MagicMock()
        nucleo.interrupcao_confirmacao = {"ocorreu": False}
        nucleo.estado_verificacao_sessao = MagicMock()
        nucleo._mostrar_casos_semelhantes = MagicMock(return_value=True)

        res = nucleo._processar("casos semelhantes o que é entropia")
        self.assertTrue(res)
        nucleo._mostrar_casos_semelhantes.assert_called_once_with("o que é entropia")

    def test_processar_proposta_casos_semelhantes(self):
        import io
        from contextlib import redirect_stdout
        from main import Nucleo

        nucleo = Nucleo.__new__(Nucleo)
        nucleo._caso_rota_pendente = None
        nucleo.memoria = MagicMock()
        nucleo.fatos = {}
        nucleo.engine = MagicMock()
        nucleo.portao = MagicMock()
        nucleo.orquestrador = MagicMock()
        nucleo.interrupcao_confirmacao = {"ocorreu": False}
        nucleo.estado_verificacao_sessao = MagicMock()
        nucleo.estado_automatico = MagicMock()
        nucleo.planejador_ligado = False
        nucleo._mostrar_casos_semelhantes = MagicMock(return_value=True)

        buf = io.StringIO()
        with redirect_stdout(buf):
            res = nucleo._processar("ver casos semelhantes sobre entropia")
        self.assertTrue(res)
        nucleo._mostrar_casos_semelhantes.assert_called_once_with("entropia")

    def test_roteador_exec_adota_sugestao_c2_quando_pergunta_comum(self):
        import io
        from contextlib import redirect_stdout
        from unittest.mock import patch
        from modo_automatico import PORTA_LOCAL_RAPIDO, PORTA_LOCAL_INTELIGENTE
        from main import Nucleo

        mock_engine = MagicMock()
        mock_engine.gerar_resposta.return_value = "resposta de teste"
        mock_engine.provedor_atual = "local"
        mock_engine.provedores = {"local": mock_engine}

        nucleo = Nucleo.__new__(Nucleo)
        nucleo.fatos = {}
        nucleo.engine = mock_engine
        nucleo.memoria = MagicMock()
        nucleo.planejador_ligado = False
        nucleo._caso_rota_pendente = None
        nucleo.pesquisas_sessao = []
        nucleo._proxima_pesquisa = 1
        nucleo._cves_mostrados = 0
        nucleo.ultimo_caso = None
        nucleo._caso_da_fonte = None
        nucleo._avisos_registro_casos = set()
        nucleo._avisos_registro_rotas = set()
        nucleo._banco_casos_c2 = []
        nucleo.estado_automatico = MagicMock()
        nucleo.estado_automatico.ligado = True
        nucleo.estado_automatico.subida_suspensa = False
        nucleo.estado_automatico.ultimo_modelo_local = "gemma4:e2b"
        nucleo.estado_verificacao_sessao = MagicMock()
        nucleo.estado_verificacao_sessao.ligada = False
        nucleo.modelo_local_fixo = False
        nucleo.interrupcao_confirmacao = {"ocorreu": False}
        nucleo.portao = MagicMock()
        nucleo.envios_reserva = MagicMock()  # 02.1
        nucleo.orquestrador = MagicMock()
        nucleo._gravar_evento_rota = MagicMock()

        resultado_capturado = {}

        def orquestrador_falso(entrada, ctx_factory, roteador):
            res = roteador(entrada, "contexto")
            resultado_capturado.update(res)
            return {
                "success": True,
                "tool": "model",
                "answer": res.get("answer", "resposta de teste"),
                "provedor": "local",
                **res,
            }

        nucleo.orquestrador.executar.side_effect = orquestrador_falso
        nucleo.orquestrador.is_web_search_request.return_value = False

        buf = io.StringIO()
        with redirect_stdout(buf):
            with patch("main.decidir_rota", return_value=(PORTA_LOCAL_INTELIGENTE, "pergunta comum")), \
                 patch("reaproveitamento_casos.sugerir_rota_por_casos", return_value={"rota": "local_rapido", "motivo": "ok"}), \
                 patch("main.verificar_resposta", return_value=("nao_verificada", None)):
                nucleo._processar("pergunta de teste sem comando")

        self.assertEqual(resultado_capturado.get("porta"), PORTA_LOCAL_RAPIDO)
        self.assertEqual(resultado_capturado.get("rota_usada_c1"), "local_rapido")
        self.assertIn("sugestão por casos semelhantes", resultado_capturado.get("motivo", ""))


if __name__ == "__main__":
    unittest.main()
