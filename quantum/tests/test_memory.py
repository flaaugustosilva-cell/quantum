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
        self.assertNotIn("json inválido", aviso.call_args.args[0])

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
        self.assertEqual(aviso.call_count, 1)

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

    def test_json_profundo_e_ignorado_com_registros_validos_preservados(self):
        valido = {"role": "user", "content": "não perder este registro"}
        # Profundidade suficiente para levantar RecursionError no decoder.
        profundo = '{"extra":' + ("[" * 100_000) + "0" + ("]" * 100_000) + "}"
        self._escrever(json.dumps(valido) + "\n" + profundo + "\n")

        with patch("builtins.print") as aviso:
            mensagens = Memory(self.caminho).carregar()

        self.assertEqual(mensagens, [valido])
        aviso.assert_called_once()
        self.assertNotIn("não perder este registro", aviso.call_args.args[0])

    def test_caminho_diretorio_nao_derruba_carregamento(self):
        os.mkdir(self.caminho)
        memoria = Memory(self.caminho)

        with patch("builtins.print") as aviso:
            self.assertEqual(memoria.carregar(), [])

        aviso.assert_called_once()

    def test_falha_de_leitura_preserva_registros_ja_carregados(self):
        registro = {"role": "user", "content": "segredo que nao deve aparecer"}

        class LeituraComFalha:
            def __enter__(self):
                return self

            def __exit__(self, *_):
                return False

            def __iter__(self):
                yield (json.dumps(registro) + "\n").encode("utf-8")
                raise OSError("falha contendo detalhes privados")

        with patch("builtins.open", return_value=LeituraComFalha()):
            with patch("builtins.print") as aviso:
                mensagens = Memory(self.caminho).carregar()

        self.assertEqual(mensagens, [registro])
        self.assertEqual(aviso.call_count, 1)
        self.assertNotIn("segredo", aviso.call_args.args[0])
        self.assertNotIn("privados", aviso.call_args.args[0])

    def test_adicionar_separa_registro_de_arquivo_sem_newline_final(self):
        primeiro = {"role": "user", "content": "primeiro"}
        segundo = {"role": "quantum", "content": "segundo"}
        self._escrever(json.dumps(primeiro))

        memoria = Memory(self.caminho)
        memoria.adicionar(
            "quantum",
            "segundo",
            source="local",
            verificacao="nao_verificada",
        )

        with open(self.caminho, "r", encoding="utf-8") as arquivo:
            linhas = arquivo.read().splitlines()
        self.assertEqual(len(linhas), 2)
        self.assertEqual(json.loads(linhas[0]), primeiro)
        self.assertEqual(
            json.loads(linhas[1]),
            {**segundo, "source": "local", "verificacao": "nao_verificada"},
        )
        self.assertEqual(
            Memory(self.caminho).carregar(),
            [
                primeiro,
                {**segundo, "source": "local", "verificacao": "nao_verificada"},
            ],
        )

    def test_adicionar_sem_metadados_nao_grava_chaves_extras(self):
        memoria = Memory(self.caminho)
        memoria.adicionar("user", "pergunta")

        with open(self.caminho, "r", encoding="utf-8") as arquivo:
            registro = json.loads(arquivo.read())
        self.assertEqual(registro, {"role": "user", "content": "pergunta"})
        self.assertNotIn("verified", registro)
        self.assertNotIn("rota", registro)

    def test_adicionar_com_rota_grava_chave_rota(self):
        memoria = Memory(self.caminho)
        memoria.adicionar("user", "pergunta profunda", rota="automatico", provider="ollama_nuvem")

        with open(self.caminho, "r", encoding="utf-8") as arquivo:
            registro = json.loads(arquivo.read())
        self.assertEqual(
            registro,
            {
                "role": "user",
                "content": "pergunta profunda",
                "provider": "ollama_nuvem",
                "rota": "automatico",
            },
        )
        self.assertEqual(memoria.mensagens[-1].get("rota"), "automatico")

    def test_adicionar_com_caso_id_grava_o_vinculo(self):
        memoria = Memory(self.caminho)
        caso_id = "2d83ee62-8d3a-4d85-9b27-1069362ddcf4"
        memoria.adicionar("user", "pergunta", caso_id=caso_id)

        with open(self.caminho, "r", encoding="utf-8") as arquivo:
            registro = json.loads(arquivo.read())
        self.assertEqual(registro["caso_id"], caso_id)

    def test_arquivo_vazio_retorna_lista_vazia(self):
        self._escrever("")

        self.assertEqual(Memory(self.caminho).carregar(), [])

    def test_arquivo_inexistente_retorna_lista_vazia(self):
        memoria = Memory(self.caminho)

        self.assertEqual(memoria.carregar(), [])
        self.assertEqual(len(memoria), 0)


if __name__ == "__main__":
    unittest.main()
