import json
import os
import tempfile
import unittest
from unittest.mock import MagicMock

from autorizacao import PortaoAutorizacao, RISCO_LEITURA, montar_registro
from percepcao_audio import (
    CHAVE_MMDEVICES_RENDER,
    DEVICE_STATE_ACTIVE,
    DEVICE_STATE_DISABLED,
    DEVICE_STATE_NOTPRESENT,
    DEVICE_STATE_UNPLUGGED,
    FERRAMENTA_ESTADO_AUDIO,
    MAX_TAMANHO_JSON,
    NOME_FERRAMENTA,
    ORIGEM,
    REGISTRO_PERCEPCAO_AUDIO,
    LeitorAudio,
    _interpretar_estado_dispositivo,
    _nome_limpo,
    definir_leitor_audio,
    diagnosticar_audio,
    estado_audio,
    estado_audio_json,
    obter_leitor_audio,
)


class LeitorAudioSimulado(LeitorAudio):
    """Leitor controlado para testes unitários determinísticos."""

    def __init__(self, suportado=True, servicos=None, dispositivos=None):
        self._suportado = suportado
        self._servicos = servicos or {
            "Audiosrv": {"status": "running", "descricao": "Áudio do Windows"},
            "AudioEndpointBuilder": {
                "status": "running",
                "descricao": "Construtor de Pontos de Extremidade de Áudio",
            },
        }
        self._dispositivos = dispositivos or [
            {
                "id": "{guid-1}",
                "nome": "Alto-falantes",
                "controlador": "Realtek Audio",
                "estado_codigo": DEVICE_STATE_ACTIVE,
                "estado": "ativo",
            }
        ]

    def eh_suportado(self):
        return self._suportado

    def ler_servicos(self):
        return dict(self._servicos)

    def ler_dispositivos(self):
        return list(self._dispositivos)


class TestPercepcaoAudioUnitario(unittest.TestCase):
    """Testes de funções puras e regras determinísticas de diagnóstico."""

    def setUp(self):
        self._leitor_original = obter_leitor_audio()

    def tearDown(self):
        definir_leitor_audio(self._leitor_original)

    def test_interpretacao_estados_dispositivo(self):
        self.assertEqual(_interpretar_estado_dispositivo(DEVICE_STATE_ACTIVE), "ativo")
        self.assertEqual(_interpretar_estado_dispositivo(DEVICE_STATE_DISABLED), "desativado")
        self.assertEqual(_interpretar_estado_dispositivo(DEVICE_STATE_UNPLUGGED), "desconectado")
        self.assertEqual(_interpretar_estado_dispositivo(DEVICE_STATE_NOTPRESENT), "nao_presente")
        self.assertEqual(_interpretar_estado_dispositivo(536870916), "nao_presente")
        self.assertEqual(_interpretar_estado_dispositivo(None), "desconhecido")
        self.assertEqual(_interpretar_estado_dispositivo(999), "desconhecido")
        # Achado da revisão: valores corrompidos ou tipos inesperados
        self.assertEqual(_interpretar_estado_dispositivo("corrompido"), "desconhecido")
        self.assertEqual(_interpretar_estado_dispositivo([]), "desconhecido")

    def test_nome_limpo(self):
        self.assertEqual(_nome_limpo("Alto-falantes"), "Alto-falantes")
        self.assertEqual(_nome_limpo(""), "?")
        self.assertEqual(_nome_limpo(None), "?")
        self.assertEqual(_nome_limpo("A" * 100, limite=10), "A" * 10)

    def test_diagnostico_ok(self):
        estado = {
            "suportado": True,
            "servicos": {
                "Audiosrv": {"status": "running"},
                "AudioEndpointBuilder": {"status": "running"},
            },
            "resumo_dispositivos": {"total": 1, "ativos": 1, "desativados": 0, "desconectados": 0},
        }
        diag = diagnosticar_audio(estado)
        self.assertEqual(diag["codigo"], "ok")
        self.assertIn("saudável", diag["recomendacao"].lower())

    def test_diagnostico_servico_audiosrv_parado(self):
        estado = {
            "suportado": True,
            "servicos": {
                "Audiosrv": {"status": "stopped"},
                "AudioEndpointBuilder": {"status": "running"},
            },
            "resumo_dispositivos": {"total": 1, "ativos": 1},
        }
        diag = diagnosticar_audio(estado)
        self.assertEqual(diag["codigo"], "servico_audiosrv_parado")
        self.assertIn("Audiosrv", diag["veredito"])
        self.assertIn("services.msc", diag["recomendacao"])

    def test_diagnostico_servico_endpoint_builder_parado(self):
        estado = {
            "suportado": True,
            "servicos": {
                "Audiosrv": {"status": "running"},
                "AudioEndpointBuilder": {"status": "stopped"},
            },
            "resumo_dispositivos": {"total": 1, "ativos": 1},
        }
        diag = diagnosticar_audio(estado)
        self.assertEqual(diag["codigo"], "servico_endpoint_builder_parado")
        self.assertIn("AudioEndpointBuilder", diag["veredito"])

    def test_diagnostico_dispositivos_desativados_e_desconectados(self):
        estado = {
            "suportado": True,
            "servicos": {
                "Audiosrv": {"status": "running"},
                "AudioEndpointBuilder": {"status": "running"},
            },
            "resumo_dispositivos": {
                "total": 2,
                "ativos": 0,
                "desativados": 1,
                "desconectados": 1,
            },
        }
        diag = diagnosticar_audio(estado)
        self.assertEqual(diag["codigo"], "dispositivos_desativados_ou_desconectados")
        self.assertIn("desativados ou desconectados", diag["veredito"].lower())

    def test_diagnostico_dispositivos_desativados(self):
        estado = {
            "suportado": True,
            "servicos": {
                "Audiosrv": {"status": "running"},
                "AudioEndpointBuilder": {"status": "running"},
            },
            "resumo_dispositivos": {
                "total": 2,
                "ativos": 0,
                "desativados": 2,
                "desconectados": 0,
            },
        }
        diag = diagnosticar_audio(estado)
        self.assertEqual(diag["codigo"], "dispositivos_desativados")
        self.assertIn("desativados", diag["veredito"].lower())

    def test_diagnostico_dispositivos_desconectados(self):
        estado = {
            "suportado": True,
            "servicos": {
                "Audiosrv": {"status": "running"},
                "AudioEndpointBuilder": {"status": "running"},
            },
            "resumo_dispositivos": {
                "total": 1,
                "ativos": 0,
                "desativados": 0,
                "desconectados": 1,
            },
        }
        diag = diagnosticar_audio(estado)
        self.assertEqual(diag["codigo"], "dispositivos_desconectados")
        self.assertIn("desconectado", diag["veredito"].lower())

    def test_diagnostico_nenhum_dispositivo(self):
        estado = {
            "suportado": True,
            "servicos": {
                "Audiosrv": {"status": "running"},
                "AudioEndpointBuilder": {"status": "running"},
            },
            "resumo_dispositivos": {
                "total": 0,
                "ativos": 0,
                "desativados": 0,
                "desconectados": 0,
            },
        }
        diag = diagnosticar_audio(estado)
        self.assertEqual(diag["codigo"], "nenhum_dispositivo")

    def test_diagnostico_plataforma_nao_suportada(self):
        estado = {"suportado": False}
        diag = diagnosticar_audio(estado)
        self.assertEqual(diag["codigo"], "plataforma_nao_suportada")

    def test_estado_audio_com_leitor_simulado(self):
        leitor = LeitorAudioSimulado(
            suportado=True,
            dispositivos=[
                {"id": "d1", "nome": "Caixa USB", "controlador": "USB Audio", "estado": "ativo"},
                {"id": "d2", "nome": "Fone", "controlador": "Realtek", "estado": "desconectado"},
            ],
        )
        definir_leitor_audio(leitor)
        res = estado_audio()
        self.assertEqual(res["origem"], ORIGEM)
        self.assertTrue(res["suportado"])
        self.assertEqual(res["resumo_dispositivos"]["total"], 2)
        self.assertEqual(res["resumo_dispositivos"]["ativos"], 1)
        self.assertEqual(res["resumo_dispositivos"]["desconectados"], 1)
        self.assertEqual(res["diagnostico"]["codigo"], "ok")

    def test_estado_audio_json_respeita_limite_tamanho(self):
        muitos_dispositivos = [
            {
                "id": f"disp-{i}",
                "nome": f"Dispositivo de Saida Muito Longo Numero {i} Para Testar Limite De Caracteres",
                "controlador": "Controlador De Audio Generico Muito Extenso",
                "estado": "ativo",
            }
            for i in range(100)
        ]
        leitor = LeitorAudioSimulado(dispositivos=muitos_dispositivos)
        definir_leitor_audio(leitor)
        texto = estado_audio_json()
        self.assertLessEqual(len(texto), MAX_TAMANHO_JSON)
        dados = json.loads(texto)
        self.assertTrue(dados.get("cortado", False))


class TestPortaoIntegracaoAudio(unittest.TestCase):
    """Testa a ferramenta estado_audio integrada ao PortaoAutorizacao com auditoria isolada."""

    def setUp(self):
        self._leitor_original = obter_leitor_audio()
        definir_leitor_audio(LeitorAudioSimulado())
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self._arquivo_auditoria = os.path.join(self._tmp.name, "auditoria.jsonl")

    def tearDown(self):
        definir_leitor_audio(self._leitor_original)

    def test_ferramenta_definida_corretamente(self):
        self.assertEqual(FERRAMENTA_ESTADO_AUDIO.nome, NOME_FERRAMENTA)
        self.assertEqual(FERRAMENTA_ESTADO_AUDIO.risco, RISCO_LEITURA)
        self.assertIn(NOME_FERRAMENTA, REGISTRO_PERCEPCAO_AUDIO)

    def test_portao_executa_leitura_com_sucesso(self):
        registro = montar_registro(REGISTRO_PERCEPCAO_AUDIO)
        portao = PortaoAutorizacao(registro=registro, arquivo_auditoria=self._arquivo_auditoria)
        resposta = portao.propor(NOME_FERRAMENTA, {}, motivo="Teste unitário de áudio.")
        self.assertTrue(resposta["executada"])
        self.assertEqual(resposta["decisao"], "executada")
        dados = json.loads(resposta["resultado"])
        self.assertEqual(dados["origem"], "audio")
        self.assertEqual(dados["diagnostico"]["codigo"], "ok")


class TestPropostaComandoAudio(unittest.TestCase):
    """Testa identificação de frases em linguagem natural para áudio (Nível 1)."""

    def test_frases_de_audio_viram_proposta_audio(self):
        from proposta_comando import identificar_proposta

        frases = [
            "como está o som?",
            "como tá o som",
            "como está o áudio?",
            "como tá o audio",
            "estado do som",
            "estado do áudio",
            "diagnóstico do som",
            "diagnóstico de áudio",
            "estou sem som",
            "sem som",
            "o som não funciona",
            "o áudio não funciona",
            "audio não funciona",
        ]
        for frase in frases:
            with self.subTest(frase=frase):
                proposta = identificar_proposta(frase)
                self.assertIsNotNone(proposta, f"Frase '{frase}' não virou proposta")
                self.assertEqual(proposta.comando, "audio")
                self.assertEqual(proposta.nivel, 1)
                self.assertEqual(proposta.comando_completo, "audio")


class TestComandosCatalogoAudio(unittest.TestCase):
    """Testa a presença do comando 'audio' no catálogo de comandos."""

    def test_catalogo_contem_comando_audio(self):
        import comandos
        nomes = [cmd for cmd, desc in comandos.COMANDOS]
        tem_audio = any("audio" in c for c in nomes)
        self.assertTrue(tem_audio, "Comando 'audio' não encontrado em comandos.COMANDOS")


class TestMainIntegracaoAudio(unittest.TestCase):
    """Testa mostrar_estado_audio em main.py e travas de privacidade com auditoria isolada."""

    def setUp(self):
        self._leitor_original = obter_leitor_audio()
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self._arquivo_auditoria = os.path.join(self._tmp.name, "auditoria.jsonl")

    def tearDown(self):
        definir_leitor_audio(self._leitor_original)

    def test_mostrar_estado_audio_formata_saida_corretamente(self):
        import io
        from contextlib import redirect_stdout
        from autorizacao import PortaoAutorizacao, montar_registro
        from main import mostrar_estado_audio

        leitor = LeitorAudioSimulado(
            suportado=True,
            dispositivos=[
                {"id": "d1", "nome": "Alto-falantes Realtek", "controlador": "Realtek Audio", "estado": "ativo"},
            ],
        )
        definir_leitor_audio(leitor)
        portao = PortaoAutorizacao(registro=montar_registro(REGISTRO_PERCEPCAO_AUDIO), arquivo_auditoria=self._arquivo_auditoria)

        buffer = io.StringIO()
        with redirect_stdout(buffer):
            mostrar_estado_audio(portao)

        saida = buffer.getvalue()
        self.assertIn("Diagnóstico de áudio do computador", saida)
        self.assertIn("Audiosrv", saida)
        self.assertIn("AudioEndpointBuilder", saida)
        self.assertIn("Alto-falantes Realtek", saida)
        self.assertIn("Veredito: OK", saida)

    def test_mostrar_estado_audio_explicar_com_modelo_local_trava_privacidade(self):
        import io
        from contextlib import redirect_stdout
        from autorizacao import PortaoAutorizacao, montar_registro
        from main import mostrar_estado_audio

        leitor = LeitorAudioSimulado(
            suportado=True,
            dispositivos=[
                {"id": "d1", "nome": "DispositivoSecreto123", "controlador": "ControladorPrivado999", "estado": "ativo"},
            ],
        )
        definir_leitor_audio(leitor)
        portao = PortaoAutorizacao(registro=montar_registro(REGISTRO_PERCEPCAO_AUDIO), arquivo_auditoria=self._arquivo_auditoria)

        mock_engine = MagicMock()
        mock_engine.gerar_analise.return_value = "O som está funcionando normalmente no seu sistema."

        buffer = io.StringIO()
        with redirect_stdout(buffer):
            mostrar_estado_audio(portao, engine=mock_engine, explicar=True)

        saida = buffer.getvalue()
        self.assertIn("Explicação do assistente local", saida)
        mock_engine.gerar_analise.assert_called_once()
        prompt_enviado = mock_engine.gerar_analise.call_args[0][0]

        # TRAVA DE PRIVACIDADE: O prompt enviado ao modelo não pode conter nomes de dispositivos
        self.assertNotIn("DispositivoSecreto123", prompt_enviado)
        self.assertNotIn("ControladorPrivado999", prompt_enviado)
        self.assertIn("diagnóstico", prompt_enviado.lower())

    def test_mostrar_estado_audio_explicar_com_dict_do_provedor_local(self):
        import io
        from contextlib import redirect_stdout
        from autorizacao import PortaoAutorizacao, montar_registro
        from main import mostrar_estado_audio

        leitor = LeitorAudioSimulado(suportado=True, dispositivos=[])
        definir_leitor_audio(leitor)
        portao = PortaoAutorizacao(registro=montar_registro(REGISTRO_PERCEPCAO_AUDIO), arquivo_auditoria=self._arquivo_auditoria)

        mock_prov_local = MagicMock()
        mock_prov_local.gerar_analise.return_value = {
            "texto": "Verifique o volume principal e reinicie o computador.",
            "done_reason": "stop",
        }
        mock_engine = MagicMock()
        mock_engine.provedores = {"local": mock_prov_local}

        buffer = io.StringIO()
        with redirect_stdout(buffer):
            mostrar_estado_audio(portao, engine=mock_engine, explicar=True)

        saida = buffer.getvalue()
        self.assertIn("Explicação do assistente local", saida)
        self.assertIn("Verifique o volume principal e reinicie o computador.", saida)
        mock_prov_local.gerar_analise.assert_called_once()


if __name__ == "__main__":
    unittest.main()
