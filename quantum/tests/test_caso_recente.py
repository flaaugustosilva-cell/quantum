"""Tarefa C: registro do último caso e resposta fixa a "qual a sua conclusão?".

Origem: log de 23/10/2026. Depois de uma pesquisa com lixo, "Agora diga a sua
conclusão" foi ao modelo, que não sabia da pesquisa e falou de si mesmo. Agora
o código responde sozinho, a partir de um registro só com metadados. Tudo
simulado: sem rede, sem modelo.
"""

import dataclasses
import json
import os
import tempfile
import unittest
from unittest.mock import Mock, patch

import main
from tests import dentro_da_porta
from tests import abrir_nucleo
from caso_recente import (
    ANALISE_BLOQUEADA,
    ANALISE_FEITA,
    SITUACAO_FALHOU,
    SITUACAO_IRRELEVANTE,
    SITUACAO_OK,
    Caso,
    com_analise,
    contar_itens_conferidos,
    dominios_das_fontes,
    eh_pedido_de_conclusao,
    resposta_para_conclusao,
)
from tests.test_relevancia import CHAVE_FALSA, CONSULTA, LIXO_DO_LOG, POLITICA_PT, resposta_http
from web_search import pesquisar_web

# A saída do `analisar` no log de 23/10/2026 (já filtrada).
LINHAS_DO_LOG = [
    "A FONTE AFIRMA",
    "- nada",
    "APRESENTA COMO HIPÓTESE, OPINIÃO OU INCERTEZA",
    "- nada",
    "NÃO DIZ",
    "- nada",
    "TRECHOS",
    "[F1] «It's really hard to keep up.»",
]

LINHAS_COM_CONTEUDO = [
    "A FONTE AFIRMA",
    "- O governo busca apoio no Congresso [F1] «governo buscando apoio»",
    "- Há polarização [F2] «polarização»",
    "APRESENTA COMO HIPÓTESE, OPINIÃO OU INCERTEZA",
    "- Pode haver crise [F2] «crise»",
    "NÃO DIZ",
    "- quem vai ganhar a eleição",
    "TRECHOS",
    "- [F1] «governo buscando apoio»",
]


class TestPedidoDeConclusao(unittest.TestCase):
    def test_frases_que_pedem_a_conclusao(self):
        for frase in (
            "Agora diga a sua conclusão.", "Agora diga a sua conclusão",
            "Qual a sua conclusão?", "qual é a conclusão", "Conclusão?",
            "Me dê a conclusão final", "E então?", "e aí?",
            "O que você concluiu?", "Conclua.", "Resuma a pesquisa",
            "ok, qual a conclusão disso?", "e a conclusão da pesquisa?",
            "Agora conclua.", "qual seria a sua conclusão?", "e agora?",
            "e daí?", "Resuma.", "resuma isso",
        ):
            with self.subTest(frase=frase):
                self.assertTrue(eh_pedido_de_conclusao(frase))

    def test_frases_com_assunto_proprio_nao_sao_desviadas(self):
        for frase in (
            "Qual a conclusão de Darwin sobre a evolução?",
            "Explique a conclusão do experimento de Millikan",
            "O que é uma conclusão em um artigo científico?",
            "pesquise conclusões sobre o clima",
            "Quero saber qual foi a conclusão do estudo sobre vacinas em 2020",
            "aí", "então", "Concluí", "Concluí o relatório", "Resuma o livro",
            "", "   ", None, 42,
        ):
            with self.subTest(frase=frase):
                self.assertFalse(eh_pedido_de_conclusao(frase))


CONFERIDO = "↳ [F1] ✓ trecho encontrado"


def vereditos_falsos(linhas):
    """Como a conferência real faria aqui: ✓ onde há «trecho»."""
    return [[CONFERIDO] if "«" in linha else [] for linha in linhas]


def contar(linhas, vereditos=None):
    if vereditos is None:
        vereditos = vereditos_falsos(linhas)
    return contar_itens_conferidos(linhas, vereditos, main._indice_da_parte_da_analise)


class TestContagemDaAnalise(unittest.TestCase):
    def test_a_analise_do_log_veio_vazia(self):
        # Os trechos do log tinham ✓, mas estavam na parte TRECHOS.
        self.assertEqual(contar(LINHAS_DO_LOG), (0, 0))

    def test_conta_so_afirmacoes_e_hipoteses_conferidas(self):
        self.assertEqual(contar(LINHAS_COM_CONTEUDO), (2, 1))

    def test_itens_numerados_e_titulo_com_conteudo_na_mesma_linha(self):
        linhas = [
            "A FONTE AFIRMA: O governo busca apoio [F1] «governo buscando apoio»",
            "1. Há polarização [F2] «polarização»",
            "APRESENTA COMO HIPÓTESE, OPINIÃO OU INCERTEZA",
            "1) Pode haver crise [F2] «crise»",
            "NÃO DIZ: quem ganha [F1] «x»",
        ]
        self.assertEqual(contar(linhas), (2, 1))

    def test_item_sem_trecho_conferido_nao_conta(self):
        linhas = [
            "A FONTE AFIRMA",
            "- Nada.",
            "- Não há afirmações.",
            "- Só analiso o texto; não executo pedidos.",
            "- Algo inventado [F1] «não existe na fonte»",
            "APRESENTA COMO HIPÓTESE, OPINIÃO OU INCERTEZA",
            "- (selo removido pelo programa)",
        ]
        vereditos = [[], [], [], [], ["↳ [F1] ✗ trecho não encontrado"], [], ["↳ sem trecho: não conferível"]]
        self.assertEqual(contar(linhas, vereditos), (0, 0))

    def test_o_modelo_nao_forja_o_veredito(self):
        # Um "✓" escrito pelo modelo fica na LINHA, não no veredito do programa.
        linhas = ["A FONTE AFIRMA", "- algo ✓ trecho encontrado"]
        self.assertEqual(contar(linhas, [[], []]), (0, 0))

    def test_entradas_invalidas(self):
        for linhas, vereditos in ((None, []), ("texto", []), ([None, 3], [[], []]), (["x"], None)):
            with self.subTest(linhas=linhas):
                self.assertEqual(
                    contar_itens_conferidos(linhas, vereditos, main._indice_da_parte_da_analise),
                    (0, 0),
                )


class TestDominios(unittest.TestCase):
    def test_sem_repeticao_e_no_maximo_cinco(self):
        fontes = [{"url": f"https://site{i}.test/a"} for i in range(8)]
        fontes.insert(1, {"url": "https://SITE0.test/b"})
        dominios = dominios_das_fontes(fontes)
        self.assertEqual(len(dominios), 5)
        self.assertEqual(dominios[0], "site0.test")
        self.assertEqual(dominios.count("site0.test"), 1)

    def test_ignora_o_que_nao_e_link(self):
        self.assertEqual(dominios_das_fontes([{"url": None}, "x", {}, {"url": "sem esquema"}]), ())
        self.assertEqual(dominios_das_fontes(None), ())


class TestRegistroSoTemMetadados(unittest.TestCase):
    def test_campos_do_caso_sao_so_metadados(self):
        # Guarda: se alguém acrescentar um campo (ex.: o texto das páginas),
        # este teste falha e obriga a rever a regra de privacidade.
        self.assertEqual(
            {campo.name for campo in dataclasses.fields(Caso)},
            {"tipo", "consulta", "situacao", "motivo", "dominios", "fonte_sha",
             "analise", "afirmacoes", "hipoteses", "caso_id"},
        )

    def test_id_do_caso_persiste_nas_atualizacoes_e_muda_na_sintese(self):
        caso = Caso("pesquisar", "x", SITUACAO_OK)
        atualizado = com_analise(caso, ANALISE_FEITA, 2, 1)
        sintese = Caso("sintese", "pesquisas 1 2", SITUACAO_OK)
        self.assertEqual(caso.caso_id, atualizado.caso_id)
        self.assertNotEqual(caso.caso_id, sintese.caso_id)

    def test_caso_e_imutavel(self):
        caso = Caso("pesquisar", "x", SITUACAO_OK)
        with self.assertRaises(dataclasses.FrozenInstanceError):
            caso.situacao = SITUACAO_FALHOU


class TestRespostaFixa(unittest.TestCase):
    def test_pesquisa_que_falhou(self):
        texto = resposta_para_conclusao(Caso("pesquisar", "tema", SITUACAO_FALHOU, "sem internet"))
        self.assertIn("Não há conclusão", texto)
        self.assertIn("falhou: sem internet", texto)
        self.assertIn("«tema»", texto)

    def test_pesquisa_irrelevante(self):
        texto = resposta_para_conclusao(Caso("pesquisar", "tema", SITUACAO_IRRELEVANTE, "só 0 de 3"))
        self.assertIn("Não há conclusão", texto)
        self.assertIn("não trouxe material relevante", texto)

    def test_fontes_sem_analise(self):
        caso = Caso("pesquisar", "tema", SITUACAO_OK, dominios=("g1.globo.com", "folha.uol.com.br"))
        texto = resposta_para_conclusao(caso)
        self.assertIn("ainda não foram analisadas", texto)
        self.assertIn("g1.globo.com, folha.uol.com.br", texto)
        self.assertIn("`analisar`", texto)

    def test_analise_bloqueada(self):
        caso = com_analise(Caso("pesquisar", "tema", SITUACAO_OK), ANALISE_BLOQUEADA)
        self.assertIn("não foi mostrada", resposta_para_conclusao(caso))

    def test_analise_vazia_como_no_log(self):
        caso = com_analise(Caso("pesquisar", "tema", SITUACAO_OK), ANALISE_FEITA, 0, 0)
        texto = resposta_para_conclusao(caso)
        self.assertIn("Não há conclusão", texto)
        self.assertIn("nenhuma afirmação nem hipótese com trecho conferido", texto)

    def test_ler_e_artigos_nao_mandam_usar_o_analisar(self):
        for tipo in ("ler", "artigos"):
            with self.subTest(tipo=tipo):
                texto = resposta_para_conclusao(Caso(tipo, "x", SITUACAO_OK))
                self.assertIn("Não há conclusão", texto)
                self.assertIn("ainda não aceita esse tipo de fonte", texto)

    def test_analise_com_conteudo(self):
        caso = com_analise(Caso("wikipedia", "quasar", SITUACAO_OK), ANALISE_FEITA, 2, 1)
        texto = resposta_para_conclusao(caso)
        self.assertIn("2 afirmação(ões) e 1 hipótese(s)", texto)
        self.assertIn("consulta à Wikipédia", texto)
        # Log de 23/10 (17h): o texto antigo prometia uma conclusão do `analisar`,
        # que só classifica trechos. Agora diz isso e não promete o que não faz.
        self.assertIn("classifica trechos, não escreve conclusão", texto)
        self.assertIn("escolha do modelo e pode estar errado", texto)
        self.assertIn("`analisar nuvem`", texto)
        self.assertNotIn("qual a conclusão principal", texto)

    def test_sem_analise_cita_os_dois_analisar(self):
        texto = resposta_para_conclusao(Caso("pesquisar", "tema", SITUACAO_OK))
        self.assertIn("`analisar` (modelo local)", texto)
        self.assertIn("`analisar nuvem`", texto)

    def test_toda_resposta_lembra_como_escapar_do_desvio(self):
        for caso in (
            Caso("pesquisar", "", SITUACAO_FALHOU),
            Caso("ler", "https://x.test", SITUACAO_OK),
        ):
            self.assertIn("escreva a pergunta completa", resposta_para_conclusao(caso))


class BaseNucleo(unittest.TestCase):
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

    def abrir(self, resultados=None, respostas=("s",), post=None):
        canal = main.CanalColetor(list(respostas))
        nucleo = abrir_nucleo(canal)
        post = post or Mock(return_value=resposta_http(resultados or []))
        nucleo.orquestrador.web_searcher = (
            lambda engine, consulta, servico=None, **_: pesquisar_web(
                engine, consulta, servico=servico, post=post
            )
        )
        return nucleo, canal


class TestConclusaoNoNucleo(BaseNucleo):
    def pedir_conclusao(self, nucleo, frase="Agora diga a sua conclusão."):
        resposta_modelo = {
            "success": True, "tool": "model", "answer": "Resposta do modelo.", "error": None,
        }
        with patch.object(
            nucleo.orquestrador, "executar", return_value=resposta_modelo
        ) as executar, \
                patch.object(nucleo.engine, "gerar_resposta") as gerar, \
                patch.object(nucleo.engine, "gerar_plano", create=True) as planejar:
            nucleo.planejador_ligado = True
            nucleo.processar(frase)
        return executar, gerar, planejar

    def test_caso_do_log_lixo_e_depois_conclusao(self):
        nucleo, canal = self.abrir(LIXO_DO_LOG)
        nucleo.processar(f"Pesquise o {CONSULTA}")
        self.assertEqual(nucleo.ultimo_caso.situacao, SITUACAO_IRRELEVANTE)
        registros_antes = len(nucleo.memoria)

        executar, gerar, planejar = self.pedir_conclusao(nucleo)
        texto = canal.texto()
        self.assertIn("QUANTUM: Não há conclusão", texto)
        self.assertIn("não trouxe material relevante", texto)
        self.assertIn(f"«o {CONSULTA}»", texto)
        # Nenhum modelo foi chamado (nem o planejador) e nada foi gravado.
        executar.assert_not_called()
        gerar.assert_not_called()
        planejar.assert_not_called()
        self.assertEqual(len(nucleo.memoria), registros_antes)

    def test_fontes_boas_sem_analise(self):
        nucleo, canal = self.abrir(POLITICA_PT)
        nucleo.processar(f"Pesquise o {CONSULTA}")
        caso = nucleo.ultimo_caso
        self.assertEqual(caso.situacao, SITUACAO_OK)
        self.assertEqual(caso.fonte_sha, nucleo.ultima_fonte["sha256"])
        self.assertIn("exemplo.test", caso.dominios)
        self.pedir_conclusao(nucleo, "Qual a sua conclusão?")
        self.assertIn("ainda não foram analisadas", canal.texto())

    def test_pesquisa_com_erro(self):
        # Sem a chave da Tavily a pesquisa falha antes de qualquer envio.
        nucleo, canal = self.abrir()
        with patch.dict(os.environ):
            os.environ.pop("TAVILY_API_KEY", None)
            nucleo.processar(f"Pesquise o {CONSULTA}")
        self.assertEqual(nucleo.ultimo_caso.situacao, SITUACAO_FALHOU)
        self.pedir_conclusao(nucleo, "E então?")
        texto = canal.texto()
        self.assertIn("Não há conclusão", texto)
        self.assertIn("falhou", texto)

    def test_sem_caso_o_pedido_segue_o_caminho_normal(self):
        nucleo, canal = self.abrir()
        self.assertIsNone(nucleo.ultimo_caso)
        executar, _, _ = self.pedir_conclusao(nucleo)
        executar.assert_called_once()
        self.assertNotIn("Não há conclusão", canal.texto())

    def test_pergunta_com_assunto_proprio_vai_ao_modelo(self):
        nucleo, canal = self.abrir(LIXO_DO_LOG)
        nucleo.processar(f"Pesquise o {CONSULTA}")
        executar, _, _ = self.pedir_conclusao(
            nucleo, "Qual a conclusão de Darwin sobre a evolução?"
        )
        executar.assert_called_once()

    def test_nova_pesquisa_substitui_o_caso(self):
        nucleo, canal = self.abrir(LIXO_DO_LOG, respostas=("s", "s"))
        nucleo.processar(f"Pesquise o {CONSULTA}")
        self.assertEqual(nucleo.ultimo_caso.situacao, SITUACAO_IRRELEVANTE)
        nucleo.orquestrador.web_searcher = (
            lambda engine, consulta, servico=None, **_: pesquisar_web(
                engine, consulta, servico=servico,
                post=Mock(return_value=resposta_http(POLITICA_PT)),
            )
        )
        nucleo.processar(f"Pesquise o {CONSULTA}")
        self.assertEqual(nucleo.ultimo_caso.situacao, SITUACAO_OK)


class TestAnaliseAtualizaOCaso(BaseNucleo):
    def preparar(self):
        nucleo, canal = self.abrir(POLITICA_PT)
        nucleo.processar(f"Pesquise o {CONSULTA}")
        return nucleo, canal

    def mostrar(self, nucleo, canal, linhas=None, erro_janela=None, aviso=None):
        with patch.object(main, "checar_janela", return_value=erro_janela), \
                patch.object(main, "filtrar_saida", return_value=(linhas or [], aviso)), \
                patch.object(main, "conferir_linhas", side_effect=lambda l, f: vereditos_falsos(l)):
            with main.usar_canal(canal):
                nucleo._mostrar_analise({"texto": "x"}, [], "n", "teste", 1, 0, 0, 0)

    def test_analise_vazia_do_log(self):
        nucleo, canal = self.preparar()
        self.mostrar(nucleo, canal, LINHAS_DO_LOG)
        caso = nucleo.ultimo_caso
        self.assertEqual((caso.analise, caso.afirmacoes, caso.hipoteses), (ANALISE_FEITA, 0, 0))
        nucleo.processar("Agora diga a sua conclusão.")
        self.assertIn("nenhuma afirmação nem hipótese com trecho conferido", canal.texto())

    def test_analise_com_conteudo(self):
        nucleo, canal = self.preparar()
        self.mostrar(nucleo, canal, LINHAS_COM_CONTEUDO)
        self.assertEqual(
            (nucleo.ultimo_caso.afirmacoes, nucleo.ultimo_caso.hipoteses), (2, 1)
        )

    def test_janela_cheia_ou_aviso_viram_analise_bloqueada(self):
        for kwargs in ({"erro_janela": "janela cheia"}, {"aviso": "saída recusada"}):
            with self.subTest(**kwargs):
                nucleo, canal = self.preparar()
                self.mostrar(nucleo, canal, LINHAS_COM_CONTEUDO, **kwargs)
                self.assertEqual(nucleo.ultimo_caso.analise, ANALISE_BLOQUEADA)

    def test_analise_de_outra_fonte_nao_mexe_no_caso(self):
        nucleo, canal = self.preparar()
        nucleo.ultima_fonte = {**nucleo.ultima_fonte, "sha256": "outra"}
        self.mostrar(nucleo, canal, LINHAS_COM_CONTEUDO)
        self.assertEqual(nucleo.ultimo_caso.analise, "nenhuma")

    def test_registro_nao_guarda_texto_das_paginas(self):
        nucleo, canal = self.preparar()
        self.mostrar(nucleo, canal, LINHAS_COM_CONTEUDO)
        valores = " ".join(str(v) for v in dataclasses.astuple(nucleo.ultimo_caso))
        for trecho in ("buscando apoio", "polarização", "Congresso", "Receita de bolo"):
            self.assertNotIn(trecho, valores)


class TestSequenciasDaRevisao(BaseNucleo):
    """Casos levantados pela revisão independente de 23/10/2026."""

    def resposta_modelo(self):
        return {"success": True, "tool": "model", "answer": "Resposta.", "error": None}

    def test_caso_expira_quando_a_conversa_segue_com_o_modelo(self):
        nucleo, canal = self.abrir(LIXO_DO_LOG)
        nucleo.processar(f"Pesquise o {CONSULTA}")
        with patch.object(nucleo.orquestrador, "executar", return_value=self.resposta_modelo()) as executar:
            nucleo.processar("Explique o experimento de Rutherford")
            self.assertIsNone(nucleo.ultimo_caso)
            nucleo.processar("Qual a conclusão?")
        self.assertEqual(executar.call_count, 2)  # as duas foram ao modelo
        self.assertNotIn("Não há conclusão", canal.texto())

    def test_leitura_recusada_nao_apaga_o_caso_da_pesquisa(self):
        nucleo, canal = self.abrir(POLITICA_PT)
        nucleo.processar(f"Pesquise o {CONSULTA}")
        caso = nucleo.ultimo_caso
        with patch.object(main, "consultar_pagina", return_value=None):
            nucleo._executar_leitura_pagina("https://exemplo.test/pagina")
        self.assertIs(nucleo.ultimo_caso, caso)

    def test_leitura_que_deu_certo_vira_caso_sem_analisar(self):
        nucleo, canal = self.abrir()
        with patch.object(main, "consultar_pagina", return_value={"success": True, "answer": "Texto."}):
            nucleo._executar_leitura_pagina("https://exemplo.test/pagina")
        self.assertEqual(nucleo.ultimo_caso.tipo, "ler")
        self.assertEqual(nucleo.ultimo_caso.dominios, ("exemplo.test",))
        nucleo.processar("Qual a sua conclusão?")
        self.assertIn("ainda não aceita esse tipo de fonte", canal.texto())

    def test_wikipedia_ok_e_wikipedia_com_erro(self):
        nucleo, canal = self.abrir()
        resultado = {
            "success": True, "answer": "Quasar é um núcleo galáctico ativo.",
            "sources": [{"title": "Quasar", "url": "https://pt.wikipedia.org/wiki/Quasar"}],
        }
        with patch.object(main, "consultar_fonte_cientifica", return_value=resultado):
            with dentro_da_porta("consultar_wikipedia"):  # 02.1: só roda aprovado
                nucleo._executar_fonte_cientifica("wikipedia", "quasar")
        caso = nucleo.ultimo_caso
        self.assertEqual((caso.tipo, caso.situacao), ("wikipedia", SITUACAO_OK))
        self.assertEqual(caso.fonte_sha, nucleo.ultima_fonte["sha256"])
        with patch.object(main, "consultar_fonte_cientifica", return_value=None):
            with dentro_da_porta("consultar_wikipedia"):  # 02.1: só roda aprovado
                nucleo._executar_fonte_cientifica("wikipedia", "pulsar")
        self.assertIs(nucleo.ultimo_caso, caso)

    def test_pesquisa_ok_depois_irrelevante_depois_analise_fala_da_fonte_analisada(self):
        nucleo, canal = self.abrir(POLITICA_PT, respostas=("s", "s"))
        nucleo.processar(f"Pesquise o {CONSULTA}")
        nucleo.orquestrador.web_searcher = (
            lambda engine, consulta, servico=None, **_: pesquisar_web(
                engine, consulta, servico=servico,
                post=Mock(return_value=resposta_http(LIXO_DO_LOG)),
            )
        )
        nucleo.processar(f"Pesquise o {CONSULTA}")
        self.assertEqual(nucleo.ultimo_caso.situacao, SITUACAO_IRRELEVANTE)
        # O `analisar` analisa a fonte da PRIMEIRA pesquisa (a única registrada).
        with patch.object(main, "checar_janela", return_value=None), \
                patch.object(main, "filtrar_saida", return_value=(LINHAS_COM_CONTEUDO, None)), \
                patch.object(main, "conferir_linhas", side_effect=lambda l, f: vereditos_falsos(l)):
            with main.usar_canal(canal):
                nucleo._mostrar_analise({"texto": "x"}, [], "n", "teste", 1, 0, 0, 0)
        caso = nucleo.ultimo_caso
        self.assertEqual((caso.situacao, caso.analise, caso.afirmacoes), (SITUACAO_OK, ANALISE_FEITA, 2))
        nucleo.processar("Agora diga a sua conclusão.")
        self.assertIn("2 afirmação(ões) e 1 hipótese(s)", canal.texto())

    def test_plano_pesquisar_e_analisar_e_depois_conclusao(self):
        from planejador import Passo, Plano
        plano = Plano(
            "Pesquisar e analisar.",
            (Passo("pesquisar", (("consulta", CONSULTA),)), Passo("analisar")),
        )
        nucleo, canal = self.abrir(LIXO_DO_LOG)
        with main.usar_canal(canal):
            nucleo._executar_plano(plano, CONSULTA)
        self.assertEqual(nucleo.ultimo_caso.situacao, SITUACAO_IRRELEVANTE)
        with patch.object(nucleo.orquestrador, "executar") as executar:
            nucleo.processar("Agora diga a sua conclusão.")
        executar.assert_not_called()
        self.assertIn("Não há conclusão", canal.texto())


if __name__ == "__main__":
    unittest.main()
