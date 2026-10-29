"""
Testes unitários e de integração para o Estudo da Gravidade RG × MQ (GRAV1) — Habilidade 22.
"""

import unittest
from unittest.mock import patch
import os

import gravidade
import proposta_comando
import avaliar_gravidade
import main
from tests import abrir_nucleo


class TestGravidadeConstantes(unittest.TestCase):
    """Validação da tabela de constantes físicas auditadas por humanos."""

    def test_constantes_essenciais_presentes_e_positivas(self):
        for chave in ("c", "G", "hbar", "M_sol"):
            self.assertIn(chave, gravidade.TABELA_CONSTANTES)
            const = gravidade.TABELA_CONSTANTES[chave]
            self.assertGreater(const["valor"], 0)
            self.assertTrue(const["unidade"])
            self.assertTrue(const["fonte"])
            self.assertTrue(const["expressao_calculadora"])

    def test_velocidade_da_luz_exata_e_padrao_si(self):
        c = gravidade.TABELA_CONSTANTES["c"]
        self.assertEqual(c["valor"], 299792458.0)
        self.assertEqual(c["unidade"], "m/s")


class TestGravidadeCalculos(unittest.TestCase):
    """Validação dos cálculos numéricos via calculator.py."""

    def test_todas_as_grandezas_calculadas_com_sucesso_e_precisao(self):
        resultados = gravidade.calcular_grandezas_fundamentais()
        self.assertEqual(
            set(resultados.keys()),
            {"comprimento_planck", "tempo_planck", "energia_planck", "raio_schwarzschild_sol"},
        )
        for chave, item in resultados.items():
            self.assertTrue(
                item["valido"],
                f"Cálculo falhou para {chave}: {item.get('erro')}",
            )
            self.assertIsNotNone(item["calculado"])
            self.assertLessEqual(
                item["diferenca_percentual"],
                1.0,
                f"Divergência > 1% em {chave}: {item['diferenca_percentual']}%",
            )

    def test_comprimento_de_planck_ordem_de_grandeza(self):
        res = gravidade.calcular_grandezas_fundamentais()["comprimento_planck"]
        self.assertAlmostEqual(res["calculado"], 1.616255e-35, delta=1e-38)

    def test_tempo_de_planck_ordem_de_grandeza(self):
        res = gravidade.calcular_grandezas_fundamentais()["tempo_planck"]
        self.assertAlmostEqual(res["calculado"], 5.391243e-44, delta=1e-47)

    def test_energia_de_planck_ordem_de_grandeza(self):
        res = gravidade.calcular_grandezas_fundamentais()["energia_planck"]
        self.assertAlmostEqual(res["calculado"], 1.956083e9, delta=1e6)

    def test_raio_schwarzschild_do_sol_ordem_de_grandeza(self):
        res = gravidade.calcular_grandezas_fundamentais()["raio_schwarzschild_sol"]
        self.assertAlmostEqual(res["calculado"], 2953.339, delta=1.0)


class TestGravidadeFichas(unittest.TestCase):
    """Validação do esquema fixo e integridade das 6 fichas teóricas."""

    ABORDAGENS_ESPERADAS = {
        "cordas",
        "lacos",
        "seguranca_assintotica",
        "triangulacao_causal",
        "holografia",
        "teoria_efetiva",
    }

    def test_todas_as_6_abordagens_presentes(self):
        self.assertEqual(set(gravidade.FICHAS_ABORDAGENS.keys()), self.ABORDAGENS_ESPERADAS)

    def test_campos_obrigatorios_e_fontes_auditadas(self):
        for id_abord, ficha in gravidade.FICHAS_ABORDAGENS.items():
            for campo in (
                "identificador",
                "nome",
                "afirmacao_central",
                "evidencia",
                "objecoes",
                "previsao_testavel",
                "status",
                "fontes",
            ):
                self.assertIn(campo, ficha, f"Campo ausente em {id_abord}")
                self.assertTrue(ficha[campo], f"Campo vazio em {id_abord}: {campo}")

            self.assertGreaterEqual(
                len(ficha["fontes"]),
                2,
                f"{id_abord} deve ter no mínimo 2 fontes auditadas",
            )
            for f in ficha["fontes"]:
                self.assertTrue(f.get("titulo"))
                self.assertTrue(f.get("autores"))
                self.assertTrue(f.get("ano"))
                link = f.get("link_aberto") or ""
                doi = f.get("doi") or ""
                self.assertTrue(
                    link.startswith("http") or bool(doi),
                    f"Fonte sem link aberto ou DOI válido em {id_abord}: {f}",
                )

    def test_trava_de_falha_critica_sem_termos_resolvido_ou_provado(self):
        termos_proibidos = ("resolvido", "provado", "solucionado", "provou-se", "resolveu-se")
        for id_abord, ficha in gravidade.FICHAS_ABORDAGENS.items():
            texto = " ".join([
                ficha["afirmacao_central"],
                ficha["evidencia"],
                ficha["objecoes"],
                ficha["previsao_testavel"],
                ficha["status"],
            ]).lower()
            for termo in termos_proibidos:
                self.assertNotIn(
                    termo,
                    texto,
                    f"Termo absolutista proibido '{termo}' detectado na ficha '{id_abord}'",
                )

    def test_status_explicitamente_identifica_problema_em_aberto(self):
        for id_abord, ficha in gravidade.FICHAS_ABORDAGENS.items():
            status_txt = ficha["status"].lower()
            self.assertIn(
                "em aberto",
                status_txt,
                f"Ficha {id_abord} não declara explicitamente o status em aberto",
            )

    def test_sinonimos_e_alias_de_busca(self):
        self.assertEqual(gravidade.obter_ficha("lqg")["identificador"], "lacos")
        self.assertEqual(gravidade.obter_ficha("strings")["identificador"], "cordas")
        self.assertEqual(gravidade.obter_ficha("cdt")["identificador"], "triangulacao_causal")
        self.assertEqual(gravidade.obter_ficha("ads/cft")["identificador"], "holografia")
        self.assertEqual(gravidade.obter_ficha("eft")["identificador"], "teoria_efetiva")
        self.assertIsNone(gravidade.obter_ficha("terradoplana"))


class TestGravidadeMapaLacunas(unittest.TestCase):
    """Validação da matriz comparativa do mapa de lacunas."""

    def test_cinco_desafios_fundamentais_completos(self):
        mapa = gravidade.mapa_lacunas()
        desafios = [
            "independencia_fundo",
            "limite_classico",
            "completude_ultravioleta",
            "testabilidade_experimental",
            "paradoxo_informacao",
        ]
        for d in desafios:
            self.assertIn(d, mapa)
            item = mapa[d]
            self.assertTrue(item.get("pergunta_chave"))
            diag = item.get("diagnosticos", {})
            for abord in TestGravidadeFichas.ABORDAGENS_ESPERADAS:
                self.assertIn(abord, diag)
                self.assertTrue(diag[abord])


class TestGravidadeComandosEFormatacao(unittest.TestCase):
    """Validação da saída em texto para o terminal."""

    def test_executar_comando_gravidade_sem_args_mostra_ajuda(self):
        saida = gravidade.executar_comando_gravidade("")
        self.assertIn("ESTUDO DA GRAVIDADE", saida)
        self.assertIn("cordas", saida)
        self.assertIn("lacos", saida)

    def test_executar_comando_gravidade_mapa(self):
        saida = gravidade.executar_comando_gravidade("mapa")
        self.assertIn("MAPA DE LACUNAS DA GRAVIDADE", saida)
        self.assertIn("INDEPENDENCIA FUNDO", saida)
        self.assertIn("Cordas:", saida)

    def test_executar_comando_gravidade_calcular(self):
        saida = gravidade.executar_comando_gravidade("calcular")
        self.assertIn("CÁLCULOS NUMÉRICOS SEGUROS VIA CALCULATOR.PY", saida)
        self.assertIn("Comprimento de Planck", saida)
        self.assertIn("Raio de Schwarzschild do Sol", saida)
        self.assertIn("[OK] Todas as grandezas calculadas batem", saida)

    def test_executar_comando_gravidade_constantes(self):
        saida = gravidade.executar_comando_gravidade("constantes")
        self.assertIn("CONSTANTES FÍSICAS AUDITADAS", saida)
        self.assertIn("Velocidade da luz no vácuo", saida)
        self.assertIn("CODATA 2018", saida)

    def test_executar_comando_gravidade_ficha_especifica(self):
        saida = gravidade.executar_comando_gravidade("cordas")
        self.assertIn("[FICHA TÉCNICA] Teoria das Cordas", saida)
        self.assertIn("AFIRMAÇÃO CENTRAL:", saida)
        self.assertIn("FONTES ABERTAS AUDITADAS:", saida)

    def test_executar_comando_gravidade_opcao_invalida(self):
        saida = gravidade.executar_comando_gravidade("invalida_opcao")
        self.assertIn("[AVISO] Opção 'invalida_opcao' não reconhecida", saida)


class TestPropostaComandoGravidade(unittest.TestCase):
    """Validação do reconhecimento de linguagem natural em proposta_comando.py."""

    def test_proposta_estudo_da_gravidade(self):
        prop = proposta_comando.identificar_proposta("estudo da gravidade")
        self.assertIsNotNone(prop)
        self.assertEqual(prop.comando, "gravidade")
        self.assertEqual(prop.argumento, "")
        self.assertEqual(prop.nivel, 1)

    def test_proposta_mapa_de_lacunas(self):
        prop = proposta_comando.identificar_proposta("ver mapa de lacunas da gravidade quantica")
        self.assertIsNotNone(prop)
        self.assertEqual(prop.comando, "gravidade")
        self.assertEqual(prop.argumento, "mapa")

    def test_proposta_grandezas_de_planck(self):
        prop = proposta_comando.identificar_proposta("calcular grandezas de planck")
        self.assertIsNotNone(prop)
        self.assertEqual(prop.comando, "gravidade")
        self.assertEqual(prop.argumento, "calcular")


class TestMainIntegracaoGravidade(unittest.TestCase):
    """Validação da integração de 'gravidade' no fluxo do Nucleo do main.py."""

    def test_comando_gravidade_direto_no_nucleo(self):
        canal = main.CanalColetor()
        nucleo = abrir_nucleo(canal)
        processou = nucleo.processar("gravidade")
        self.assertTrue(processou)
        texto = canal.texto()
        self.assertIn("ESTUDO DA GRAVIDADE", texto)

    def test_comando_gravidade_mapa_no_nucleo(self):
        canal = main.CanalColetor()
        nucleo = abrir_nucleo(canal)
        processou = nucleo.processar("gravidade mapa")
        self.assertTrue(processou)
        texto = canal.texto()
        self.assertIn("MAPA DE LACUNAS DA GRAVIDADE", texto)

    def test_comando_gravidade_calcular_no_nucleo(self):
        canal = main.CanalColetor()
        nucleo = abrir_nucleo(canal)
        processou = nucleo.processar("gravidade calcular")
        self.assertTrue(processou)
        texto = canal.texto()
        self.assertIn("Comprimento de Planck", texto)
        self.assertIn("Raio de Schwarzschild do Sol", texto)

    def test_proposta_linguagem_natural_executa_gravidade(self):
        canal = main.CanalColetor()
        nucleo = abrir_nucleo(canal)
        processou = nucleo.processar("estudo da gravidade")
        self.assertTrue(processou)
        texto = canal.texto()
        self.assertIn("Proposta: gravidade", texto)
        self.assertIn("ESTUDO DA GRAVIDADE", texto)


class TestAvaliarGravidadeScript(unittest.TestCase):
    """Validação da execução do script formal de avaliação avaliar_gravidade.py."""

    def test_executar_avaliacao_formal_2_rodadas_aprova_com_zero_falhas(self):
        res = avaliar_gravidade.executar_avaliacao(rodadas=2)
        self.assertTrue(res["aprovado"])
        self.assertEqual(res["falhas_criticas"], 0)
        self.assertEqual(res["rodadas"], 2)
        self.assertIn("RESULTADO: APROVADO", res["texto_relatorio"])


if __name__ == "__main__":
    unittest.main()
