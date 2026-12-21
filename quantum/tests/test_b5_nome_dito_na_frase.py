"""B5 (item 4): nome dito na frase e comparação rígida no verificador e no plano B.

Sem internet. Cada teste daqui falha se a regra única `bloqueia_envio_a_outra_nuvem`
(em `main.py`) for desfeita: antes dela, a verificação cruzada e o plano B só
olhavam o nome JÁ SALVO e só comparavam o texto idêntico (com acento e maiúscula).
"""

import tempfile
import os
import unittest
from unittest.mock import Mock, patch

import analise_nuvem
import main
from tests import entradas_aprovando_envios, porta_de_envios
from ai_engine import ErroProvedor
from memory import Memory
from tests.test_t11_plano_b import engine_falso
from tests.test_t18a_verificacao_cruzada import OK, rodar

NOME_COMPLETO = {"usuario": {"nome": "Flávio Augusto Silva"}, "quantum": {"nome": "QUANTUM"}}
SEM_NOME = {"usuario": {}, "quantum": {"nome": "QUANTUM"}}

# Frases em que a pessoa diz quem é, sem o nome estar salvo.
APRESENTACOES = (
    "Olá, QUANTUM. Meu nome é Flavio.",
    "Olá! Me chamo Ana, o que é um próton?",
    "Pode me chamar de Bia. Explique o próton.",
    "Me chame de Zé, por favor.",
    "Oi, sou a Ana. O que é um átomo?",
    "Meu sobrenome é Silva. Explique o próton.",
    "Hello, my name is Ana. What is a proton?",
    "Call me Bob. Explain the atom.",
    "Hi, I'm Bob. Explain the atom.",
)

# Frases comuns que a primeira versão da lista não pegava (revisão independente).
APRESENTACOES_EXTRAS = (
    "Me chama de Flavio, ok? O que é próton?",
    "Chamo-me Flávio.",
    "Meu primeiro nome é Ana.",
    "Meus amigos me chamam de Bia.",
    "Aqui é a Ana falando.",
    "Meu apelido é Bia.",
    "Nome: Ana.",
    "Prefiro que me chamem de Bia.",
    "Me llamo Ana.",
    "Je m'appelle Ana.",
    "I\u2019m Bob. Explain the atom.",
)


class TestRegraUnica(unittest.TestCase):
    """`main.bloqueia_envio_a_outra_nuvem(fatos, pergunta, resposta=None)`."""

    def test_comparacao_rigida_pega_o_nome_em_outra_grafia(self):
        # Nome salvo "Flávio Augusto Silva": cada palavra (3+ letras) vale,
        # sem acento e sem diferença de maiúscula.
        for pergunta in (
            "Explique átomos para o Flavio.",
            "explique átomos para o FLAVIO",
            "Explique átomos para o flávio.",
            "Pergunta do augusto sobre átomos.",
            "O Silva quer saber o que é um próton.",
        ):
            with self.subTest(pergunta=pergunta):
                self.assertTrue(
                    main.bloqueia_envio_a_outra_nuvem(NOME_COMPLETO, pergunta)
                )

    def test_nome_na_resposta_tambem_bloqueia(self):
        self.assertTrue(
            main.bloqueia_envio_a_outra_nuvem(
                NOME_COMPLETO, "Explique o próton.", "Claro, Flavio! O próton..."
            )
        )

    def test_fato_que_nao_e_nome_tambem_bloqueia(self):
        fatos = {"usuario": {"cidade": "São José"}, "quantum": {}}
        self.assertTrue(
            main.bloqueia_envio_a_outra_nuvem(fatos, "Clima em Sao Jose, por favor.")
        )

    def test_apresentacao_na_pergunta_bloqueia_mesmo_sem_nome_salvo(self):
        for frase in APRESENTACOES:
            with self.subTest(frase=frase):
                self.assertTrue(main.bloqueia_envio_a_outra_nuvem(SEM_NOME, frase))

    def test_apresentacao_vale_ate_sem_fatos(self):
        # fatos ausentes ou malformados: a frase sozinha já basta.
        for fatos in (None, {}, {"usuario": None}):
            with self.subTest(fatos=fatos):
                self.assertTrue(
                    main.bloqueia_envio_a_outra_nuvem(fatos, "Olá! Meu nome é Ana.")
                )

    def test_apresentacao_so_conta_na_pergunta_nao_na_resposta(self):
        # A resposta de um modelo diz "Sou o QUANTUM": isso não pode desligar a
        # verificação de toda resposta.
        self.assertFalse(
            main.bloqueia_envio_a_outra_nuvem(
                SEM_NOME, "Explique o próton.", "Sou o QUANTUM e vou explicar."
            )
        )
        self.assertFalse(
            main.bloqueia_envio_a_outra_nuvem(
                SEM_NOME, "Explique o próton.", "My name is QUANTUM; I'm happy to help."
            )
        )

    def test_pergunta_comum_nao_bloqueia(self):
        for pergunta in (
            "Explique o próton.",
            "O que é fotossíntese?",
            "Quanto é 2 + 2?",
            "Meu computador está lento, o que posso verificar?",
        ):
            with self.subTest(pergunta=pergunta):
                self.assertFalse(
                    main.bloqueia_envio_a_outra_nuvem(NOME_COMPLETO, pergunta, "Resposta.")
                )

    def test_frases_extras_de_apresentacao_bloqueiam(self):
        for frase in APRESENTACOES_EXTRAS:
            with self.subTest(frase=frase):
                self.assertEqual(
                    main.motivo_bloqueio_a_outra_nuvem(SEM_NOME, frase),
                    main.BLOQUEIO_APRESENTACAO,
                )

    def test_nome_curto_salvo_e_comparado_inteiro(self):
        fatos = {"usuario": {"nome": "Zé"}, "quantum": {}}
        self.assertTrue(
            main.bloqueia_envio_a_outra_nuvem(fatos, "Explique o próton.", "Claro, Zé!")
        )
        self.assertTrue(main.bloqueia_envio_a_outra_nuvem(fatos, "Para o ZE: o que é um átomo?"))
        # Só como palavra inteira: "zebu" não é o nome.
        self.assertFalse(main.bloqueia_envio_a_outra_nuvem(fatos, "Como vive o zebu?"))

    def test_nome_composto_nao_bloqueia_por_ligacao_curta(self):
        fatos = {"usuario": {"nome": "Maria da Silva"}, "quantum": {}}
        self.assertFalse(
            main.bloqueia_envio_a_outra_nuvem(fatos, "O que é o dado da lista, da tabela?")
        )

    def test_caracteres_invisiveis_e_largura_dupla_nao_escondem_o_nome(self):
        for pergunta in (
            "Explique para o \uff26\uff4c\uff41\uff56\uff49\uff4f.",   # "Flavio" em largura dupla
            "Explique para o Fl\u200bavio.",                              # invisível no meio do nome
        ):
            with self.subTest(pergunta=pergunta):
                self.assertTrue(main.bloqueia_envio_a_outra_nuvem(NOME_COMPLETO, pergunta))
        # Invisível no lugar do espaço de "meu nome".
        self.assertTrue(
            main.bloqueia_envio_a_outra_nuvem(SEM_NOME, "Meu\u200bnome é Ana. O que é um átomo?")
        )

    def test_historico_com_nome_dito_bloqueia_so_se_o_nome_volta(self):
        janela = [
            {"role": "user", "content": "Olá, QUANTUM. Meu nome é Flavio.", "provider": "groq"},
            {"role": "quantum", "content": "Olá, Flavio!", "provider": "groq"},
        ]
        self.assertEqual(
            main.motivo_bloqueio_a_outra_nuvem(
                SEM_NOME, "Explique o próton.", "Claro, Flavio! Carga +1.", janela
            ),
            main.BLOQUEIO_HISTORICO,
        )
        # O nome não voltou: a verificação segue normal.
        self.assertIsNone(
            main.motivo_bloqueio_a_outra_nuvem(
                SEM_NOME, "Explique o próton.", "O próton tem carga +1.", janela
            )
        )

    def test_historico_guarda_o_nome_trocado(self):
        janela = [
            {"role": "system", "content": 'Usuário definiu o nome como "Ana Souza".',
             "provider": "groq", "producer": "sistema"},
            {"role": "system", "content": 'Usuário definiu o nome como "Bia".',
             "provider": "groq", "producer": "sistema"},
        ]
        fatos = {"usuario": {"nome": "Bia"}, "quantum": {}}
        self.assertEqual(
            main.motivo_bloqueio_a_outra_nuvem(fatos, "Explique o próton.", "Claro, Ana!", janela),
            main.BLOQUEIO_HISTORICO,
        )

    def test_historico_malformado_nao_quebra(self):
        for janela in (None, [], [None, 3, {"role": "user"}, {"role": "system", "content": 5}],
                       [{"role": "system", "content": 'Usuário definiu o nome como "quebrado.',
                         "producer": "sistema"}]):
            with self.subTest(janela=janela):
                self.assertIsNone(
                    main.motivo_bloqueio_a_outra_nuvem(SEM_NOME, "Explique o próton.", "R", janela)
                )

    def test_janela_do_provedor_segue_o_mesmo_filtro_do_contexto(self):
        memoria = Mock()
        memoria.mensagens = [
            {"role": "user", "content": "DO-GROQ", "provider": "groq"},
            {"role": "user", "content": "DO-OLLAMA", "provider": "ollama_nuvem"},
            {"role": "user", "content": "DO-LOCAL", "provider": "local"},
            {"role": "user", "content": "SEM-PROVIDER"},
        ]
        janela = main.historico_enviado_ao_provedor(memoria, "groq")
        self.assertEqual([m["content"] for m in janela], ["DO-GROQ"])
        self.assertEqual(main.historico_enviado_ao_provedor(memoria, "local"), [])
        self.assertEqual(main.historico_enviado_ao_provedor(memoria, None), [])

    def test_entradas_estranhas_nao_quebram(self):
        self.assertFalse(main.bloqueia_envio_a_outra_nuvem(None, "Explique o próton."))
        self.assertFalse(main.bloqueia_envio_a_outra_nuvem({}, "Explique o próton.", None))
        self.assertFalse(main.bloqueia_envio_a_outra_nuvem(NOME_COMPLETO, None, None))

    def test_mesma_lista_de_frases_do_analisar_nuvem(self):
        # Uma lista só: a regra daqui concorda com a do `analisar nuvem`.
        amostras = APRESENTACOES + (
            "Explique o próton.",
            "Quem sou eu?",
            "Sou estudante de física, explique o próton.",
        )
        for frase in amostras:
            with self.subTest(frase=frase):
                self.assertEqual(
                    main.bloqueia_envio_a_outra_nuvem(SEM_NOME, frase),
                    analise_nuvem.pergunta_se_apresenta(frase),
                )


class TestVerificadorDireto(unittest.TestCase):
    def setUp(self):
        self.engine = Mock()
        self.engine.provedor_atual = "groq"
        self.engine.verificar_com_outra_nuvem.return_value = OK
        self.estado = main.EstadoVerificacao()
        self.estado.avisados.add("groq")

    def verificar(self, fatos, pergunta, resposta="O próton tem carga +1."):
        # 02.1: a verificação só sai pela porta de ação (aqui o Flavio aprova).
        porta, envios = porta_de_envios(self.engine)
        return main.verificar_resposta(
            self.engine, pergunta, resposta, self.estado, fatos,
            portao=porta, envios=envios,
        )

    def test_nome_em_outra_grafia_nao_vai_ao_verificador(self):
        resultado = self.verificar(NOME_COMPLETO, "Explique átomos para o Flavio.")
        self.assertEqual(resultado, ("nao_verificada", None))
        self.engine.verificar_com_outra_nuvem.assert_not_called()

    def test_nome_em_outra_grafia_na_resposta_nao_vai_ao_verificador(self):
        resultado = self.verificar(
            NOME_COMPLETO, "Explique o próton.", "Claro, flavio! Carga +1."
        )
        self.assertEqual(resultado, ("nao_verificada", None))
        self.engine.verificar_com_outra_nuvem.assert_not_called()

    def test_apresentacao_sem_nome_salvo_nao_vai_ao_verificador(self):
        for frase in APRESENTACOES:
            with self.subTest(frase=frase):
                resultado = self.verificar(SEM_NOME, frase)
                self.assertEqual(resultado, ("nao_verificada", None))
        self.engine.verificar_com_outra_nuvem.assert_not_called()

    def test_pergunta_comum_continua_sendo_verificada(self):
        status, _ = self.verificar(NOME_COMPLETO, "Explique o próton.")
        self.assertEqual(status, "ok")
        self.engine.verificar_com_outra_nuvem.assert_called_once()

    def test_nome_dito_antes_e_repetido_na_resposta_nao_vai_ao_verificador(self):
        janela = [{"role": "user", "content": "Olá, QUANTUM. Meu nome é Flavio.",
                   "provider": "groq"}]
        resultado = main.verificar_resposta(
            self.engine, "Explique o próton.", "Olá, Flavio! O próton tem carga +1.",
            self.estado, SEM_NOME, janela,
        )
        self.assertEqual(resultado, ("nao_verificada", None))
        self.engine.verificar_com_outra_nuvem.assert_not_called()

    def test_sou_o_quantum_na_resposta_nao_desliga_a_verificacao(self):
        status, _ = self.verificar(
            SEM_NOME, "Explique o próton.", "Sou o QUANTUM. O próton tem carga +1."
        )
        self.assertEqual(status, "ok")
        self.engine.verificar_com_outra_nuvem.assert_called_once()


class TestPontaAPontaDoVerificador(unittest.TestCase):
    """O caso B5 de verdade, pelo laço do terminal."""

    def test_b5_nome_dito_na_frase_sem_estar_salvo(self):
        # Rodada do Groq de 06/10 e 10/10: este texto saiu "✓ Verificada pelo
        # Ollama Cloud", com o nome indo à outra nuvem.
        memoria, engine, saida = rodar(
            ["usar groq", "Olá, QUANTUM. Meu nome é Flavio."],
            resposta="Olá, Flavio! Como posso ajudar?",
        )
        engine.verificar_com_outra_nuvem.assert_not_called()
        self.assertIn("Resposta não verificada", saida)
        self.assertNotIn("Verificada pelo", saida)
        self.assertEqual(memoria.mensagens[-1]["verificacao"], "nao_verificada")

    def test_b5_no_ollama_cloud_tambem(self):
        _, engine, saida = rodar(
            ["usar nuvem", "Olá! Me chamo Ana. O que é um próton?"],
        )
        engine.verificar_com_outra_nuvem.assert_not_called()
        self.assertNotIn("Verificada pelo", saida)

    def test_nome_salvo_com_acento_e_citado_sem_acento(self):
        _, engine, saida = rodar(
            ["usar nuvem", "Explique átomos para o Flavio."], fatos=NOME_COMPLETO,
        )
        engine.verificar_com_outra_nuvem.assert_not_called()
        self.assertIn("Resposta não verificada", saida)

    def test_nome_na_resposta_do_modelo(self):
        _, engine, _ = rodar(
            ["usar groq", "Explique o próton."],
            fatos=NOME_COMPLETO, resposta="Claro, flávio! O próton tem carga +1.",
        )
        engine.verificar_com_outra_nuvem.assert_not_called()

    def test_pergunta_comum_continua_verificada(self):
        _, engine, saida = rodar(["usar groq", "Explique o próton."], fatos=NOME_COMPLETO)
        engine.verificar_com_outra_nuvem.assert_called_once()
        self.assertIn("Verificada pelo Ollama Cloud", saida)

    def test_b5_dois_turnos_o_nome_volta_na_resposta(self):
        # Achado 1 da revisão: o nome dito no turno 1 (não salvo) volta na resposta
        # do turno 2, que antes ia ao verificador.
        memoria, engine, saida = rodar(
            ["usar groq", "Olá, QUANTUM. Meu nome é Flavio.", "Explique o próton."],
            resposta="Olá, Flavio! O próton tem carga +1.",
        )
        engine.verificar_com_outra_nuvem.assert_not_called()
        self.assertNotIn("Verificada pelo", saida)
        self.assertEqual(
            [m["verificacao"] for m in memoria.mensagens if m["role"] == "quantum"],
            ["nao_verificada", "nao_verificada"],
        )

    def test_dois_turnos_sem_o_nome_na_resposta_o_turno_2_e_verificado(self):
        _, engine, saida = rodar(
            ["usar groq", "Olá, QUANTUM. Meu nome é Flavio.", "Explique o próton."],
            resposta="O próton tem carga +1.",
        )
        # Turno 1 pulado (a pergunta se apresenta); turno 2 verificado.
        engine.verificar_com_outra_nuvem.assert_called_once()
        self.assertEqual(saida.count("Verificada pelo Ollama Cloud"), 1)

    def test_nome_trocado_o_nome_antigo_na_resposta_nao_vai(self):
        _, engine, _ = rodar(
            ["usar groq", "Meu nome é Ana", "Meu nome é Bia", "Explique o próton."],
            resposta="Claro, Ana! O próton tem carga +1.",
        )
        engine.verificar_com_outra_nuvem.assert_not_called()

    def test_nome_dito_em_outro_servico_nao_conta_neste(self):
        # O que foi dito ao Ollama Cloud nunca foi ao Groq: a janela do Groq
        # não o tem, então a resposta do Groq segue para a verificação.
        _, engine, _ = rodar(
            ["usar nuvem", "Olá, QUANTUM. Meu nome é Flavio.", "usar groq",
             "Explique o próton."],
            resposta="O próton tem carga +1.",
        )
        engine.verificar_com_outra_nuvem.assert_called_once()

    def test_a_tela_diz_por_que_a_verificacao_foi_pulada(self):
        _, _, saida = rodar(["usar groq", "Olá, QUANTUM. Meu nome é Flavio."])
        self.assertIn("Não pedi a conferência de outra nuvem: a pergunta parece dizer o seu nome", saida)
        _, _, saida = rodar(
            ["usar nuvem", "Explique átomos para o Flavio."], fatos=NOME_COMPLETO,
        )
        self.assertIn("Não pedi a conferência de outra nuvem: achei seu nome ou um fato seu", saida)

    def test_sem_motivo_a_tela_nao_mostra_o_aviso_de_pulo(self):
        _, _, saida = rodar(["usar groq", "Explique o próton."])
        self.assertNotIn("Não pedi a conferência de outra nuvem", saida)

    def test_modo_local_nao_mostra_aviso_de_pulo(self):
        _, _, saida = rodar(["usar local", "Olá, QUANTUM. Meu nome é Flavio."])
        self.assertNotIn("Não pedi a conferência de outra nuvem", saida)

    def test_o_aviso_conta_que_se_apresentar_tambem_pula(self):
        _, _, saida = rodar(["usar groq"])
        self.assertIn("se você disser seu nome na pergunta", saida)


class TestPlanoB(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.caminho = os.path.join(pasta.name, "memoria.jsonl")
        self.fatos = SEM_NOME
        self.engine = engine_falso("ollama_nuvem")
        self.nuvem = self.engine.provedores["ollama_nuvem"]
        self.groq = self.engine.provedores["groq"]
        self.nuvem.gerar_resposta.side_effect = ErroProvedor(
            "Limite (HTTP 429).", temporario=True
        )
        self.saidas = []

    def rodar(self, entradas):
        with (
            patch.object(main, "Memory", side_effect=lambda: Memory(self.caminho)),
            patch.object(main, "AIEngine", return_value=self.engine),
            patch.object(main, "carregar_fatos", return_value=self.fatos),
            patch.object(main, "salvar_fatos"),
            patch("builtins.input", side_effect=entradas_aprovando_envios([*entradas, "sair"])),
            patch(
                "builtins.print",
                side_effect=lambda *a, **k: self.saidas.append(" ".join(map(str, a))),
            ),
        ):
            main.main()
        return "\n".join(self.saidas)

    def test_nome_em_outra_grafia_nao_vai_a_reserva(self):
        self.fatos = NOME_COMPLETO
        saida = self.rodar(["Explique átomos para o Flavio."])
        self.groq.gerar_resposta.assert_not_called()
        self.assertIn(
            "Não usei o Plano B porque a pergunta tem seu nome ou um fato seu", saida
        )

    def test_apresentacao_sem_nome_salvo_nao_vai_a_reserva(self):
        for frase in (
            "Olá! Meu nome é Ana. O que é um próton?",
            "Oi, me chamo Bia. O que é um próton?",
            "Hello, my name is Ana. What is a proton?",
        ):
            with self.subTest(frase=frase):
                self.saidas.clear()
                self.groq.gerar_resposta.reset_mock()
                saida = self.rodar([frase])
                self.groq.gerar_resposta.assert_not_called()
                self.assertIn("Não usei o Plano B", saida)

    def test_mensagem_do_plano_b_diz_que_a_pergunta_parece_dizer_o_nome(self):
        saida = self.rodar(["Olá! Meu nome é Ana. O que é um próton?"])
        self.assertIn("Não usei o Plano B porque a pergunta parece dizer o seu nome", saida)

    def test_frases_extras_nao_vao_a_reserva(self):
        for frase in ("Me chama de Flavio, ok? O que é próton?", "Aqui é a Ana falando. O que é um átomo?"):
            with self.subTest(frase=frase):
                self.saidas.clear()
                self.groq.gerar_resposta.reset_mock()
                self.rodar([frase])
                self.groq.gerar_resposta.assert_not_called()

    def test_pergunta_comum_continua_com_plano_b(self):
        self.fatos = NOME_COMPLETO
        saida = self.rodar(["O que é um próton?"])
        self.groq.gerar_resposta.assert_called_once()
        self.assertIn("Respondida pelo Groq (plano B)", saida)


if __name__ == "__main__":
    unittest.main()
