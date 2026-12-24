"""Tarefa 11, parte A: arrumar o texto de PDF que o `ler` traz."""

import ast
import json
import time
import unittest
from pathlib import Path
from unittest.mock import patch

import leitor_paginas
import texto_pagina
from texto_pagina import arrumar, juntar_palavras, separar_cabecalhos

RAIZ = Path(__file__).resolve().parent.parent

# Critério de pronto do desenho: 20 palavras escritas ANTES de rodar; pelo menos 18 certas.
VINTE = (
    ("cromos-\nsomos", "cromossomos"),
    ("evapo-\nração", "evaporação"),
    ("mitocôn-\ndrias", "mitocôndrias"),
    ("tempe-\nratura", "temperatura"),
    ("ele-\ntromagnético", "eletromagnético"),
    ("biodiver-\nsidade", "biodiversidade"),
    ("sedimen-\ntares", "sedimentares"),
    ("ace-\nleração", "aceleração"),
    ("ecossis-\ntemas", "ecossistemas"),
    ("atmos-\nféricos", "atmosféricos"),
    ("hidro-\ngênio", "hidrogênio"),
    ("vaci-\nnação", "vacinação"),
    ("gravita-\ncional", "gravitacional"),
    ("neurô-\nnios", "neurônios"),
    ("decom-\npositores", "decompositores"),
    ("Magne-\ntismo", "Magnetismo"),
    ("semicon-\ndutores", "semicondutores"),
    ("polini-\nzação", "polinização"),
    ("arco-\níris", "arco-íris"),
    ("tornou-\nse", "tornou-se"),
)


class TestJuntarPalavras(unittest.TestCase):
    def test_vinte_palavras_novas(self):
        certas = [certa for partida, certa in VINTE
                  if juntar_palavras(f"antes {partida} depois") == f"antes {certa}\ndepois"]
        self.assertGreaterEqual(len(certas), 18, certas)

    def test_so_o_resto_da_palavra_sobe(self):
        self.assertEqual(juntar_palavras("seres fo-\ntoautotróficos, como as algas"),
                         "seres fotoautotróficos,\ncomo as algas")

    def test_hifen_fica_quando_o_texto_usa_a_forma_com_hifen(self):
        texto = "O guarda-chuva abriu. Um guarda-\nchuva fechou."
        self.assertEqual(juntar_palavras(texto),
                         "O guarda-chuva abriu. Um guarda-chuva\nfechou.")

    def test_hifen_tipografico_conta_como_hifen(self):
        texto = "O guarda\u2010chuva abriu. Um guarda\u2010\nchuva"
        self.assertTrue(juntar_palavras(texto).endswith("guarda-chuva"))

    def test_palavra_partida_em_tres_linhas(self):
        self.assertEqual(juntar_palavras("a fo-\ntossín-\ntese das plantas"),
                         "a fotossíntese\ndas plantas")

    def test_abertura_antes_da_palavra(self):
        self.assertEqual(juntar_palavras("(cito-\nplasma) aqui"), "(citoplasma)\naqui")

    def test_nao_mexe_no_que_nao_e_palavra_partida(self):
        for texto in ("entre 10-\n20 graus", "CO2-\nequivalente", "- item\n- outro",
                      "fim -\noutra frase", "Rio-\nSão Paulo", "fo-\n\ntossíntese",
                      "f = x-\ny", "x²-\ny²", "(a-\nb)", "L-\nalanina", "β-\ncaroteno",
                      "p-\nvalor", "exemplo-\nsite.org/pag", "meu-\nemail@ex.org",
                      "texto-\npagina.py", "seno-\ncos(x)", "fo-\nⓐ item", "fo-\n\u0345x",
                      "a" * 61 + "-\nbcd",
                      "https://ex.org/foto-\nsintese", "ana@ex-\nemplo", "x_a-\nb", "-\na", "", "a-"):
            with self.subTest(texto=texto):
                self.assertEqual(juntar_palavras(texto), texto)


class TestCabecalhos(unittest.TestCase):
    CAB = "REVISTA DE CIÊNCIA ELEMENTAR"

    def test_cabecalho_colado_tres_vezes_vai_para_linha_propria(self):
        texto = "\n".join(f"{p}{self.CAB}\nmais texto" for p in ("os eletrões", "a luz", "o calor"))
        arrumado = separar_cabecalhos(texto)
        self.assertEqual(arrumado.split("\n").count(self.CAB), 3)
        self.assertEqual(arrumado.replace("\n", ""), texto.replace("\n", ""))

    def test_conta_junto_o_cabecalho_que_ja_estava_sozinho(self):
        texto = f"{self.CAB}\num\n{self.CAB}\nos eletrões{self.CAB}"
        self.assertTrue(separar_cabecalhos(texto).endswith(f"os eletrões\n{self.CAB}"))

    def test_numero_da_pagina_pode_mudar(self):
        texto = "\n".join(f"{p}{self.CAB} {n}" for p, n in (("luz", 9), ("calor", 10), ("som", 11)))
        self.assertIn(f"calor\n{self.CAB} 10", separar_cabecalhos(texto))

    def test_duas_vezes_nao_basta_e_frase_repetida_nao_some(self):
        texto = f"os eletrões{self.CAB}\na luz{self.CAB}"
        self.assertEqual(separar_cabecalhos(texto), texto)
        refrao = "\n".join(["O mesmo verso repetido"] * 5)
        self.assertEqual(arrumar(refrao), refrao)


    def test_unidades_siglas_e_nomes_nao_sao_cortados(self):
        for linha in ("10 mL de água destilada", "Vacina de mRNA contra covid", "pH do solo ácido",
                      "gasta kWh por mês em casa", "Publicado por YouTube Brasil"):
            with self.subTest(linha=linha):
                texto = "\n".join([linha, "um", linha, "dois", linha, linha])
                self.assertEqual(separar_cabecalhos(texto), texto)

    def test_tamanho_do_cabecalho(self):
        for cab, corta in (("REVISTA ABC", False), ("REVISTA ABCD", True),
                           ("R " + "x" * 118, True), ("R " + "x" * 119, False)):
            with self.subTest(tamanho=len(cab)):
                texto = "\n".join(p + cab for p in ("luz", "calor", "som"))
                self.assertEqual(separar_cabecalhos(texto) != texto, corta)


class TestArrumar(unittest.TestCase):
    def test_hifen_invisivel_so_vale_depois_de_letra(self):
        marcar = texto_pagina.marcar_hifen_invisivel
        self.assertEqual(marcar("cé\u00ad \r\nlula"), "cé-\r\nlula")
        for texto in ("10\u00ad\n20", "fo-\u00ad\ntossíntese", "meio\u00ad da linha"):
            self.assertEqual(marcar(texto), texto)

    def test_nao_perde_nada_alem_do_hifen_e_das_quebras(self):
        texto = "Vê-se a cé-\nlula.\nx² + 10² = ½\n\n- um\n- dois"
        self.assertEqual(arrumar(texto), "Vê-se a célula.\nx² + 10² = ½\n\n- um\n- dois")

    def test_acento_solto_e_letras_coladas(self):
        self.assertEqual(arrumar("fotossi\u0301n-\ntese"), "fotossíntese")
        self.assertEqual(arrumar("e\ufb01caz"), "eficaz")

    def test_texto_hostil_termina_rapido(self):
        casos = ["a-\n" * 6666, "a" * 20000, "-" * 20000, "aaB " * 5000, "a-" * 10000,
                 "ab-\n" * 5000, "aaB c" * 4000, ("aaB " * 30 + "\n") * 166, "a\u0301" * 10000, "a" + "\u0301\u0316" * 9999, "\n" * 20000]
        for texto in casos:
            with self.subTest(texto=texto[:8]):
                inicio = time.perf_counter()
                arrumar(texto)
                self.assertLess(time.perf_counter() - inicio, 1)

    def test_modulo_puro(self):
        arvore = ast.parse((RAIZ / "texto_pagina.py").read_text(encoding="utf-8"))
        nomes = {a.name for n in ast.walk(arvore) if isinstance(n, ast.Import) for a in n.names}
        nomes |= {n.module for n in ast.walk(arvore) if isinstance(n, ast.ImportFrom)}
        self.assertEqual(nomes, {"re", "unicodedata", "collections"})
        chamadas = {n.func.id for n in ast.walk(arvore)
                    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
        self.assertFalse(chamadas & {"open", "eval", "exec", "print", "input"})


class _Resposta:
    status_code = 200

    def __init__(self, texto):
        self._corpo = json.dumps({"data": {"text": texto}}).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def iter_bytes(self, chunk_size=None):
        yield self._corpo


class TestNoLer(unittest.TestCase):
    def ler(self, texto):
        with patch("leitor_paginas.httpx.stream", return_value=_Resposta(texto)):
            return leitor_paginas.ler_pagina("https://exemplo.org/artigo.pdf")

    def test_ler_mostra_o_texto_arrumado(self):
        resultado = self.ler("seres fo-\r\ntoautotróficos\ncé\u00ad\nlula viva")
        self.assertEqual(resultado["answer"], "seres fotoautotróficos\ncélula\nviva")
        self.assertFalse(resultado["truncated"])

    def test_continua_sem_codigo_de_terminal_nem_invisivel(self):
        resposta = self.ler("fo-\n\x1b[31mtossíntese\u202e fim\x07")["answer"]
        self.assertEqual(resposta, "fotossíntese\nfim")

    def test_limite_vale_depois_de_arrumar(self):
        cab = "luzCABEÇALHO DA REVISTA\nsomCABEÇALHO DA REVISTA\n"
        # O segundo tem exatamente 20.000 caracteres: só passa do limite ao ser arrumado.
        fim = "\n" + (cab * 2).strip()
        for texto in (cab * 1000, "b" * (20_000 - len(fim)) + fim):
            resultado = self.ler(texto)
            self.assertLessEqual(len(resultado["answer"]), leitor_paginas.MAX_TEXTO)
            self.assertTrue(resultado["truncated"])


if __name__ == "__main__":
    unittest.main()
