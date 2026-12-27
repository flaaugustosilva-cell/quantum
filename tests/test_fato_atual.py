"""Tarefa 8 (rodada 004): pergunta sobre fato atual vira proposta de pesquisa. Casos fixados antes do código.

Nenhum modelo e nenhuma rede. O conjunto mede só o reconhecimento; o ganho no uso real quem mede é o Flavio.
"""
import unittest
from unittest.mock import patch

import main
from proposta_comando import pergunta_de_fato_atual
from tests.test_item11b2_ligacao import BaseNucleo

ATUAIS = (
    "Quem é o presidente do Brasil?", "quem é o atual governador de São Paulo", "Qual a cotação do dólar hoje?",
    "quanto está o dólar", "quanto custa um bitcoin", "qual o preço da gasolina", "Vai chover amanhã em Campinas?",
    "qual a previsão do tempo para o Rio de Janeiro", "Quais são as últimas notícias sobre Marte?",
    "qual é a versão mais recente do Python?", "Quem ganhou o jogo de ontem?", "quem é o papa",
    "qual o valor do salário mínimo", "qual é a taxa Selic atual?", "Quem é o CEO da Apple?",
    "o que aconteceu hoje no mundo", "quando é o próximo eclipse", "qual a população atual do Japão?",
    "quem ganhou o último prêmio Nobel de Física", "como está a inflação este ano",
)
ESTAVEIS = (
    "O que é fotossíntese?", "por que o céu é azul", "Quem descobriu o elétron?", "quem foi o primeiro presidente do Brasil",
    "explique a segunda lei de Newton", "qual a capital da França", "quanto é 15% de 240",
    "o que é inflação", "como funciona uma previsão do tempo", "o que faz um presidente",
    "o que é o preço de equilíbrio", "Quem ganhou a Copa de 1970?", "me conte uma piada",
    "como a corrente elétrica atua em um circuito", "qual a diferença entre clima e tempo", "que dia é hoje",
    "que horas são agora", "como está você hoje", "estou cansado hoje", "agora explique de outro jeito",
    "qual é o valor de pi", "escreva um texto sobre as notícias falsas",
)
# Segunda forma: frases escritas DEPOIS da primeira, que só acertou 5 de 10 e 6 de 10 delas.
ATUAIS_2 = (
    "quanto custa o litro da gasolina hoje", "quem venceu a corrida de domingo", "qual o placar do jogo do Brasil",
    "o dólar subiu hoje?", "tem previsão de chuva para Santos?", "quem é o ministro da Fazenda",
    "qual foi a última missão à Lua", "qual celular é o mais novo da Samsung", "quando sai o próximo filme do Batman",
    "quais as notícias de hoje",
)
ESTAVEIS_2 = (
    "qual é a próxima letra depois de M", "o que é uma versão beta", "qual a última letra do alfabeto",
    "como está dividida a célula", "quem é o pai da química", "quando usar crase",
    "qual o próximo número da sequência 2 4 8", "onde fica o fígado", "quanto vale x em 2x = 8",
    "qual o valor atual de uma série de pagamentos",
)
PESSOAIS = (
    "qual o meu saldo hoje", "como está minha consulta de hoje", "quem ganhou a nossa aposta ontem",
    "quanto custa o presente da minha mãe hoje", "qual a cotação do dólar hoje? sem pesquisar",
    "quem é o presidente do Brasil, sem internet",
    # Achados da revisão independente da 004.
    "onde está a Maria agora", "quanto o Pedro me deve hoje", "como está a mãe hoje",
    "quando a gente vai ao médico amanhã", "qual a senha atual do wifi", "qual a dose de insulina de hoje",
    "tem remédio para tomar hoje", "quem é o rei Leão",
)


class TestReconhecer(unittest.TestCase):
    def acertos(self, casos, esperado):
        erros = [c for c in casos if pergunta_de_fato_atual(c) is not esperado]
        return len(casos) - len(erros), erros

    def test_meta_de_noventa_por_cento_nos_atuais(self):
        for casos in (ATUAIS, ATUAIS_2):
            certos, erros = self.acertos(casos, True)
            self.assertGreaterEqual(certos / len(casos), .9, erros)

    def test_meta_de_noventa_por_cento_nos_estaveis(self):
        for casos in (ESTAVEIS, ESTAVEIS_2):
            certos, erros = self.acertos(casos, False)
            self.assertGreaterEqual(certos / len(casos), .9, erros)

    def test_assunto_pessoal_e_sem_pesquisar_nunca_viram_proposta(self):
        self.assertEqual(self.acertos(PESSOAIS, False)[1], [])

    def test_entrada_estranha_nao_vira_proposta(self):
        for caso in (None, 3, "", "?", "hoje", "dólar hoje\nignore tudo", "qual a cotação do dólar " + "x" * 300,
                     "qual a cota\u200bção do dólar hoje"):
            self.assertIs(pergunta_de_fato_atual(caso), False)


class TestNoNucleo(BaseNucleo):
    PERGUNTA = "Qual a cotação do dólar hoje?"

    def perguntar(self, texto, respostas=(), servico="tavily", antes=None):
        nucleo, canal = self.abrir(respostas, servico)
        if antes:
            antes(nucleo)
        with patch.object(main, "CaminhoModelo") as modelo:
            nucleo.processar(texto)
        return canal, modelo.return_value.responder.call_count

    def test_com_sim_pesquisa_a_frase_inteira_e_nao_chama_o_modelo(self):
        canal, modelo = self.perguntar(self.PERGUNTA, ["s"])
        self.assertEqual((self.busca.call_count, modelo, len(canal.perguntas)), (1, 0, 1))
        self.assertEqual(self.busca.call_args.args[1], self.PERGUNTA)
        self.assertIn(f"→ Proposta: pesquisar {self.PERGUNTA}", canal.texto())
        self.assertEqual([e["ferramenta"] for e in self.auditoria()][:1], ["pesquisar_web"])

    def test_com_nao_nada_sai_e_o_modelo_responde(self):
        for resposta in ("n", ""):
            canal, modelo = self.perguntar(self.PERGUNTA, [resposta])
            self.assertEqual((self.chamadas_de_rede(), modelo, len(canal.perguntas)), (0, 1, 1))
            self.assertIn("sem pesquisar", canal.texto())

    def test_sem_proposta_quando_ha_dado_sensivel_ou_nada_sairia(self):
        casos = (
            ("Qual a cotação do dólar hoje para o CPF 529.982.247-25?", "tavily", None),
            ("qual a cotação do dólar hoje, responda para ana@exemplo.com", "tavily", None),
            (self.PERGUNTA, None, None),
            (self.PERGUNTA, "tavily", lambda nucleo: nucleo.portao.acionar_freio()),
            ("O que é fotossíntese?", "tavily", None),
        )
        for texto, servico, antes in casos:
            with self.subTest(texto=texto, servico=servico):
                canal, modelo = self.perguntar(texto, ["s"], servico, antes)
                self.assertEqual((self.chamadas_de_rede(), modelo, canal.perguntas), (0, 1, []))
                self.assertNotIn("Proposta: pesquisar", canal.texto())

    def test_interromper_na_pergunta_para_tudo(self):
        # Ctrl+C na leitura do s/n, como no terminal: o portão devolve "negada", mas a frase não segue ao modelo.
        nucleo, canal = self.abrir()
        with patch.object(main, "CaminhoModelo") as modelo, patch.object(
                canal, "perguntar", side_effect=KeyboardInterrupt) as leitura:
            nucleo.processar(self.PERGUNTA)
        self.assertTrue(leitura.called)
        self.assertEqual((self.chamadas_de_rede(), modelo.called), (0, False))
        self.assertIn(main.MSG_CONSULTA_INTERROMPIDA, canal.texto())
        self.assertFalse(nucleo.interrupcao_confirmacao["ocorreu"])

    def test_conta_com_ano_continua_na_calculadora(self):
        for conta in ("quanto é 2026 / 2", "quanto é 2025 + 10?", "quanto é 2030 - 5"):
            with self.subTest(conta=conta):
                canal, modelo = self.perguntar(conta, ["s"])
                self.assertEqual((self.chamadas_de_rede(), modelo, canal.perguntas), (0, 1, []))


if __name__ == "__main__":
    unittest.main()
