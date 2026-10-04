import json
import os
import tempfile
import unittest
from unittest.mock import patch

from memory import Memory


class TestCarregamentoMemoria(unittest.TestCase):
    def setUp(self):
        self.diretorio = tempfile.TemporaryDirectory()
        self.addCleanup(self.diretorio.cleanup)
        self.caminho = os.path.join(self.diretorio.name, "memoria.jsonl")

    def _escrever(self, conteudo):
        with open(self.caminho, "w", encoding="utf-8") as arquivo:
            arquivo.write(conteudo)

    def test_arquivo_totalmente_valido(self):
        registros = [
            {"role": "user", "content": "Pergunta."},
            {"role": "quantum", "content": "Resposta."},
        ]
        self._escrever(
            "".join(json.dumps(registro, ensure_ascii=False) + "\n" for registro in registros)
        )

        self.assertEqual(Memory(self.caminho).carregar(), registros)

    def test_linha_invalida_entre_linhas_validas_nao_interrompe(self):
        primeiro = {"role": "user", "content": "Antes."}
        segundo = {"role": "quantum", "content": "Depois."}
        self._escrever(
            json.dumps(primeiro) + "\n{json inválido\n" + json.dumps(segundo) + "\n"
        )

        with patch("builtins.print") as aviso:
            mensagens = Memory(self.caminho).carregar()

        self.assertEqual(mensagens, [primeiro, segundo])
        aviso.assert_called_once()
        self.assertIn("Linha 2", aviso.call_args.args[0])

    def test_multiplas_linhas_invalidas_sao_ignoradas(self):
        primeiro = {"role": "user", "content": "Mantida."}
        self._escrever(
            "{inválido}\n"
            + json.dumps(primeiro)
            + "\n"
            + json.dumps(["estrutura inválida"])
            + "\n"
        )

        with patch("builtins.print") as aviso:
            mensagens = Memory(self.caminho).carregar()

        self.assertEqual(mensagens, [primeiro])
        self.assertEqual(aviso.call_count, 2)

    def test_bytes_utf8_invalidos_nao_interrompem_outras_linhas(self):
        primeiro = {"role": "user", "content": "Antes."}
        segundo = {"role": "quantum", "content": "Depois."}
        conteudo = (
            (json.dumps(primeiro) + "\n").encode("utf-8")
            + b"\xff\xfe\n"
            + (json.dumps(segundo) + "\n").encode("utf-8")
        )
        with open(self.caminho, "wb") as arquivo:
            arquivo.write(conteudo)

        with patch("builtins.print") as aviso:
            mensagens = Memory(self.caminho).carregar()

        self.assertEqual(mensagens, [primeiro, segundo])
        aviso.assert_called_once()

    def test_arquivo_vazio_retorna_lista_vazia(self):
        self._escrever("")

        self.assertEqual(Memory(self.caminho).carregar(), [])

    def test_arquivo_inexistente_retorna_lista_vazia(self):
        memoria = Memory(self.caminho)

        self.assertEqual(memoria.carregar(), [])
        self.assertEqual(len(memoria), 0)


if __name__ == "__main__":
    unittest.main()
