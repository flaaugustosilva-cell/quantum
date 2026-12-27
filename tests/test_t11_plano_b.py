"""T11, etapa 1: plano B entre nuvens (Ollama Cloud <-> Groq). Sem internet."""

import os
import tempfile
import unittest
from unittest.mock import Mock, patch

import httpx
import ollama

import main
from tests import entradas_aprovando_envios
import tests  # noqa: F401 — garante isolamento de dados/ mesmo rodando por caminho de arquivo
from ai_engine import (
    AIEngine,
    ErroProvedor,
    GroqProvider,
    OllamaNuvemProvider,
    RESERVA_DE,
    erro_http_aciona_plano_b,
)
from memory import Memory

AVISO_PLANO_B = "Um aviso sobre o Plano B (só desta vez nesta sessão): se a nuvem que estou usando falhar"
OK = '{"status":"ok","resumo":"Tudo certo.","problemas":[]}'


def resposta_http(codigo, corpo=None):
    resposta = Mock()
    resposta.status_code = codigo
    resposta.json.return_value = corpo or {}
    return resposta


class ComChaves(unittest.TestCase):
    def setUp(self):
        valores = {"OLLAMA_API_KEY": "chave-ollama-teste", "GROQ_API_KEY": "chave-groq-teste"}
        anteriores = {k: os.environ.get(k) for k in valores}
        os.environ.update(valores)

        def restaurar():
            for chave, valor in anteriores.items():
                if valor is None:
                    os.environ.pop(chave, None)
                else:
                    os.environ[chave] = valor

        self.addCleanup(restaurar)


# ------------------------------------------------------------
# ai_engine: quais erros acionam o plano B
# ------------------------------------------------------------

class TestErrosTemporarios(ComChaves):
    def test_regra_dos_codigos_http(self):
        for codigo in (402, 429, 500, 502, 503, 504):
            with self.subTest(codigo=codigo):
                self.assertTrue(erro_http_aciona_plano_b(codigo))
        for codigo in (400, 401, 403, 404, 413, None, "429"):
            with self.subTest(codigo=codigo):
                self.assertFalse(erro_http_aciona_plano_b(codigo))

    def test_ollama_cloud_marca_falhas_temporarias(self):
        casos = {402: True, 429: True, 503: True, 401: False, 404: False}
        for codigo, esperado in casos.items():
            with self.subTest(codigo=codigo):
                cliente = Mock()
                cliente.chat.side_effect = ollama.ResponseError("x", codigo)
                with self.assertRaises(ErroProvedor) as ctx:
                    OllamaNuvemProvider(cliente=cliente).gerar_resposta("oi")
                self.assertEqual(ctx.exception.temporario, esperado)

    def test_ollama_cloud_demora_e_temporaria_e_sem_conexao_nao(self):
        cliente = Mock()
        cliente.chat.side_effect = httpx.ReadTimeout("lento")
        with self.assertRaises(ErroProvedor) as ctx:
            OllamaNuvemProvider(cliente=cliente).gerar_resposta("oi")
        self.assertTrue(ctx.exception.temporario)

        cliente.chat.side_effect = httpx.ConnectError("sem internet")
        with self.assertRaises(ErroProvedor) as ctx:
            OllamaNuvemProvider(cliente=cliente).gerar_resposta("oi")
        self.assertFalse(ctx.exception.temporario)

    def test_groq_marca_falhas_temporarias(self):
        casos = {402: True, 429: True, 500: True, 503: True,
                 401: False, 404: False, 413: False}
        for codigo, esperado in casos.items():
            with self.subTest(codigo=codigo):
                post = Mock(return_value=resposta_http(codigo))
                with self.assertRaises(ErroProvedor) as ctx:
                    GroqProvider(post=post).gerar_resposta("oi")
                self.assertEqual(ctx.exception.temporario, esperado)

    def test_groq_402_tem_mensagem_propria(self):
        post = Mock(return_value=resposta_http(402))
        with self.assertRaises(ErroProvedor) as ctx:
            GroqProvider(post=post).gerar_resposta("oi")
        self.assertIn("HTTP 402", str(ctx.exception))

    def test_groq_demora_e_temporaria(self):
        post = Mock(side_effect=httpx.ReadTimeout("lento"))
        with self.assertRaises(ErroProvedor) as ctx:
            GroqProvider(post=post).gerar_resposta("oi")
        self.assertTrue(ctx.exception.temporario)

    def test_erro_comum_continua_nao_temporario(self):
        self.assertFalse(ErroProvedor("qualquer").temporario)


# ------------------------------------------------------------
# ai_engine: quem é a reserva
# ------------------------------------------------------------

def provedor_falso(nome, resposta="Resposta.", ativo=True):
    provedor = Mock()
    provedor.gerar_resposta.return_value = resposta
    provedor.status.return_value = {
        "ativo": ativo, "provedor": nome, "modelo": "m", "motivo": "Ok",
    }
    return provedor


def engine_falso(atual="ollama_nuvem", groq_ativo=True):
    engine = AIEngine.__new__(AIEngine)
    engine.provedores = {
        "local": provedor_falso("Ollama", "Resposta local."),
        "ollama_nuvem": provedor_falso("Ollama Cloud", "Resposta do Ollama Cloud."),
        "groq": provedor_falso("Groq", "Resposta do Groq.", ativo=groq_ativo),
    }
    engine.provedor_atual = atual
    return engine


class TestReserva(unittest.TestCase):
    def test_reservas_sao_as_duas_nuvens_e_nunca_o_local(self):
        self.assertEqual(RESERVA_DE, {"ollama_nuvem": "groq", "groq": "ollama_nuvem"})
        self.assertNotIn("local", RESERVA_DE)
        self.assertNotIn("local", RESERVA_DE.values())

    def test_reserva_para(self):
        engine = engine_falso()
        self.assertEqual(engine.reserva_para("ollama_nuvem"), "groq")
        self.assertEqual(engine.reserva_para("groq"), "ollama_nuvem")
        self.assertIsNone(engine.reserva_para("local"))
        self.assertIsNone(engine.reserva_para("tavily"))
        self.assertIsNone(engine.reserva_para(None))

    def test_reserva_sem_chave_nao_e_usada(self):
        engine = engine_falso(groq_ativo=False)
        self.assertIsNone(engine.reserva_para("ollama_nuvem"))

    def test_gerar_resposta_em_recusa_o_modo_local(self):
        engine = engine_falso()
        for nome in ("local", "tavily", "gemini"):
            with self.subTest(nome=nome):
                with self.assertRaises(ErroProvedor):
                    engine.gerar_resposta_em(nome, "contexto")
        engine.provedores["local"].gerar_resposta.assert_not_called()

    def test_gerar_resposta_em_nao_troca_o_modo(self):
        engine = engine_falso("ollama_nuvem")
        self.assertEqual(engine.gerar_resposta_em("groq", "c"), "Resposta do Groq.")
        self.assertEqual(engine.provedor_atual, "ollama_nuvem")


# ------------------------------------------------------------
# main.py: fluxo completo com memória real em pasta temporária
# ------------------------------------------------------------

class TestPlanoBNoMain(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.caminho = os.path.join(pasta.name, "memoria.jsonl")
        self.fatos = {"usuario": {}, "quantum": {"nome": "QUANTUM"}}
        self.engine = engine_falso("ollama_nuvem")
        self.nuvem = self.engine.provedores["ollama_nuvem"]
        self.groq = self.engine.provedores["groq"]
        self.local = self.engine.provedores["local"]
        self.saidas = []

    def falha(self, provedor, temporario=True, mensagem="Limite (HTTP 429)."):
        provedor.gerar_resposta.side_effect = ErroProvedor(
            mensagem, temporario=temporario
        )

    def rodar(self, entradas, historico=()):
        memoria_inicial = Memory(self.caminho)
        for registro in historico:
            memoria_inicial.adicionar(**registro)
        with (
            patch.object(main, "Memory", side_effect=lambda: Memory(self.caminho)),
            patch.object(main, "AIEngine", return_value=self.engine),
            patch.object(main, "carregar_fatos", return_value=self.fatos),
            patch.object(main, "salvar_fatos"),
            patch("builtins.input", side_effect=entradas_aprovando_envios([*entradas, "sair"])),
            patch("builtins.print", side_effect=lambda *a, **k: self.saidas.append(" ".join(map(str, a)))),
        ):
            main.main()
        return "\n".join(self.saidas)

    def gravado(self):
        memoria = Memory(self.caminho)
        memoria.carregar()
        return memoria.mensagens

    # --- caminho feliz -------------------------------------------------

    def test_ollama_cloud_falha_e_groq_responde(self):
        self.falha(self.nuvem)
        saida = self.rodar(["O que é um próton?"])
        self.groq.gerar_resposta.assert_called_once()
        self.assertIn("QUANTUM: Resposta do Groq.", saida)
        self.assertIn("Respondida pelo Groq (plano B)", saida)
        self.assertIn("Resposta não verificada", saida)
        self.assertIn("Sem verificação", saida)
        self.assertNotIn("Verificada pelo", saida)

    def test_groq_falha_e_ollama_cloud_responde(self):
        self.engine.provedor_atual = "groq"
        self.falha(self.groq)
        saida = self.rodar(["O que é um próton?"])
        self.assertIn("QUANTUM: Resposta do Ollama Cloud.", saida)
        self.assertIn("Respondida pelo Ollama Cloud (plano B)", saida)

    def test_grava_com_o_provider_de_quem_respondeu(self):
        self.falha(self.nuvem)
        self.rodar(["Pergunta X."])
        registros = self.gravado()
        self.assertEqual(len(registros), 2)
        self.assertEqual({r["provider"] for r in registros}, {"groq"})
        resposta = [r for r in registros if r["role"] == "quantum"][0]
        self.assertEqual(resposta["verificacao"], "nao_verificada")

    def test_verificador_que_falhou_nao_recebe_nada(self):
        # A resposta do Groq seria verificada pelo Ollama Cloud, que acabou
        # de falhar: ele só recebeu a pergunta original, nada mais.
        self.falha(self.nuvem)
        self.rodar(["Pergunta X."])
        self.assertEqual(self.nuvem.gerar_resposta.call_count, 1)

    def test_plano_b_vale_so_para_aquela_resposta(self):
        respostas = iter([ErroProvedor("429", temporario=True), "Segunda do Ollama Cloud."])

        def gerar(contexto):
            item = next(respostas)
            if isinstance(item, Exception):
                raise item
            return item

        self.nuvem.gerar_resposta.side_effect = gerar
        self.groq.gerar_resposta.side_effect = ["Resposta do Groq.", OK]
        saida = self.rodar(["Primeira?", "Segunda?"])
        self.assertEqual(self.engine.provedor_atual, "ollama_nuvem")
        self.assertIn("QUANTUM: Segunda do Ollama Cloud.", saida)
        # Groq: 1 resposta (plano B) + 1 verificação da segunda resposta.
        self.assertEqual(self.groq.gerar_resposta.call_count, 2)

    # --- privacidade -----------------------------------------------------

    def test_reserva_recebe_so_a_pergunta_e_o_que_nasceu_nela(self):
        self.fatos = {
            "usuario": {"nome": "Nuvia Reis"},
            "quantum": {"nome": "QUANTUM"},
            "_origem_privacidade": {"usuario.nome": "ollama_nuvem"},
        }
        historico = [
            {"role": "user", "content": "SEGREDO-NUVEM", "provider": "ollama_nuvem", "producer": "usuario"},
            {"role": "quantum", "content": "RESPOSTA-NUVEM", "provider": "ollama_nuvem", "producer": "quantum"},
            {"role": "user", "content": "SEGREDO-LOCAL", "provider": "local", "producer": "usuario"},
            {"role": "user", "content": "CONVERSA-GROQ", "provider": "groq", "producer": "usuario"},
        ]
        self.falha(self.nuvem)
        self.rodar(["Pergunta PLANO-B."], historico=historico)
        enviado = self.groq.gerar_resposta.call_args.args[0]
        self.assertIn("Pergunta PLANO-B.", enviado)
        self.assertIn("CONVERSA-GROQ", enviado)  # nasceu no Groq: pode
        for proibido in ("SEGREDO-NUVEM", "RESPOSTA-NUVEM", "SEGREDO-LOCAL", "Nuvia Reis"):
            with self.subTest(proibido=proibido):
                self.assertNotIn(proibido, enviado)

    def test_modo_local_nunca_usa_o_plano_b(self):
        self.engine.provedor_atual = "local"
        self.falha(self.local, temporario=True)
        saida = self.rodar(["Pergunta local?"])
        self.groq.gerar_resposta.assert_not_called()
        self.nuvem.gerar_resposta.assert_not_called()
        self.assertNotIn("Plano B", saida)
        self.assertEqual(self.gravado(), [])

    def test_verificacao_desligada_desliga_o_plano_b(self):
        self.falha(self.nuvem)
        saida = self.rodar(["verificar desligado", "Pergunta?"])
        self.groq.gerar_resposta.assert_not_called()
        self.assertIn("Não usei o Plano B porque a verificação está desligada", saida)
        self.assertEqual(self.gravado(), [])

    def test_pergunta_com_o_nome_nao_vai_a_reserva(self):
        self.fatos = {"usuario": {"nome": "Flavio"}, "quantum": {"nome": "QUANTUM"}}
        self.falha(self.nuvem)
        saida = self.rodar(["Explique átomos para o Flavio."])
        self.groq.gerar_resposta.assert_not_called()
        self.assertIn("Não usei o Plano B porque a pergunta tem seu nome ou um fato seu", saida)

    def test_pergunta_com_dado_sensivel_da_p1_nao_vai_a_reserva(self):
        # P3: o Plano B usa a mesma regra da verificação cruzada (B5 + P1).
        casos = (
            ("Explique átomos para 123.456.789-09.", "um número com formato de CPF", "123.456.789-09"),
            ("Explique átomos e escreva para ana@exemplo.com.", "um endereço de e-mail", "ana@exemplo.com"),
        )
        for pergunta, motivo, dado in casos:
            with self.subTest(pergunta=pergunta):
                self.saidas = []
                self.groq.gerar_resposta.reset_mock()
                self.falha(self.nuvem)
                saida = self.rodar([pergunta])
                self.groq.gerar_resposta.assert_not_called()
                self.assertIn(f"Não usei o Plano B porque a pergunta parece ter {motivo}", saida)
                self.assertNotIn(dado, saida.split("Não usei o Plano B")[1])

    def test_erro_que_nao_e_temporario_nao_aciona(self):
        self.falha(self.nuvem, temporario=False, mensagem="Chave recusada (HTTP 401).")
        saida = self.rodar(["Pergunta?"])
        self.groq.gerar_resposta.assert_not_called()
        self.assertNotIn("Plano B", saida)
        self.assertIn("Chave recusada (HTTP 401).", saida)

    def test_reserva_sem_chave_avisa_e_nao_envia(self):
        self.groq.status.return_value = {
            "ativo": False, "provedor": "Groq", "modelo": "m", "motivo": "sem chave",
        }
        self.falha(self.nuvem)
        saida = self.rodar(["Pergunta?"])
        self.groq.gerar_resposta.assert_not_called()
        self.assertIn("o outro serviço de nuvem não está configurado", saida)

    def test_plano_b_desligado_no_codigo(self):
        self.falha(self.nuvem)
        with patch.object(main.caminho_modelo, "PLANO_B_LIGADO", False):
            saida = self.rodar(["Pergunta?"])
        self.groq.gerar_resposta.assert_not_called()
        self.assertNotIn("Plano B", saida)

    # --- avisos ----------------------------------------------------------

    def test_aviso_uma_vez_por_sessao_e_antes_do_primeiro_envio(self):
        momento_do_envio = []
        self.groq.gerar_resposta.side_effect = lambda c: (
            momento_do_envio.append(len(self.saidas)) or "Resposta do Groq."
        )
        self.falha(self.nuvem)
        saida = self.rodar(["Primeira?", "Segunda?"])
        self.assertEqual(saida.count(AVISO_PLANO_B), 1)
        self.assertEqual(saida.count("↪ Plano B: proponho enviar só esta pergunta ao Groq"), 2)
        antes_do_envio = "\n".join(self.saidas[: momento_do_envio[0]])
        self.assertIn(AVISO_PLANO_B, antes_do_envio)
        self.assertIn("proponho enviar só esta pergunta ao Groq", antes_do_envio)

    def test_erro_original_aparece(self):
        self.falha(self.nuvem, mensagem="Limite de uso do Ollama Cloud atingido (HTTP 429).")
        saida = self.rodar(["Pergunta?"])
        self.assertIn("Limite de uso do Ollama Cloud atingido (HTTP 429).", saida)

    # --- falhas no plano B ----------------------------------------------

    def test_reserva_tambem_falha_e_nada_e_gravado(self):
        self.falha(self.nuvem)
        self.groq.gerar_resposta.side_effect = ErroProvedor("Groq fora (HTTP 503).", temporario=True)
        saida = self.rodar(["Pergunta?"])
        self.assertIn("O plano B também falhou: Groq fora (HTTP 503).", saida)
        self.assertEqual(self.groq.gerar_resposta.call_count, 1)  # sem ping-pong
        self.assertEqual(self.nuvem.gerar_resposta.call_count, 1)
        self.assertEqual(self.gravado(), [])

    def test_ctrl_c_no_plano_b_volta_ao_prompt_sem_gravar(self):
        self.falha(self.nuvem)
        self.groq.gerar_resposta.side_effect = KeyboardInterrupt
        saida = self.rodar(["Pergunta?"])
        self.assertIn("Resposta interrompida.", saida)
        self.assertEqual(self.gravado(), [])


if __name__ == "__main__":
    unittest.main()
