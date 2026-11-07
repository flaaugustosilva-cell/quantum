"""AUD3, achados da revisão independente: privacidade do prompt, ordem, limites e leitor do registro."""
import json
import unittest
from unittest.mock import patch

import main
import percepcao_audio as pa
from tests.test_aud3_drivers import HOJE, REALTEK, LeitorComDrivers


class TestPrivacidadeEOrdem(unittest.TestCase):
    def test_nome_do_driver_nunca_vai_ao_prompt(self):
        secreto = dict(REALTEK, nome="Realtek DriverSecreto123", data="12-1-2099")
        with patch.object(pa, "_leitor_ativo", LeitorComDrivers([secreto])):
            estado = pa.estado_audio()
        self.assertTrue(estado["diagnostico"]["tipos_aviso"])
        prompt = main.prompt_explicacao_audio(
            estado["diagnostico"]["veredito"], estado["diagnostico"]["tipos_aviso"])
        for proibido in ("DriverSecreto123", "Realtek", "12-1-2099", "Semiconductor"):
            self.assertNotIn(proibido, prompt)

    def test_aviso_de_driver_cortado_da_lista_ainda_aparece(self):
        fabricantes = [dict(REALTEK, nome=f"Driver{i}") for i in range(7)]
        generico = dict(REALTEK, fabricante="Microsoft")
        with patch.object(pa, "_leitor_ativo", LeitorComDrivers(fabricantes + [generico])):
            estado = pa.estado_audio()
        self.assertEqual(estado["diagnostico"]["tipos_aviso"], ["generico_microsoft"])
        self.assertEqual(estado["drivers"][0]["fabricante"], "Microsoft")  # com aviso: primeiro
        self.assertEqual(len(estado["drivers"]), pa.MAX_DRIVERS)

    def test_data_gigante_nao_derruba_o_diagnostico(self):
        ruim = dict(REALTEK, data="1-1-99999999999999999999")
        with patch.object(pa, "_leitor_ativo", LeitorComDrivers([ruim])):
            estado = pa.estado_audio()
        self.assertEqual(estado["diagnostico"]["codigo"], "ok")

    def test_leitura_de_drivers_que_falha_nao_derruba_o_diagnostico(self):
        class Quebrado(LeitorComDrivers):
            def ler_drivers(self):
                raise RuntimeError("falhou")

        with patch.object(pa, "_leitor_ativo", Quebrado([])):
            estado = pa.estado_audio()
        self.assertEqual(estado["drivers"], [])
        self.assertEqual(estado["diagnostico"]["codigo"], "ok")

    def test_json_cabe_no_limite_mesmo_com_nomes_de_aspas(self):
        drivers = [dict(REALTEK, nome='"' * 60, fabricante="Microsoft", data="12-1-2099")
                   for _ in range(6)]
        with patch.object(pa, "_leitor_ativo", LeitorComDrivers(drivers)):
            texto = pa.estado_audio_json()
        self.assertLessEqual(len(texto), pa.MAX_TAMANHO_JSON)

    def test_dispositivos_nao_sao_cortados_por_causa_dos_drivers(self):
        drivers = [dict(REALTEK, nome=f"Realtek {i}" + "x" * 40) for i in range(6)]
        with patch.object(pa, "_leitor_ativo", LeitorComDrivers(drivers)):
            estado = json.loads(pa.estado_audio_json())
        self.assertNotIn("cortado", estado)
        self.assertGreaterEqual(len(estado["dispositivos"]), 1)

    def test_marca_so_por_palavra_inteira(self):
        for nome in ("Microsoft Bluetooth A2dp Source", "USB Audio Device",
                     "High Definition Audio Device", "Intelligent Audio Helper", "Samdsung Audio"):
            driver = {"nome": nome, "fabricante": "Microsoft", "versao": "1", "data": "1-1-2024"}
            self.assertEqual(pa.avisos_de_drivers([driver], hoje=HOJE), [], nome)
        driver = {"nome": "Intel(R) Display Audio", "fabricante": "Microsoft",
                  "versao": "1", "data": "1-1-2024"}
        self.assertEqual(len(pa.avisos_de_drivers([driver], hoje=HOJE)), 1)

    def test_nome_com_caractere_solto_e_limpo(self):
        self.assertEqual(pa._nome_limpo("ab\ud800cd"), "abcd")


class FalsoWinreg:
    """winreg falso: a classe de som com subchaves; valor None = acesso negado."""
    HKEY_LOCAL_MACHINE = object()

    class _Chave:
        def __init__(self, dados):
            self.dados = dados

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def __init__(self, subchaves):
        self.subchaves = subchaves

    def OpenKey(self, pai, caminho):
        if isinstance(pai, FalsoWinreg._Chave):
            dados = self.subchaves[caminho]
            if dados is None:
                raise PermissionError("negado")
            return FalsoWinreg._Chave(dados)
        return FalsoWinreg._Chave(self.subchaves)

    def QueryInfoKey(self, chave):
        return (len(chave.dados), 0, 0)

    def EnumKey(self, chave, i):
        return list(chave.dados)[i]

    def QueryValueEx(self, chave, nome):
        if nome not in chave.dados:
            raise OSError("sem valor")
        return chave.dados[nome], 1


class TestLeitorWindows(unittest.TestCase):
    def ler(self, subchaves, falso=FalsoWinreg):
        leitor = pa.LeitorAudioWindows()
        with patch.object(pa, "winreg", falso(subchaves)), \
                patch.object(pa.LeitorAudioWindows, "eh_suportado", lambda self: True):
            return leitor.ler_drivers()

    def test_le_deduplica_ordena_e_pula_o_invalido(self):
        ms = {"DriverDesc": "Microsoft Bluetooth A2dp Source", "ProviderName": "Microsoft",
              "DriverVersion": "10.0", "DriverDate": "3-31-2024"}
        rt = {"DriverDesc": "Realtek Audio", "ProviderName": "Realtek Semiconductor Corp.",
              "DriverVersion": "6.0", "DriverDate": "5-2-2023"}
        drivers = self.ler({
            "0000": ms, "0001": dict(ms), "0002": rt,
            "0003": {"DriverDesc": "   ", "ProviderName": "X"},   # nome vazio
            "0004": {"DriverDesc": ["lista", "nao-string"]},       # REG_MULTI_SZ
            "Properties": None,                                    # acesso negado
        })
        self.assertEqual([d["nome"] for d in drivers],
                         ["Realtek Audio", "Microsoft Bluetooth A2dp Source"])

    def test_nome_com_controle_e_limpo(self):
        drivers = self.ler({"0000": {"DriverDesc": "Real\x1b[31mtek‮ Audio\n",
                                     "ProviderName": "R"}})
        self.assertEqual(len(drivers), 1)
        for ruim in ("\x1b", "‮", "\n"):
            self.assertNotIn(ruim, drivers[0]["nome"])

    def test_chave_ausente_devolve_lista_vazia(self):
        class SemChave(FalsoWinreg):
            def OpenKey(self, pai, caminho):
                raise FileNotFoundError()

        self.assertEqual(self.ler({}, falso=SemChave), [])


if __name__ == "__main__":
    unittest.main()
