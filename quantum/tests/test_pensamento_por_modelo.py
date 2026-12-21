"""Pensamento por modelo no chat local (09/10/2026).

`usar modelo X` aplica o padrão do modelo (qwen3 liga; llama3.2 e gemma3
desligam; desconhecido usa OLLAMA_PENSAR). `pensar ligado/desligado` manda na
sessão. Se o Ollama recusa 'think' porque o modelo não pensa, o QUANTUM tenta
de novo sem pensamento, sem o aviso de atualizar; só servidor antigo mostra o
aviso. A análise de fontes não muda. Sem rede e sem Ollama.
"""

import unittest
from unittest.mock import Mock, patch

import ollama

import ai_engine
import main
from ai_engine import ErroProvedor, OllamaProvider, pensamento_padrao_do_modelo
from tests.test_usar_modelo import criar_engine

RECUSA_DO_MODELO = '"llama3.2:3b" does not support thinking'
RECUSA_SERVIDOR_ANTIGO = 'json: unknown field "think"'


def provedor(modelo):
    prov = OllamaProvider.__new__(OllamaProvider)
    prov.cliente = Mock()
    prov.cliente.chat.return_value = {"message": {"content": "ok"}}
    prov.cliente_status = Mock()
    prov.cliente_status.list.side_effect = ConnectionError("sem Ollama")
    prov.modelo = modelo
    return prov


class TestTabela(unittest.TestCase):
    def test_padrao_de_cada_familia(self):
        casos = {
            "qwen3:1.7b": True,
            "qwen3:4b": True,
            "llama3.2:3b": False,
            "llama3.2:latest": False,
            "gemma3:1b": False,
            "gemma3:1b-it": False,
            "gemma4:e2b": False,
            "gemma4:e4b": False,
        }
        for nome, esperado in casos.items():
            with self.subTest(modelo=nome):
                self.assertIs(pensamento_padrao_do_modelo(nome), esperado)

    def test_modelo_desconhecido_usa_a_configuracao_global(self):
        self.assertIs(pensamento_padrao_do_modelo("xyz:1b"), True)
        with patch.object(ai_engine, "OLLAMA_PENSAR", False):
            self.assertIs(pensamento_padrao_do_modelo("xyz:1b"), False)


class TestUsarModelo(unittest.TestCase):
    def test_usar_modelo_aplica_o_padrao_e_envia_think_certo(self):
        engine, local, _ = criar_engine()
        for nome, esperado in [
            ("gemma4:e2b", False),
            ("gemma3:1b", False),
            ("llama3.2:3b", False),
            ("qwen3:1.7b", True),
        ]:
            with self.subTest(modelo=nome):
                self.assertTrue(engine.selecionar_modelo_local(nome))
                self.assertIs(engine.status()["pensamento"], esperado)
                local.gerar_resposta("oi")
                self.assertIs(local.cliente.chat.call_args.kwargs["think"], esperado)

    def test_usar_modelo_esquece_a_escolha_da_sessao_do_modelo_anterior(self):
        engine, local, _ = criar_engine()
        engine.selecionar_modelo_local("qwen3:1.7b")
        engine.definir_pensamento_local(False)
        engine.selecionar_modelo_local("qwen3:1.7b")
        self.assertIs(local.pensar, True)
        engine.selecionar_modelo_local("gemma3:1b")
        engine.definir_pensamento_local(True)
        engine.selecionar_modelo_local("llama3.2:3b")
        self.assertIs(local.pensar, False)

    def test_pensar_da_sessao_manda_depois_do_usar_modelo(self):
        engine, local, _ = criar_engine()
        engine.selecionar_modelo_local("qwen3:1.7b")
        engine.definir_pensamento_local(False)
        self.assertIs(local.pensar, False)
        self.assertIs(engine.status()["pensamento"], False)

    def test_nome_invalido_nao_mexe_no_pensamento(self):
        engine, local, _ = criar_engine()
        engine.definir_pensamento_local(False)
        self.assertFalse(engine.selecionar_modelo_local("../x"))
        self.assertIs(local._pensar_sessao, False)

    def test_escolha_nunca_e_gravada_na_classe(self):
        engine, local, _ = criar_engine()
        engine.selecionar_modelo_local("gemma3:1b")
        engine.definir_pensamento_local(True)
        self.assertIsNone(OllamaProvider._pensar_sessao)
        self.assertEqual(OllamaProvider._sem_pensamento, frozenset())


class TestModeloSemPensamento(unittest.TestCase):
    def test_recusa_do_modelo_tenta_de_novo_sem_think_e_sem_aviso(self):
        prov = provedor("llama3.2:3b")
        prov.definir_pensar(True)
        prov.cliente.chat.side_effect = [
            ollama.ResponseError(RECUSA_DO_MODELO, 400),
            {"message": {"content": "Resposta."}},
        ]
        self.assertEqual(prov.gerar_resposta("oi"), "Resposta.")
        self.assertEqual(prov.cliente.chat.call_count, 2)
        primeira, segunda = prov.cliente.chat.call_args_list
        self.assertIs(primeira.kwargs["think"], True)
        self.assertNotIn("think", segunda.kwargs)

    def test_depois_da_recusa_o_modelo_fica_desligado_e_nao_repete_a_falha(self):
        prov = provedor("llama3.2:3b")
        prov.definir_pensar(True)
        prov.cliente.chat.side_effect = [
            ollama.ResponseError(RECUSA_DO_MODELO, 400),
            {"message": {"content": "A"}},
            {"message": {"content": "B"}},
        ]
        prov.gerar_resposta("1")
        self.assertIs(prov.pensar, False)
        self.assertIs(prov.status()["pensamento"], False)
        prov.gerar_resposta("2")
        self.assertEqual(prov.cliente.chat.call_count, 3)
        self.assertIs(prov.cliente.chat.call_args.kwargs["think"], False)

    def test_so_tenta_uma_vez(self):
        prov = provedor("gemma3:1b")
        prov.cliente.chat.side_effect = [
            ollama.ResponseError(RECUSA_DO_MODELO, 400),
            ollama.ResponseError(RECUSA_DO_MODELO, 400),
        ]
        with self.assertRaises(ErroProvedor) as ctx:
            prov.gerar_resposta("oi")
        self.assertEqual(prov.cliente.chat.call_count, 2)
        self.assertNotIn("Atualize o Ollama", str(ctx.exception))

    def test_servidor_antigo_continua_mostrando_o_aviso_sem_nova_tentativa(self):
        prov = provedor("qwen3:1.7b")
        prov.cliente.chat.side_effect = ollama.ResponseError(RECUSA_SERVIDOR_ANTIGO, 400)
        with self.assertRaises(ErroProvedor) as ctx:
            prov.gerar_resposta("oi")
        self.assertIn("Atualize o Ollama", str(ctx.exception))
        self.assertEqual(prov.cliente.chat.call_count, 1)
        self.assertEqual(prov._sem_pensamento, frozenset())

    def test_outros_erros_400_e_500_nao_disparam_a_nova_tentativa(self):
        for codigo, texto in [(400, "modelo ruim"), (500, RECUSA_DO_MODELO)]:
            with self.subTest(codigo=codigo):
                prov = provedor("llama3.2:3b")
                prov.cliente.chat.side_effect = ollama.ResponseError(texto, codigo)
                with self.assertRaises(ErroProvedor):
                    prov.gerar_resposta("oi")
                self.assertEqual(prov.cliente.chat.call_count, 1)

    def test_biblioteca_antiga_continua_mostrando_o_aviso(self):
        prov = provedor("qwen3:1.7b")
        prov.cliente.chat.side_effect = TypeError("unexpected keyword argument 'think'")
        with self.assertRaises(ErroProvedor) as ctx:
            prov.gerar_resposta("oi")
        self.assertIn("Atualize o Ollama", str(ctx.exception))

    def test_trocar_de_modelo_nao_herda_a_recusa(self):
        engine, local, _ = criar_engine()
        engine.selecionar_modelo_local("llama3.2:3b")
        local.cliente.chat.side_effect = [
            ollama.ResponseError(RECUSA_DO_MODELO, 400),
            {"message": {"content": "ok"}},
        ]
        local.gerar_resposta("oi")
        engine.selecionar_modelo_local("qwen3:1.7b")
        self.assertIs(local.pensar, True)


class TestSemMudancas(unittest.TestCase):
    def test_analise_de_fontes_continua_com_a_propria_configuracao(self):
        for nome in ["gemma3:1b", "qwen3:1.7b", "llama3.2:3b"]:
            with self.subTest(modelo=nome):
                prov = provedor(nome)
                prov.definir_pensar(True)
                prov.gerar_analise("prompt")
                self.assertIs(
                    prov.cliente.chat.call_args.kwargs["think"],
                    ai_engine.OLLAMA_PENSAR_ANALISE,
                )

    def test_status_e_provedores_mostram_o_pensamento_efetivo(self):
        engine, local, _ = criar_engine()
        engine.selecionar_modelo_local("gemma3:1b")
        self.assertIs(engine.status_todos()["local"]["pensamento"], False)
        with patch("builtins.print") as imprimir:
            main.mostrar_status(engine)
        saida = "\n".join(str(c.args[0]) for c in imprimir.call_args_list if c.args)
        self.assertIn("Pensamento: desligado", saida)


if __name__ == "__main__":
    unittest.main()
