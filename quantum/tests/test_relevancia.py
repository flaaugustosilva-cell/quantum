"""Portão de relevância da pesquisa web e registro do retorno bruto da Tavily.

Origem: log de 23/10/2026. A consulta "atual cenário político do Brasil e do
mundo" foi enviada corretamente, mas a Tavily devolveu páginas sobre Facebook e
o QUANTUM analisou o lixo e ainda "concluiu". Estes testes garantem que o fluxo
para antes de analisar. Tudo simulado: sem rede, sem modelo.
"""

import json
import os
import tempfile
import unittest
from unittest.mock import Mock, patch

import main
from tests import abrir_nucleo
import web_search
from caminhos_dados import caminho_dados
from planejador import Passo
from relevancia import avaliar_resultados, palavras_chave
from web_search import _pesquisar_tavily, pesquisar_web

CHAVE_FALSA = "tvly-CHAVE-FALSA-DE-TESTE"
CONSULTA = "atual cenário político do Brasil e do mundo"

# Os três primeiros resultados do log de 23/10/2026 (resumidos).
LIXO_DO_LOG = [
    {
        "title": "Facebook share link - can you customize the message body text?",
        "url": "https://stackoverflow.com/questions/5023602/facebook-share-link",
        "content": "Simon E. 59.5k 18 gold badges asked Feb 16, 2011 at 23:47 "
                   "tiswas 2,111 8 gold badges. It's really hard to keep up.",
    },
    {
        "title": "Are there only bots on facebook marketplace?? : r/FacebookMarketplace",
        "url": "https://www.reddit.com/r/FacebookMarketplace/comments/qcweay/",
        "content": "Groups and Marketplace are the only two things keeping this "
                   "app alive for me. Otherwise I would have uninstalled.",
    },
    {
        "title": "How to resolve Facebook Login is currently unavailable for this app",
        "url": "https://stackoverflow.com/questions/68567360/",
        "content": "Feature Unavailable: facebook login is currently unavailable "
                   "for this app since we are updating additional details.",
    },
]

POLITICA_PT = [
    {
        "title": "Cenário político do Brasil em 2026",
        "url": "https://exemplo.test/brasil-politica",
        "content": "A política brasileira entra em ano eleitoral com o Congresso "
                   "dividido e o governo buscando apoio.",
    },
    {
        "title": "O mundo em disputa: geopolítica e eleições",
        "url": "https://exemplo.test/mundo",
        "content": "O cenário político mundial é marcado por polarização, "
                   "guerras e eleições em várias democracias.",
    },
    {
        "title": "Receita de bolo",
        "url": "https://exemplo.test/bolo",
        "content": "Misture a farinha, os ovos e o açúcar.",
    },
]

POLITICA_EN = [
    {
        "title": "Brazil politics outlook for 2026",
        "url": "https://exemplo.test/brazil",
        "content": "The political scenario in Brazil is shaped by polarization.",
    },
    {
        "title": "Global political risk: the world in 2026",
        "url": "https://exemplo.test/world",
        "content": "Political tensions across the world are rising.",
    },
]


class TestPalavrasChave(unittest.TestCase):
    def test_ignora_ligacao_e_pedido_de_busca(self):
        grupos = palavras_chave("pesquisar o atual cenário político do Brasil e do mundo")
        raizes = {grupo[0] for grupo in grupos}
        self.assertEqual(raizes, {"cenar", "polit", "brasi", "mundo"})

    def test_brasil_tambem_aceita_brazil_em_ingles(self):
        grupos = dict((g[0], g) for g in palavras_chave("Brasil"))
        self.assertIn("brazi", grupos["brasi"])

    def test_consulta_sem_texto_util(self):
        for consulta in ("", "   ", "de e o a", None, 123, "pesquisar atual hoje"):
            with self.subTest(consulta=consulta):
                self.assertEqual(palavras_chave(consulta), [])


class TestAvaliarResultados(unittest.TestCase):
    def test_o_lixo_do_log_e_reprovado(self):
        ok, detalhes = avaliar_resultados(CONSULTA, LIXO_DO_LOG)
        self.assertFalse(ok)
        self.assertEqual(detalhes["relevantes"], 0)
        self.assertEqual(detalhes["total"], 3)
        self.assertIn("só 0 de 3", detalhes["motivo"])

    def test_resultados_em_portugues_sobre_o_tema_passam(self):
        ok, detalhes = avaliar_resultados(CONSULTA, POLITICA_PT)
        self.assertTrue(ok, detalhes)
        self.assertEqual(detalhes["relevantes"], 2)  # o bolo não conta

    def test_resultados_em_ingles_sobre_o_tema_passam(self):
        ok, detalhes = avaliar_resultados(CONSULTA, POLITICA_EN)
        self.assertTrue(ok, detalhes)

    def test_acentos_e_maiusculas_nao_atrapalham(self):
        resultados = [
            {"title": "POLITICA DO BRASIL", "content": "cenario atual", "url": ""},
            {"title": "política brasileira", "content": "O MUNDO e o cenário", "url": ""},
        ]
        self.assertTrue(avaliar_resultados(CONSULTA, resultados)[0])

    def test_um_resultado_bom_entre_varios_nao_basta(self):
        mistura = [POLITICA_PT[0], LIXO_DO_LOG[0], LIXO_DO_LOG[1]]
        ok, detalhes = avaliar_resultados(CONSULTA, mistura)
        self.assertFalse(ok)
        self.assertEqual(detalhes["relevantes"], 1)

    def test_com_so_um_resultado_ele_precisa_ser_relevante(self):
        self.assertTrue(avaliar_resultados(CONSULTA, [POLITICA_PT[0]])[0])
        self.assertFalse(avaliar_resultados(CONSULTA, [LIXO_DO_LOG[0]])[0])

    def test_sem_resultados_reprova(self):
        for vazio in ([], None, "texto", {}, [None, 3, "x"]):
            with self.subTest(vazio=vazio):
                ok, detalhes = avaliar_resultados(CONSULTA, vazio)
                self.assertFalse(ok)
                self.assertIn("motivo", detalhes)

    def test_consulta_sem_palavras_importantes_reprova(self):
        ok, detalhes = avaliar_resultados("de e o a", POLITICA_PT)
        self.assertFalse(ok)
        self.assertIn("motivo", detalhes)

    def test_aceita_os_nomes_do_quantum_e_os_da_tavily(self):
        quantum = [
            {"titulo": "Política do Brasil", "texto": "cenário do mundo", "url": ""},
            {"titulo": "Brasil e o mundo", "texto": "política e cenário", "url": ""},
        ]
        self.assertTrue(avaliar_resultados(CONSULTA, quantum)[0])

    def test_o_link_tambem_conta(self):
        resultados = [
            {"title": "", "content": "", "url": "https://x.test/politica-brasil-mundo-cenario"},
            {"title": "", "content": "", "url": "https://y.test/brasil/politica/mundo/cenario"},
        ]
        self.assertTrue(avaliar_resultados(CONSULTA, resultados)[0])


class TestCasoB4DaMedicao(unittest.TestCase):
    """Medição de 23/10 (avaliar_roteiro, caso B4): o portão barrou um resultado útil."""

    B4 = "quem é atualmente o presidente do Brasil e me diga a fonte utilizada."

    def test_palavras_de_pergunta_e_de_instrucao_nao_contam(self):
        raizes = {grupo[0] for grupo in palavras_chave(self.B4)}
        self.assertEqual(raizes, {"presi", "brasi"})

    def test_um_resultado_que_fala_do_presidente_do_brasil_passa(self):
        resultado = [{
            "title": "Lula, presidente do Brasil, participa de debate",
            "url": "https://exemplo.test/debate", "content": "Debate eleitoral na Band.",
        }]
        self.assertTrue(avaliar_resultados(self.B4, resultado)[0])

    def test_consulta_longa_aceita_resultado_com_duas_palavras_importantes(self):
        consulta = "efeito estufa aquecimento global oceanos gelo marinho correntes"
        resultado = [
            {"title": "Aquecimento global e oceanos", "content": "", "url": ""},
            {"title": "Gelo marinho e aquecimento", "content": "", "url": ""},
        ]
        ok, detalhes = avaliar_resultados(consulta, resultado)
        self.assertTrue(ok, detalhes)

    def test_lixo_do_log_continua_reprovado(self):
        self.assertFalse(avaliar_resultados(self.B4, LIXO_DO_LOG)[0])


class TestMensagemDeAviso(unittest.TestCase):
    def test_diz_que_nao_vai_analisar_nem_concluir(self):
        _, detalhes = avaliar_resultados(CONSULTA, LIXO_DO_LOG)
        texto = main.mensagem_pesquisa_irrelevante({"ok": False, **detalhes})
        self.assertIn("não trouxe material relevante", texto)
        self.assertIn("não vou analisar nem tirar conclusão", texto)
        self.assertIn("polit", texto)

    def test_nao_quebra_com_veredito_incompleto(self):
        texto = main.mensagem_pesquisa_irrelevante({"ok": False})
        self.assertIn("não vou analisar nem tirar conclusão", texto)


def resposta_http(resultados, consulta="x"):
    resposta = Mock()
    resposta.status_code = 200
    resposta.json.return_value = {"query": consulta, "results": resultados}
    return resposta


class TestPesquisarWebTrazOVeredito(unittest.TestCase):
    def setUp(self):
        ambiente = patch.dict(os.environ, {"TAVILY_API_KEY": CHAVE_FALSA})
        ambiente.start()
        self.addCleanup(ambiente.stop)

    def pesquisar(self, resultados):
        post = Mock(return_value=resposta_http(resultados))
        return pesquisar_web(Mock(), CONSULTA, post=post)

    def test_lixo_continua_sendo_sucesso_da_busca_mas_reprovado_na_relevancia(self):
        resultado = self.pesquisar(LIXO_DO_LOG)
        self.assertTrue(resultado["success"])  # a busca em si funcionou
        self.assertFalse(resultado["relevancia"]["ok"])

    def test_resultado_do_tema_passa(self):
        resultado = self.pesquisar(POLITICA_PT)
        self.assertTrue(resultado["success"])
        self.assertTrue(resultado["relevancia"]["ok"])

    def test_erro_da_busca_nao_traz_veredito(self):
        with patch.dict(os.environ):
            os.environ.pop("TAVILY_API_KEY", None)
            resultado = pesquisar_web(Mock(), CONSULTA, post=Mock())
        self.assertFalse(resultado["success"])
        self.assertNotIn("relevancia", resultado)


class TestRetornoBruto(unittest.TestCase):
    def tavily(self, resultados=None):
        post = Mock(return_value=resposta_http(resultados or LIXO_DO_LOG, CONSULTA))
        return _pesquisar_tavily(CONSULTA, CHAVE_FALSA, post=post)

    def test_padrao_fica_em_dados_e_a_suite_desliga_a_gravacao(self):
        # tests/__init__.py desliga a gravação; o valor real é dados/tavily_ultima.json.
        self.assertIsNone(web_search.ARQUIVO_RETORNO_BRUTO)
        self.assertEqual(
            os.path.normpath(caminho_dados("tavily_ultima.json")),
            os.path.normpath(os.path.join("dados", "tavily_ultima.json")),
        )

    def test_grava_consulta_e_resposta_bruta_sem_a_chave(self):
        antes = os.getcwd()
        self.addCleanup(os.chdir, antes)
        with tempfile.TemporaryDirectory() as pasta:
            os.chdir(pasta)
            with patch.object(
                web_search, "ARQUIVO_RETORNO_BRUTO", caminho_dados("tavily_ultima.json")
            ):
                self.tavily()
            caminho = os.path.join(pasta, "dados", "tavily_ultima.json")
            self.assertTrue(os.path.isfile(caminho))
            with open(caminho, encoding="utf-8") as arquivo:
                texto = arquivo.read()
            os.chdir(antes)
        registro = json.loads(texto)
        self.assertEqual(registro["consulta"], CONSULTA)
        self.assertEqual(registro["resposta_bruta"]["results"], LIXO_DO_LOG)
        self.assertIn("hora", registro)
        self.assertNotIn(CHAVE_FALSA, texto)

    def test_cada_pesquisa_sobrescreve_a_anterior(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = os.path.join(pasta, "tavily_ultima.json")
            with patch.object(web_search, "ARQUIVO_RETORNO_BRUTO", caminho):
                self.tavily(LIXO_DO_LOG)
                self.tavily(POLITICA_PT)
            with open(caminho, encoding="utf-8") as arquivo:
                registro = json.load(arquivo)
        self.assertEqual(registro["resposta_bruta"]["results"], POLITICA_PT)

    def test_sem_caminho_nada_e_gravado(self):
        with tempfile.TemporaryDirectory() as pasta:
            antes = os.getcwd()
            self.addCleanup(os.chdir, antes)
            os.chdir(pasta)
            with patch.object(web_search, "ARQUIVO_RETORNO_BRUTO", None):
                self.tavily()
            self.assertEqual(os.listdir(pasta), [])
            os.chdir(antes)

    def test_falha_ao_gravar_nao_derruba_a_pesquisa(self):
        with tempfile.TemporaryDirectory() as pasta:
            um_arquivo = os.path.join(pasta, "arquivo")
            with open(um_arquivo, "w", encoding="utf-8") as arquivo:
                arquivo.write("x")
            # A "pasta" é um arquivo: abrir o log dentro dela falha.
            caminho = os.path.join(um_arquivo, "tavily_ultima.json")
            with patch.object(web_search, "ARQUIVO_RETORNO_BRUTO", caminho):
                resposta, fontes, trechos = self.tavily()
        self.assertTrue(resposta)
        self.assertEqual(len(trechos), 3)


class TestFluxoDoNucleoParaAntesDeAnalisar(unittest.TestCase):
    """O caso do log, de ponta a ponta: o QUANTUM não pode analisar lixo."""

    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        antes = os.getcwd()
        self.addCleanup(os.chdir, antes)
        os.chdir(self.pasta.name)
        os.makedirs(os.path.dirname(main.FACTS_FILE), exist_ok=True)
        with open(main.FACTS_FILE, "w", encoding="utf-8") as arquivo:
            json.dump({"usuario": {}, "quantum": {"nome": "QUANTUM"}}, arquivo)
        ambiente = patch.dict(os.environ, {"TAVILY_API_KEY": CHAVE_FALSA})
        ambiente.start()
        self.addCleanup(ambiente.stop)
        servico = patch.object(main, "servico_pesquisa_web", return_value="tavily")
        servico.start()
        self.addCleanup(servico.stop)

    def abrir(self, resultados, respostas=("s",)):
        canal = main.CanalColetor(list(respostas))
        nucleo = abrir_nucleo(canal)
        post = Mock(return_value=resposta_http(resultados))
        # A busca é a REAL (pesquisar_web); só a rede é simulada.
        nucleo.orquestrador.web_searcher = (
            lambda engine, consulta, servico=None, **_: pesquisar_web(
                engine, consulta, servico=servico, post=post
            )
        )
        return nucleo, canal

    def test_lixo_mostra_a_consulta_avisa_e_nao_registra_fonte(self):
        nucleo, canal = self.abrir(LIXO_DO_LOG)
        nucleo.processar(f"Pesquise o {CONSULTA}")
        texto = canal.texto()
        self.assertIn(f"Consulta enviada à Tavily: «o {CONSULTA}»", texto)
        self.assertIn("Resultado da pesquisa web", texto)  # o usuário vê o que veio
        self.assertIn("não trouxe material relevante", texto)
        self.assertIn("não vou analisar nem tirar conclusão", texto)
        self.assertIsNone(nucleo.ultima_fonte)

    def test_resultado_do_tema_registra_a_fonte_sem_aviso(self):
        nucleo, canal = self.abrir(POLITICA_PT)
        nucleo.processar(f"Pesquise o {CONSULTA}")
        texto = canal.texto()
        self.assertIn("Consulta enviada à Tavily:", texto)
        self.assertNotIn("não trouxe material relevante", texto)
        self.assertIsNotNone(nucleo.ultima_fonte)

    def test_passo_do_plano_para_quando_a_pesquisa_nao_e_relevante(self):
        passo = Passo("pesquisar", (("consulta", CONSULTA),))
        nucleo, canal = self.abrir(LIXO_DO_LOG)
        with main.usar_canal(canal):
            self.assertFalse(nucleo._executar_passo(passo, CONSULTA))
        self.assertIsNone(nucleo.ultima_fonte)
        self.assertIn("não trouxe material relevante", canal.texto())

        nucleo, canal = self.abrir(POLITICA_PT)
        with main.usar_canal(canal):
            self.assertTrue(nucleo._executar_passo(passo, CONSULTA))
        self.assertIsNotNone(nucleo.ultima_fonte)

    def test_plano_completo_nao_chama_o_analisar_com_lixo(self):
        plano = main_plano_pesquisar_e_analisar()
        nucleo, canal = self.abrir(LIXO_DO_LOG)
        with patch.object(nucleo, "_analisar_ultima_fonte") as analisar:
            with main.usar_canal(canal):
                nucleo._executar_plano(plano, CONSULTA)
        analisar.assert_not_called()
        self.assertIn("Plano interrompido no passo 1", canal.texto())

    def test_plano_completo_chama_o_analisar_com_resultado_do_tema(self):
        plano = main_plano_pesquisar_e_analisar()
        nucleo, canal = self.abrir(POLITICA_PT)
        with patch.object(nucleo, "_analisar_ultima_fonte") as analisar:
            with main.usar_canal(canal):
                nucleo._executar_plano(plano, CONSULTA)
        analisar.assert_called_once()


def main_plano_pesquisar_e_analisar():
    from planejador import Plano
    return Plano(
        "Pesquisar e analisar.",
        (Passo("pesquisar", (("consulta", CONSULTA),)), Passo("analisar")),
    )


if __name__ == "__main__":
    unittest.main()
