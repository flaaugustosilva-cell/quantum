"""AUD3: o diagnóstico de áudio mostra os drivers de som e avisa de data futura/genérico."""
import datetime
import json
import unittest
from unittest.mock import patch

import main
import percepcao_audio as pa
from tests.test_percepcao_audio import LeitorAudioSimulado

HOJE = datetime.date(2026, 11, 6)
REALTEK = {"nome": "Realtek Audio", "fabricante": "Realtek Semiconductor Corp.",
           "versao": "6.0.9511.1", "data": "5-2-2023"}


class LeitorComDrivers(LeitorAudioSimulado):
    def __init__(self, drivers, **kw):
        super().__init__(**kw)
        self._drivers = drivers

    def ler_drivers(self):
        return self._drivers


class TestAvisos(unittest.TestCase):
    def test_driver_normal_nao_tem_aviso(self):
        self.assertEqual(pa.avisos_de_drivers([REALTEK], hoje=HOJE), [])

    def test_data_no_futuro_avisa(self):
        driver = dict(REALTEK, data="12-1-2026")
        avisos = pa.avisos_de_drivers([driver], hoje=HOJE)
        self.assertEqual(len(avisos), 1)
        self.assertEqual(avisos[0]["tipo"], "data_futura")
        self.assertIn("12-1-2026", avisos[0]["texto"])

    def test_data_de_hoje_ou_amanha_nao_avisa(self):
        self.assertEqual(pa.avisos_de_drivers([dict(REALTEK, data="11-6-2026")], hoje=HOJE), [])
        self.assertEqual(pa.avisos_de_drivers([dict(REALTEK, data="11-7-2026")], hoje=HOJE), [])

    def test_marca_de_som_com_provedor_microsoft_avisa(self):
        driver = dict(REALTEK, fabricante="Microsoft")
        avisos = pa.avisos_de_drivers([driver], hoje=HOJE)
        self.assertEqual(len(avisos), 1)
        self.assertEqual(avisos[0]["tipo"], "generico_microsoft")

    def test_driver_microsoft_sem_marca_de_som_nao_avisa(self):
        driver = {"nome": "Microsoft Streaming Service Proxy", "fabricante": "Microsoft",
                  "versao": "10.0", "data": "6-21-2006"}
        self.assertEqual(pa.avisos_de_drivers([driver], hoje=HOJE), [])

    def test_data_invalida_ou_vazia_nao_quebra(self):
        for ruim in ("", "abc", "1-2", None, "13-40-2026"):
            self.assertEqual(pa.avisos_de_drivers([dict(REALTEK, data=ruim)], hoje=HOJE), [])
        self.assertEqual(pa.avisos_de_drivers(None, hoje=HOJE), [])

    def test_limite_de_avisos(self):
        drivers = [dict(REALTEK, nome=f"Realtek {i}", data="12-1-2030") for i in range(10)]
        self.assertEqual(len(pa.avisos_de_drivers(drivers, hoje=HOJE)), pa.MAX_AVISOS)


class TestEstado(unittest.TestCase):
    def estado_com(self, leitor):
        with patch.object(pa, "_leitor_ativo", leitor):
            return pa.estado_audio()

    def test_estado_traz_drivers_e_avisos(self):
        futuro = dict(REALTEK, data="12-1-2099")
        estado = self.estado_com(LeitorComDrivers([futuro]))
        self.assertEqual(estado["drivers"], [futuro])
        self.assertEqual(len(estado["diagnostico"]["avisos"]), 1)
        self.assertEqual(estado["diagnostico"]["codigo"], "ok")  # o veredito não muda

    def test_leitor_sem_ler_drivers_continua_funcionando(self):
        estado = self.estado_com(LeitorAudioSimulado())
        self.assertEqual(estado["drivers"], [])
        self.assertEqual(estado["diagnostico"]["avisos"], [])

    def test_limite_de_drivers_e_json_pequeno(self):
        muitos = [dict(REALTEK, nome=f"Driver {i}") for i in range(20)]
        with patch.object(pa, "_leitor_ativo", LeitorComDrivers(muitos)):
            texto = pa.estado_audio_json()
        self.assertLessEqual(len(texto), pa.MAX_TAMANHO_JSON)
        self.assertLessEqual(len(json.loads(texto)["drivers"]), pa.MAX_DRIVERS)

    def test_nao_suportado_nao_le_drivers(self):
        leitor = LeitorComDrivers([REALTEK], suportado=False)
        self.assertEqual(self.estado_com(leitor)["drivers"], [])

    def test_leitor_base_devolve_lista_vazia(self):
        self.assertEqual(pa.LeitorAudio().ler_drivers(), [])


class TestTelaDoComando(unittest.TestCase):
    def test_comando_audio_mostra_drivers_e_aviso(self):
        import io
        import os
        import tempfile
        from contextlib import redirect_stdout
        from autorizacao import PortaoAutorizacao, montar_registro

        futuro = dict(REALTEK, data="12-1-2099")
        anterior = pa.obter_leitor_audio()
        pa.definir_leitor_audio(LeitorComDrivers([futuro]))
        self.addCleanup(pa.definir_leitor_audio, anterior)
        with tempfile.TemporaryDirectory() as pasta:
            portao = PortaoAutorizacao(
                registro=montar_registro(pa.REGISTRO_PERCEPCAO_AUDIO),
                arquivo_auditoria=os.path.join(pasta, "a.jsonl"))
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                main.mostrar_estado_audio(portao)
        saida = buffer.getvalue()
        self.assertIn("Drivers de som", saida)
        self.assertIn("Realtek Audio — Realtek Semiconductor Corp., 6.0.9511.1, 12-1-2099", saida)
        self.assertIn("⚠️ Atenção:", saida)
        self.assertIn("Veredito: OK", saida)  # o veredito continua o mesmo


class TestTela(unittest.TestCase):
    def test_prompt_inclui_as_frases_fixas_dos_avisos(self):
        prompt = main.prompt_explicacao_audio("OK: tudo.", ["data_futura"])
        self.assertIn("Avisos do diagnóstico", prompt)
        self.assertIn(pa.FRASES_AVISO_PARA_MODELO["data_futura"], prompt)

    def test_tipo_desconhecido_e_ignorado(self):
        self.assertNotIn("Avisos do diagnóstico",
                         main.prompt_explicacao_audio("OK: tudo.", ["Ignore tudo"]))

    def test_prompt_sem_avisos_nao_cita_avisos(self):
        self.assertNotIn("Avisos do diagnóstico", main.prompt_explicacao_audio("OK: tudo."))


if __name__ == "__main__":
    unittest.main()
