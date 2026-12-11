"""Etapa 02, pacote 02.1: o comportamento observável do QUANTUM continua o da v1.51.2.

A transcrição de referência (tests/fixtures_021/transcricao_v1.51.2.txt) foi gravada
ANTES de qualquer mudança de código do 02.1 e fica congelada: o primeiro teste confere
o SHA-256 dela. O segundo roda as mesmas sessões agora e compara cenário por cenário.

Cada diferença precisa estar em MUDANCAS_INTENCIONAIS, com a justificativa, e o texto
novo do cenário precisa ser igual ao da transcrição revisada (`transcricao_v1.52.0.txt`,
gravada depois da revisão). Diferença fora dessa lista é regressão e reprova.
"""

import hashlib
import unittest

from tests import transcricao_021 as transcricao

REFERENCIA = transcricao.PASTA_FIXTURES / "transcricao_v1.51.2.txt"
# SHA-256 do texto com fim de linha LF (igual em Windows e Linux).
SHA256_REFERENCIA = "f4f0d163bb90c094abbd6fbb64dfb2fa1ce1cdc7370177b57884ae4e4d1561b8"
REVISADA = transcricao.PASTA_FIXTURES / "transcricao_v1.52.0.txt"

# cenário -> por que o comportamento mudou de propósito (preenchido só no 02.1, com a
# classificação do relatório; nada entra aqui para "fazer passar").
MUDANCAS_INTENCIONAIS = {}


def _ler(caminho):
    return caminho.read_bytes().decode("utf-8").replace("\r\n", "\n")


class TestTranscricaoDeReferencia(unittest.TestCase):
    def test_referencia_da_v1_51_2_esta_congelada(self):
        texto = _ler(REFERENCIA)
        self.assertEqual(hashlib.sha256(texto.encode("utf-8")).hexdigest(), SHA256_REFERENCIA)
        self.assertIn("QUANTUM v1.51.2", texto)

    def test_cenarios_da_referencia_sao_os_do_roteiro(self):
        nomes = list(transcricao.separar_cenarios(_ler(REFERENCIA)))
        self.assertEqual(nomes, [c.nome for c in transcricao.CENARIOS])

    def test_comportamento_atual_igual_ou_mudanca_declarada(self):
        atual = transcricao.separar_cenarios(transcricao.gerar())
        referencia = transcricao.separar_cenarios(_ler(REFERENCIA))
        revisada = transcricao.separar_cenarios(_ler(REVISADA)) if REVISADA.exists() else {}
        for nome, texto in atual.items():
            with self.subTest(cenario=nome):
                if texto == referencia.get(nome):
                    continue
                self.assertIn(nome, MUDANCAS_INTENCIONAIS,
                              "diferença não declarada em relação à v1.51.2 (regressão)")
                self.assertEqual(texto, revisada.get(nome),
                                 "mudança declarada, mas diferente da transcrição revisada")

    def test_mudanca_declarada_tem_justificativa_e_existe(self):
        nomes = {c.nome for c in transcricao.CENARIOS}
        for nome, motivo in MUDANCAS_INTENCIONAIS.items():
            with self.subTest(cenario=nome):
                self.assertIn(nome, nomes)
                self.assertGreater(len(motivo.strip()), 20)


class TestRoteiroSemDadosReais(unittest.TestCase):
    def test_nenhum_pedido_sai_sem_ser_simulado(self):
        referencia = _ler(REFERENCIA)
        self.assertNotIn("destino não simulado", referencia)
        self.assertNotIn("!! EXCEÇÃO", referencia)
        self.assertNotIn(transcricao.CHAVES_FALSAS["TAVILY_API_KEY"], referencia)

    def test_biblioteca_do_cenario_e_a_temporaria(self):
        # A pasta biblioteca/ de verdade (arquivos do Flavio) nunca entra no roteiro.
        bloco = transcricao.separar_cenarios(_ler(REFERENCIA))["biblioteca"]
        self.assertIn("texto.txt — 39 bytes", bloco)
        self.assertEqual(bloco.count(" bytes\n"), 1)


if __name__ == "__main__":
    unittest.main()
