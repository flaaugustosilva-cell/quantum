"""Linha de base de leveza (`ferramentas/medir_leveza.py`): contas certas, sem rede, sem dados e sem gravar."""

import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import auditoria_codigo
import caminhos_dados
import main
import porta_guardiao
import tests  # noqa: F401  (sentinelas da suíte)
from ferramentas import medir_leveza as leveza

RAIZ = Path(__file__).resolve().parent.parent
FONTE = RAIZ / "ferramentas" / "medir_leveza.py"


def medida(cenario="nucleo", abertura=100.0, pico=50.0):
    return {"cenario": cenario, "abertura_ms": abertura, "trabalho_ms": 1.0, "ram_mib": 40.0,
            "pico_mib": pico, "modulos": 10}


class TestContas(unittest.TestCase):
    def test_percentil_e_sempre_um_valor_medido(self):
        valores = list(range(20, 0, -1))
        self.assertEqual(leveza.percentil(valores, 50), 10)
        self.assertEqual(leveza.percentil(valores, 95), 19)
        self.assertEqual(leveza.percentil([7], 95), 7)

    def test_resumo_mostra_p50_p95_primeira_e_pico_maximo(self):
        medidas = [medida(abertura=float(v), pico=50.0 + v) for v in range(1, 21)]
        linha = next(li for li in leveza.resumir(medidas) if li.startswith("nucleo"))
        self.assertEqual(
            linha.split(), "nucleo 20 10 ms 19 ms 1 ms 40 MiB 70 MiB 10".split())

    def test_resumo_avisa_poucas_rodadas_e_cenario_que_faltou(self):
        texto = "\n".join(leveza.resumir([medida()]))
        self.assertIn("menos de 20 rodadas", texto)
        self.assertRegex(texto, r"janela\s+não medido")
        self.assertNotIn("da meta", texto)

    def test_resumo_compara_janela_mais_guardiao_com_a_meta(self):
        texto = "\n".join(leveza.resumir([medida("janela", pico=412.0), medida("guardiao", pico=100.0)]))
        self.assertIn("512 MiB de pico, 50% da meta de 1024 MiB", texto)

    def test_linha_estranha_e_erro_e_nao_medida_perdida(self):
        boa = json.dumps(medida())
        self.assertEqual(leveza.ler_medidas(["\ufeff" + boa + "\r\n", "\n"]), [medida()])
        for ruim in ("Traceback", "[]", '{"cenario": "outro"}', '{"cenario": "nucleo"}'):
            with self.subTest(linha=ruim), self.assertRaises(ValueError):
                leveza.ler_medidas([boa, ruim])

    def test_tamanho_so_soma_a_lista_fechada(self):
        with tempfile.TemporaryDirectory() as pasta:
            raiz = Path(pasta)
            for caminho, tamanho in (("main.py", 10), ("guardiao/a.py", 5), ("dados/pessoal.py", 1000),
                                     ("biblioteca/x.md", 1000), ("notas/n.md", 1000), ("quantum_memory.jsonl", 1000),
                                     ("ponte/w.js", 3), ("ponte/node_modules/m.js", 1000)):
                (raiz / caminho).parent.mkdir(parents=True, exist_ok=True)
                (raiz / caminho).write_bytes(b"x" * tamanho)
            somas = {nome: (bytes_, quantos) for nome, bytes_, quantos in leveza.tamanhos(raiz)}
        self.assertEqual(somas["Código do QUANTUM"], (15, 2))
        self.assertEqual(somas["Ponte (ponte/)"], (3, 1))
        self.assertEqual(sum(b for b, _ in somas.values()), 18)


class TestAberturaSemDados(unittest.TestCase):
    def test_abre_o_nucleo_sem_dados_sem_guardiao_e_devolve_tudo_ao_lugar(self):
        lidos = []
        carregar = main.Memory.carregar

        def espiar(memoria):
            lidos.append(memoria.arquivo)
            return carregar(memoria)

        with patch.object(porta_guardiao, "PORTA_DOS_TESTES", None), \
                patch.object(porta_guardiao, "_abrir_conexao", side_effect=AssertionError("foi ao guardião")), \
                patch.object(porta_guardiao.A, "ler_chave", side_effect=AssertionError("leu a chave")), \
                patch.object(main.AIEngine, "status", return_value={"provedor": "Ollama local", "modelo": "x"}), \
                patch.object(main.Memory, "carregar", espiar):
            antes = (caminhos_dados.pasta_raiz, main.garantir_pasta, porta_guardiao.PortaGuardiao.conectar)
            nucleo = leveza.abrir_nucleo_vazio()
            self.assertIsInstance(nucleo.portao, porta_guardiao.PortaGuardiao)
        falsa = RAIZ / "ferramentas" / "sem_dados_na_medicao"
        self.assertEqual(lidos, [os.path.join(str(falsa), "dados", "quantum_memory.jsonl")])
        self.assertFalse(falsa.exists())
        self.assertEqual(len(nucleo.memoria), 0)
        self.assertEqual(
            antes, (caminhos_dados.pasta_raiz, main.garantir_pasta, porta_guardiao.PortaGuardiao.conectar))

    def test_rede_recusada(self):
        for evento in ("socket.connect", "socket.getaddrinfo"):
            with self.subTest(evento=evento), self.assertRaises(ConnectionRefusedError):
                leveza._recusar_rede(evento, ())
        self.assertIsNone(leveza._recusar_rede("open", ()))

    def test_a_ferramenta_nao_grava_nem_executa(self):
        texto = FONTE.read_text(encoding="utf-8")
        self.assertEqual(auditoria_codigo._achados_r4(texto), [])
        self.assertEqual(auditoria_codigo._achados_r1(texto), [])


class TestLinhaDeComando(unittest.TestCase):
    def rodar(self, argumentos, entrada=""):
        saida = io.TextIOWrapper(io.BytesIO(), encoding="utf-8")
        with redirect_stdout(saida), patch("sys.stdin", io.TextIOWrapper(io.BytesIO(entrada.encode()))):
            codigo = leveza.principal(argumentos)
            saida.flush()
        return codigo, saida.buffer.getvalue().decode("utf-8")

    def test_resumo_sem_medidas_ou_com_erro_falha(self):
        self.assertEqual(self.rodar(["resumo"])[0], 1)
        codigo, texto = self.rodar(["resumo"], "Traceback\n")
        self.assertEqual(codigo, 1)
        self.assertIn("Não resumi", texto)

    def test_sem_argumento_mostra_o_comando_do_pc(self):
        codigo, texto = self.rodar([])
        self.assertEqual(codigo, 2)
        self.assertIn(r"ferramentas\medir_leveza.py resumo", texto)


if __name__ == "__main__":
    unittest.main()
