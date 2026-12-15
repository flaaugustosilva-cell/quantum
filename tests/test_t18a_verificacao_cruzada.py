"""T18a: verificação cruzada (Ollama Cloud <-> Groq). Sem internet."""

import os
import unittest
from unittest.mock import Mock, patch

import main
from tests import entradas_aprovando_envios
from ai_engine import AIEngine, GroqProvider
from tests.test_main_verifier import MemoriaFake
from verifier import montar_prompt_verificacao

OK = '{"status":"ok","resumo":"Tudo certo.","problemas":[]}'


def rodar(entradas, provedor_inicial="local", historico=None, fatos=None,
          resposta="Resposta do modelo.", engine=None):
    memoria = MemoriaFake(historico or [])
    if engine is None:
        engine = Mock()
        engine.provedor_atual = provedor_inicial
        engine.status.return_value = {
            "provedor": "X", "modelo": "m", "ativo": True, "motivo": "Ok",
        }
        engine.status_todos.return_value = {}

        def selecionar(nome):
            engine.provedor_atual = nome
            return True

        engine.selecionar_provedor.side_effect = selecionar
        engine.gerar_resposta.return_value = resposta
        engine.verificar_com_outra_nuvem.return_value = OK
    with (
        patch.object(main, "Memory", return_value=memoria),
        patch.object(main, "AIEngine", return_value=engine),
        patch.object(main, "carregar_fatos", return_value=fatos or {
            "usuario": {}, "quantum": {"nome": "QUANTUM"},
        }),
        # Nunca grava os fatos reais: "Meu nome é…" num teste chamaria salvar_fatos.
        patch.object(main, "salvar_fatos"),
        patch("builtins.input", side_effect=entradas_aprovando_envios(list(entradas) + ["sair"])),
        patch("builtins.print") as impressao,
    ):
        main.main()
    saida = "\n".join(
        " ".join(str(a) for a in c.args) for c in impressao.call_args_list
    )
    return memoria, engine, saida


class TestAviso(unittest.TestCase):
    def test_aviso_aparece_uma_vez_por_provedor_e_antes_do_envio(self):
        _, engine, saida = rodar(
            ["usar groq", "Pergunta 1?", "Pergunta 2?", "usar nuvem", "usar groq"]
        )
        self.assertEqual(saida.count("também são enviadas ao Ollama Cloud"), 1)
        self.assertEqual(saida.count("também são enviadas ao Groq"), 1)
        # Aviso do Groq veio antes da primeira resposta.
        self.assertLess(
            saida.index("também são enviadas ao Ollama Cloud"),
            saida.index("QUANTUM: Resposta do modelo."),
        )
        self.assertEqual(engine.verificar_com_outra_nuvem.call_count, 2)

    def test_modo_local_nao_avisa_nem_verifica(self):
        _, engine, saida = rodar(["usar local", "Pergunta?"])
        self.assertNotIn("também são enviadas", saida)
        engine.verificar_com_outra_nuvem.assert_not_called()
        self.assertIn("Resposta não verificada", saida)


class TestRotulos(unittest.TestCase):
    def test_groq_e_verificado_pelo_ollama_cloud(self):
        _, _, saida = rodar(["usar groq", "Pergunta?"])
        self.assertIn("Verificada pelo Ollama Cloud", saida)

    def test_ollama_cloud_e_verificado_pelo_groq(self):
        _, _, saida = rodar(["usar nuvem", "Pergunta?"])
        self.assertIn("Verificada pelo Groq", saida)

    def test_comandos_gemini_e_mistral_foram_removidos(self):
        # "usar <palavra>" desconhecido: aviso, sem modelo e sem memória.
        for modo in ("usar gemini", "usar mistral"):
            memoria, engine, saida = rodar([modo])
            engine.gerar_resposta.assert_not_called()
            engine.verificar_com_outra_nuvem.assert_not_called()
            self.assertIn(
                "Não conheço esse provedor. Você pode usar: 'usar local', 'usar nuvem' ou 'usar groq'.",
                saida,
            )
            self.assertNotIn("agora estou usando", saida)
            self.assertEqual(memoria.mensagens, [])

    def test_frases_normais_com_usar_continuam_indo_ao_modelo(self):
        for frase in ("usar o microscópio", "usar?", "Usar gemini?"):
            _, engine, saida = rodar([frase])
            engine.gerar_resposta.assert_called_once()
            self.assertNotIn("Não conheço esse provedor", saida)


class TestCtrlC(unittest.TestCase):
    def test_ctrl_c_na_resposta_volta_ao_prompt_sem_gravar(self):
        engine = Mock()
        engine.provedor_atual = "local"
        engine.status.return_value = {
            "provedor": "X", "modelo": "m", "ativo": True, "motivo": "Ok",
        }
        engine.gerar_resposta.side_effect = KeyboardInterrupt
        memoria, _, saida = rodar(["Pergunta?"], engine=engine)
        self.assertIn("Resposta interrompida.", saida)
        self.assertEqual(memoria.mensagens, [])

    def test_ctrl_c_na_verificacao_mantem_a_resposta_como_nao_verificada(self):
        # A resposta já foi gerada: interromper só a verificação não a joga
        # fora. Ela aparece, marcada como não verificada, e fica na conversa.
        engine = Mock()
        engine.provedor_atual = "ollama_nuvem"
        engine.status.return_value = {
            "provedor": "X", "modelo": "m", "ativo": True, "motivo": "Ok",
        }
        engine.gerar_resposta.return_value = "Resposta."
        engine.verificar_com_outra_nuvem.side_effect = KeyboardInterrupt
        memoria, _, saida = rodar(["Pergunta?"], engine=engine)
        self.assertIn("QUANTUM: Resposta.", saida)
        self.assertIn("Resposta não verificada", saida)
        self.assertIn("Verificação interrompida", saida)
        self.assertNotIn("Verificada pelo", saida)
        self.assertNotIn("Resposta interrompida.", saida)
        respostas = [m for m in memoria.mensagens if m["role"] == "quantum"]
        self.assertEqual(len(respostas), 1)
        self.assertEqual(respostas[0]["content"], "Resposta.")
        self.assertEqual(respostas[0]["verificacao"], "nao_verificada")

    def test_ctrl_c_no_prompt_continua_encerrando(self):
        with (
            patch.object(main, "Memory"),
            patch.object(main, "AIEngine"),
            patch.object(main, "carregar_fatos", return_value={"usuario": {}, "quantum": {}}),
            patch("builtins.input", side_effect=KeyboardInterrupt),
            patch("builtins.print") as impressao,
        ):
            main.main()
        saida = " ".join(str(a) for c in impressao.call_args_list for a in c.args)
        self.assertIn("QUANTUM encerrado.", saida)


class TestPrivacidadeProvedoresRemovidos(unittest.TestCase):
    def test_registros_gemini_e_mistral_nao_vao_a_groq_nem_ollama_nuvem(self):
        memoria = MemoriaFake([])
        for prov in ("gemini", "mistral"):
            memoria.adicionar("user", f"SEGREDO-{prov}", provider=prov, producer="usuario")
        fatos = {"usuario": {"nome": "NOME-ANTIGO"}, "quantum": {"nome": "QUANTUM"},
                 main.FACTS_PRIVACY_ORIGIN_KEY: {"usuario.nome": "gemini"}}
        for destino in ("groq", "ollama_nuvem"):
            ctx = main.preparar_contexto("Oi", fatos, memoria, provedor=destino)
            self.assertNotIn("SEGREDO", ctx)
            self.assertNotIn("NOME-ANTIGO", ctx)


class TestLigarDesligar(unittest.TestCase):
    def test_desligado_nao_envia_nada_e_ligado_volta(self):
        memoria, engine, saida = rodar([
            "usar groq", "verificar desligado", "Pergunta A?",
            "verificar ligado", "Pergunta B?",
        ])
        self.assertEqual(engine.verificar_com_outra_nuvem.call_count, 1)
        prompt = engine.verificar_com_outra_nuvem.call_args.args[0]
        self.assertIn("Pergunta B?", prompt)
        self.assertNotIn("Pergunta A?", prompt)
        self.assertIn("nada será enviado a outra nuvem", saida)
        respostas = [m for m in memoria.mensagens if m["role"] == "quantum"]
        self.assertEqual(respostas[0]["verificacao"], "nao_verificada")
        self.assertEqual(respostas[1]["verificacao"], "ok")

    def test_ligar_em_modo_nuvem_mostra_o_aviso_se_ainda_nao_foi_dado(self):
        _, _, saida = rodar([
            "verificar desligado", "usar groq", "verificar ligado",
        ])
        self.assertEqual(saida.count("também são enviadas ao Ollama Cloud"), 1)

    def test_desligado_nao_mostra_aviso_ao_entrar_na_nuvem(self):
        _, _, saida = rodar(["verificar desligado", "usar groq"])
        self.assertNotIn("também são enviadas", saida)


class TestComandoMalDigitado(unittest.TestCase):
    def test_variacoes_de_desligar_nao_viram_pergunta(self):
        for texto in ("verificar  desligado", "verificar desligado.",
                      "VERIFICAR Desligado!", "verificar desligada"):
            _, engine, saida = rodar(["usar groq", texto, "Pergunta?"])
            engine.verificar_com_outra_nuvem.assert_not_called()
            self.assertEqual(engine.gerar_resposta.call_count, 1, texto)
            self.assertIn("nada será enviado a outra nuvem", saida)

    def test_pergunta_que_comeca_com_verificar_continua_sendo_pergunta(self):
        _, engine, _ = rodar(["usar groq", "verificar se a água ferve a 100 graus"])
        self.assertEqual(engine.gerar_resposta.call_count, 1)


class TestDadosPessoais(unittest.TestCase):
    def test_resposta_com_o_nome_nao_vai_ao_verificador(self):
        fatos = {"usuario": {"nome": "Ana Souza"}, "quantum": {"nome": "QUANTUM"}}
        memoria, engine, saida = rodar(
            ["usar groq", "Explique o próton."],
            fatos=fatos, resposta="Claro, Ana Souza! O próton tem carga +1.",
        )
        engine.verificar_com_outra_nuvem.assert_not_called()
        self.assertIn("Resposta não verificada", saida)
        self.assertEqual(memoria.mensagens[-1]["verificacao"], "nao_verificada")

    def test_pergunta_com_o_nome_nao_vai_ao_verificador(self):
        fatos = {"usuario": {"nome": "Ana Souza"}, "quantum": {}}
        _, engine, _ = rodar(
            ["usar groq", "Sou ana souza, explique o próton."], fatos=fatos,
        )
        engine.verificar_com_outra_nuvem.assert_not_called()

    def test_sem_dado_pessoal_verifica_normalmente(self):
        fatos = {"usuario": {"nome": "Ana Souza"}, "quantum": {}}
        _, engine, _ = rodar(["usar groq", "Explique o próton."], fatos=fatos)
        engine.verificar_com_outra_nuvem.assert_called_once()


class TestFalhaFechada(unittest.TestCase):
    def test_sem_estado_nada_e_enviado(self):
        engine = Mock()
        engine.provedor_atual = "groq"
        self.assertEqual(main.verificar_resposta(engine, "p", "r"), ("nao_verificada", None))
        engine.verificar_com_outra_nuvem.assert_not_called()

    def test_sem_aviso_dado_nada_e_enviado(self):
        engine = Mock()
        engine.provedor_atual = "groq"
        estado = main.EstadoVerificacao()
        r = main.verificar_resposta(engine, "p", "r", estado)
        self.assertEqual(r, ("nao_verificada", None))
        engine.verificar_com_outra_nuvem.assert_not_called()

    def test_desligada_nada_e_enviado(self):
        engine = Mock()
        engine.provedor_atual = "groq"
        estado = main.EstadoVerificacao(ligada=False)
        estado.avisados.add("groq")
        r = main.verificar_resposta(engine, "p", "r", estado)
        self.assertEqual(r, ("nao_verificada", None))
        engine.verificar_com_outra_nuvem.assert_not_called()


class TestSoPerguntaERespostaVao(unittest.TestCase):
    def test_historico_nome_e_fatos_nao_chegam_ao_verificador(self):
        historico = [
            {"role": "user", "content": "SEGREDO-HISTORICO", "provider": "groq"},
            {"role": "quantum", "content": "RESPOSTA-ANTIGA", "provider": "groq",
             "producer": "quantum", "verificacao": "ok"},
        ]
        fatos = {"usuario": {"nome": "Ana Souza", "cidade": "FATO-CIDADE"},
                 "quantum": {"nome": "QUANTUM"}}
        _, engine, _ = rodar(
            ["usar groq", "Explique o próton."],
            historico=historico, fatos=fatos, resposta="O próton tem carga +1.",
        )
        prompt = engine.verificar_com_outra_nuvem.call_args.args[0]
        self.assertEqual(
            prompt,
            montar_prompt_verificacao("Explique o próton.", "O próton tem carga +1."),
        )
        for privado in ("SEGREDO-HISTORICO", "RESPOSTA-ANTIGA", "Ana Souza", "FATO-CIDADE"):
            self.assertNotIn(privado, prompt)


class TestEnvioReal(unittest.TestCase):
    """AIEngine de verdade, com a internet simulada: o que sai pela rede."""

    def test_groq_recebe_so_o_prompt_de_verificacao_do_ollama_cloud(self):
        with patch.dict(os.environ, {"GROQ_API_KEY": "chave-groq-teste",
                                     "OLLAMA_API_KEY": "chave-ollama-teste"}):
            engine = AIEngine()
        posts = []

        def post_falso(url, headers=None, json=None, timeout=None, trust_env=True):
            posts.append((url, json))
            resposta = Mock(status_code=200)
            resposta.json.return_value = {
                "choices": [{"message": {"content": OK}}]
            }
            return resposta

        engine.provedores["groq"] = GroqProvider(post=post_falso)
        engine.provedores["groq"].api_key = "chave-groq-teste"
        engine.provedores["ollama_nuvem"].gerar_resposta = Mock(
            return_value="Resposta do Ollama."
        )
        engine.provedor_atual = "ollama_nuvem"

        memoria, _, saida = rodar(
            ["Pergunta real?"], engine=engine,
            historico=[{"role": "user", "content": "SEGREDO", "provider": "ollama_nuvem"}],
        )
        self.assertEqual(len(posts), 1)
        mensagem = posts[0][1]["messages"][0]["content"]
        self.assertEqual(len(posts[0][1]["messages"]), 1)
        self.assertEqual(
            mensagem, montar_prompt_verificacao("Pergunta real?", "Resposta do Ollama.")
        )
        self.assertNotIn("SEGREDO", mensagem)
        self.assertIn("Verificada pelo Groq", saida)


if __name__ == "__main__":
    unittest.main()
