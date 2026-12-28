"""Resposta em voz alta (`fala.py`). Sem alto-falante e sem modelo: a voz e a caixa de som são de mentira."""

import ast
import inspect
import threading
import unittest
from pathlib import Path

import fala
import voz

RAIZ = Path(__file__).resolve().parent.parent


class TestTexto(unittest.TestCase):
    def test_numeros_por_extenso(self):
        for numero, texto in {0: "zero", 16: "dezesseis", 21: "vinte e um", 100: "cem", 101: "cento e um", 999: "novecentos e noventa e nove", 1000: "mil",
                              1100: "mil e cem", 1945: "mil novecentos e quarenta e cinco", 2026: "dois mil e vinte e seis", 1_000_000: "um milhão",
                              2_500_000: "dois milhões e quinhentos mil"}.items():
            self.assertEqual(fala.por_extenso(numero), texto)

    def test_o_que_a_voz_le_errado_vira_palavra(self):
        for texto, falado in {
            "Livre: 120 GB, 45,5% em uso": "Livre: cento e vinte gigabytes, quarenta e cinco vírgula cinco por cento em uso.",
            "às 14h30": "às quatorze horas e trinta minutos.", "são 21:01": "são vinte e uma horas e um minuto.",
            "em 01/02/2026": "em primeiro de fevereiro de dois mil e vinte e seis.", "R$ 1.250,05": "mil duzentos e cinquenta reais e cinco centavos.",
            "R$ 1": "um real.", "versão 1.5": "versão um ponto cinco.", "-5 °C": "menos cinco graus.", "2 + 2 = 4": "dois mais dois igual a quatro.",
            "1 GB": "um gigabyte.", "2ª aula": "segunda aula.", "0,05": "zero vírgula zero cinco.", "2026-12-28": "vinte e oito de dezembro de dois mil e vinte e seis.",
        }.items():
            self.assertEqual(fala.para_falar(texto), falado, texto)

    def test_o_que_e_so_para_os_olhos_nao_e_falado(self):
        texto = "QUANTUM: **Pronto**\n----------\n⏱ 2 s\n```py\nx = 1\n```\n- veja https://a.com/b?c=1\nVocê (voz): oi\n"
        self.assertEqual(fala.para_falar(texto), "Pronto. O código está na tela. veja o link que está na tela.")
        for vazio in ("", None, "\n---\n", "⚠"):
            self.assertEqual(fala.para_falar(vazio), "")

    def test_tarefa_na_tela_so_diz_o_fim(self):
        itens = ["Vai à IA: {json}\n", "\n✋ Lista terminada: 2 passos enviados.\n", "\n"]
        self.assertEqual(fala.resposta_para_falar(itens), "Lista terminada: dois passos enviados.")
        self.assertEqual(fala.resposta_para_falar(["a\n", "b\n"]), "a. b.")

    def test_corte_no_fim_de_uma_frase_e_nada_se_perde(self):
        texto = " ".join(f"Frase número {n} da resposta." for n in range(60))
        agora, resto = fala.cortar(texto)
        self.assertLessEqual(len(agora), fala.MAX_FALA)
        self.assertTrue(agora.endswith("."))
        self.assertEqual(f"{agora} {resto}", texto)
        self.assertEqual(fala.cortar("curto"), ("curto", ""))
        comprida = "palavra " * 200
        self.assertEqual("".join(fala.frases(comprida)).replace(" ", ""), comprida.replace(" ", ""))
        self.assertLessEqual(max(map(len, fala.frases(comprida))), 220)
        self.assertEqual("".join(fala.frases("x" * 500)), "x" * 500)


class Caixa:
    def __init__(self, taxa):
        self.tocado, self.fechada = b"", None

    def tocar(self, som):
        self.tocado += som

    def fechar(self, ja=False):
        self.fechada = ja


class TestFalante(unittest.TestCase):
    def falante(self, voz_falsa, caixa=Caixa):
        self.avisos, self.caixas, novo = [], [], threading.Event()

        def avisar(*aviso):
            self.avisos.append(aviso)
            novo.set()

        def criar(taxa):
            self.caixas.append(caixa(taxa))
            return self.caixas[-1]
        f = fala.Falante(avisar, lambda: voz_falsa, criar)
        self.addCleanup(lambda: (f.desligar(), f.aguardar_fim(2)))
        return f, novo

    def test_fala_tudo_e_avisa_o_fim(self):
        class V:
            def falar(self, frase):
                return b"\x01\x00" * len(frase), 100
        f, novo = self.falante(V())
        numero = f.dizer("Oi. Tudo bem?")
        self.assertTrue(novo.wait(2))
        self.assertEqual(self.avisos, [(f, "acabou", numero, "")])
        self.assertEqual((len(self.caixas), len(self.caixas[0].tocado), self.caixas[0].fechada), (1, 2 * len("Oi.Tudo bem?"), False))

    def test_calar_corta_no_meio(self):
        comecou = threading.Event()
        segue = threading.Event()

        class Lenta(Caixa):
            def tocar(self, som):
                super().tocar(som)
                comecou.set()
                segue.wait(2)

        class V:
            def falar(self, frase):
                return b"\x01\x00" * 1000, 100
        f, novo = self.falante(V(), Lenta)
        f.dizer("Uma. Duas.")
        self.assertTrue(comecou.wait(2))
        f.calar()
        segue.set()
        self.assertTrue(novo.wait(2))
        self.assertEqual((len(self.caixas[0].tocado), self.caixas[0].fechada), (20, True))

    def test_falha_vira_aviso_e_o_fio_continua(self):
        class V:
            def falar(self, frase):
                raise voz.ErroVoz("sem som")
        f, novo = self.falante(V())
        numero = f.dizer("Oi.")
        self.assertTrue(novo.wait(2))
        self.assertEqual(self.avisos, [(f, "erro", numero, "sem som")])
        self.assertTrue(f._fio.is_alive())


class TestCodigo(unittest.TestCase):
    def test_nao_usa_rede_nao_grava_e_nao_conhece_o_portao(self):
        fonte = inspect.getsource(fala)
        importados = set()
        for no in ast.walk(ast.parse(fonte)):
            if isinstance(no, ast.Import):
                importados |= {a.name for a in no.names}
            elif isinstance(no, ast.ImportFrom):
                importados.add(no.module)
        self.assertEqual(importados, {"array", "os", "re", "threading", "voz", "sherpa_onnx", "sounddevice"})
        self.assertNotIn("open(", fonte)

    def test_sem_os_arquivos_diz_o_que_falta(self):
        with self.assertRaisesRegex(voz.ErroVoz, "voz alta"):
            fala.Voz(pasta=str(RAIZ / "nao-existe"))

    def test_o_instalador_usa_os_mesmos_arquivos(self):
        instalador = (RAIZ / "ferramentas" / "instalar-voz.ps1").read_text(encoding="utf-8-sig")
        for nome, codigo in fala.ARQUIVOS.items():
            self.assertIn(nome, instalador)
            self.assertIn(codigo, instalador.lower())


if __name__ == "__main__":
    unittest.main()
