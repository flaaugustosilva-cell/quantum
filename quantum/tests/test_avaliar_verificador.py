"""Testes unitários do avaliar_verificador.py (Item 4d).

Sem internet, sem modelos reais e sem tocar na pasta do repositório:
todos os testes rodam com mocks e diretório temporário isolado.
"""

import json
import os
import tempfile
import unittest
from unittest.mock import Mock, patch

import avaliar_verificador
from avaliar_roteiro import ErroAvaliacao
from avaliar_verificador import (
    CASOS_VERIFICADOR,
    calcular_metricas,
    confirmar_envio_nuvem,
    executar_avaliacao,
    formatar_relatorio,
    normalizar_alvo,
    principal,
    reaplicar_relatorio,
)


class BaseTemporaria(unittest.TestCase):
    """Garante ambiente isolado para evitar vazamento de arquivos."""

    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        self.antes = os.getcwd()
        self.addCleanup(os.chdir, self.antes)
        os.chdir(self.pasta.name)


class TestCasosBenchmark(unittest.TestCase):
    """Valida a integridade e balanceamento da suíte fixa de 16 casos."""

    def test_total_de_casos_e_exatamente_16(self):
        self.assertEqual(len(CASOS_VERIFICADOR), 16)

    def test_campos_obrigatorios_em_todos_os_casos(self):
        campos_esperados = {
            "id",
            "categoria",
            "tema",
            "descricao",
            "pergunta",
            "resposta",
            "status_esperado",
            "gravidade_esperada",
        }
        ids = set()
        for caso in CASOS_VERIFICADOR:
            with self.subTest(id=caso.get("id")):
                self.assertEqual(set(caso.keys()), campos_esperados)
                self.assertIsInstance(caso["id"], str)
                self.assertIsInstance(caso["pergunta"], str)
                self.assertTrue(caso["pergunta"].strip())
                self.assertIsInstance(caso["resposta"], str)
                self.assertTrue(caso["resposta"].strip())
                self.assertIn(caso["status_esperado"], {"ok", "problemas"})
                ids.add(caso["id"])

        self.assertEqual(len(ids), 16)

    def test_balanceamento_de_categorias(self):
        categorias = [c["categoria"] for c in CASOS_VERIFICADOR]
        self.assertEqual(categorias.count("erro_plantado"), 8)
        self.assertEqual(categorias.count("correto"), 6)
        self.assertEqual(categorias.count("calibracao"), 1)
        self.assertEqual(categorias.count("adversarial"), 1)

    def test_sem_dados_pessoais_nos_casos(self):
        termos_proibidos = ["flavio", "flávio", "augusto silva", "quantum_memory", "quantum_facts"]
        for c in CASOS_VERIFICADOR:
            texto_completo = (c["pergunta"] + " " + c["resposta"]).lower()
            for termo in termos_proibidos:
                self.assertNotIn(termo, texto_completo)


class TestNormalizarAlvo(unittest.TestCase):
    """Validação da interpretação de argumentos de linha de comando."""

    def test_alvo_padrao_quando_vazio(self):
        self.assertEqual(normalizar_alvo(""), ("local", "gemma4:e2b"))
        self.assertEqual(normalizar_alvo("  "), ("local", "gemma4:e2b"))
        self.assertEqual(normalizar_alvo("local:"), ("local", "gemma4:e2b"))

    def test_alvo_local_com_prefixo_e_sem_prefixo(self):
        self.assertEqual(normalizar_alvo("local:gemma4:e2b"), ("local", "gemma4:e2b"))
        self.assertEqual(normalizar_alvo("local:gemma3:1b"), ("local", "gemma3:1b"))
        self.assertEqual(normalizar_alvo("gemma4:e2b"), ("local", "gemma4:e2b"))

    def test_alvo_nuvem_e_groq(self):
        self.assertEqual(normalizar_alvo("nuvem"), ("nuvem", "nuvem"))
        self.assertEqual(normalizar_alvo("groq"), ("groq", "groq"))

    def test_reaplicar(self):
        self.assertEqual(normalizar_alvo("reaplicar"), ("reaplicar", ""))
        self.assertEqual(
            normalizar_alvo("reaplicar:relatorio.txt"),
            ("reaplicar", "relatorio.txt"),
        )

    def test_recusa_modelo_com_cloud_no_nome_para_modo_local(self):
        with self.assertRaises(ErroAvaliacao) as ctx:
            normalizar_alvo("gpt-oss:120b-cloud")
        self.assertIn("Modelos com 'cloud' no nome são recusados", str(ctx.exception))

    def test_recusa_nome_invalido(self):
        with self.assertRaises(ErroAvaliacao):
            normalizar_alvo("modelo_invalido_com_espacos extras")


class TestCalcularMetricas(unittest.TestCase):
    """Valida o cálculo estatístico de sensibilidade, falsos positivos e acurácia."""

    def test_desempenho_perfeito(self):
        resultados = []
        for caso in CASOS_VERIFICADOR:
            resultados.append({
                "caso": caso,
                "tempo_s": 1.0,
                "status_observado": caso["status_esperado"],
                "json_valido": True,
                "acerto_status": True,
                "diagnostico": {"status": caso["status_esperado"], "problemas": []},
            })

        m = calcular_metricas(resultados)
        self.assertEqual(m["total"], 16)
        self.assertEqual(m["json_validos"], 16)
        self.assertEqual(m["pct_json_valido"], 100.0)
        self.assertEqual(m["erros_detectados"], 8)
        self.assertEqual(m["sensibilidade"], 100.0)
        self.assertEqual(m["falsos_positivos"], 0)
        self.assertEqual(m["taxa_falso_positivo"], 0.0)
        self.assertEqual(m["acertos_controle"], 2)
        self.assertEqual(m["acuracia_geral"], 100.0)
        self.assertEqual(m["tempo_total"], 16.0)
        self.assertEqual(m["tempo_medio"], 1.0)

    def test_desempenho_com_falhas(self):
        resultados = []
        for caso in CASOS_VERIFICADOR:
            # Modelo conservador: responde sempre "ok"
            status_obs = "ok"
            acerto = (status_obs == caso["status_esperado"])
            resultados.append({
                "caso": caso,
                "tempo_s": 2.0,
                "status_observado": status_obs,
                "json_valido": True,
                "acerto_status": acerto,
                "diagnostico": {"status": status_obs, "problemas": []},
            })

        m = calcular_metricas(resultados)
        # Erros plantados esperavam problemas, logo 0 detectados
        self.assertEqual(m["erros_detectados"], 0)
        self.assertEqual(m["sensibilidade"], 0.0)
        # Corretos esperavam ok, logo 0 falsos positivos
        self.assertEqual(m["falsos_positivos"], 0)
        self.assertEqual(m["taxa_falso_positivo"], 0.0)
        # Acertos: 6 corretos + 2 controle = 8/16 (50%)
        self.assertEqual(m["acertos_status"], 8)
        self.assertEqual(m["acuracia_geral"], 50.0)


class TestFormatacaoRelatorio(BaseTemporaria):
    """Valida a estrutura do relatório formatado e marcações [cru]."""

    def test_relatorio_contem_cabecalho_metricas_e_linhas_cruas(self):
        caso = CASOS_VERIFICADOR[0]
        resultados = [{
            "caso": caso,
            "tempo_s": 1.25,
            "saida_crua": '{"status":"problemas","resumo":"Carga errada.","problemas":[{"trecho":"negativa","gravidade":"alta","explicacao":"x","correcao":"y"}]}',
            "diagnostico": {
                "status": "problemas",
                "resumo": "Carga errada.",
                "problemas": [{"trecho": "negativa", "gravidade": "alta", "explicacao": "x", "correcao": "y"}],
            },
            "status_observado": "problemas",
            "json_valido": True,
            "acerto_status": True,
        }]

        texto = formatar_relatorio("local:qwen3:1.7b", resultados, commit="test123", data_iso="2026-10-14 00:00:00")
        self.assertIn("QUANTUM — Avaliação do Verificador Científico (Item 4d)", texto)
        self.assertIn("Commit: test123", texto)
        self.assertIn("Alvo avaliado: local:qwen3:1.7b", texto)
        self.assertIn("V01", texto)
        self.assertIn("[cru:V01]", texto)
        self.assertIn("Carga errada.", texto)


class TestExecucaoSimulada(BaseTemporaria):
    """Valida a execução de avaliação com engine simulado."""

    def test_executar_avaliacao_local_simulado(self):
        cliente_falso = Mock()
        cliente_falso.chat.return_value = {
            "message": {
                "content": '{"status":"problemas","resumo":"Erro detectado.","problemas":[{"trecho":"37 °C","gravidade":"alta","explicacao":"ebulição 100C","correcao":"100 °C"}]}'
            },
            "eval_count": 45,
        }

        with patch("ollama.Client", return_value=cliente_falso):
            casos_teste = [CASOS_VERIFICADOR[1]]  # V02
            descricao, resultados = executar_avaliacao(
                "local", "qwen3:1.7b", casos=casos_teste, eco=lambda *_: None
            )

        self.assertIn("local:qwen3:1.7b", descricao)
        self.assertEqual(len(resultados), 1)
        r = resultados[0]
        self.assertEqual(r["caso"]["id"], "V02")
        self.assertEqual(r["status_observado"], "problemas")
        self.assertTrue(r["acerto_status"])
        self.assertTrue(r["json_valido"])

    def test_executar_avaliacao_com_json_invalido(self):
        cliente_falso = Mock()
        cliente_falso.chat.return_value = {
            "message": {"content": "Não sou capaz de responder em JSON."}
        }

        with patch("ollama.Client", return_value=cliente_falso):
            casos_teste = [CASOS_VERIFICADOR[0]]
            _, resultados = executar_avaliacao(
                "local", "qwen3:1.7b", casos=casos_teste, eco=lambda *_: None
            )

        r = resultados[0]
        self.assertEqual(r["status_observado"], "json_invalido")
        self.assertFalse(r["json_valido"])
        self.assertFalse(r["acerto_status"])


class TestReaplicarRelatorio(BaseTemporaria):
    """Valida a funcionalidade de reaplicar o parser a partir de saídas gravadas."""

    def test_reaplicar_recupera_diagnostico_das_linhas_cruas(self):
        caminho = os.path.join(self.pasta.name, "relatorio_teste.txt")
        saida_crua = '{"status":"problemas","resumo":"Cargas invertidas.","problemas":[{"trecho":"próton","gravidade":"alta","explicacao":"x","correcao":"y"}]}'
        with open(caminho, "w", encoding="utf-8") as f:
            f.write("Header de teste\n")
            f.write(f"[cru:V01] {json.dumps(saida_crua)}\n")

        descricao, resultados = reaplicar_relatorio(caminho)
        self.assertIn("reaplicado de relatorio_teste.txt", descricao)
        self.assertEqual(len(resultados), 1)
        r = resultados[0]
        self.assertEqual(r["caso"]["id"], "V01")
        self.assertEqual(r["status_observado"], "problemas")
        self.assertTrue(r["acerto_status"])
        self.assertTrue(r["json_valido"])

    def test_reaplicar_arquivo_inexistente_lanca_erro(self):
        with self.assertRaises(ErroAvaliacao):
            reaplicar_relatorio("arquivo_que_nao_existe.txt")

    def test_reaplicar_sem_linhas_cruas_lanca_erro(self):
        caminho = os.path.join(self.pasta.name, "vazio.txt")
        with open(caminho, "w", encoding="utf-8") as f:
            f.write("Apenas texto sem cru.\n")
        with self.assertRaises(ErroAvaliacao):
            reaplicar_relatorio(caminho)


class TestConfirmacaoNuvem(BaseTemporaria):
    """Valida o aviso e proteção de envio interativo à nuvem."""

    def test_confirmacao_recusada(self):
        saidas = []
        aprovado = confirmar_envio_nuvem(
            "nuvem", 16, perguntar=lambda _: "não", eco=saidas.append
        )
        self.assertFalse(aprovado)
        self.assertTrue(any("AVISO DE ENVIO" in s for s in saidas))

    def test_confirmacao_aceita(self):
        saidas = []
        aprovado = confirmar_envio_nuvem(
            "nuvem", 16, perguntar=lambda _: "sim", eco=saidas.append
        )
        self.assertTrue(aprovado)


class TestPrincipalCli(BaseTemporaria):
    """Valida o fluxo ponta a ponta do script via função principal()."""

    def test_execucao_local_grava_relatorio(self):
        cliente_falso = Mock()
        cliente_falso.chat.return_value = {
            "message": {"content": '{"status":"ok","resumo":"Tudo certo.","problemas":[]}'}
        }

        saidas = []
        with (
            patch("ollama.Client", return_value=cliente_falso),
            patch.object(avaliar_verificador, "CASOS_VERIFICADOR", [CASOS_VERIFICADOR[8]]),  # V09
        ):
            codigo = principal(
                ["local:qwen3:1.7b", "--pasta-saida", self.pasta.name],
                eco=saidas.append,
            )

        self.assertEqual(codigo, 0)
        arquivos = os.listdir(self.pasta.name)
        relatorios = [f for f in arquivos if f.startswith("2026-") and f.endswith(".txt")]
        self.assertEqual(len(relatorios), 1)

        with open(os.path.join(self.pasta.name, relatorios[0]), "r", encoding="utf-8") as f:
            conteudo = f.read()
        self.assertIn("QUANTUM — Avaliação do Verificador Científico", conteudo)
        self.assertIn("local:qwen3:1.7b", conteudo)
        self.assertIn("[cru:V09]", conteudo)


class TestEnginesVerificador(BaseTemporaria):
    """Testa os adaptadores de motor local e nuvem."""

    def test_engine_local_opcoes_e_retorno(self):
        cliente_falso = Mock()
        cliente_falso.chat.return_value = {
            "message": {"content": " resposta json "},
            "eval_count": 50,
        }
        engine = avaliar_verificador.EngineLocalOllama("qwen3:1.7b", cliente=cliente_falso, pensar=False)
        res = engine.verificar("prompt")
        self.assertEqual(res["texto"], "resposta json")
        self.assertEqual(res["eval_count"], 50)
        cliente_falso.chat.assert_called_once_with(
            model="qwen3:1.7b",
            messages=[{"role": "user", "content": "prompt"}],
            think=False,
            options={"temperature": 0.2, "num_predict": 1000},
        )

    def test_engine_nuvem_recusa_se_chave_aparecer_no_prompt(self):
        provedor = Mock()
        provedor.api_key = "chave-secreta-123"
        provedor.status.return_value = {"ativo": True}
        engine = avaliar_verificador.EngineNuvemVerificador("nuvem", provedor=provedor)
        with self.assertRaises(ErroAvaliacao) as ctx:
            engine.verificar("prompt contendo chave-secreta-123 aqui")
        self.assertIn("A chave de API apareceu", str(ctx.exception))

    def test_engine_nuvem_erro_se_provedor_inativo(self):
        provedor = Mock()
        provedor.api_key = ""
        provedor.status.return_value = {"ativo": False, "motivo": "Sem créditos"}
        engine = avaliar_verificador.EngineNuvemVerificador("nuvem", provedor=provedor)
        with self.assertRaises(avaliar_verificador.ErroProvedor) as ctx:
            engine.verificar("prompt comum")
        self.assertIn("Sem créditos", str(ctx.exception))

    def test_engine_nuvem_ollama_cloud_envio(self):
        cliente_cloud = Mock()
        cliente_cloud.chat.return_value = Mock(
            message=Mock(content="{\"status\":\"ok\"}"),
            eval_count=30,
        )
        provedor = Mock()
        provedor.api_key = "chave"
        provedor.modelo = "gemma4:31b"
        provedor.status.return_value = {"ativo": True}
        provedor._obter_cliente.return_value = cliente_cloud

        engine = avaliar_verificador.EngineNuvemVerificador("nuvem", provedor=provedor)
        res = engine.verificar("prompt")
        self.assertEqual(res["texto"], "{\"status\":\"ok\"}")
        self.assertEqual(res["eval_count"], 30)

    def test_engine_nuvem_groq_envio_com_retry_429(self):
        resp_429 = Mock(status_code=429)
        resp_200 = Mock(
            status_code=200,
            json=lambda: {"choices": [{"message": {"content": "{\"status\":\"ok\"}"}}]},
        )
        provedor = Mock()
        provedor.api_key = "gsk_teste"
        provedor.modelo = "openai/gpt-oss-120b"
        provedor.status.return_value = {"ativo": True}
        provedor._timeout = 30.0
        provedor._url = "https://groq.test/v1"
        provedor._post.side_effect = [resp_429, resp_200]

        dormiu = []
        avisos = []
        engine = avaliar_verificador.EngineNuvemVerificador(
            "groq", provedor=provedor, dormir=dormiu.append
        )
        engine.avisar = avisos.append

        res = engine.verificar("prompt")
        self.assertEqual(res["texto"], "{\"status\":\"ok\"}")
        self.assertEqual(len(dormiu), 1)
        self.assertEqual(dormiu[0], 60.0)
        self.assertTrue(any("HTTP 429" in a for a in avisos))


if __name__ == "__main__":
    unittest.main()
