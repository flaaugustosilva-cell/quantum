"""Testes da T14: registro local, explícito e isolado de experiências."""

import ast
import datetime
import json
import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch

import experiencias
import main


def registro_base(**alteracoes):
    registro = {
        "problema": "falha na rede local",
        "sintomas": "conexão interrompida",
        "hipoteses": "roteador",
        "testes": "reiniciar o roteador",
        "resultado": "conexão restaurada",
        "solucao": "reiniciar o roteador",
        "eficacia": "resolveu",
        "efeitos_colaterais": "",
        "origem": "flavio",
        "gerador": "",
        "verificada": False,
        "verificador": "",
    }
    registro.update(alteracoes)
    return registro


class TestMascararTexto(unittest.TestCase):
    def test_mascara_valores_de_ambiente_com_8_ou_mais_caracteres(self):
        with patch.dict(os.environ, {
            "OLLAMA_API_KEY": "env-secret-value",
            "GROQ_API_KEY": "short7",
            "TAVILY_API_KEY": "",
        }):
            texto = experiencias.mascarar_texto(
                "ollama=env-secret-value groq=short7 tavily="
            )
        self.assertNotIn("env-secret-value", texto)
        self.assertIn("ollama=***", texto)
        self.assertIn("groq=short7", texto)
        self.assertIn("tavily=", texto)

    def test_ignora_variaveis_de_ambiente_vazias_ou_com_menos_de_8(self):
        with patch.dict(os.environ, {
            "OLLAMA_API_KEY": "",
            "GROQ_API_KEY": "1234567",
            "TAVILY_API_KEY": "tiny",
        }):
            texto = experiencias.mascarar_texto(
                "valores 1234567 e tiny continuam"
            )
        self.assertEqual(texto, "valores 1234567 e tiny continuam")

    def test_mascara_valor_de_ambiente_com_exatamente_8_caracteres(self):
        with patch.dict(os.environ, {"OLLAMA_API_KEY": "12345678"}):
            texto = experiencias.mascarar_texto("chave 12345678")
        self.assertEqual(texto, "chave ***")

    def test_mascara_padroes_de_chave_e_bearer(self):
        texto = experiencias.mascarar_texto(
            "gsk_example123456 tvly-example123 sk-example123 "
            "Bearer abc.def/ghi=="
        )
        self.assertEqual(texto, "*** *** *** ***")

    def test_mascara_atribuicoes_com_nomes_secretos(self):
        texto = experiencias.mascarar_texto(
            "api_key=abc123 password: letmein secret = 'duas palavras' "
            "token=xyz"
        )
        self.assertEqual(
            texto,
            "api_key=*** password: *** secret = *** token=***",
        )

    def test_texto_normal_nao_muda(self):
        original = "O roteador reiniciou e a conexão voltou."
        self.assertEqual(experiencias.mascarar_texto(original), original)


class TestValidacao(unittest.TestCase):
    def test_normaliza_respostas_naturais(self):
        exemplos = {
            "não verificado": "nao_verificado",
            "Não resolveu": "nao_resolveu",
            "Flávio": "flavio",
            "modelo local": "modelo_local",
            "teste automático": "teste_automatico",
        }
        for entrada, esperado in exemplos.items():
            with self.subTest(entrada=entrada):
                self.assertEqual(
                    experiencias._normalizar_opcao(entrada), esperado
                )

    def test_verificador_com_barra_preserva_a_identidade(self):
        self.assertEqual(
            experiencias._normalizar_verificador("Ollama / Qwen 3"),
            "Ollama / Qwen 3",
        )

    def test_origem_e_obrigatoria_e_deve_ser_permitida(self):
        for registro in (
            registro_base(origem=""),
            registro_base(origem="internet"),
        ):
            with self.subTest(origem=registro["origem"]):
                with self.assertRaises(ValueError):
                    experiencias.validar_experiencia(registro)

    def test_modelo_exige_gerador_no_formato_provedor_modelo(self):
        for origem, gerador in (
            ("modelo_local", ""),
            ("modelo_nuvem", "provedor/"),
        ):
            with self.subTest(origem=origem, gerador=gerador):
                with self.assertRaises(ValueError):
                    experiencias.validar_experiencia(registro_base(
                        origem=origem, gerador=gerador,
                    ))

    def test_origens_nao_modelo_nao_aceitam_gerador(self):
        with self.assertRaises(ValueError):
            experiencias.validar_experiencia(
                registro_base(origem="flavio", gerador="groq/modelo")
            )

    def test_verificada_exige_verificador_e_eficacia_compativel(self):
        for alteracoes in (
            {"verificada": True},
            {
                "verificada": True,
                "verificador": "flavio",
                "eficacia": "nao_verificado",
            },
        ):
            with self.subTest(alteracoes=alteracoes):
                with self.assertRaises(ValueError):
                    experiencias.validar_experiencia(
                        registro_base(**alteracoes)
                    )

    def test_nao_aceita_verificador_com_mesmo_provedor(self):
        with self.assertRaises(ValueError):
            experiencias.validar_experiencia(registro_base(
                origem="modelo_nuvem",
                gerador="Groq/openai/gpt-oss-120b",
                verificada=True,
                verificador=" groq / outro-modelo ",
            ))

    def test_nao_aceita_verificador_com_mesmo_nome_de_modelo(self):
        with self.assertRaises(ValueError):
            experiencias.validar_experiencia(registro_base(
                origem="modelo_local",
                gerador="ollama/Qwen 3",
                verificada=True,
                verificador="outro-provedor/qwen3",
            ))

    def test_aceita_verificador_independente(self):
        registro = registro_base(
            origem="modelo_nuvem",
            gerador="groq/openai/gpt-oss-120b",
            verificada=True,
            verificador="ollama_cloud/gemma4:31b",
        )
        self.assertIs(experiencias.validar_experiencia(registro), registro)

    def test_limite_de_tamanho_de_campo(self):
        with self.assertRaises(ValueError):
            experiencias.validar_experiencia(
                registro_base(problema="x" * 2001)
            )


class TestPersistenciaEBusca(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.arquivo = os.path.join(pasta.name, "experiencias.jsonl")

    def test_grava_em_acrescimo_com_data_utc_e_segredo_mascarado(self):
        with patch.dict(os.environ, {"GROQ_API_KEY": "long-env-secret"}):
            experiencias.gravar_experiencia(registro_base(
                solucao="use long-env-secret para autenticar"
            ), self.arquivo)
        experiencias.gravar_experiencia(registro_base(), self.arquivo)
        with open(self.arquivo, "r", encoding="utf-8") as arquivo:
            linhas = arquivo.readlines()
        self.assertEqual(len(linhas), 2)
        primeiro = json.loads(linhas[0])
        self.assertEqual(
            primeiro["solucao"], "use *** para autenticar"
        )
        self.assertNotIn("long-env-secret", linhas[0])
        data = datetime.datetime.fromisoformat(primeiro["data"])
        self.assertEqual(data.utcoffset(), datetime.timedelta(0))

    def test_recusa_origem_invalida_sem_gravar(self):
        with self.assertRaises(ValueError):
            experiencias.gravar_experiencia(
                registro_base(origem="web"), self.arquivo
            )
        self.assertFalse(os.path.exists(self.arquivo))

    def test_ignora_linha_corrompida_na_busca(self):
        with open(self.arquivo, "w", encoding="utf-8") as arquivo:
            arquivo.write("{linha corrompida\n")
            arquivo.write(json.dumps({"problema": "rede local"}) + "\n")
            arquivo.write(json.dumps(registro_base(), ensure_ascii=False) + "\n")
        resultado = experiencias.buscar_experiencias("REDE local", self.arquivo)
        self.assertEqual(len(resultado), 1)
        self.assertEqual(resultado[0]["origem"], "flavio")

    def test_busca_avisa_para_registro_externo_nao_verificado(self):
        experiencias.gravar_experiencia(registro_base(
            origem="externo", solucao="reiniciar rede"
        ), self.arquivo)
        resultado = experiencias.buscar_experiencias("rede", self.arquivo)
        self.assertEqual(resultado[0]["origem"], "externo")
        self.assertIn("não usar como regra", resultado[0]["aviso"])

    def test_busca_limita_a_dez_resultados(self):
        for indice in range(12):
            experiencias.gravar_experiencia(registro_base(
                problema=f"rede {indice}"
            ), self.arquivo)
        self.assertEqual(
            len(experiencias.buscar_experiencias("rede", self.arquivo)), 10
        )

    def test_exibicao_remove_controles_e_respeita_limite(self):
        texto = experiencias.formatar_experiencia({
            "origem": "flavio",
            "problema": "\x1b[31m" + "x" * 3000,
        })
        self.assertNotIn("\x1b", texto)
        linha_problema = next(
            linha for linha in texto.splitlines()
            if linha.startswith("Problema:")
        )
        self.assertLessEqual(len(linha_problema.split(": ", 1)[1]), 2000)

    def test_exibicao_mostra_estado_de_verificacao_e_gerador(self):
        texto = experiencias.formatar_experiencia({
            "origem": "modelo_nuvem",
            "gerador": "groq/openai/gpt",
            "verificada": True,
            "verificador": "teste_automatico",
        })
        self.assertIn("Gerador: groq/openai/gpt", texto)
        self.assertIn("Verificada: sim (por teste_automatico)", texto)
        texto_nao_verificado = experiencias.formatar_experiencia({
            "origem": "flavio",
            "verificada": False,
        })
        self.assertIn("Verificada: não", texto_nao_verificado)

    def test_cancelar_ou_nao_confirmar_nao_grava(self):
        saidas = []
        self.assertIsNone(experiencias.registrar_experiencia(
            ler_terminal=lambda _: "cancelar",
            escrever=saidas.append,
            arquivo=self.arquivo,
        ))
        self.assertFalse(os.path.exists(self.arquivo))

        respostas = iter([
            "erro", "tosse", "poeira", "ventilar", "melhorou",
            "arejar", "parcial", "", "flavio", "não", "não",
        ])
        self.assertIsNone(experiencias.registrar_experiencia(
            ler_terminal=lambda _: next(respostas),
            escrever=saidas.append,
            arquivo=self.arquivo,
        ))
        self.assertFalse(os.path.exists(self.arquivo))

    def test_ctrl_c_na_pergunta_nao_grava(self):
        def interromper(_):
            raise KeyboardInterrupt

        self.assertIsNone(experiencias.registrar_experiencia(
            ler_terminal=interromper,
            escrever=lambda *_: None,
            arquivo=self.arquivo,
        ))
        self.assertFalse(os.path.exists(self.arquivo))

    def test_eof_na_pergunta_cancela_sem_gravar(self):
        def fim_entrada(_):
            raise EOFError

        self.assertIsNone(experiencias.registrar_experiencia(
            ler_terminal=fim_entrada,
            escrever=lambda *_: None,
            arquivo=self.arquivo,
        ))
        self.assertFalse(os.path.exists(self.arquivo))

    def test_respostas_invalidas_repetem_pergunta_sem_perder_as_anteriores(self):
        respostas = iter([
            "problema preservado", "sintoma preservado", "hipotese",
            "teste", "resultado", "solucao", "opcao invalida",
            "Não resolveu", "", "origem invalida", "Flávio", "não", "sim",
        ])
        perguntas = []
        telas = []
        resultado = experiencias.registrar_experiencia(
            ler_terminal=lambda pergunta: (
                perguntas.append(pergunta), next(respostas)
            )[1],
            escrever=telas.append,
            arquivo=self.arquivo,
        )
        self.assertEqual(resultado["problema"], "problema preservado")
        self.assertEqual(resultado["sintomas"], "sintoma preservado")
        self.assertEqual(resultado["eficacia"], "nao_resolveu")
        self.assertEqual(resultado["origem"], "flavio")
        self.assertEqual(perguntas.count(
            "Eficácia (resolveu/parcial/nao_resolveu/nao_verificado): "
        ), 2)
        self.assertEqual(perguntas.count(
            "Origem (flavio/sistema/modelo_local/modelo_nuvem/externo): "
        ), 2)
        self.assertTrue(any("Opções válidas:" in tela for tela in telas))
        with open(self.arquivo, "r", encoding="utf-8") as arquivo:
            salvo = json.loads(arquivo.readline())
        self.assertEqual(salvo["problema"], "problema preservado")

    def test_confirmacao_grava_so_depois_do_resumo_mascarado(self):
        with patch.dict(os.environ, {"GROQ_API_KEY": "secret-value"}):
            respostas = iter([
                "erro token=secret-value", "tosse", "poeira", "ventilar",
                "melhorou", "arejar", "parcial", "", "flavio", "não", "sim",
            ])
            telas = []
            resultado = experiencias.registrar_experiencia(
                ler_terminal=lambda _: next(respostas),
                escrever=telas.append,
                arquivo=self.arquivo,
            )
        self.assertIsNotNone(resultado)
        self.assertIn("Resumo da experiência:", telas)
        self.assertEqual(telas[-1], "Experiência registrada localmente.")
        self.assertTrue(any("problema: erro token=***" in tela for tela in telas))
        self.assertTrue(os.path.exists(self.arquivo))


class TestIntegracaoLocal(unittest.TestCase):
    class MemoriaFalsa:
        def __init__(self):
            self.adicionar = MagicMock()

        def carregar(self):
            return None

        def __len__(self):
            return 0

    def _rodar_main(self, entradas):
        engine = MagicMock()
        engine.status.return_value = {
            "provedor": "local",
            "modelo": "modelo-falso",
            "ativo": True,
            "motivo": "",
        }
        memoria = self.MemoriaFalsa()
        with (
            patch.object(main, "Memory", return_value=memoria),
            patch.object(main, "AIEngine", return_value=engine),
            patch.object(
                main, "carregar_fatos",
                return_value={"usuario": {}, "quantum": {}},
            ),
            patch("builtins.input", side_effect=entradas),
            patch("builtins.print"),
        ):
            main.main()
        return engine, memoria

    def test_busca_com_acento_e_pontuacao_nao_chama_engine(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = os.path.join(pasta, "experiencias.jsonl")
            experiencias.gravar_experiencia(
                registro_base(), caminho
            )
            with patch.object(experiencias, "ARQUIVO_EXPERIENCIAS", caminho):
                engine, memoria = self._rodar_main(
                    ["Buscar experiência rede.;", "sair"]
                )
        engine.gerar_resposta.assert_not_called()
        engine.gerar_resposta_em.assert_not_called()
        memoria.adicionar.assert_not_called()

    def test_registro_nao_envia_dados_ao_engine_ou_a_memoria(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = os.path.join(pasta, "experiencias.jsonl")
            with patch.object(experiencias, "ARQUIVO_EXPERIENCIAS", caminho):
                engine, memoria = self._rodar_main([
                    "registrar experiencia",
                    "erro", "tosse", "poeira", "ventilar", "melhorou",
                    "arejar", "parcial", "", "flavio", "não", "sim", "sair",
                ])
            self.assertTrue(os.path.exists(caminho))
        engine.gerar_resposta.assert_not_called()
        engine.gerar_resposta_em.assert_not_called()
        memoria.adicionar.assert_not_called()

    def test_modulo_nao_importa_dependencias_proibidas(self):
        with open(experiencias.__file__, "r", encoding="utf-8") as arquivo:
            arvore = ast.parse(arquivo.read())
        proibidos = {
            "ai_engine", "orchestrator", "httpx", "memory", "web_search",
        }
        importados = set()
        for no in ast.walk(arvore):
            if isinstance(no, ast.Import):
                importados.update(item.name.split(".")[0] for item in no.names)
            elif isinstance(no, ast.ImportFrom) and no.module:
                importados.add(no.module.split(".")[0])
        self.assertFalse(proibidos & importados)


if __name__ == "__main__":
    unittest.main()
