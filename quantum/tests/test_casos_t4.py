"""Testes da T4: todas as frases do casos_t4.md passam pelo orquestrador."""

import os
import re
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import main
from calculator import avaliar_expressao
from orchestrator import Orchestrator
from tests.test_main_calculator import MemoriaFake


ARQUIVO_CASOS = Path(__file__).resolve().parent.parent / "casos_t4.md"

# Seção 1 — vão para a calculadora: (frase, resposta da calculadora).
CALCULADORA = [
    ("Calcule 137 * 48 + 925.", "7501"),
    ("quanto é 2+2?", "4"),
    ("Quanto é 15 * 7?", "105"),
    ("CALCULE 100 / 4.", "25.0"),
    ("calcula 25 + 37 - 12", "50"),
    ("calcule 3 ** 4", "81"),
    ("Quanto é 144 / 12?", "12.0"),
    ("calcule 50 * 3 + 10.", "160"),
    ("quanto é 1000 - 275?", "725"),
    ("Calcule (25 + 5) * 4.", "120"),
]

# Seção 1, mas a resposta esperada é "deve ser tratado como modelo".
CALCULO_NAO_SUPORTADO = [
    "Quanto é 2 elevado a 8?",
    "CALCULA 7 + 8 * 2!",
]

# Seção 2 — números que não são conta.
NAO_CALCULAR = [
    "Calcule a data da prova 25/12/2024.",
    "quanto é a gravidade na Lua?",
    "Meu telefone é 5511999998888.",
    "O CEP da minha cidade é 06000-000.",
    "Qual é a população do Brasil em 2026?",
    "A prova será no dia 15/10.",
    "Qual é a temperatura de 25 °C em Fahrenheit?",
    "O número do meu documento termina em 4827.",
    "Nasci em 2003.",
    "Quanto tempo dura uma aula de 50 minutos?",
    "A distância entre São Paulo e Campinas é de aproximadamente 100 km?",
    "O código da sala é 204.",
    # Casos difíceis.
    "Calcule 25/12/2024",
    "quanto é 2026-10-04?",
    "Quanto é 13010-100?",
]

# Seção 2, caso que só passa depois da tarefa C2.
DEPENDE_DA_C2 = "Calcule +5511999998888"

# Seção 3 — pesquisa web: (frase, consulta enviada à Tavily).
PESQUISA = [
    ("Pesquise quem é o presidente do Brasil.",
     "quem é o presidente do Brasil."),
    ("pesquisa quem é o atual presidente do Brasil",
     "quem é o atual presidente do Brasil"),
    ("Procure na internet as notícias mais recentes sobre o CERN.",
     "as notícias mais recentes sobre o CERN."),
    ("procure na internet qual é a cotação do dólar hoje.",
     "qual é a cotação do dólar hoje."),
    ("PESQUISE a previsão do tempo para São Paulo.",
     "a previsão do tempo para São Paulo."),
    ("Pesquise quando será o próximo eclipse solar.",
     "quando será o próximo eclipse solar."),
    ("Pesquisa quais foram os resultados mais recentes do LHC.",
     "quais foram os resultados mais recentes do LHC."),
    ("procure na internet a data da próxima missão Artemis.",
     "a data da próxima missão Artemis."),
    ("Pesquise as notícias de hoje sobre inteligência artificial.",
     "as notícias de hoje sobre inteligência artificial."),
    ("pesquise na web a temperatura atual em Campinas.",
     "na web a temperatura atual em Campinas."),
    ("Procure na internet informações atuais sobre a missão espacial "
     "Europa Clipper.",
     "informações atuais sobre a missão espacial Europa Clipper."),
]

# Seção 4 — não são pedido de pesquisa.
NAO_PESQUISAR = [
    "Você pesquisou isso?",
    "Minha pesquisa de TCC é sobre átomos.",
    "O que é um átomo?",
    "Explique o que é entropia.",
    "Você pode me explicar a segunda lei da termodinâmica?",
    "Eu pesquisei isso ontem.",
    "Qual é a diferença entre massa e peso?",
    "Minha pesquisa é sobre partículas elementares.",
    "Você sabe explicar como funciona um buraco negro?",
    "O que você sabe sobre os orbitais atômicos?",
    "Estou fazendo uma pesquisa sobre o efeito fotoelétrico.",
    "Você consegue explicar por que o céu é azul?",
    # Casos difíceis.
    "Pesquisa científica exige método?",
    "Pesquisa de campo é obrigatória no curso?",
    "Você pode pesquisar quem descobriu o elétron?",
]


def ler_casos_do_arquivo():
    """{número da seção: [(frase, resposta esperada), ...]} do casos_t4.md."""
    secoes = {}
    secao = None
    with open(ARQUIVO_CASOS, encoding="utf-8") as arquivo:
        for linha in arquivo:
            titulo = re.match(r"## (\d)\.", linha)
            if titulo:
                secao = int(titulo[1])
                secoes[secao] = []
                continue
            caso = re.match(r"\* `([^`]+)` → \*\*(.+?)\*\*", linha)
            if caso and secao is not None:
                secoes[secao].append((caso[1], caso[2]))
    return secoes



def sem_chave_tavily(caso):
    """Ignora a TAVILY_API_KEY do computador."""
    ambiente = patch.dict(os.environ)
    ambiente.start()
    caso.addCleanup(ambiente.stop)
    os.environ.pop("TAVILY_API_KEY", None)

class TestCasosT4NoOrquestrador(unittest.TestCase):
    def rotear(self, frase):
        engine = Mock()
        engine.gerar_resposta.return_value = "Resposta do modelo."
        calculadora = Mock(wraps=avaliar_expressao)
        pesquisador = Mock(
            return_value={
                "success": True,
                "answer": "Resultado da pesquisa.",
                "sources": [],
                "error": None,
                "query": "",
            }
        )
        orquestrador = Orchestrator(
            engine,
            calculator=calculadora,
            web_searcher=pesquisador,
        )
        resultado = orquestrador.executar(frase, "contexto")
        return resultado, engine, calculadora, pesquisador

    def test_secao_1_frases_de_calculo_vao_para_calculadora(self):
        for frase, resposta in CALCULADORA:
            with self.subTest(frase=frase):
                resultado, engine, _, pesquisador = self.rotear(frase)

                self.assertEqual(resultado["tool"], "calculator")
                self.assertEqual(resultado["answer"], resposta)
                engine.gerar_resposta.assert_not_called()
                pesquisador.assert_not_called()

    def test_secao_1_so_a_expressao_vai_para_calculadora(self):
        _, _, calculadora, _ = self.rotear("Calcule 137 * 48 + 925.")

        calculadora.assert_called_once_with("137 * 48 + 925")

    def test_secao_1_calculos_nao_suportados_vao_para_modelo(self):
        for frase in CALCULO_NAO_SUPORTADO:
            with self.subTest(frase=frase):
                resultado, engine, _, pesquisador = self.rotear(frase)

                self.assertEqual(resultado["tool"], "model")
                engine.gerar_resposta.assert_called_once_with("contexto")
                pesquisador.assert_not_called()

    def test_secao_2_numeros_que_nao_sao_conta_vao_para_modelo(self):
        for frase in NAO_CALCULAR:
            with self.subTest(frase=frase):
                resultado, engine, calculadora, pesquisador = self.rotear(frase)

                self.assertEqual(resultado["tool"], "model")
                calculadora.assert_not_called()
                engine.gerar_resposta.assert_called_once_with("contexto")
                pesquisador.assert_not_called()

    def test_secao_2_telefone_com_mais_depende_da_c2(self):
        resultado, _, calculadora, _ = self.rotear(DEPENDE_DA_C2)

        self.assertEqual(resultado["tool"], "model")
        calculadora.assert_not_called()

    def test_secao_3_pedidos_de_pesquisa_enviam_so_a_consulta(self):
        for frase, consulta in PESQUISA:
            with self.subTest(frase=frase):
                resultado, engine, calculadora, pesquisador = self.rotear(frase)

                self.assertEqual(resultado["tool"], "web_search")
                pesquisador.assert_called_once_with(engine, consulta)
                calculadora.assert_not_called()
                engine.gerar_resposta.assert_not_called()

    def test_secao_4_frases_comuns_nao_pesquisam(self):
        for frase in NAO_PESQUISAR:
            with self.subTest(frase=frase):
                resultado, engine, _, pesquisador = self.rotear(frase)

                self.assertEqual(resultado["tool"], "model")
                self.assertFalse(Orchestrator.is_web_search_request(frase))
                pesquisador.assert_not_called()
                engine.gerar_resposta.assert_called_once_with("contexto")


class TestBordasT4(unittest.TestCase):
    def test_palavras_parecidas_com_o_comando_nao_pesquisam(self):
        for frase in [
            "Pesquisei isso ontem.",
            "Pesquisador famoso descobriu o elétron?",
            "Pesquisas mostram que o café faz bem?",
            "Procure entender a segunda lei.",
            "pesquisa",
        ]:
            with self.subTest(frase=frase):
                self.assertFalse(Orchestrator.is_web_search_request(frase))

    def test_comando_antigo_pesquisar_continua_funcionando(self):
        self.assertEqual(
            Orchestrator.extrair_consulta_pesquisa("pesquisar física quântica"),
            "física quântica",
        )
        self.assertEqual(Orchestrator.extrair_consulta_pesquisa("pesquisar"), "")

    def test_comando_sem_consulta_vira_pesquisa_vazia(self):
        # A pesquisa web recusa consulta vazia com mensagem clara.
        for frase in ["Pesquise", "procure na internet"]:
            with self.subTest(frase=frase):
                self.assertEqual(Orchestrator.extrair_consulta_pesquisa(frase), "")

    def test_quanto_e_sem_acento(self):
        self.assertEqual(Orchestrator.extrair_expressao("quanto e 2+2?"), "2+2")

    def test_expressao_pura_nao_muda(self):
        self.assertEqual(Orchestrator.extrair_expressao("2 + 2"), "2 + 2")

    def test_pedido_de_calculo_gigante_nao_e_calculado(self):
        engine = Mock()
        engine.gerar_resposta.return_value = "Tratado como texto."
        calculadora = Mock(wraps=avaliar_expressao)
        orquestrador = Orchestrator(engine, calculator=calculadora)

        resultado = orquestrador.executar("calcule " + "1+" * 10_000 + "1.")

        self.assertEqual(resultado["tool"], "model")
        calculadora.assert_not_called()


class TestCasosT4CobremOArquivo(unittest.TestCase):
    def test_toda_frase_do_casos_t4_tem_teste(self):
        secoes = ler_casos_do_arquivo()
        esperado = {
            1: [frase for frase, _ in CALCULADORA] + CALCULO_NAO_SUPORTADO,
            2: NAO_CALCULAR + [DEPENDE_DA_C2],
            3: [frase for frase, _ in PESQUISA],
            4: NAO_PESQUISAR,
        }

        for numero, frases in esperado.items():
            with self.subTest(secao=numero):
                do_arquivo = [frase for frase, _ in secoes[numero]]
                self.assertCountEqual(do_arquivo, frases)

    def test_respostas_da_calculadora_batem_com_o_arquivo(self):
        do_arquivo = dict(ler_casos_do_arquivo()[1])

        for frase, resposta in CALCULADORA:
            with self.subTest(frase=frase):
                self.assertEqual(do_arquivo[frase], resposta)


class TestRoteiroBlocoB(unittest.TestCase):
    """Casos B1, B3 e B4 do roteiro_avaliacao.md, pelo main()."""

    def setUp(self):
        sem_chave_tavily(self)

    def executar_main(self, entradas):
        memoria = MemoriaFake()
        engine = Mock()
        engine.provedor_atual = "local"
        engine.status.return_value = {
            "provedor": "Ollama",
            "modelo": "qwen3:0.6b",
            "ativo": True,
            "motivo": "Ok",
        }
        engine.gerar_resposta.return_value = "Resposta do modelo."
        eventos = []

        def registrar_print(*args, **kwargs):
            eventos.append(("print", " ".join(str(arg) for arg in args)))

        def registrar_pesquisa(engine_recebido, consulta, **_):
            eventos.append(("pesquisa", consulta))
            return {
                "success": True,
                "answer": "Resumo.",
                "sources": [{"title": "Fonte A", "url": "https://example.test/a"}],
                "error": None,
                "query": consulta,
            }

        with (
            patch.object(main, "Memory", return_value=memoria),
            patch.object(main, "AIEngine", return_value=engine),
            patch.object(
                main,
                "carregar_fatos",
                return_value={"usuario": {}, "quantum": {"nome": "QUANTUM"}},
            ),
            patch.object(main, "pesquisar_web", side_effect=registrar_pesquisa),
            patch("builtins.input", side_effect=entradas),
            patch("builtins.print", side_effect=registrar_print),
        ):
            main.main()

        saida = "\n".join(texto for tipo, texto in eventos if tipo == "print")
        return memoria, engine, eventos, saida

    def test_b1_calcule_com_ponto_final_usa_calculadora(self):
        memoria, engine, _, saida = self.executar_main(
            ["Calcule 137 * 48 + 925.", "sair"],
        )

        self.assertIn("QUANTUM: 7501", saida)
        self.assertNotIn("Resposta não verificada", saida)
        engine.gerar_resposta.assert_not_called()
        self.assertEqual(memoria.mensagens[0]["content"], "Calcule 137 * 48 + 925.")
        self.assertEqual(memoria.mensagens[1]["content"], "7501")
        self.assertEqual(memoria.mensagens[1]["producer"], "calculadora")

    def test_b3_expressao_pura_continua_na_calculadora(self):
        memoria, engine, _, saida = self.executar_main(["137 * 48 + 925", "sair"])

        self.assertIn("QUANTUM: 7501", saida)
        engine.gerar_resposta.assert_not_called()
        self.assertEqual(memoria.mensagens[1]["producer"], "calculadora")

    def test_b4_pesquise_avisa_antes_e_pesquisa(self):
        frase = (
            "Pesquise quem é atualmente o presidente do Brasil "
            "e me diga a fonte utilizada."
        )
        consulta = (
            "quem é atualmente o presidente do Brasil "
            "e me diga a fonte utilizada."
        )

        # Com chave da Tavily (falsa: a pesquisa em si é simulada).
        os.environ["TAVILY_API_KEY"] = "CHAVE-FALSA-DE-TESTE"
        memoria, engine, eventos, saida = self.executar_main([frase, "s", "sair"])

        self.assertIn(("pesquisa", consulta), eventos)
        indice_aviso = next(
            indice for indice, (tipo, texto) in enumerate(eventos)
            if tipo == "print" and "enviará a consulta à Tavily" in texto
        )
        self.assertLess(indice_aviso, eventos.index(("pesquisa", consulta)))
        self.assertIn("Fonte A — https://example.test/a", saida)
        engine.gerar_resposta.assert_not_called()
        # Pesquisa web não é gravada no histórico.
        self.assertEqual(memoria.mensagens, [])


if __name__ == "__main__":
    unittest.main()
