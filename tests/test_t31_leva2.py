"""T31, Leva 2: `seguranca` (estado do Windows) e `conferir arquivo` (docs/t31_seguranca_malware.md).

Nada aqui usa o registro real, o Windows real nem a pasta Downloads real: o leitor é falso e a pasta
de Downloads é temporária. Provam: "ausente ou negado nunca dá ok", só `KEY_READ`, a saída sem palavras
de falsa segurança, o SHA-256 igual ao do `hashlib`, os alertas F1 a F7, as travas de nome e de pasta,
que o conteúdo nunca aparece e que o hash nunca vai à auditoria.
"""

import ast
import datetime
import hashlib
import json
import os
import socket
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import auditoria_codigo
import conferir_arquivo
import main
import planejador
import seguranca_pc
from tests.test_t31_triagem_link import PastaTemporaria

RAIZ = Path(__file__).resolve().parent.parent
# a função de verdade (o setUp a troca por um mock nos outros testes)
_MARCA_REAL = conferir_arquivo._ler_marca_de_origem
AGORA = datetime.datetime(2026, 11, 4, 12, 0, tzinfo=datetime.timezone.utc)


def filetime(data):
    delta = data - datetime.datetime(1601, 1, 1, tzinfo=datetime.timezone.utc)
    return int(delta.total_seconds() * 10_000_000).to_bytes(8, "little")


class LeitorFalso:
    """Leitor injetável: tudo que não foi dado é 'ausente' (ou 'negado', se pedido)."""

    def __init__(self, valores=None, servicos=None, chaves=None, padrao="ausente", disponivel=True):
        self.valores = valores or {}
        self.servicos = servicos or {}
        self.chaves = chaves or {}
        self.padrao = padrao
        self._disponivel = disponivel

    def disponivel(self):
        return self._disponivel

    def ler_valor(self, chave, nome):
        return self.valores.get((chave, nome), (self.padrao, None))

    def chave_existe(self, chave):
        return self.chaves.get(chave, ("negado", None) if self.padrao == "negado" else ("ok", False))

    def estado_servico(self, nome):
        return self.servicos.get(nome, (self.padrao, None))


D = r"SOFTWARE\Microsoft\Windows Defender"
PD = r"SOFTWARE\Policies\Microsoft\Windows Defender"
FW = r"SYSTEM\CurrentControlSet\Services\SharedAccess\Parameters\FirewallPolicy"
PFW = r"SOFTWARE\Policies\Microsoft\WindowsFirewall"
SYS = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System"
REBOOT = r"SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\Auto Update\RebootRequired"
rodando = ("ok", {"status": "running", "start_type": "auto"})
parado = ("ok", {"status": "stopped", "start_type": "auto"})


def leitor_tudo_ligado(**mudancas):
    valores = {
        (D + r"\Real-Time Protection", "DisableRealtimeMonitoring"): ("ok", 0),
        (D + r"\Signature Updates", "SignaturesLastUpdated"): ("ok", filetime(AGORA - datetime.timedelta(days=2))),
        (D + r"\Features", "TamperProtection"): ("ok", 5),
        (D + r"\MpEngine", "MpEnablePus"): ("ok", 1),
        (SYS, "EnableLUA"): ("ok", 1),
        (SYS, "ConsentPromptBehaviorAdmin"): ("ok", 5),
        (r"SYSTEM\CurrentControlSet\Control\CI\Policy", "VerifiedAndReputablePolicyState"): ("ok", 1),
    }
    for perfil in ("DomainProfile", "StandardProfile", "PublicProfile"):
        valores[(FW + "\\" + perfil, "EnableFirewall")] = ("ok", 1)
    servicos = {"WinDefend": rodando, "mpssvc": rodando, "wuauserv": rodando}
    valores.update(mudancas.pop("valores", {}))
    servicos.update(mudancas.pop("servicos", {}))
    return LeitorFalso(valores, servicos, **mudancas)


def por_codigo(indicadores):
    return {i["codigo"]: i for i in indicadores}


# --------------------------------------------------------------------------
# 11. Indicadores I1 a I9
# --------------------------------------------------------------------------
class TestIndicadores(unittest.TestCase):
    def avaliar(self, leitor):
        return por_codigo(seguranca_pc.avaliar(leitor, AGORA))

    def test_tudo_ligado_da_ok_nos_nove(self):
        resultado = self.avaliar(leitor_tudo_ligado())
        self.assertEqual({c: i["estado"] for c, i in resultado.items()}, {f"I{n}": "ok" for n in range(1, 10)})

    def test_defender_parado_e_atencao_e_lembra_de_outro_antivirus(self):
        r = self.avaliar(leitor_tudo_ligado(servicos={"WinDefend": parado}))
        self.assertEqual(r["I1"]["estado"], "atencao")
        self.assertIn("outro antivírus", r["I1"]["texto"])

    def test_tempo_real_desligado_e_conflito_com_servico_parado(self):
        chave = (D + r"\Real-Time Protection", "DisableRealtimeMonitoring")
        self.assertEqual(self.avaliar(leitor_tudo_ligado(valores={chave: ("ok", 1)}))["I2"]["estado"], "atencao")
        r = self.avaliar(leitor_tudo_ligado(servicos={"WinDefend": parado}))
        self.assertEqual(r["I2"]["estado"], "atencao")  # configuração ligada, mas o serviço parou

    def test_politica_vence_a_configuracao(self):
        r = self.avaliar(leitor_tudo_ligado(valores={
            (PD + r"\Real-Time Protection", "DisableRealtimeMonitoring"): ("ok", 1)}))
        self.assertEqual(r["I2"]["estado"], "atencao")
        r = self.avaliar(leitor_tudo_ligado(valores={
            (D + r"\Real-Time Protection", "DisableRealtimeMonitoring"): ("ok", 1),
            (PD + r"\Real-Time Protection", "DisableRealtimeMonitoring"): ("ok", 0)}))
        self.assertEqual(r["I2"]["estado"], "ok")
        r = self.avaliar(leitor_tudo_ligado(valores={(PD, "PUAProtection"): ("ok", 0)}))
        self.assertEqual(r["I5"]["estado"], "atencao")  # a política vence o MpEnablePus 1
        r = self.avaliar(leitor_tudo_ligado(valores={
            (PFW + r"\PublicProfile", "EnableFirewall"): ("ok", 0)}))
        self.assertEqual(r["I6"]["estado"], "atencao")

    def test_definicoes_antigas_futuras_e_ilegiveis(self):
        chave = (D + r"\Signature Updates", "SignaturesLastUpdated")
        velho = filetime(AGORA - datetime.timedelta(days=12))
        r = self.avaliar(leitor_tudo_ligado(valores={chave: ("ok", velho)}))
        self.assertEqual(r["I3"]["estado"], "atencao")
        self.assertIn("12 dias", r["I3"]["texto"])
        futuro = filetime(AGORA + datetime.timedelta(days=400))
        self.assertEqual(self.avaliar(leitor_tudo_ligado(valores={chave: ("ok", futuro)}))["I3"]["estado"], "desconhecido")
        for ruim in (b"abc", "texto", 0, None):
            self.assertEqual(self.avaliar(leitor_tudo_ligado(valores={chave: ("ok", ruim)}))["I3"]["estado"],
                             "desconhecido", ruim)

    def test_adulteracao_pua_uac_firewall_atualizacoes_e_sac(self):
        casos = [
            ({(D + r"\Features", "TamperProtection"): ("ok", 4)}, "I4", "atencao"),
            ({(D + r"\Features", "TamperProtection"): ("ok", 0)}, "I4", "atencao"),
            ({(D + r"\Features", "TamperProtection"): ("ok", 9)}, "I4", "desconhecido"),
            ({(D + r"\MpEngine", "MpEnablePus"): ("ok", 0)}, "I5", "atencao"),
            ({(SYS, "EnableLUA"): ("ok", 0)}, "I7", "atencao"),
            ({(SYS, "ConsentPromptBehaviorAdmin"): ("ok", 0)}, "I7", "atencao"),
            ({(FW + r"\DomainProfile", "EnableFirewall"): ("ok", 0)}, "I6", "atencao"),
            ({(r"SYSTEM\CurrentControlSet\Control\CI\Policy", "VerifiedAndReputablePolicyState"): ("ok", 0)}, "I9", "info"),
            ({(r"SYSTEM\CurrentControlSet\Control\CI\Policy", "VerifiedAndReputablePolicyState"): ("ok", 2)}, "I9", "info"),
        ]
        for valores, codigo, esperado in casos:
            with self.subTest(codigo=codigo, valores=valores):
                self.assertEqual(self.avaliar(leitor_tudo_ligado(valores=valores))[codigo]["estado"], esperado)
        self.assertEqual(self.avaliar(leitor_tudo_ligado(servicos={"mpssvc": parado}))["I6"]["estado"], "atencao")
        self.assertEqual(self.avaliar(leitor_tudo_ligado(chaves={REBOOT: ("ok", True)}))["I8"]["estado"], "atencao")
        desab = ("ok", {"status": "stopped", "start_type": "disabled"})
        self.assertEqual(self.avaliar(leitor_tudo_ligado(servicos={"wuauserv": desab}))["I8"]["estado"], "atencao")

    def test_tipo_inesperado_nunca_vira_ok(self):
        for ruim in ("1", 1.0, b"\x01", None, True):
            r = self.avaliar(leitor_tudo_ligado(valores={(D + r"\Features", "TamperProtection"): ("ok", ruim)}))
            self.assertNotEqual(r["I4"]["estado"], "ok", ruim)

    def test_ausente_ou_negado_nunca_da_ok(self):
        for padrao in ("ausente", "negado"):
            with self.subTest(padrao=padrao):
                r = self.avaliar(LeitorFalso(padrao=padrao))
                self.assertEqual([c for c, i in r.items() if i["estado"] == "ok"], [])
                self.assertEqual(r["I1"]["estado"], "desconhecido")

    def test_registro_negado_com_servicos_rodando_so_o_i1_e_ok(self):
        leitor = LeitorFalso(
            servicos={"WinDefend": rodando, "mpssvc": rodando, "wuauserv": rodando}, padrao="negado")
        r = self.avaliar(leitor)
        self.assertEqual([c for c, i in r.items() if i["estado"] == "ok"], ["I1"])
        self.assertEqual(r["I2"]["estado"], "desconhecido")  # "negado" nunca vira "ligada"

    def test_tempo_real_ausente_com_servico_rodando_e_ok_so_se_nada_foi_negado(self):
        r = self.avaliar(LeitorFalso(servicos={"WinDefend": rodando}))
        self.assertEqual(r["I2"]["estado"], "ok")
        leitor = LeitorFalso(servicos={"WinDefend": rodando})
        leitor.valores[(PD + r"\Real-Time Protection", "DisableRealtimeMonitoring")] = ("negado", None)
        self.assertEqual(self.avaliar(leitor)["I2"]["estado"], "desconhecido")

    def test_modo_passivo_ou_antivirus_desligado_nao_da_ok_no_tempo_real(self):
        for chave, nome in ((D, "PassiveMode"), (D, "DisableAntiSpyware"), (PD, "DisableAntiSpyware"),
                            (D, "DisableAntiVirus"), (PD, "DisableAntiVirus")):
            with self.subTest(nome=nome, chave=chave):
                r = self.avaliar(leitor_tudo_ligado(valores={(chave, nome): ("ok", 1)}))
                self.assertEqual(r["I2"]["estado"], "atencao")
                self.assertIn("outro antivírus", r["I2"]["texto"])
        r = self.avaliar(leitor_tudo_ligado(valores={(D, "PassiveMode"): ("ok", 2)}))
        self.assertEqual(r["I2"]["estado"], "atencao")
        r = self.avaliar(leitor_tudo_ligado(valores={(D, "PassiveMode"): ("negado", None)}))
        self.assertEqual(r["I2"]["estado"], "desconhecido")
        r = self.avaliar(leitor_tudo_ligado(valores={(D, "PassiveMode"): ("ok", 0)}))
        self.assertEqual(r["I2"]["estado"], "ok")
        r = self.avaliar(LeitorFalso(servicos={"WinDefend": rodando}, valores={(D, "PassiveMode"): ("ok", 1)}))
        self.assertEqual(r["I2"]["estado"], "atencao")  # nem a ausência de valor engana

    def test_erro_do_leitor_vira_nao_deu_para_saber(self):
        class Quebrado(LeitorFalso):
            def ler_valor(self, chave, nome):
                raise RuntimeError("boom")

        r = self.avaliar(Quebrado(servicos={"WinDefend": rodando}))
        self.assertEqual([c for c, i in r.items() if i["estado"] == "ok"], ["I1"])
        self.assertEqual(len(r), 9)

    def test_fora_do_windows_tudo_desconhecido(self):
        r = self.avaliar(LeitorFalso(disponivel=False))
        self.assertEqual({i["estado"] for i in r.values()}, {"desconhecido"})
        self.assertEqual(len(r), 9)


# --------------------------------------------------------------------------
# 12 e 13. A saída e o KEY_READ
# --------------------------------------------------------------------------
class TestSaidaSeguranca(unittest.TestCase):
    PALAVRAS_PROIBIDAS = ("protegido", "seguro", "está tudo bem", "tudo certo", "sem riscos")

    def linhas(self, leitor):
        resultado = json.loads(seguranca_pc.estado_seguranca_json(leitor, AGORA))
        return seguranca_pc.linhas_da_tela(resultado)

    def test_nunca_diz_protegido_nem_seguro_e_termina_com_as_frases_fixas(self):
        for leitor in (leitor_tudo_ligado(), LeitorFalso(), LeitorFalso(padrao="negado"),
                       leitor_tudo_ligado(servicos={"WinDefend": parado}), LeitorFalso(disponivel=False)):
            linhas = self.linhas(leitor)
            texto = "\n".join(linhas).casefold()
            for palavra in self.PALAVRAS_PROIBIDAS:
                self.assertNotIn(palavra, texto)
            self.assertEqual(linhas[-2], seguranca_pc.FRASE_FIXA)
            self.assertEqual(linhas[-1], seguranca_pc.FRASE_PORTAS)

    def test_atencao_e_desconhecido_dizem_onde_conferir(self):
        linhas = self.linhas(leitor_tudo_ligado(servicos={"WinDefend": parado}))
        self.assertTrue(any("I1" in l and "Confira em Segurança do Windows" in l for l in linhas))

    def test_o_codigo_so_le_o_registro_com_key_read(self):
        fonte = (RAIZ / "seguranca_pc.py").read_text(encoding="utf-8")
        for proibido in ("SetValue", "CreateKey", "DeleteKey", "DeleteValue", "SaveKey", "LoadKey",
                         "ConnectRegistry", "KEY_WRITE", "KEY_ALL_ACCESS", "KEY_SET_VALUE", "KEY_CREATE"):
            self.assertNotIn(proibido, fonte)
        for no in ast.walk(ast.parse(fonte)):
            if isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute) and no.func.attr == "OpenKey":
                self.assertIn("KEY_READ", ast.unparse(no))

    def test_leitor_real_abre_com_key_read_e_nao_escreve(self):
        abertas = []

        class Chave:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        class RegistroFalso:
            KEY_READ = 0x20019
            KEY_WOW64_64KEY = 0x100
            HKEY_LOCAL_MACHINE = 1

            @staticmethod
            def OpenKey(raiz, chave, reservado, acesso):
                abertas.append((chave, acesso))
                if "Ausente" in chave:
                    raise FileNotFoundError
                if "Negado" in chave:
                    raise PermissionError
                return Chave()

            @staticmethod
            def QueryValueEx(chave, nome):
                return (5, 4)

        with patch.object(seguranca_pc, "winreg", RegistroFalso):
            leitor = seguranca_pc.LeitorWindows()
            self.assertEqual(leitor.ler_valor("A\\B", "x"), ("ok", 5))
            self.assertEqual(leitor.ler_valor("Ausente", "x"), ("ausente", None))
            self.assertEqual(leitor.ler_valor("Negado", "x"), ("negado", None))
            self.assertEqual(leitor.chave_existe("Ausente"), ("ok", False))
            self.assertEqual(leitor.chave_existe("A\\B"), ("ok", True))
            self.assertEqual(leitor.chave_existe("Negado"), ("negado", None))
        self.assertTrue(abertas)
        for _, acesso in abertas:
            self.assertEqual(acesso, RegistroFalso.KEY_READ | RegistroFalso.KEY_WOW64_64KEY)

    def test_modulos_novos_nao_importam_rede_execucao_nem_escrita(self):
        proibidos = {"httpx", "requests", "http", "socket", "ssl", "ollama", "subprocess", "ctypes",
                     "webbrowser", "shutil", "importlib", "urllib.request", "tempfile", "pathlib"}
        for arquivo, permitidos in (
            ("seguranca_pc.py", {"datetime", "json", "sys", "autorizacao", "winreg", "psutil"}),
            ("conferir_arquivo.py", {"hashlib", "json", "os", "re", "stat", "unicodedata", "urllib.parse",
                                     "autorizacao", "triagem_link"}),
        ):
            nomes = set()
            for no in ast.walk(ast.parse((RAIZ / arquivo).read_text(encoding="utf-8"))):
                if isinstance(no, ast.Import):
                    nomes.update(a.name for a in no.names)
                elif isinstance(no, ast.ImportFrom):
                    nomes.add(no.module)
            self.assertEqual(nomes & proibidos, set(), arquivo)
            self.assertLessEqual(nomes, permitidos, arquivo)


# --------------------------------------------------------------------------
# 14, 15, 16. conferir arquivo
# --------------------------------------------------------------------------
class ComDownloadsTemporario(unittest.TestCase):
    def setUp(self):
        self.base = tempfile.TemporaryDirectory()
        self.addCleanup(self.base.cleanup)
        self.pasta = os.path.join(self.base.name, "Downloads")
        os.mkdir(self.pasta)
        patcher = patch.object(conferir_arquivo, "PASTA_DOWNLOADS", self.pasta)
        patcher.start()
        self.addCleanup(patcher.stop)
        patcher = patch.object(conferir_arquivo, "_ler_marca_de_origem", return_value=None)
        self.marca = patcher.start()
        self.addCleanup(patcher.stop)

    def criar(self, nome, conteudo=b"conteudo"):
        caminho = os.path.join(self.pasta, nome)
        with open(caminho, "wb") as arquivo:
            arquivo.write(conteudo)
        return caminho

    def conferir(self, nome):
        return conferir_arquivo.conferir(nome)

    def codigos(self, nome):
        return [a["codigo"] for a in self.conferir(nome).get("alertas", [])]


class TestConferir(ComDownloadsTemporario):
    def test_hash_e_tamanho_batem_com_o_hashlib(self):
        dados = os.urandom(3 * 1024 * 1024 + 17)  # passa de um bloco de 1 MiB
        self.criar("grande.bin", dados)
        r = self.conferir("grande.bin")
        self.assertEqual(r["sha256"], hashlib.sha256(dados).hexdigest())
        self.assertEqual(r["tamanho"], len(dados))

    def test_tipos_pela_assinatura(self):
        casos = {
            "a.pdf": (b"%PDF-1.7 ...", "PDF"), "a.png": (b"\x89PNG\r\n\x1a\n", "PNG"),
            "a.jpg": (b"\xff\xd8\xff\xe0abc", "JPEG"), "a.gif": (b"GIF89a", "GIF"),
            "a.zip": (b"PK\x03\x04abc", "ZIP"), "a.rar": (b"Rar!\x1a\x07", "RAR"),
            "a.7z": (b"7z\xbc\xaf\x27\x1c", "7-Zip"), "a.exe": (b"MZ\x90\x00", "programa do Windows"),
            "a.doc": (b"\xd0\xcf\x11\xe0abc", "documento antigo do Office"),
            "a.txt": (b"so texto", "tipo não reconhecido"), "a.sh": (b"#!/bin/sh\n", "script"),
        }
        for nome, (dados, esperado) in casos.items():
            with self.subTest(nome=nome):
                self.criar(nome, dados)
                self.assertIn(esperado, self.conferir(nome)["tipo"])

    def test_pdf_de_verdade_nao_tem_alerta(self):
        self.criar("relatorio final.pdf", b"%PDF-1.7 ...")
        self.assertEqual(self.codigos("relatorio final.pdf"), [])

    def test_alertas_f1_a_f7(self):
        self.criar("instalador.exe", b"MZ\x90\x00")
        self.assertEqual(self.codigos("instalador.exe"), ["F1", "F2"])
        self.criar("boleto.pdf", b"MZ\x90\x00")  # .pdf que é programa
        self.assertEqual(self.codigos("boleto.pdf"), ["F1", "F3"])
        self.criar("teste_t31.jpg", b"isto e um txt")
        self.assertEqual(self.codigos("teste_t31.jpg"), ["F3"])
        self.criar("boleto.pdf.exe", b"MZ\x90\x00")
        self.assertEqual(self.codigos("boleto.pdf.exe"), ["F1", "F2", "F4"])
        self.criar("pacote.zip", b"PK\x03\x04")
        self.assertEqual(self.codigos("pacote.zip"), ["F5"])
        self.criar("planilha.xlsm", b"PK\x03\x04")
        self.assertEqual(self.codigos("planilha.xlsm"), ["F6"])
        self.criar("velho.doc", b"\xd0\xcf\x11\xe0")
        self.assertEqual(self.codigos("velho.doc"), ["F6"])
        self.criar("a.docx", b"PK\x03\x04")
        self.assertEqual(self.codigos("a.docx"), [])
        self.criar("nome       .exe", b"MZ")
        self.assertIn("F4", self.codigos("nome       .exe"))
        self.criar("vazio.jpg", b"")
        self.assertEqual(self.codigos("vazio.jpg"), [])

    def test_f7_com_marca_da_internet_e_so_o_nome_do_site(self):
        self.criar("setup.exe", b"MZ\x90\x00")
        self.marca.return_value = (
            "[ZoneTransfer]\r\nZoneId=3\r\nReferrerUrl=https://r.example/x?token=SEGREDO88\r\n"
            "HostUrl=https://arquivos-boleto.xyz/a/b/setup.exe?token=SEGREDO99&senha=1\r\n")
        r = self.conferir("setup.exe")
        self.assertEqual([a["codigo"] for a in r["alertas"]], ["F1", "F2", "F7"])
        self.assertIn("veio da internet", r["origem_marca"])
        self.assertIn("arquivos-boleto.xyz", r["origem_marca"])
        saida = json.dumps(r) + "\n".join(conferir_arquivo.linhas_da_tela(r))
        for segredo in ("SEGREDO99", "SEGREDO88", "token", "senha", "/a/b/", "r.example"):
            self.assertNotIn(segredo, saida)

    def test_marca_de_site_nao_confiavel_e_sem_marca(self):
        self.criar("a.txt", b"x")
        self.marca.return_value = "[ZoneTransfer]\nZoneId=4\n"
        self.assertIn("não confiável", self.conferir("a.txt")["origem_marca"])
        self.marca.return_value = None
        self.assertIn("sem marca de origem", self.conferir("a.txt")["origem_marca"])

    def test_zoneid_com_digito_unicode_ou_enorme_nao_derruba(self):
        self.criar("a.txt", b"x")
        for marca in ("ZoneId=\u00b2\n", "ZoneId=" + "9" * 4000 + "\n", "ZoneId=\u0663\n"):
            self.marca.return_value = marca
            r = self.conferir("a.txt")
            self.assertIn("sha256", r)
            self.assertIn("sem marca de origem", r["origem_marca"])

    def test_host_estranho_na_marca_nao_aparece(self):
        self.criar("a.txt", b"x")
        self.marca.return_value = "ZoneId=3\nHostUrl=https://exa<mple>.com/\n"
        self.assertNotIn("<", self.conferir("a.txt")["origem_marca"])

    def test_o_conteudo_nunca_aparece(self):
        self.criar("x.txt", b"MARCA_SECRETA_31 conteudo do arquivo")
        r = self.conferir("x.txt")
        self.assertNotIn("MARCA_SECRETA_31", json.dumps(r) + "\n".join(conferir_arquivo.linhas_da_tela(r)))
        self.assertEqual(set(r), {"origem", "nome", "tamanho", "sha256", "tipo", "origem_marca", "alertas"})

    def test_a_tela_traz_a_frase_do_virustotal_e_do_defender(self):
        self.criar("x.txt", b"a")
        texto = "\n".join(conferir_arquivo.linhas_da_tela(self.conferir("x.txt")))
        self.assertIn("VirusTotal", texto)
        self.assertIn("Não envie (upload) documento pessoal", texto)
        self.assertIn("Verificar com o Microsoft Defender", texto)
        self.assertNotIn("é seguro", texto)


class TestTravasDeConferir(ComDownloadsTemporario):
    NOMES_RUINS = [
        "", " ", "..", ".", "a/b", "a\\b", "..\\x.pdf", "../x", "C:\\Windows\\notepad.exe", "a:b", "a:Zone.Identifier",
        "a*b", "a?b", 'a"b', "a<b", "a>b", "a|b", "CON", "con.txt", "NUL", "COM1.pdf", "LPT9", "aux.exe",
        "x" * 121, "nome\u202etxt.exe", "nome\u200bx", "nome\x00x", "nome\nx", "termina.", "termina ", " começa",
        "a\u2028b", None, 5,
    ]

    def test_nome_ruim_e_recusado_antes_de_qualquer_acesso_ao_disco(self):
        def proibido(*args, **kwargs):
            raise AssertionError("não pode tocar no disco antes de validar o nome")

        with patch("os.lstat", proibido), patch("os.stat", proibido), patch("os.scandir", proibido), \
                patch("os.path.realpath", proibido), patch("builtins.open", proibido):
            for nome in self.NOMES_RUINS:
                with self.subTest(nome=repr(nome)):
                    self.assertEqual(conferir_arquivo.conferir(nome)["erro"], "nome_invalido")

    def test_nomes_bons_com_acento_e_espaco_sao_aceitos(self):
        for nome in ("relatório final (2).pdf", "Fatura 10-2026.pdf", "a", "x" * 120):
            self.assertTrue(conferir_arquivo.nome_valido(nome), nome)

    def test_arquivo_inexistente_e_subpasta_e_hard_link(self):
        self.assertEqual(self.conferir("nao_existe.pdf")["erro"], "nao_encontrado")
        os.mkdir(os.path.join(self.pasta, "subpasta"))
        self.assertEqual(self.conferir("subpasta")["erro"], "nao_comum")
        original = self.criar("original.txt")
        try:
            os.link(original, os.path.join(self.pasta, "gemeo.txt"))
        except OSError:
            self.skipTest("este disco não aceita hard link")
        self.assertEqual(self.conferir("gemeo.txt")["erro"], "nao_comum")
        self.assertEqual(self.conferir("original.txt")["erro"], "nao_comum")  # nlink 2 dos dois lados

    def test_atalho_simbolico_e_recusado(self):
        alvo = self.criar("alvo.txt")
        try:
            os.symlink(alvo, os.path.join(self.pasta, "atalho.txt"))
        except (OSError, NotImplementedError):
            self.skipTest("sem permissão para criar link simbólico")
        self.assertEqual(self.conferir("atalho.txt")["erro"], "nao_comum")

    def test_ponto_de_reparse_no_arquivo_e_na_pasta(self):
        self.criar("a.txt")
        with patch.object(conferir_arquivo, "_eh_reparse", return_value=True):
            self.assertEqual(self.conferir("a.txt")["erro"], "pasta_invalida")  # a pasta é checada primeiro
        real = conferir_arquivo._eh_reparse
        chamadas = []

        def so_o_arquivo(info):
            chamadas.append(1)
            return len(chamadas) > 1 or real(info)

        with patch.object(conferir_arquivo, "_eh_reparse", so_o_arquivo):
            self.assertEqual(self.conferir("a.txt")["erro"], "nao_comum")

    def test_pasta_downloads_inexistente_ou_arquivo(self):
        with patch.object(conferir_arquivo, "PASTA_DOWNLOADS", os.path.join(self.base.name, "nao_existe")):
            self.assertEqual(self.conferir("a.txt")["erro"], "pasta_invalida")
        arquivo = self.criar("virou_arquivo")
        with patch.object(conferir_arquivo, "PASTA_DOWNLOADS", arquivo):
            self.assertEqual(self.conferir("a.txt")["erro"], "pasta_invalida")

    def test_pasta_via_atalho_simbolico_e_recusada(self):
        ligacao = os.path.join(self.base.name, "Atalho")
        try:
            os.symlink(self.pasta, ligacao, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("sem permissão para criar link simbólico")
        self.criar("a.txt")
        with patch.object(conferir_arquivo, "PASTA_DOWNLOADS", ligacao):
            self.assertEqual(self.conferir("a.txt")["erro"], "pasta_invalida")

    def test_downloads_dentro_da_pasta_do_programa_e_recusada(self):
        self.criar("a.txt")
        with patch.object(conferir_arquivo, "PASTA_PROJETO", self.base.name):
            self.assertEqual(self.conferir("a.txt")["erro"], "fora")

    def test_arquivo_acima_do_limite_e_recusado_sem_ler(self):
        self.criar("a.bin", b"x" * 100)
        with patch.object(conferir_arquivo, "MAX_BYTES", 10), \
                patch.object(conferir_arquivo, "_abrir_e_calcular") as abrir:
            self.assertEqual(self.conferir("a.bin")["erro"], "grande")
        abrir.assert_not_called()
        self.assertEqual(conferir_arquivo.MAX_BYTES, 4 * 1024 ** 3)

    def test_leitura_que_passa_do_limite_e_interrompida(self):
        self.criar("a.bin", b"x" * 100)
        with patch.object(conferir_arquivo, "MAX_BYTES", 100), patch.object(conferir_arquivo, "BLOCO", 10):
            self.assertIn("sha256", self.conferir("a.bin"))
        caminho = os.path.join(self.pasta, "a.bin")
        info = os.lstat(caminho)
        with patch.object(conferir_arquivo, "MAX_BYTES", 50), patch.object(conferir_arquivo, "BLOCO", 10):
            with self.assertRaises(conferir_arquivo._Recusa):
                conferir_arquivo._abrir_e_calcular(caminho, info)

    def test_arquivo_trocado_depois_do_lstat_e_recusado(self):
        self.criar("a.txt")
        real = os.fstat

        def outro(descritor):
            r = real(descritor)
            return SimpleNamespace(st_dev=r.st_dev, st_ino=r.st_ino + 1, st_nlink=r.st_nlink,
                                   st_mode=r.st_mode, st_size=r.st_size)

        with patch("os.fstat", outro):
            self.assertEqual(self.conferir("a.txt")["erro"], "trocado")

    def test_so_abre_para_leitura_binaria_e_nunca_cria_arquivo(self):
        self.criar("a.txt")
        antes = sorted(os.listdir(self.pasta))
        modos = []
        real_open = open

        def espiao(arquivo, modo="r", *args, **kwargs):
            modos.append(modo)
            return real_open(arquivo, modo, *args, **kwargs)

        with patch("builtins.open", espiao):
            self.conferir("a.txt")
        self.assertEqual(set(modos), {"rb"})
        self.assertEqual(sorted(os.listdir(self.pasta)), antes)

    def test_o_fluxo_de_origem_tambem_e_aberto_so_para_leitura_binaria(self):
        caminho = self.criar("a.txt")
        aberturas = []
        real_open = open

        def espiao(arquivo, modo="r", *args, **kwargs):
            aberturas.append((str(arquivo), modo))
            if str(arquivo).endswith(":Zone.Identifier"):
                raise FileNotFoundError
            return real_open(arquivo, modo, *args, **kwargs)

        with patch("builtins.open", espiao):
            self.assertIsNone(_MARCA_REAL(caminho))
        self.assertEqual(aberturas, [(caminho + ":Zone.Identifier", "rb")])

    def test_nao_abre_socket(self):
        self.criar("a.txt")

        def proibido(*args, **kwargs):
            raise AssertionError("sem rede")

        with patch.object(socket.socket, "connect", proibido), patch.object(socket, "getaddrinfo", proibido):
            self.assertIn("sha256", self.conferir("a.txt"))


class TestComandoConferir(unittest.TestCase):
    def test_interpretacao(self):
        f = conferir_arquivo.interpretar_comando
        self.assertEqual(f("conferir arquivo instalador.exe"), ("arquivo", "instalador.exe"))
        self.assertEqual(f("Conferir  Arquivo   meu relatório.pdf "), ("arquivo", "meu relatório.pdf"))
        self.assertEqual(f('conferir arquivo "nome com espaco.pdf"'), ("arquivo", "nome com espaco.pdf"))
        self.assertEqual(f("conferir arquivo"), ("uso", None))
        self.assertEqual(f("conferir arquivos"), None)
        self.assertEqual(f("posso conferir arquivo no antivírus?"), None)
        self.assertEqual(f("conferir o hash"), None)
        self.assertEqual(f(None), None)

    def test_seguranca_so_o_comando_exato(self):
        self.assertTrue(seguranca_pc.eh_comando("seguranca"))
        self.assertTrue(seguranca_pc.eh_comando("  Segurança "))
        for frase in ("segurança do windows", "como está a segurança?", "seguranca agora", "", None):
            self.assertFalse(seguranca_pc.eh_comando(frase), frase)


# --------------------------------------------------------------------------
# No núcleo: portão, auditoria, memória e freio
# --------------------------------------------------------------------------
class TestNoNucleo(PastaTemporaria):
    def setUp(self):
        super().setUp()
        self.downloads = os.path.join(self.pasta.name, "Downloads")
        os.mkdir(self.downloads)
        for alvo, valor in (("PASTA_DOWNLOADS", self.downloads),):
            patcher = patch.object(conferir_arquivo, alvo, valor)
            patcher.start()
            self.addCleanup(patcher.stop)
        patcher = patch.object(conferir_arquivo, "_ler_marca_de_origem", return_value=None)
        patcher.start()
        self.addCleanup(patcher.stop)
        # a pasta temporária fica dentro de tmp: o "projeto" de mentira é outra
        patcher = patch.object(conferir_arquivo, "PASTA_PROJETO", os.path.join(tempfile.gettempdir(), "nao_e_este"))
        patcher.start()
        self.addCleanup(patcher.stop)

    def arquivo(self, nome, dados):
        with open(os.path.join(self.downloads, nome), "wb") as saida:
            saida.write(dados)

    def test_conferir_mostra_o_hash_e_nao_o_conteudo_e_nao_audita_o_hash(self):
        dados = b"MARCA_SECRETA_31 e mais um pouco de texto"
        self.arquivo("teste_t31.jpg", dados)
        nucleo, canal = self.abrir()
        antes = len(nucleo.memoria.mensagens)
        self.assertTrue(self.rodar(nucleo, canal, "conferir arquivo teste_t31.jpg"))
        saida = canal.texto()
        sha = hashlib.sha256(dados).hexdigest()
        self.assertIn(sha, saida)
        self.assertIn("F3", saida)
        self.assertNotIn("MARCA_SECRETA_31", saida)
        auditoria = self.auditoria()
        self.assertIn("conferir_arquivo", auditoria)
        self.assertIn("teste_t31.jpg", auditoria)  # a ação e o nome ficam
        self.assertNotIn(sha, auditoria)
        self.assertNotIn("MARCA_SECRETA_31", auditoria)
        self.assertEqual(canal.perguntas, [])
        self.assertEqual(len(nucleo.memoria.mensagens), antes)
        self.assertEqual([c for c in self.engine.mock_calls if sha in str(c) or "teste_t31" in str(c)], [])
        self.assertNotIn("conferir arquivo", json.dumps(nucleo._frases_usuario_sessao))
        self.assertIsNone(nucleo.ultima_fonte)

    def test_conferir_auditoria_so_le_e_nao_chega_ao_modelo(self):
        """22c (M6): o comando do passo 8 do roteiro do P9."""
        from guardiao import auditoria as A
        pasta = os.path.join(self.pasta.name, "guardiao_teste")
        A.Auditoria(pasta).registrar("teste")
        leitura = A.conferir_somente_leitura
        nucleo, canal = self.abrir()
        antes = len(nucleo.memoria.mensagens)
        with patch.object(A, "conferir_somente_leitura", lambda: leitura(pasta)):
            self.assertTrue(self.rodar(nucleo, canal, "Conferir auditoria"))
        self.assertIn("Registro do guardião: 1 linhas.\nNenhuma alteração encontrada.", canal.texto())
        self.assertEqual((canal.perguntas, len(nucleo.memoria.mensagens)), ([], antes))
        with patch.object(A, "conferir_somente_leitura", side_effect=A.ErroAuditoria("sem acesso")):
            self.assertTrue(self.rodar(nucleo, canal, "conferir auditoria"))
        self.assertIn("sem acesso", canal.texto())

    def test_nome_ruim_nao_chega_ao_portao_nem_a_auditoria(self):
        nucleo, canal = self.abrir()
        with patch.object(nucleo.portao, "propor") as propor:
            self.rodar(nucleo, canal, r"conferir arquivo ..\Documents\x.pdf")
            self.rodar(nucleo, canal, r"conferir arquivo C:\Windows\notepad.exe")
        propor.assert_not_called()
        self.assertEqual(canal.texto().count("Nome inválido"), 2)
        self.assertNotIn("notepad", self.auditoria())

    def test_arquivo_que_nao_existe(self):
        nucleo, canal = self.abrir()
        self.rodar(nucleo, canal, "conferir arquivo nao_existe.pdf")
        self.assertIn("Não encontrei esse arquivo em Downloads.", canal.texto())

    def test_so_o_comando_sozinho_mostra_o_uso_e_nao_vai_ao_modelo(self):
        nucleo, canal = self.abrir()
        self.rodar(nucleo, canal, "conferir arquivo")
        self.assertIn(conferir_arquivo.TEXTO_USO, canal.texto())
        self.assertEqual([c for c in self.engine.mock_calls if "gerar" in c[0] or "responder" in c[0]], [])

    def test_freio_parar_recusa_antes_de_abrir(self):
        self.arquivo("a.txt", b"x")
        nucleo, canal = self.abrir()
        self.rodar(nucleo, canal, "parar")
        with patch.object(conferir_arquivo, "conferir") as conferir, \
                patch.object(seguranca_pc, "avaliar") as avaliar:
            self.rodar(nucleo, canal, "conferir arquivo a.txt")
            self.rodar(nucleo, canal, "seguranca")
        conferir.assert_not_called()
        avaliar.assert_not_called()
        self.assertIn("Freio", canal.texto())

    def test_ctrl_c_durante_a_leitura_vira_interrompida_na_auditoria(self):
        nucleo, canal = self.abrir()
        with patch.object(conferir_arquivo, "conferir", side_effect=KeyboardInterrupt):
            self.rodar(nucleo, canal, "conferir arquivo a.txt")
        self.assertIn("interrompida", self.auditoria())
        self.assertIn("interrompida", canal.texto().casefold())

    def test_seguranca_mostra_e_nao_vai_a_memoria_nem_a_modelo(self):
        nucleo, canal = self.abrir()
        antes = len(nucleo.memoria.mensagens)
        with patch.object(seguranca_pc, "LeitorWindows", lambda: leitor_tudo_ligado()):
            self.assertTrue(self.rodar(nucleo, canal, "seguranca"))
        saida = canal.texto()
        self.assertIn("Proteção do Windows", saida)
        self.assertIn("I1 Serviço do Microsoft Defender: rodando", saida)
        self.assertIn(seguranca_pc.FRASE_FIXA, saida)
        self.assertEqual(len(nucleo.memoria.mensagens), antes)
        self.assertEqual([c for c in self.engine.mock_calls if c[0] not in ("status", "provedor_atual_eh_local")], [])
        auditoria = self.auditoria()
        self.assertIn("estado_seguranca", auditoria)
        self.assertNotIn("Defender", auditoria)
        self.assertEqual(canal.perguntas, [])

    def test_sistema_aponta_para_seguranca(self):
        nucleo, canal = self.abrir()
        self.rodar(nucleo, canal, "sistema")
        self.assertIn("Para a proteção do Windows, digite `seguranca`.", canal.texto())


# --------------------------------------------------------------------------
# Fora do planejador, da A2 e do que governa a gravação
# --------------------------------------------------------------------------
class TestArquitetura(unittest.TestCase):
    def test_fora_do_planejador_e_do_modo_automatico(self):
        for nome in ("estado_seguranca", "conferir_arquivo"):
            self.assertNotIn(nome, planejador.CATALOGO)
        fonte = (RAIZ / "modo_automatico.py").read_text(encoding="utf-8")
        for palavra in ("seguranca_pc", "conferir_arquivo", "estado_seguranca"):
            self.assertNotIn(palavra, fonte)

    def test_as_duas_ferramentas_sao_de_leitura_sem_destino(self):
        for ferramenta in (seguranca_pc.FERRAMENTA_ESTADO_SEGURANCA, conferir_arquivo.FERRAMENTA_CONFERIR_ARQUIVO):
            self.assertEqual(ferramenta.risco, "leitura")
            self.assertEqual(ferramenta.destino, "")
            self.assertIsNone(ferramenta.reverter)

    def test_a_r4_nao_ganhou_modulo_novo_e_nao_ha_achado(self):
        relatorio = auditoria_codigo.auditar()
        self.assertEqual(relatorio["contagem"]["R4"], 0)
        self.assertEqual(relatorio["contagem"]["R1"], 0)
        permitidos = str(auditoria_codigo.GRAVACAO_PERMITIDA)
        for nome in ("seguranca_pc", "conferir_arquivo"):
            self.assertNotIn(nome, permitidos)

    def test_nomes_dos_modulos_estao_na_lista_da_t28(self):
        import melhorias
        for nome in ("seguranca_pc", "conferir_arquivo"):
            self.assertIn(nome, melhorias.MODULOS_RAIZ)


if __name__ == "__main__":
    unittest.main()
