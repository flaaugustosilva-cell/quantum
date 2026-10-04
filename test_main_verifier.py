import json
import unittest
from unittest.mock import Mock, patch

import main
from ai_engine import ErroProvedor
from verifier import montar_prompt_verificacao


class MemoriaFake:
    def __init__(self, mensagens=None):
        self.mensagens = list(mensagens or [])

    def carregar(self):
        return self.mensagens

    def recentes(self):
        return self.mensagens

    def adicionar(self, role, content):
        self.mensagens.append({"role": role, "content": content})

    def __len__(self):
        return len(self.mensagens)


class TestIntegracaoVerificadorMain(unittest.TestCase):
    def executar_main(self, resultado_verificacao, provedor="gemini"):
        memoria = MemoriaFake()
        engine = Mock()
        engine.status.return_value = {
            "provedor": "Ollama",
            "modelo": "qwen3:0.6b",
            "ativo": True,
            "motivo": "Ok",
        }
        engine.status_todos.return_value = {
            "local": {"ativo": True, "modelo": "qwen3:0.6b", "motivo": "Ok"},
            "gemini": {"ativo": True, "modelo": "Gemini", "motivo": "Ok"},
        }
        engine.provedor_atual = provedor
        engine.gerar_resposta.return_value = "Resposta principal intacta."
        if isinstance(resultado_verificacao, BaseException):
            engine.verificar_com_gemini.side_effect = resultado_verificacao
        else:
            engine.verificar_com_gemini.return_value = resultado_verificacao

        with (
            patch.object(main, "Memory", return_value=memoria),
            patch.object(main, "AIEngine", return_value=engine),
            patch.object(main, "carregar_fatos", return_value={
                "usuario": {},
                "quantum": {"nome": "QUANTUM"},
            }),
            patch("builtins.input", side_effect=["Explique a pergunta.", "sair"]),
            patch("builtins.print") as impressao,
        ):
            main.main()

        saida = "\n".join(
            " ".join(str(arg) for arg in chamada.args)
            for chamada in impressao.call_args_list
        )
        return memoria, engine, saida

    def test_resposta_correta_permanece_e_verificador_e_chamado(self):
        texto = '{"status":"ok","resumo":"Tudo certo.","problemas":[]}'

        memoria, engine, saida = self.executar_main(texto)

        self.assertIn("QUANTUM: Resposta principal intacta.", saida)
        engine.verificar_com_gemini.assert_called_once_with(
            montar_prompt_verificacao(
                "Explique a pergunta.",
                "Resposta principal intacta.",
            )
        )
        self.assertEqual(
            [registro["role"] for registro in memoria.mensagens],
            ["user", "quantum", "verification"],
        )
        self.assertEqual(
            memoria.mensagens[1]["content"],
            "Resposta principal intacta.",
        )
        registro_verificacao = memoria.mensagens[2]
        self.assertEqual(registro_verificacao["role"], "verification")
        self.assertEqual(
            json.loads(registro_verificacao["content"]),
            {"status": "ok", "resumo": "Tudo certo.", "problemas": []},
        )

    def test_problemas_sao_apresentados_sem_substituir_resposta(self):
        texto = json.dumps({
            "status": "problemas",
            "resumo": "Erro factual.",
            "problemas": [
                {
                    "trecho": "O núcleo é neutro.",
                    "gravidade": "alta",
                    "explicacao": "O núcleo possui carga positiva líquida.",
                    "correcao": "O núcleo é positivamente carregado.",
                }
            ],
        }, ensure_ascii=False)

        memoria, _, saida = self.executar_main(texto)

        self.assertIn("QUANTUM: Resposta principal intacta.", saida)
        self.assertIn("foi encontrado 1 problema", saida)
        self.assertIn("[alta] Trecho: O núcleo é neutro.", saida)
        self.assertIn("Problema: O núcleo possui carga positiva líquida.", saida)
        self.assertIn(
            "Correção: O núcleo é positivamente carregado.",
            saida,
        )
        self.assertEqual(
            [registro["role"] for registro in memoria.mensagens],
            ["user", "verification"],
        )
        self.assertEqual(memoria.mensagens[0]["content"], "Explique a pergunta.")

    def test_resposta_local_nao_e_enviada_ao_verificador_gemini(self):
        memoria, engine, saida = self.executar_main(
            '{"status":"ok","resumo":"Tudo certo.","problemas":[]}',
            provedor="local",
        )

        engine.gerar_resposta.assert_called_once()
        engine.verificar_com_gemini.assert_not_called()
        self.assertIn("QUANTUM: Resposta principal intacta.", saida)
        self.assertEqual(
            [registro["role"] for registro in memoria.mensagens],
            ["user", "quantum"],
        )

    def test_resposta_problematicamente_verificada_nao_entra_no_contexto(self):
        memoria = MemoriaFake([
            {"role": "user", "content": "Pergunta anterior."},
            {"role": "quantum", "content": "Resposta comprovadamente errada."},
            {
                "role": "verification",
                "content": (
                    '{"status":"problemas","resumo":"Erro factual.",'
                    '"problemas":[{"trecho":"x","gravidade":"alta",'
                    '"explicacao":"x","correcao":"y"}]}'
                ),
            },
        ])

        contexto = main.preparar_contexto(
            "Pergunta atual.",
            {"usuario": {}, "quantum": {}},
            memoria,
        )

        self.assertIn("Pergunta anterior.", contexto)
        self.assertNotIn("Resposta comprovadamente errada.", contexto)
        self.assertNotIn('"status":"problemas"', contexto)

    def test_inconclusivo_nao_e_tratado_como_falha_do_modelo(self):
        texto = '{"status":"inconclusivo","resumo":"Sem confiança.","problemas":[]}'

        memoria, engine, saida = self.executar_main(texto)

        self.assertIn("QUANTUM: Resposta principal intacta.", saida)
        self.assertIn("Verificação científica inconclusiva.", saida)
        engine.gerar_resposta.assert_called_once()
        self.assertEqual(memoria.mensagens[1]["content"], "Resposta principal intacta.")

    def test_falha_do_verificador_preserva_resposta_e_fluxo(self):
        memoria, engine, saida = self.executar_main(
            ErroProvedor("Gemini indisponível.")
        )

        self.assertIn("QUANTUM: Resposta principal intacta.", saida)
        self.assertIn(
            "Verificação científica indisponível: Gemini indisponível.",
            saida,
        )
        engine.gerar_resposta.assert_called_once()
        self.assertEqual(
            [registro["role"] for registro in memoria.mensagens],
            ["user", "quantum"],
        )

    def test_json_invalido_preserva_resposta_e_marca_diagnostico(self):
        memoria, engine, saida = self.executar_main("texto que não é JSON")

        self.assertIn("QUANTUM: Resposta principal intacta.", saida)
        self.assertIn(
            "O diagnóstico do verificador não pôde ser interpretado.",
            saida,
        )
        engine.gerar_resposta.assert_called_once()
        self.assertEqual(
            [registro["role"] for registro in memoria.mensagens],
            ["user", "quantum"],
        )

    def test_diagnostico_de_verificacao_nao_entra_no_contexto(self):
        memoria = MemoriaFake([
            {"role": "user", "content": "Pergunta anterior."},
            {"role": "quantum", "content": "Resposta anterior."},
            {
                "role": "verification",
                "content": '{"status":"problemas","resumo":"segredo do diagnóstico"}',
            },
        ])

        contexto = main.preparar_contexto(
            "Pergunta atual.",
            {"usuario": {}, "quantum": {}},
            memoria,
        )

        self.assertIn("Pergunta anterior.", contexto)
        self.assertNotIn("Resposta anterior.", contexto)
        self.assertNotIn("segredo do diagnóstico", contexto)
        self.assertNotIn('"status":"problemas"', contexto)

    def test_comandos_intencao_e_calculadora_nao_chamam_verificador(self):
        memoria = MemoriaFake()
        fatos = {"usuario": {}, "quantum": {"nome": "QUANTUM"}}
        engine = Mock()
        engine.status.return_value = {
            "provedor": "Ollama",
            "modelo": "qwen3:0.6b",
            "ativo": True,
            "motivo": "Ok",
        }
        engine.status_todos.return_value = {
            "local": {"ativo": True, "modelo": "qwen3:0.6b", "motivo": "Ok"},
            "gemini": {"ativo": True, "modelo": "Gemini", "motivo": "Ok"},
        }
        entradas = [
            "status",
            "provedores",
            "fatos",
            "usar local",
            "usar gemini",
            "meu nome é Ada",
            "quem sou eu",
            "2 + 2",
            "sair",
        ]

        with (
            patch.object(main, "Memory", return_value=memoria),
            patch.object(main, "AIEngine", return_value=engine),
            patch.object(main, "carregar_fatos", return_value=fatos),
            patch.object(main, "salvar_fatos"),
            patch("builtins.input", side_effect=entradas),
            patch("builtins.print"),
        ):
            main.main()

        engine.verificar_com_gemini.assert_not_called()
        engine.gerar_resposta.assert_not_called()


if __name__ == "__main__":
    unittest.main()
