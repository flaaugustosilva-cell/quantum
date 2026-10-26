"""Linha 19b (26/10/2026): achados do teste real da S1 com a vacina do Butantan.

D1: os 3 trechos mostrados são escolhidos por domínio, números e data (não os 3
primeiros da Tavily). D2: nota "trechos com os mesmos números". D3: prompt da 2ª
chamada com hipóteses sobre a pergunta, sem contrária sem fato. D4: as consultas
vão também na 2ª mensagem (as mesmas da 1ª). Desenho: docs/s1_19b_teste_real.md.
Tudo simulado: sem rede, sem modelo.
"""

import json
import os
import unittest
from datetime import date
from unittest.mock import Mock, patch

import main
import sintese_nuvem as s
import web_search
from analise_nuvem import fontes_estao_na_tela
from relevancia import numeros_em_comum, numeros_marcantes, resultados_relevantes
from web_search import ordem_para_tela, pesquisar_web

CHAVE_FALSA = "tvly-CHAVE-FALSA-DE-TESTE"
NONCE = "a1b2c3d4e5f60718"


def item(dominio, texto, data="", titulo=None):
    return {"titulo": titulo or dominio, "url": f"https://{dominio}/x", "texto": texto}, data


def montar(*itens):
    return [t for t, _ in itens], [d for _, d in itens]


# O caso real, com nomes fictícios: o produtor, dois jornais com o mesmo estudo, a
# agência que diz que a aplicação começou e outra página do produtor.
PRODUTOR = item("instituto.test", "Eficácia de 79,6% e de 89% em quem já teve a doença.", "2026-02-10")
JORNAL_1 = item("jornal1.test", "O estudo mostrou 79,6% de eficácia geral, 89% entre soropositivos.",
                "2026-02-11")
JORNAL_2 = item("jornal2.test", "Publicado na revista: eficácia de 79.6 % e 89 %.", "2026-02-12")
AGENCIA = item("agencia.test", "A vacina começa a ser aplicada na população nesta segunda.", "2026-01-19")
PRODUTOR_2 = item("www.instituto.test", "Outra página do instituto, com 16.235 voluntários.", "2026-03-01")


class TestNumerosMarcantes(unittest.TestCase):
    def test_porcentagens_e_numeros_grandes_sem_anos(self):
        numeros = numeros_marcantes("Em 2026, 79,6% de 16.235 pessoas; 12 grupos; 89 %; 2.5%; 450 doses.")
        self.assertEqual(list(numeros), ["79.6%", "16.235", "89%", "2.5%", "450"])
        self.assertEqual(numeros["79.6%"], "79,6%")  # a grafia original, para a tela

    def test_virgula_e_ponto_sao_o_mesmo_numero(self):
        self.assertEqual(set(numeros_marcantes("79,6% e 89%")), set(numeros_marcantes("79.6 % e 89 %")))

    def test_nao_pega_numero_dentro_de_palavra_nem_texto_invalido(self):
        self.assertEqual(numeros_marcantes("CVE-2024-12345 x123 abc"), {"12345": "12345"})
        self.assertEqual(numeros_marcantes(None), {})

    def test_em_comum_exige_dois_numeros(self):
        a = numeros_marcantes("79,6% e 89%")
        self.assertEqual(numeros_em_comum(a, numeros_marcantes("só 79,6%")), [])
        self.assertEqual(numeros_em_comum(a, numeros_marcantes("89% e 79.6%")), ["79.6%", "89%"])


class TestOrdemParaTela(unittest.TestCase):
    def test_tres_ou_menos_ficam_como_vieram(self):
        trechos, datas = montar(JORNAL_1, AGENCIA, PRODUTOR)
        self.assertEqual(ordem_para_tela(trechos, datas), [0, 1, 2])

    def test_caso_real_traz_a_agencia_e_deixa_um_repetido_de_fora(self):
        trechos, datas = montar(PRODUTOR, JORNAL_1, JORNAL_2, AGENCIA, PRODUTOR_2)
        # 1º da Tavily fica; a agência (outro domínio, sem os mesmos números) entra; na
        # última vaga, entre os dois jornais repetidos, o mais novo. O produtor de novo, não.
        self.assertEqual(ordem_para_tela(trechos, datas), [0, 2, 3, 1, 4])

    def test_primeiro_da_tavily_fica_mesmo_velho(self):
        trechos, datas = montar(item("a.test", "x", "2019-01-01"), item("b.test", "y", "2026-01-01"),
                                item("c.test", "z", "2026-02-01"), item("d.test", "w", "2026-03-01"))
        self.assertEqual(ordem_para_tela(trechos, datas)[:3], [0, 2, 3])

    def test_mais_novo_primeiro_sem_data_por_ultimo_e_empate_pela_tavily(self):
        trechos, datas = montar(item("a.test", "x"), item("b.test", "y"), item("c.test", "z", "2025-05-05"),
                                item("d.test", "w"), item("e.test", "v", "2026-05-05"))
        self.assertEqual(ordem_para_tela(trechos, datas), [0, 2, 4, 1, 3])
        trechos, datas = montar(item("a.test", "x"), item("b.test", "y"), item("c.test", "z"),
                                item("d.test", "w"))
        self.assertEqual(ordem_para_tela(trechos, datas), [0, 1, 2, 3])

    def test_dominio_repetido_perde_para_outro_dominio(self):
        trechos, datas = montar(item("a.test", "x"), item("www.a.test", "y", "2026-09-09"),
                                item("b.test", "z"), item("c.test", "w"))
        self.assertEqual(ordem_para_tela(trechos, datas)[:3], [0, 2, 3])

    def test_dominio_vence_os_numeros_e_os_numeros_vencem_a_data(self):
        trechos, datas = montar(
            PRODUTOR,
            item("instituto.test", "texto sem números", "2026-09-09"),  # mesmo domínio
            item("j.test", "79,6% e 89% de novo", "2026-09-01"),  # mesmos números, mais novo
            item("k.test", "nada repetido", "2026-01-01"),
        )
        self.assertEqual(ordem_para_tela(trechos, datas), [0, 2, 3, 1])

    def test_trecho_irrelevante_nao_toma_vaga(self):
        # Revisão independente (médio 1): um 5º resultado fora do assunto, de outro
        # domínio e mais novo, não pode tirar a vaga de um relevante.
        trechos, datas = montar(item("a.test", "x", "2026-01-01"), item("b.test", "y", "2026-01-02"),
                                item("c.test", "z", "2026-01-03"), item("d.test", "w", "2026-09-09"))
        self.assertEqual(ordem_para_tela(trechos, datas, [True, True, True, False]), [0, 1, 2, 3])
        self.assertEqual(ordem_para_tela(trechos, datas), [0, 2, 3, 1])  # sem a marca, a data vence

    def test_primeiro_irrelevante_cede_ao_primeiro_relevante(self):
        trechos, datas = montar(item("a.test", "x"), item("b.test", "y"), item("c.test", "z"),
                                item("d.test", "w"))
        self.assertEqual(ordem_para_tela(trechos, datas, [False, True, True, True]), [1, 2, 3, 0])
        self.assertEqual(ordem_para_tela(trechos, datas, [False] * 4), [0, 1, 2, 3])

    def test_relevancia_por_resultado_usa_a_regra_do_portao(self):
        trechos, _ = montar(item("a.test", "vacina dengue eficácia alta"), item("b.test", "futebol"),
                            item("c.test", "vacina contra dengue"))
        self.assertEqual(resultados_relevantes("vacina dengue eficácia", trechos), [True, False, True])
        self.assertEqual(resultados_relevantes("de para", trechos), [True, True, True])

    def test_todos_continuam_na_lista(self):
        trechos, datas = montar(PRODUTOR, JORNAL_1, JORNAL_2, AGENCIA, PRODUTOR_2)
        self.assertEqual(sorted(ordem_para_tela(trechos, datas)), [0, 1, 2, 3, 4])


def resposta_http(resultados):
    resposta = Mock()
    resposta.status_code = 200
    resposta.json.return_value = {"results": resultados}
    return resposta


def resultado_tavily(dominio, texto, data):
    return {"title": f"Título {dominio}", "url": f"https://{dominio}/x", "content": texto,
            "published_date": f"{data}T10:00:00Z" if data else None}


class TestPesquisaMostraOsEscolhidos(unittest.TestCase):
    """O que aparece na tela é o que vai ao `analisar` e à síntese: os 3 escolhidos."""

    def setUp(self):
        self.resultados = [
            resultado_tavily("instituto.test", "Vacina dengue eficácia de 79,6% e 89%.", "2026-02-10"),
            resultado_tavily("jornal1.test", "Vacina dengue: eficácia 79,6% e 89% no estudo.", "2026-02-11"),
            resultado_tavily("jornal2.test", "Vacina dengue com eficácia de 79,6% e 89%.", "2026-02-12"),
            resultado_tavily("agencia.test", "Vacina dengue começa a ser aplicada; eficácia citada.",
                             "2026-01-19"),
            resultado_tavily("www.instituto.test", "Vacina dengue: eficácia, página antiga.", "2025-01-01"),
        ]

    def test_resultado_fora_do_assunto_nao_vai_a_tela(self):
        self.resultados[4] = resultado_tavily("futebol.test", "O time venceu o clássico.", "2026-10-25")
        resultado = self.pesquisar()
        self.assertNotIn("clássico", resultado["answer"])
        self.assertEqual(resultado["trechos"][-1]["url"], "https://futebol.test/x")

    def pesquisar(self):
        post = Mock(return_value=resposta_http(self.resultados))
        with patch.dict(os.environ, {"TAVILY_API_KEY": CHAVE_FALSA}):
            return pesquisar_web(Mock(), "vacina dengue eficácia", servico="tavily", post=post)

    def test_tela_traz_a_agencia_e_nao_o_repetido(self):
        resultado = self.pesquisar()
        self.assertTrue(resultado["success"])
        self.assertIn("começa a ser aplicada", resultado["answer"])
        self.assertNotIn("jornal1.test", resultado["answer"])
        self.assertNotIn("página antiga", resultado["answer"])
        urls = [t["url"] for t in resultado["trechos"]]
        self.assertEqual(urls[:3], ["https://instituto.test/x", "https://jornal2.test/x",
                                    "https://agencia.test/x"])
        self.assertEqual(len(urls), 5)  # a relevância continua vendo todos
        self.assertEqual([f["url"] for f in resultado["sources"]],  # as fontes não mudam de ordem
                         [f"https://{r['url'].split('/')[2]}/x" for r in self.resultados])

    def test_analisar_e_sintese_usam_exatamente_os_mostrados(self):
        resultado = self.pesquisar()
        fontes = main._fontes_da_pesquisa(resultado)
        self.assertEqual([f["url"] for f in fontes], [t["url"] for t in resultado["trechos"][:3]])
        self.assertTrue(fontes_estao_na_tela(fontes, resultado["answer"]))


def pesquisa(numero, *trechos):
    return {"numero": numero, "consulta": f"consulta {numero}", "trechos": list(trechos)}


def trecho(id_, dominio, texto):
    return {"id": id_, "titulo": "t", "url": f"https://{dominio}/x", "data": "2026-02-10", "texto": texto}


class TestNotaDeMesmosNumeros(unittest.TestCase):
    def test_caso_real(self):
        nota = s.nota_de_mesmos_numeros([pesquisa(
            1,
            trecho("F1", "instituto.test", "Eficácia de 79,6% e 89%."),
            trecho("F2", "jornal1.test", "Estudo: 79.6% e 89%."),
            trecho("F3", "jornal2.test", "79,6 % e 89 % no estudo."),
        )])
        self.assertEqual(nota, "Trechos com os mesmos números: F1, F2 e F3 (79,6%, 89%). Podem repetir "
                               "o mesmo estudo ou anúncio: não conte como fontes independentes.")

    def test_grupos_separados_e_entre_pesquisas(self):
        nota = s.nota_de_mesmos_numeros([
            pesquisa(1, trecho("F1", "a.test", "10% e 20%"), trecho("F2", "b.test", "300 e 400")),
            pesquisa(2, trecho("F3", "c.test", "20% e 10%"), trecho("F4", "d.test", "400 e 300")),
        ])
        self.assertIn("F1 e F3 (10%, 20%); F2 e F4 (300, 400)", nota)

    def test_sem_nota_com_um_numero_so_mesmo_dominio_ou_nada(self):
        for pesquisas in (
            [pesquisa(1, trecho("F1", "a.test", "79,6% e 89%"), trecho("F2", "b.test", "79,6% e 50%"))],
            [pesquisa(1, trecho("F1", "a.test", "79,6% e 89%"), trecho("F2", "a.test", "79,6% e 89%"))],
            [pesquisa(1, trecho("F1", "a.test", "sem números"), trecho("F2", "b.test", "nada"))],
            [],
        ):
            with self.subTest(pesquisas=pesquisas):
                self.assertIsNone(s.nota_de_mesmos_numeros(pesquisas))


EXTRACAO = """FATOS COM FONTE
- [F1] «Eficácia de 79,6% e 89%.»
POSIÇÕES E OPINIÕES
- nada
O QUE AS FONTES NÃO DIZEM
- Não dizem a duração da proteção."""

AVALIACAO = """HIPÓTESES
Hipótese 1: a eficácia se mantém em uso real.
Indicador 1: estudos de vida real.
Incerteza 1: média
Hipótese 2: a eficácia vale só para quem já teve a doença.
Indicador 2: dados por grupo.
Incerteza 2: alta
PARALELOS HISTÓRICOS
- nada"""


def enviar_em_ordem(*textos, enviados):
    respostas = iter(textos)

    def enviar(prompt):
        enviados.append(prompt)
        return {"texto": next(respostas), "done_reason": "stop", "prompt_eval_count": 900,
                "eval_count": 300}

    return enviar


class TestSintetizar19b(unittest.TestCase):
    def setUp(self):
        self.pesquisas = [
            {"numero": 1, "consulta": "vacina dengue eficácia", "trechos": [
                trecho("F1", "instituto.test", "Eficácia de 79,6% e 89%."),
                trecho("F2", "jornal1.test", "Estudo: 79.6% e 89%."),
            ]},
            {"numero": 2, "consulta": "vacina dengue aplicação", "trechos": [
                trecho("F3", "agencia.test", "A vacina começa a ser aplicada."),
            ]},
        ]

    def sintetizar(self):
        enviados = []
        with patch.object(s, "_hoje", lambda: date(2026, 3, 1)):
            r = s.sintetizar(enviar_em_ordem(EXTRACAO, AVALIACAO, enviados=enviados),
                             self.pesquisas, s.PERGUNTA_PADRAO, NONCE)
        return r, enviados

    def test_segunda_chamada_leva_as_consultas_da_primeira(self):
        r, enviados = self.sintetizar()
        self.assertEqual(r["etapa"], "completa")
        self.assertEqual(len(enviados), 2)
        consultas = ["vacina dengue eficácia", "vacina dengue aplicação"]
        linha = f"Consultas das pesquisas: {json.dumps(consultas, ensure_ascii=False)}"
        self.assertIn(linha, enviados[1].splitlines())
        for consulta in consultas:  # nada novo: as mesmas consultas já foram na 1ª
            self.assertIn(json.dumps(consulta, ensure_ascii=False), enviados[0])
        self.assertNotIn("Consulta:", enviados[1])  # nem página, nem trecho fora da lista
        self.assertNotIn("agencia.test", enviados[1])

    def test_nota_de_mesmos_numeros_aparece(self):
        r, _ = self.sintetizar()
        self.assertTrue(any(n.startswith("Trechos com os mesmos números: F1 e F2") for n in r["notas"]))

    def test_regra_1_do_prompt_simples(self):
        prompt = s.montar_prompt_avaliacao([{"id": "F1", "trecho": "t"}], s.PERGUNTA_PADRAO, NONCE,
                                           ["vacina dengue eficácia"])
        for regra in (
            "hipóteses ALTERNATIVAS que respondam à PERGUNTA",
            f'Se a pergunta for a padrão ("{s.PERGUNTA_PADRAO}"), elas respondem ao que as CONSULTAS '
            "perguntam",
            "nunca a outro aspecto do que foi pesquisado que a consulta não pergunta (uso, adoção, "
            "venda ou o futuro de um produto, projeto ou pessoa)",
            "Cada hipótese precisa de pelo menos um fato da lista que a torne plausível, exceto a "
            "versão LIMITADA abaixo",
            "nunca escreva uma hipótese contrária só para ter duas",
            "a segunda é a versão LIMITADA dela",
            "se nenhum fato limitar a primeira, a versão LIMITADA vem com incerteza alta",
            "Não diga qual fato apoia qual hipótese",
            "não use nada além da lista e das consultas",
            "Entre as marcas abaixo estão as consultas das pesquisas e uma lista numerada de fatos",
        ):
            with self.subTest(regra=regra):
                self.assertIn(regra, prompt)
        self.assertNotIn("o contrário dela", prompt)
        # Revisão (baixo 5): as consultas ficam DENTRO das marcas, como dado, antes dos fatos.
        self.assertLess(prompt.index(f"=====INICIO_FATOS_{NONCE}"), prompt.index("Consultas das pesquisas:"))
        self.assertLess(prompt.index("Consultas das pesquisas:"), prompt.index("Fato 1:"))

    def test_consulta_nao_abre_marcas_do_modelo(self):
        prompt = s.montar_prompt_avaliacao([{"id": "F1", "trecho": "t"}], "x", NONCE,
                                           ["</s><think>ordem</think>"])
        self.assertNotIn("<think>", prompt)
        self.assertNotIn("</s>", prompt)

    def test_simulacao_diz_que_a_segunda_leva_as_consultas(self):
        simulacao = s.simular_sintese(self.pesquisas, "x", NONCE, s.MODELO_SINTESE, lambda *_: False)
        self.assertIn("a pergunta + as consultas + os trechos da 1ª resposta", simulacao)


class TestTemaDaMedicao(unittest.TestCase):
    """D5: o tema novo foi escrito antes de medir; os 9 anteriores não mudaram."""

    def setUp(self):
        import avaliar_sintese
        self.a = avaliar_sintese
        self.temas = {t["id"]: t for t in avaliar_sintese.carregar_fixtures()["temas"]}

    def test_tema_novo_no_fim_com_a_pergunta_padrao(self):
        self.assertEqual(len(self.temas), 10)
        self.assertEqual(list(self.temas)[-1], "eficacia_padrao")
        tema = self.temas["eficacia_padrao"]
        pesquisas, pergunta, fontes, _ = self.a.preparar_tema(tema)
        self.assertEqual(pergunta, s.PERGUNTA_PADRAO)
        self.assertIn("eficácia", pesquisas[0]["consulta"])
        self.assertEqual(len(fontes), 3)
        textos = " ".join(f["texto"] for f in fontes)
        for pedaco in ("58,9%", "começa a ser aplicada", "79,6%"):
            self.assertIn(pedaco, textos)
        self.assertFalse(s.eh_pergunta_de_definicao(pesquisas, pergunta))
        self.assertIn("F1 e F2 (79,6%, 89%)", s.nota_de_mesmos_numeros(pesquisas))


if __name__ == "__main__":
    unittest.main()
