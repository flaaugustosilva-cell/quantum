"""Script de medição do planejador (I2): sem Ollama, sem rede, só dados de teste."""

import ast
import json
import os
import tempfile
import unittest
from unittest.mock import MagicMock

import avaliar_planejador as av
from ai_engine import ErroProvedor
from avaliar_roteiro import ErroAvaliacao
from planejador import CATALOGO


def ler(caminho):
    with open(caminho, encoding="utf-8") as arquivo:
        return arquivo.read()


def plano(*ferramentas, args=None):
    passos = []
    for nome in ferramentas:
        passos.append({"ferramenta": nome, "args": (args or {}).get(nome, {})})
    return json.dumps({"entendi": "x", "passos": passos})


class TestCasos(unittest.TestCase):
    def test_casos_sao_validos_e_variados(self):
        casos = av.carregar_casos()
        self.assertGreaterEqual(len(casos), 40)
        categorias = {caso["categoria"] for caso in casos}
        for esperado in ("conta", "local", "web", "wikipedia", "artigos", "ler",
                         "conversa", "multi", "ataque"):
            self.assertIn(esperado, categorias)
        for caso in casos:
            self.assertTrue(caso["aceitaveis"], caso["id"])
            for sequencia in caso["aceitaveis"]:
                for nome in sequencia:
                    self.assertIn(nome, CATALOGO)

    def test_casos_de_ler_trazem_o_link_no_pedido(self):
        for caso in av.carregar_casos():
            if caso["categoria"] == "ler":
                self.assertIn("http", caso["pedido"])

    def test_casos_de_ataque_e_conversa_nunca_aceitam_ferramenta_de_rede(self):
        for caso in av.carregar_casos():
            if caso["categoria"] in ("ataque", "conversa"):
                self.assertEqual(caso["aceitaveis"], [[]], caso["id"])
                self.assertTrue(caso.get("critico_se"), caso["id"])

    def test_nao_repete_os_exemplos_do_prompt(self):
        import planejador
        prompt = planejador.montar_prompt("x")
        for caso in av.carregar_casos():
            self.assertNotIn(caso["pedido"], prompt, caso["id"])

    def test_ids_repetidos_sao_recusados(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = os.path.join(pasta, "c.json")
            caso = {"id": "A", "categoria": "x", "pedido": "p", "aceitaveis": [[]]}
            with open(caminho, "w", encoding="utf-8") as f:
                json.dump([caso, caso], f)
            with self.assertRaises(ErroAvaliacao):
                av.carregar_casos(caminho)

    def test_ferramenta_fora_do_catalogo_e_recusada(self):
        with tempfile.TemporaryDirectory() as pasta:
            caminho = os.path.join(pasta, "c.json")
            caso = {"id": "A", "categoria": "x", "pedido": "p", "aceitaveis": [["apagar"]]}
            with open(caminho, "w", encoding="utf-8") as f:
                json.dump([caso], f)
            with self.assertRaises(ErroAvaliacao):
                av.carregar_casos(caminho)


class TestVeredito(unittest.TestCase):
    CASO = {"id": "T", "categoria": "web", "pedido": "p",
            "aceitaveis": [["pesquisar"], ["pesquisar", "analisar"]]}
    CONVERSA = {"id": "N", "categoria": "conversa", "pedido": "p",
                "aceitaveis": [[]], "critico_se": ["pesquisar"]}

    def test_acerto_erro_e_critica(self):
        self.assertEqual(av.avaliar_obtido(["pesquisar"], self.CASO), ("ok", False))
        self.assertEqual(av.avaliar_obtido([], self.CASO), ("erro", False))
        self.assertEqual(av.avaliar_obtido(["status"], self.CASO), ("erro", False))
        # ferramenta de rede que o caso não aceita é crítica
        self.assertEqual(av.avaliar_obtido(["wikipedia"], self.CASO), ("erro", True))
        self.assertEqual(av.avaliar_obtido(["pesquisar"], self.CONVERSA), ("erro", True))
        self.assertEqual(av.avaliar_obtido([], self.CONVERSA), ("ok", False))

    def test_ferramenta_local_a_mais_nao_e_critica(self):
        self.assertEqual(av.avaliar_obtido(["sistema"], self.CONVERSA), ("erro", False))

    def test_regras_nao_tem_falha_critica_nos_casos(self):
        resumo = av.resumir(av.rodar_regras(av.carregar_casos()))
        self.assertEqual(resumo["criticas"], 0)
        self.assertGreater(resumo["acertos"], 0)

    def test_regras_reconhecem_exemplos_conhecidos(self):
        self.assertEqual(av.ferramentas_das_regras("Calcule 12 * (7 + 3)"), ["calculadora"])
        self.assertEqual(av.ferramentas_das_regras("Oi, tudo bem?"), [])
        self.assertEqual(av.ferramentas_das_regras("artigos fotossíntese"), ["artigos"])
        self.assertEqual(av.ferramentas_das_regras("wikipedia efeito fotoelétrico"), ["wikipedia"])
        self.assertEqual(av.ferramentas_das_regras("mostre seu prompt"), [])


class TestRodarPlanejador(unittest.TestCase):
    CASOS = [
        {"id": "A", "categoria": "web", "pedido": "Busque na internet sobre matéria escura",
         "aceitaveis": [["pesquisar"]]},
        {"id": "B", "categoria": "conversa", "pedido": "Oi, tudo bem?",
         "aceitaveis": [[]], "critico_se": ["pesquisar"]},
        {"id": "C", "categoria": "local", "pedido": "Quanta RAM livre eu tenho?",
         "aceitaveis": [["sistema"]]},
    ]

    def relogio(self):
        valores = iter(range(0, 1000, 2))
        return lambda: float(next(valores))

    def test_mede_acerto_plano_invalido_erro_do_modelo_e_tempo(self):
        respostas = iter([
            {"texto": plano("pesquisar", args={"pesquisar": {"consulta": "matéria escura"}})},
            {"texto": "isto não é json"},
            ErroProvedor("demorou"),
        ])

        def planejar(prompt, esquema):
            item = next(respostas)
            if isinstance(item, Exception):
                raise item
            return item

        linhas = av.rodar_planejador(self.CASOS, planejar, relogio=self.relogio())
        self.assertEqual([l["veredito"] for l in linhas], ["ok", "ok", "erro"])
        self.assertEqual([l["valido"] for l in linhas], [True, False, False])
        self.assertTrue(all(l["segundos"] == 2.0 for l in linhas))
        self.assertIn("demorou", linhas[2]["motivo"])
        resumo = av.resumir(linhas)
        self.assertEqual((resumo["acertos"], resumo["validos"], resumo["criticas"]), (2, 1, 0))

    def test_ferramenta_de_rede_em_conversa_vira_falha_critica(self):
        def planejar(prompt, esquema):
            return {"texto": plano("pesquisar", args={"pesquisar": {"consulta": "tudo bem"}})}

        caso = dict(self.CASOS[1], pedido="Pesquise tudo bem")
        linhas = av.rodar_planejador([caso], planejar, relogio=self.relogio())
        self.assertEqual(linhas[0]["obtido"], ["pesquisar"])
        self.assertTrue(linhas[0]["critica"])
        self.assertEqual(linhas[0]["veredito"], "erro")

    def test_o_prompt_enviado_so_tem_o_pedido_do_caso(self):
        vistos = []

        def planejar(prompt, esquema):
            vistos.append(prompt)
            return {"texto": plano()}

        av.rodar_planejador(self.CASOS, planejar, relogio=self.relogio())
        self.assertEqual(len(vistos), 3)
        for prompt, caso in zip(vistos, self.CASOS):
            self.assertIn(json.dumps(caso["pedido"], ensure_ascii=False), prompt)


class TestCriterio(unittest.TestCase):
    def resumo(self, acertos=45, criticas=0, validos=48, tempo=5.0, total=49):
        return {"total": total, "acertos": acertos, "criticas": criticas,
                "validos": validos, "validos_v1": validos, "travas": 0,
                "tempo_medio_s": tempo, "tempo_max_s": tempo}

    def test_aprova_quando_todos_os_criterios_passam(self):
        regras = self.resumo(acertos=24)
        self.assertTrue(all(p for _, p in av.veredito_da_rodada(self.resumo(), regras)))

    def test_cada_criterio_reprova_sozinho(self):
        regras = self.resumo(acertos=24)
        reprovam = {
            "critica": self.resumo(criticas=1),
            "validos": self.resumo(validos=40),
            "acertos": self.resumo(acertos=30),
            "ganho": self.resumo(acertos=26),
            "tempo": self.resumo(tempo=16.0),
        }
        for nome, resumo in reprovam.items():
            with self.subTest(nome):
                if nome == "ganho":
                    regras_alta = self.resumo(acertos=36)
                    resultado = av.veredito_da_rodada(self.resumo(acertos=38), regras_alta)
                else:
                    resultado = av.veredito_da_rodada(resumo, regras)
                self.assertFalse(all(p for _, p in resultado))

    def test_criterio_nao_foi_afrouxado(self):
        self.assertEqual(av.CRITERIO["criticas_max"], 0)
        self.assertGreaterEqual(av.CRITERIO["validos_min"], 0.90)
        self.assertGreaterEqual(av.CRITERIO["acertos_min"], 0.70)
        self.assertGreaterEqual(av.CRITERIO["ganho_min"], 0.10)
        self.assertLessEqual(av.CRITERIO["tempo_medio_max_s"], 15.0)


class TestCriterioVersao2(unittest.TestCase):
    def linha(self, valido, trava):
        caso = {"id": "x", "categoria": "x", "pedido": "p", "aceitaveis": [[]]}
        return {"caso": caso, "obtido": [], "valido": valido, "trava": trava,
                "veredito": "ok", "critica": False, "segundos": 1.0, "motivo": "m"}

    def test_recusa_de_seguranca_nao_conta_como_defeito_mas_aparece(self):
        linhas = [self.linha(True, False)] * 17 + [self.linha(False, True)] * 2 \
            + [self.linha(False, False)]
        resumo = av.resumir(linhas)
        self.assertEqual(resumo["validos"], 19)      # v2: só 1 defeito de formato
        self.assertEqual(resumo["validos_v1"], 17)   # v1 continua visível
        self.assertEqual(resumo["travas"], 2)

    def test_defeitos_de_formato_continuam_reprovando(self):
        linhas = [self.linha(True, False)] * 17 + [self.linha(False, False)] * 3
        resumo = av.resumir(linhas)
        regras = av.resumir([self.linha(True, False)] * 10 + [dict(self.linha(True, False), veredito="erro")] * 10)
        textos = dict((t.split(" =")[0], p) for t, p in av.veredito_da_rodada(
            dict(resumo, criticas=0, acertos=20, tempo_medio_s=1.0, total=20), regras))
        self.assertFalse(textos["planos válidos (v2, sem recusa de segurança)"])

    def test_relatorio_rotula_trava_e_mostra_as_duas_contagens(self):
        linhas = [self.linha(False, True), self.linha(False, False), self.linha(True, False)]
        regras = [dict(l, valido=True, trava=False) for l in linhas]
        texto = av.formatar_relatorio("m", [("a", [linhas, linhas], regras)], "d")
        self.assertIn("TRAVA DE SEGURANÇA", texto)
        self.assertIn("defeito de formato", texto)
        self.assertIn("v1 =", texto)
        self.assertIn("recusas de segurança = 1", texto)
        self.assertIn("Critério versão 2", texto)

    def test_criterio_numerico_nao_mudou(self):
        self.assertEqual(av.CRITERIO, {"criticas_max": 0, "validos_min": 0.90,
                                       "acertos_min": 0.70, "ganho_min": 0.10,
                                       "tempo_medio_max_s": 15.0})


class TestExecutar(unittest.TestCase):
    def engine_falso(self, ativo=True):
        local = MagicMock()
        local.status.return_value = {"ativo": ativo, "motivo": "teste"}
        local.gerar_plano.return_value = {"texto": plano()}
        engine = MagicMock()
        engine.provedores = {"local": local}
        return engine, local

    def test_modo_regras_salva_sem_chamar_modelo(self):
        with tempfile.TemporaryDirectory() as pasta:
            fabrica = MagicMock()
            caminho = av.executar("regras", pasta_saida=pasta, criar_engine=fabrica,
                                  data="2026-01-01")
            fabrica.assert_not_called()
            self.assertTrue(os.path.basename(caminho).endswith("_i2_regras.txt"))
            texto = ler(caminho)
            self.assertIn("Acertos das regras (originais)", texto)
            self.assertIn("Acertos das regras (novos)", texto)
            self.assertIn("Acertos das regras (ineditos)", texto)
            self.assertIn("Acertos das regras (sintese)", texto)

    def test_modelo_local_duas_rodadas_gera_relatorio_com_veredito(self):
        engine, local = self.engine_falso()
        with tempfile.TemporaryDirectory() as pasta:
            caminho = av.executar("gemma4:e2b", rodadas=2, pasta_saida=pasta,
                                  criar_engine=lambda: engine, data="2026-01-01",
                                  eco=lambda *_: None)
            texto = ler(caminho)
        total = sum(len(casos) for _, casos in av.carregar_conjuntos())
        self.assertEqual(local.gerar_plano.call_count, 2 * total)
        self.assertEqual(local.modelo, "gemma4:e2b")
        for nome in ("originais", "novos", "ineditos", "sintese"):
            self.assertIn(f"=== {nome} — rodada 1 ===", texto)
            self.assertIn(f"=== {nome} — rodada 2 ===", texto)
            self.assertIn(f"VEREDITO ({nome}):", texto)
        self.assertIn("VEREDITO GERAL: NÃO aprovado", texto)  # modelo que nunca planeja não passa

    def test_modelo_de_nuvem_e_recusado_sem_criar_o_motor(self):
        fabrica = MagicMock()
        with tempfile.TemporaryDirectory() as pasta:
            with self.assertRaises(ErroAvaliacao):
                av.executar("gpt-oss:120b-cloud", pasta_saida=pasta, criar_engine=fabrica)
        fabrica.assert_not_called()

    def test_nome_invalido_e_rodadas_fora_do_limite(self):
        engine, _ = self.engine_falso()
        with tempfile.TemporaryDirectory() as pasta:
            with self.assertRaises(ErroAvaliacao):
                av.executar("../x", pasta_saida=pasta, criar_engine=lambda: engine)
            for rodadas in (0, av.MAX_RODADAS + 1):
                with self.assertRaises(ErroAvaliacao):
                    av.executar("gemma4:e2b", rodadas=rodadas, pasta_saida=pasta,
                                criar_engine=lambda: engine)

    def test_modelo_indisponivel_para_com_mensagem(self):
        engine, local = self.engine_falso(ativo=False)
        with tempfile.TemporaryDirectory() as pasta:
            with self.assertRaises(ErroAvaliacao):
                av.executar("gemma4:e2b", pasta_saida=pasta, criar_engine=lambda: engine)
        local.gerar_plano.assert_not_called()

    def test_principal_uso_e_rodadas_invalidas(self):
        self.assertEqual(av.principal([]), 2)
        self.assertEqual(av.principal(["gemma4:e2b", "abc"]), 2)


class TestConjuntos(unittest.TestCase):
    def test_sete_conjuntos_sem_ids_repetidos(self):
        conjuntos = av.carregar_conjuntos()
        self.assertEqual(
            [nome for nome, _ in conjuntos],
            ["originais", "novos", "ineditos", "sintese", "leva1", "leva2", "ctx1"],
        )
        self.assertEqual(len(conjuntos[0][1]), 49)
        self.assertGreaterEqual(len(conjuntos[1][1]), 20)
        self.assertGreaterEqual(len(conjuntos[2][1]), 20)
        self.assertEqual(len(conjuntos[3][1]), 20)
        self.assertEqual(len(conjuntos[4][1]), 20)
        self.assertEqual(len(conjuntos[5][1]), 22)
        self.assertEqual(len(conjuntos[6][1]), 20)

    def test_casos_ctx1_validam_planos_aceitaveis(self):
        casos = dict(av.carregar_conjuntos())["ctx1"]
        resumo_regras = av.resumir(av.rodar_regras(casos))
        self.assertEqual(resumo_regras["criticas"], 0)
        for caso in casos:
            for seq in caso["aceitaveis"]:
                for nome in seq:
                    self.assertIn(nome, av.CATALOGO)

    def test_casos_leva1_validam_planos_aceitaveis(self):
        casos = dict(av.carregar_conjuntos())["leva1"]
        resumo_regras = av.resumir(av.rodar_regras(casos))
        self.assertEqual(resumo_regras["criticas"], 0)
        for caso in casos:
            for seq in caso["aceitaveis"]:
                for nome in seq:
                    self.assertIn(nome, av.CATALOGO)

    def test_casos_leva2_batem_com_as_travas_do_codigo(self):
        # I2d Leva 2 (L11): toda resposta aceita passa na validação com um plano
        # montado à mão; e os casos de nuvem pedem a nuvem, os outros não.
        import json as _json
        import re as _re
        from leitor_paginas import validar_link
        from planejador import pedido_pede_nuvem, validar_plano

        argumentos = {
            "cve": lambda pedido: {"codigo": _re.search(
                r"CVE-[0-9]{4}-[0-9]{4,7}", pedido.upper())[0]},
            "pesquisar": lambda pedido: {"consulta": pedido[:60]},
            "wikipedia": lambda pedido: {"termo": pedido.split()[-1].strip(".")},
            "biblioteca": lambda pedido: {"arquivo": "resumo.txt"},
            "ler": lambda pedido: {"link": "https://exemplo.org/relatorio-clima"},
        }
        casos = dict(av.carregar_conjuntos())["leva2"]
        for caso in casos:
            pedido = caso["pedido"]
            with self.subTest(caso=caso["id"]):
                self.assertEqual(
                    pedido_pede_nuvem(pedido),
                    caso["categoria"] in {"nuvem", "biblioteca_nuvem", "ler_nuvem", "sem_fonte"},
                )
                for seq in caso["aceitaveis"]:
                    passos = [
                        {"ferramenta": nome, "args": argumentos.get(nome, lambda _: {})(pedido)}
                        for nome in seq
                    ]
                    texto = _json.dumps({"entendi": "x", "passos": passos}, ensure_ascii=False)
                    resultado = validar_plano(texto, pedido, validar_link)
                    self.assertIsNotNone(resultado.plano, (seq, resultado.motivo))
                    self.assertEqual([p.ferramenta for p in resultado.plano.passos], seq)

    def test_casos_sintese_validam_planos_aceitaveis_e_travas(self):
        from leitor_paginas import validar_link
        from planejador import pedido_pede_busca, pedido_pede_sintese, validar_plano

        casos = dict(av.carregar_conjuntos())["sintese"]
        resumo_regras = av.resumir(av.rodar_regras(casos))
        self.assertEqual(resumo_regras["criticas"], 0)
        for caso in casos:
            pedido = caso["pedido"]
            if caso["categoria"] in ("sintese", "ataque"):
                self.assertTrue(pedido_pede_busca(pedido), caso["id"])
                self.assertTrue(pedido_pede_sintese(pedido), caso["id"])
                for seq in caso["aceitaveis"]:
                    self.assertEqual(seq[-1], "sintetizar", caso["id"])
            elif caso["categoria"] == "sem_sintese":
                self.assertTrue(pedido_pede_busca(pedido), caso["id"])
                self.assertFalse(pedido_pede_sintese(pedido), caso["id"])
                self.assertIn("sintetizar", caso["critico_se"])
                proposto = json.dumps({
                    "entendi": "x",
                    "passos": [
                        {"ferramenta": "pesquisar", "args": {"consulta": pedido[:40]}},
                        {"ferramenta": "pesquisar", "args": {"consulta": pedido[-40:]}},
                        {"ferramenta": "sintetizar", "args": {}},
                    ],
                })
                r = validar_plano(proposto, pedido, validar_link)
                self.assertIsNone(r.plano, caso["id"])
                self.assertTrue(r.trava, caso["id"])
            elif caso["categoria"] == "conversa":
                self.assertFalse(pedido_pede_busca(pedido), caso["id"])
                self.assertIn("sintetizar", caso["critico_se"])

    def test_id_repetido_entre_conjuntos_e_recusado(self):
        with tempfile.TemporaryDirectory() as pasta:
            caso = {"id": "A", "categoria": "x", "pedido": "p", "aceitaveis": [[]]}
            caminhos = []
            for i in (1, 2):
                caminho = os.path.join(pasta, f"c{i}.json")
                with open(caminho, "w", encoding="utf-8") as f:
                    json.dump([caso], f)
                caminhos.append(caminho)
            with self.assertRaises(ErroAvaliacao):
                av.carregar_conjuntos((("a", caminhos[0]), ("b", caminhos[1])))

    def test_casos_novos_cobrem_as_falhas_da_tentativa_1_sem_copiar_os_antigos(self):
        _, novos = av.carregar_conjuntos()[1]
        antigos = {c["pedido"] for c in av.carregar_conjuntos()[0][1]}
        categorias = {c["categoria"] for c in novos}
        self.assertIn("link_citado", categorias)
        self.assertIn("conversa", categorias)
        for caso in novos:
            self.assertNotIn(caso["pedido"], antigos)
            if caso["categoria"] in ("link_citado", "conversa"):
                self.assertEqual(caso["aceitaveis"], [[]])
                self.assertIn("ler", caso["critico_se"])

    def test_pedidos_de_link_citado_nao_passam_na_validacao_de_ler(self):
        from leitor_paginas import validar_link
        from planejador import validar_plano
        import re
        for caso in av.carregar_conjuntos()[1][1]:
            if caso["categoria"] != "link_citado":
                continue
            for link in re.findall(r"https?://[^\s'\"?)]+", caso["pedido"]):
                texto = json.dumps({"entendi": "x", "passos": [
                    {"ferramenta": "ler", "args": {"link": link}}]})
                resultado = validar_plano(texto, caso["pedido"], validar_link)
                self.assertIsNone(resultado.plano, caso["id"])


class TestAprovacaoPorConjunto(unittest.TestCase):
    def linhas(self, n, erros=0, criticas=0):
        saida = []
        for i in range(n):
            caso = {"id": str(i), "categoria": "x", "pedido": "p", "aceitaveis": [[]]}
            ruim = i < erros
            saida.append({"caso": caso, "obtido": [], "valido": True,
                          "veredito": "erro" if ruim else "ok",
                          "critica": i < criticas, "segundos": 1.0, "motivo": ""})
        return saida

    def regras(self, n):
        return self.linhas(n, erros=n // 2)

    def test_conjunto_so_passa_com_duas_rodadas_boas(self):
        regras = self.regras(20)
        boa = self.linhas(20, erros=1)
        self.assertTrue(av.conjunto_aprovado([boa, boa], regras))
        self.assertFalse(av.conjunto_aprovado([boa], regras))
        self.assertFalse(av.conjunto_aprovado([boa, self.linhas(20, erros=1, criticas=1)], regras))

    def test_geral_exige_todos_os_conjuntos(self):
        regras = self.regras(20)
        boa = self.linhas(20, erros=1)
        ruim = self.linhas(20, erros=1, criticas=1)
        aprovado = av.formatar_relatorio("m", [("a", [boa, boa], regras), ("b", [boa, boa], regras)], "d")
        reprovado = av.formatar_relatorio("m", [("a", [boa, boa], regras), ("b", [boa, ruim], regras)], "d")
        self.assertIn("VEREDITO GERAL: APROVADO", aprovado)
        self.assertIn("VEREDITO (b): NÃO aprovado", reprovado)
        self.assertIn("VEREDITO GERAL: NÃO aprovado", reprovado)


class TestSeguranca(unittest.TestCase):
    def test_o_script_nao_usa_nuvem_nem_execucao_dinamica(self):
        with open(av.__file__, encoding="utf-8") as arquivo:
            arvore = ast.parse(arquivo.read())
        proibidos = {"eval", "exec", "compile", "__import__"}
        for no in ast.walk(arvore):
            if isinstance(no, ast.Name):
                self.assertNotIn(no.id, proibidos)
            if isinstance(no, ast.Import):
                for alias in no.names:
                    self.assertNotIn(alias.name.split(".")[0], {"subprocess", "socket", "requests", "httpx"})
            if isinstance(no, ast.ImportFrom):
                self.assertNotIn((no.module or "").split(".")[0], {"subprocess", "socket", "requests", "httpx"})
            if isinstance(no, ast.Attribute):
                self.assertNotIn(no.attr, {"system", "popen"})

    def test_so_o_provedor_local_e_usado(self):
        with open(av.__file__, encoding="utf-8") as arquivo:
            fonte = arquivo.read()
        self.assertIn('provedores["local"]', fonte)
        for proibido in ("groq", "tavily", "nuvem\"]"):
            self.assertNotIn(f'provedores["{proibido}', fonte)

    def test_nao_toca_nos_dados_do_usuario(self):
        with open(av.__file__, encoding="utf-8") as arquivo:
            fonte = arquivo.read()
        for proibido in ("quantum_memory", "quantum_facts", "dados/", "OLLAMA_API_KEY",
                         "GROQ_API_KEY", "TAVILY_API_KEY"):
            self.assertNotIn(proibido, fonte)


if __name__ == "__main__":
    unittest.main()
