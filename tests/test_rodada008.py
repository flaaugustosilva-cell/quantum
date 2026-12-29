"""Rodada 008: respostas presas à fonte. Dados fictícios; sem disco, rede ou modelo."""
import builtins
import socket
import unittest
from fractions import Fraction
from unittest.mock import patch

import revisao_fontes as R

CARRO = "Qual foi a velocidade média do carrinho?"


def fonte(id_, versao, texto, deriva=()):
    return R.Fonte(id_, versao, texto, deriva)


def com(*textos, **opcoes):
    memoria = R.Memoria(**opcoes)
    for i, texto in enumerate(textos, 1):
        memoria.registrar(fonte(f"F{i}", 1, texto))
    return memoria


V1 = "O carrinho percorreu 120 metros em 20 segundos."
V2 = "O carrinho percorreu 100 metros em 20 segundos."
CICLISTA = "O ciclista percorreu 1 km em 4 min."


class TestCorrecao(unittest.TestCase):
    def test_corrigir_supera_recalcula_explica_e_preserva(self):
        m = com(V1, CICLISTA)
        antes = m.responder(CARRO)
        outra = m.responder("Qual foi a velocidade média do ciclista?")
        self.assertEqual((antes.valor, antes.fontes, antes.estado), (6, (("F1", 1),), R.INFERIDA))
        mudancas = m.registrar(fonte("F1", 2, V2))
        self.assertEqual([p for p, _, _ in mudancas], [CARRO])
        velha, nova = m.historico(CARRO)
        self.assertEqual((velha.estado, velha.valor, velha.fontes), (R.SUPERADA, 6, (("F1", 1),)))
        self.assertEqual((nova.valor, nova.fontes), (5, (("F1", 2),)))
        self.assertIn("F1 passou para a versão 2", nova.motivo_da_mudanca)
        self.assertEqual(m.historico("Qual foi a velocidade média do ciclista?"), (outra,))
        self.assertEqual(outra.valor, Fraction(25, 6))
        self.assertEqual(m.versoes("F1")[0].texto, V1)

    def test_corrigida_mais_de_uma_vez(self):
        m = com(V1)
        m.responder(CARRO)
        m.registrar(fonte("F1", 2, V2))
        m.registrar(fonte("F1", 3, "O carrinho percorreu 80 metros em 20 segundos."))
        self.assertEqual([(r.estado, r.valor) for r in m.historico(CARRO)],
                         [(R.SUPERADA, 6), (R.SUPERADA, 5), (R.INFERIDA, 4)])
        with self.assertRaises(ValueError):
            m.registrar(fonte("F1", 3, V1))

    def test_correcao_que_apaga_o_dado_deixa_sem_conclusao(self):
        m = com(V1)
        m.responder(CARRO)
        m.registrar(fonte("F1", 2, "A medida do carrinho foi retirada."))
        self.assertEqual((m.historico(CARRO)[-1].estado, m.historico(CARRO)[-1].valor), (R.DESCONHECIDA, None))

    def test_fonte_nova_que_discorda_contesta(self):
        m = com(V1)
        m.responder(CARRO)
        m.registrar(fonte("F2", 1, V2))
        self.assertEqual(m.historico(CARRO)[-1].estado, R.CONTESTADA)
        self.assertIn("Chegou uma fonte nova", m.historico(CARRO)[-1].motivo_da_mudanca)


class TestCasosDaRodada(unittest.TestCase):
    def test_sem_conclusao_quando_nao_da(self):
        casos = (
            ("tempo zero", com("O carrinho percorreu 10 m em 0 s."), CARRO, "zero"),
            ("fonte ausente", R.Memoria(), CARRO, "Não encontrei"),
            ("sem fonte e sem objeto", R.Memoria(), "Qual a velocidade média?", "Não há fonte"),
            ("dados insuficientes", com("O carrinho percorreu 10 metros."), CARRO, "Não encontrei"),
            ("pergunta ambígua", com(V1, CICLISTA), "Qual a velocidade média?", "de qual objeto"),
            ("dois objetos", com(V1, CICLISTA), "Qual a velocidade média do carrinho e do ciclista?", "mais de um"),
            ("conceito não encontrado", com(V1), "Qual foi a aceleração do carrinho?", "só responde"),
            ("outro objeto", com(V1), "Qual a velocidade média do trem?", "Não encontrei"),
            ("milhar com ponto", com("O carrinho percorreu 1.000 metros em 20 s."), CARRO, "Não encontrei"),
            ("negação", com("O carrinho não percorreu 100 m em 20 s."), CARRO, "Não encontrei"),
            ("frase hipotética", com("Se o carrinho percorreu 100 m em 20 s, ele é rápido."), CARRO, "Não encontrei"),
            ("unidade estranha", com("O carrinho percorreu 10 milhas em 20 s."), CARRO, "Não encontrei"),
        )
        for nome, memoria, pergunta, trecho in casos:
            with self.subTest(nome):
                resposta = memoria.responder(pergunta)
                self.assertEqual(resposta.estado, R.DESCONHECIDA)
                self.assertIsNone(resposta.valor)
                self.assertIn(trecho, resposta.texto)

    def test_unidades_diferentes_dao_o_mesmo_valor_e_copia_nao_corrobora(self):
        m = com(V1, "O carrinho percorreu 0,12 km em 20 s.")
        self.assertEqual((m.responder(CARRO).valor, m.responder(CARRO).estado), (6, R.CORROBORADA))
        copia = R.Memoria()
        copia.registrar(fonte("F1", 1, V1))
        copia.registrar(fonte("F2", 1, V1, ("F1",)))
        self.assertEqual(copia.responder(CARRO).estado, R.INFERIDA)

    def test_relacao_circular_termina_e_conta_uma_vez(self):
        m = R.Memoria()
        m.registrar(fonte("A", 1, V1, ("B",)))
        m.registrar(fonte("B", 1, V1, ("A",)))
        self.assertEqual(m.responder(CARRO).estado, R.INFERIDA)

    def test_objeto_mais_especifico(self):
        m = com(V1, "O carrinho azul percorreu 40 m em 20 s.")
        self.assertEqual(m.responder("velocidade média do carrinho azul?").valor, 2)

    def test_orcamento_esgotado_nao_conclui(self):
        m = com(V1, V2, orcamento=1)
        resposta = m.responder(CARRO)
        self.assertEqual((resposta.estado, resposta.valor), (R.DESCONHECIDA, None))
        self.assertIn("limite de consulta", resposta.texto)

    def test_localizador_so_ordena(self):
        esperado = com(V1, CICLISTA).responder(CARRO)

        def quebrado(pergunta, textos):
            raise RuntimeError("C:/ficticio")

        for nome, localizador in (("errado", lambda p, t: [1]), ("fora da faixa", lambda p, t: [9, -1, "x", 0]),
                                  ("mudo", lambda p, t: None)):
            with self.subTest(nome):
                self.assertEqual(com(V1, CICLISTA, localizador=localizador).responder(CARRO), esperado)
        com_defeito = com(V1, CICLISTA, localizador=quebrado).responder(CARRO)
        self.assertEqual((com_defeito.valor, com_defeito.estado), (6, R.INFERIDA))
        self.assertIn("localizador falhou", " ".join(com_defeito.limitacoes))
        self.assertNotIn("ficticio", " ".join(com_defeito.limitacoes))

    def test_palpite_do_estudante_nao_muda_nada(self):
        m = com(V1)
        resposta = m.responder(CARRO)
        for palpite in ("2400", "5", "6.000", "seis", "1/0", ""):
            self.assertNotIn("Confere com", R.conferir_palpite(resposta, palpite), palpite)
        self.assertIn("Confere com", R.conferir_palpite(resposta, " 6 m/s "))
        self.assertEqual(m.historico(CARRO), (resposta,))
        self.assertEqual(m.responder(CARRO), resposta)

    def test_demonstracao_sem_disco_nem_rede(self):
        with patch.object(builtins, "open", side_effect=AssertionError("disco")), \
                patch.object(socket.socket, "connect", side_effect=AssertionError("rede")):
            texto = R.demonstracao()
        for trecho in ("6 m/s. Fonte: F1 v1", "5 m/s. Fonte: F1 v2", "superada", "F2 v1", "fictícios"):
            self.assertIn(trecho, texto)


if __name__ == "__main__":
    unittest.main()


class TestComando(unittest.TestCase):
    def test_ensaio_fontes_so_mostra_na_tela(self):
        import main
        from tests import abrir_nucleo

        nucleo = abrir_nucleo(main.CanalColetor())
        antes = len(nucleo.fatos)
        with patch.object(main, "escrever") as saida, \
                patch.object(nucleo, "_gravar_evento_rota") as rota:
            self.assertTrue(nucleo._despachar_comando("ensaio fontes"))
        self.assertIn("5 m/s. Fonte: F1 v2", saida.call_args.args[0])
        self.assertEqual(len(nucleo.fatos), antes)
        rota.assert_not_called()

    def test_esta_no_menu_e_na_ajuda(self):
        import botoes_janela
        import comandos

        self.assertIn("ensaio fontes", comandos.texto_ajuda())
        self.assertIn("ensaio fontes", [item.comando for _, itens in botoes_janela.MENU for item in itens])


class TestClienteDaMedicao(unittest.TestCase):
    def test_medicao_do_verificador_nao_leva_a_credencial_da_nuvem(self):
        import os

        import avaliar_verificador

        with patch.dict(os.environ, {"OLLAMA_API_KEY": "chave-ficticia"}):
            motor = avaliar_verificador.EngineLocalOllama("gemma4:e2b")
        self.assertNotIn("authorization", motor.cliente._client.headers)
