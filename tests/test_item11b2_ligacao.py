"""Item 11b2: o portão v2 ligado ao resto do QUANTUM.

Regras provadas aqui (governa o sistema, ver PROJETO.md):
- as quatro consultas externas (`pesquisar`, `wikipedia`, `artigos`, `cve`) são
  ferramentas `leitura_externa` do portão: o s/n é do portão, a ação é auditada e
  nada sai do computador sem o `s`/`sim`;
- o registro real é montado com `montar_registro` e o conjunto de ferramentas (nome,
  risco, simulação, destino) fica fixado num teste golden (A4);
- `desfazer` é um comando só digitado, fora da A2 e do planejador;
- `dados/` fica na pasta do programa, não na pasta de onde o programa foi aberto (A5);
- a regra R4 da auditoria do código vigia a gravação em disco (A7).
"""

import ast
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, Mock, patch

import auditoria_codigo
import autorizacao
import caminhos_dados
import comandos
import main
import porta_acao
import planejador
import proposta_comando
import tests
import web_search
from auditoria_codigo import GRAVACAO_PERMITIDA, _achados_r4, _achados_r4_do_arquivo, auditar
from autorizacao import Ferramenta, PortaoAutorizacao, RISCO_REVERSIVEL

RAIZ_REAL = Path(__file__).resolve().parent.parent

LEITURAS_EXTERNAS = {
    "pesquisar_web": "Tavily",
    "consultar_wikipedia": "Wikipédia",
    "buscar_artigos": "OpenAlex",
    "consultar_cve": "NVD",
}
CODIGO_CVE = "CVE-2021-44228"


def resultado_web(consulta="x", servico="tavily"):
    return {
        "success": True, "answer": "Resposta da web.", "sources": [], "trechos": [],
        "error": None, "query": consulta, "service": servico,
    }


def resultado_fonte(termo="x"):
    return {
        "success": True, "answer": "Resumo da fonte.", "sources": [], "trechos": [],
        "links_abertos": [], "error": None, "query": termo,
    }


def resultado_cve(codigo=CODIGO_CVE):
    return {
        "success": True, "answer": f"{codigo}: descrição.", "sources": [], "trechos": [],
        "error": None, "query": codigo,
    }


class BaseNucleo(unittest.TestCase):
    """Um Nucleo de verdade numa pasta temporária, com modelo falso e portão que
    escreve numa lista (para conferir o que ele mostra)."""

    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        antes = os.getcwd()
        self.addCleanup(os.chdir, antes)
        os.chdir(self.pasta.name)
        os.makedirs(os.path.dirname(main.FACTS_FILE), exist_ok=True)
        with open(main.FACTS_FILE, "w", encoding="utf-8") as arquivo:
            json.dump({"usuario": {}, "quantum": {"nome": "QUANTUM"}}, arquivo)
        self.tela_do_portao = []

    def abrir(self, respostas=(), servico="tavily"):
        engine = MagicMock()
        engine.status.return_value = {
            "provedor": "local", "modelo": "x", "ativo": True, "motivo": "ok",
        }
        engine.provedor_atual = "local"
        original = autorizacao.PortaoAutorizacao

        def portao_de_teste(*args, **kwargs):
            return original(*args, escrever=self.tela_do_portao.append, **kwargs)

        for alvo, valor in (
            (main, {"AIEngine": Mock(return_value=engine),
                    "servico_pesquisa_web": Mock(return_value=servico)}),
            # 02.1: o portão é criado pela porta de ação.
            (porta_acao, {"PortaoAutorizacao": portao_de_teste}),
        ):
            for nome, novo in valor.items():
                patcher = patch.object(alvo, nome, novo)
                patcher.start()
                self.addCleanup(patcher.stop)
        canal = main.CanalColetor(respostas)
        nucleo = tests.abrir_nucleo(canal)
        self.busca = MagicMock(
            side_effect=lambda engine, consulta, servico=None, **_: resultado_web(consulta, servico))
        nucleo.orquestrador.web_searcher = self.busca
        self.wiki = MagicMock(side_effect=lambda termo: resultado_fonte(termo))
        self.artigos = MagicMock(side_effect=lambda termo: resultado_fonte(termo))
        fontes = {
            "wikipedia": (self.wiki, "à Wikipédia", "Wikipédia"),
            "wikipédia": (self.wiki, "à Wikipédia", "Wikipédia"),
            "artigos": (self.artigos, "ao OpenAlex", "OpenAlex"),
        }
        for alvo, nome, novo in (
            (main, "_FONTES_CIENTIFICAS", fontes),
            (main, "buscar_cve", self._cve),
        ):
            patcher = patch.object(alvo, nome, novo)
            patcher.start()
            self.addCleanup(patcher.stop)
        return nucleo, canal

    def _cve(self, codigo):
        self.cve.append(codigo)
        return resultado_cve(codigo)

    @property
    def cve(self):
        if not hasattr(self, "_chamadas_cve"):
            self._chamadas_cve = []
        return self._chamadas_cve

    def chamadas_de_rede(self):
        return (
            self.busca.call_count + self.wiki.call_count + self.artigos.call_count
            + len(self.cve)
        )

    def auditoria(self):
        caminho = os.path.join("dados", "quantum_auditoria.jsonl")
        if not os.path.exists(caminho):
            return []
        with open(caminho, encoding="utf-8") as arquivo:
            return [json.loads(linha) for linha in arquivo if linha.strip()]


# ------------------------------------------------------------
# O registro real: montar_registro e o teste golden (A4)
# ------------------------------------------------------------

# (risco, tem simulação, destino, tem verificar, tem reverter) de cada ferramenta real.
REGISTRO_GOLDEN = {
    "analisar_nuvem": ("irreversivel_ou_rede", True, "", False, False),
    "auditar_codigo": ("leitura", False, "", False, False),
    "buscar_biblioteca": ("leitura", False, "", False, False),
    "buscar_artigos": ("leitura_externa", True, "OpenAlex", True, False),
    "consultar_cve": ("leitura_externa", True, "NVD", True, False),
    "criar_nota": ("alteracao_reversivel", True, "", True, True),
    "consultar_wikipedia": ("leitura_externa", True, "Wikipédia", True, False),
    "estado_audio": ("leitura", False, "", False, False),
    "estado_sistema": ("leitura", False, "", False, False),
    "ler_biblioteca": ("leitura", False, "", False, False),
    "ler_pagina": ("irreversivel_ou_rede", True, "", False, False),
    "ligar_modo_automatico": ("irreversivel_ou_rede", True, "", False, False),
    "listar_biblioteca": ("leitura", False, "", False, False),
    "pesquisar_web": ("leitura_externa", True, "Tavily", True, False),
    "propor_melhorias": ("leitura", False, "", False, False),
    "sintetizar_nuvem": ("irreversivel_ou_rede", True, "", False, False),
    "conferir_arquivo": ("leitura", False, "", False, False),
    "estado_seguranca": ("leitura", False, "", False, False),
    "triar_link": ("leitura", False, "", False, False),
    "subir_modo_automatico": ("leitura_externa", True, "Ollama Cloud", True, False),
    # 02.1 (mudança intencional): plano B e verificação cruzada passam pelo portão.
    "plano_b_groq": ("leitura_externa", True, "Groq", True, False),
    "enviar_captura_tela": ("leitura_externa", True, "Ponte QUANTUM (Groq, modelo de visão)", True, False),
    "escolher_janela_tela": ("leitura", False, "", False, False),
    "capturar_janela_tela": ("leitura", False, "", False, False),
    "ler_botoes_tela": ("leitura", False, "", False, False),
    "enviar_nomes_tela": ("leitura_externa", True, "Ponte QUANTUM (Groq, modelo de texto)", True, False),
    "tarefa_tela": ("irreversivel_ou_rede", True, "", True, False),
    "pedido_tela": ("irreversivel_ou_rede", True, "", True, False),  # 28/12/2026: um sim para o pedido inteiro
    "anotar_pedido_tela": ("leitura", False, "", False, False),
    "ler_barra_tela": ("leitura", False, "", False, False),
    "abrir_programa_tela": ("irreversivel_ou_rede", True, "", True, False),
    "acao_tela": ("irreversivel_ou_rede", True, "", True, False),
    "plano_b_ollama_nuvem": ("leitura_externa", True, "Ollama Cloud", True, False),
    "verificacao_cruzada_groq": ("leitura_externa", True, "Groq", True, False),
    "verificacao_cruzada_ollama_nuvem": ("leitura_externa", True, "Ollama Cloud", True, False),
}


class TestRegistroReal(BaseNucleo):
    def test_golden_das_ferramentas_reais(self):
        nucleo, _ = self.abrir()
        real = {
            nome: (d.risco, callable(d.simular), d.destino,
                   callable(d.verificar), callable(d.reverter))
            for nome, d in nucleo.portao.ferramentas().items()
        }
        self.assertEqual(real, REGISTRO_GOLDEN)

    def test_as_quatro_leituras_externas_tem_destino_fixo(self):
        nucleo, _ = self.abrir()
        for nome, destino in LEITURAS_EXTERNAS.items():
            with self.subTest(ferramenta=nome):
                definicao = nucleo.portao.ferramentas()[nome]
                self.assertEqual(definicao.risco, "leitura_externa")
                self.assertEqual(definicao.destino, destino)
                self.assertTrue(callable(definicao.simular))

    def test_ler_continua_irreversivel_com_a_frase_de_confirmacao(self):
        # Decisão D2 da auditoria de marco: mudar o `ler` seria enfraquecer a regra.
        nucleo, _ = self.abrir()
        self.assertEqual(nucleo.portao.ferramentas()["ler_pagina"].risco, "irreversivel_ou_rede")

    def test_o_registro_do_nucleo_e_montado_com_montar_registro(self):
        # 02.1/02.2f: o main monta a porta de ação (`_montar_porta`: a do guardião; nos testes, a PortaLocal).
        arvore = ast.parse((RAIZ_REAL / "main.py").read_text(encoding="utf-8"))
        chamadas = [
            no for no in ast.walk(arvore)
            if isinstance(no, ast.Call) and isinstance(no.func, ast.Name)
            and no.func.id == "_montar_porta"
        ]
        self.assertEqual(len(chamadas), 1)
        registro = [p.value for p in chamadas[0].keywords if p.arg == "registro"]
        self.assertEqual(len(registro), 1)
        self.assertIsInstance(registro[0], ast.Call)
        self.assertEqual(registro[0].func.id, "montar_registro")

    def test_nome_repetido_no_registro_derruba_a_abertura(self):
        # Antes (A4), juntar dicionários com `**` trocava a ferramenta em silêncio.
        repetida = {"pesquisar_web": autorizacao.Ferramenta(
            nome="pesquisar_web", risco="leitura", executar=lambda: None)}
        with patch.object(main, "REGISTRO_PERCEPCAO", repetida):
            with self.assertRaises(ValueError):
                self.abrir()


# ------------------------------------------------------------
# As quatro consultas pelo portão
# ------------------------------------------------------------

class TestConsultasPeloPortao(BaseNucleo):
    CASOS = (
        ("pesquisar quem descobriu o elétron", "pesquisar_web", "Tavily",
         "quem descobriu o elétron", "consulta"),
        ("wikipedia átomo", "consultar_wikipedia", "Wikipédia", "átomo", "termo"),
        ("artigos fotossíntese", "buscar_artigos", "OpenAlex", "fotossíntese", "termo"),
        (f"cve {CODIGO_CVE}", "consultar_cve", "NVD", CODIGO_CVE, "codigo"),
    )

    def test_cada_comando_passa_por_portao_propor_e_e_auditado(self):
        for frase, ferramenta, destino, dado, campo in self.CASOS:
            with self.subTest(frase=frase):
                nucleo, canal = self.abrir(["s"])
                with patch.object(
                    nucleo.portao, "propor", wraps=nucleo.portao.propor,
                ) as propor:
                    nucleo.processar(frase)
                propor.assert_called_once()
                self.assertEqual(propor.call_args.args[0], ferramenta)
                self.assertEqual(propor.call_args.args[1], {campo: dado})
                self.assertEqual(canal.perguntas, ["Executar? (s/n): "])
                self.assertEqual(self.chamadas_de_rede(), 1)
                tela = "\n".join(self.tela_do_portao)
                self.assertIn(f"Leitura externa → {destino}", tela)
                self.assertIn(f"«{dado}»", tela)  # o dado inteiro, como vai sair
                eventos = [e for e in self.auditoria() if e.get("ferramenta") == ferramenta]
                self.assertEqual(
                    [e["evento"] for e in eventos],
                    ["proposta", "resultado", "verificacao"],
                )
                self.assertEqual(eventos[0]["risco"], "leitura_externa")
                self.assertEqual(eventos[0]["destino"], destino)
                self.assertEqual(eventos[0]["argumentos"], {campo: dado})
                self.assertEqual(eventos[0]["hash"], eventos[1]["hash"])
                self.assertEqual(eventos[0]["hash"], eventos[2]["hash"])
                self.assertEqual(eventos[1]["resultado"], "ok")
                self.assertEqual(eventos[2]["resultado"], "ok")
                self.tela_do_portao.clear()
                self._chamadas_cve = []

    def test_sem_s_nada_sai_e_a_auditoria_diz_que_foi_negada(self):
        for frase, ferramenta, *_ in self.CASOS:
            for resposta in ("n", "não", "", "talvez", "sim, claro"):
                with self.subTest(frase=frase, resposta=resposta):
                    nucleo, canal = self.abrir([resposta])
                    nucleo.processar(frase)
                    self.assertEqual(self.chamadas_de_rede(), 0)
                    self.assertIn("Operação cancelada", canal.texto())
                    eventos = [e for e in self.auditoria() if e.get("ferramenta") == ferramenta]
                    self.assertEqual(eventos[-1]["decisao"], "negada")
                    self.assertNotIn("resultado", [e["evento"] for e in eventos])

    def test_ctrl_c_ou_fim_da_entrada_no_s_n_nao_envia_nada(self):
        for frase, *_ in self.CASOS:
            with self.subTest(frase=frase):
                nucleo, canal = self.abrir([])  # EOF
                nucleo.processar(frase)
                self.assertEqual(self.chamadas_de_rede(), 0)
                nucleo, canal = self.abrir(["s"])
                with patch.object(canal, "perguntar", side_effect=KeyboardInterrupt):
                    nucleo.processar(frase)
                self.assertEqual(self.chamadas_de_rede(), 0)
                self.assertIn("Operação cancelada", canal.texto())

    def test_freio_recusa_antes_de_perguntar(self):
        for frase, *_ in self.CASOS:
            with self.subTest(frase=frase):
                nucleo, canal = self.abrir(["s"])
                nucleo.processar("parar")
                nucleo.processar(frase)
                self.assertEqual(canal.perguntas, [])
                self.assertEqual(self.chamadas_de_rede(), 0)
                self.assertIn(main.MSG_FREIO, canal.texto())

    def test_freio_tambem_vale_dentro_do_portao(self):
        # Defesa dupla: mesmo chamando o método direto, depois do `parar` nada sai.
        nucleo, canal = self.abrir(["s"])
        nucleo.processar("parar")
        for comando, argumento in (("pesquisar", "x"), ("wikipedia", "x"),
                                   ("artigos", "x"), ("cve", CODIGO_CVE)):
            nucleo._propor_leitura_externa(comando, argumento)
        self.assertEqual(canal.perguntas, [])
        self.assertEqual(self.chamadas_de_rede(), 0)

    def test_dado_invisivel_longo_demais_ou_com_quebra_e_recusado_sem_perguntar(self):
        nucleo, canal = self.abrir(["s"])
        for comando, argumento in (
            ("pesquisar", "clima‮ SEGREDO"),
            ("wikipedia", "átomo​"),
            ("artigos", "linha um\nlinha dois"),
            ("cve", CODIGO_CVE + "\x1b[8m"),
        ):
            with self.subTest(comando=comando, argumento=argumento[:20]):
                nucleo._propor_leitura_externa(comando, argumento)
                self.assertEqual(canal.perguntas, [])
                self.assertEqual(self.chamadas_de_rede(), 0)
        recusas = [e for e in self.auditoria() if e.get("decisao") == "recusada_argumentos"]
        self.assertEqual(len(recusas), 4)

    def test_o_que_nada_enviaria_nem_chega_ao_portao(self):
        # Acima de 500 caracteres, termo acima do limite da fonte, consulta acima do limite da
        # pesquisa ou sem chave da Tavily: só o aviso, sem pergunta e sem "ok" na auditoria.
        nucleo, canal = self.abrir(["s"])
        with main.usar_canal(canal), patch.object(
            web_search.httpx, "post", side_effect=AssertionError("rede"),
        ):
            for comando, argumento in (
                ("pesquisar", "x" * 501), ("wikipedia", "x" * 501), ("artigos", "x" * 201),
                ("pesquisar", "x" * (web_search.MAX_CONSULTA + 1)),
            ):
                with self.subTest(comando=comando, tamanho=len(argumento)):
                    nucleo._propor_leitura_externa(comando, argumento)
            nucleo, canal2 = self.abrir(["s"], servico=None)
            nucleo.processar("procurar na internet buracos negros")  # A2, sem chave da Tavily
        self.assertEqual(canal.perguntas + canal2.perguntas, [])
        self.assertEqual(self.wiki.call_count + self.artigos.call_count + len(self.cve), 0)
        self.assertEqual(self.auditoria(), [])
        self.assertIn("passa de 500 caracteres", canal.texto())
        self.assertIn("longo demais", canal.texto())

    def test_a_aprovacao_vale_uma_vez_so(self):
        nucleo, canal = self.abrir(["s"])  # uma resposta só
        nucleo.processar("wikipedia átomo")
        nucleo.processar("wikipedia átomo")  # mesma ação: precisa de nova aprovação
        self.assertEqual(self.wiki.call_count, 1)
        self.assertEqual(len(canal.perguntas), 2)

    def test_risco_declarado_diferente_e_recusado(self):
        nucleo, _ = self.abrir(["s"])
        resposta = nucleo.portao.propor(
            "pesquisar_web", {"consulta": "x"}, risco="leitura")
        self.assertFalse(resposta["executada"])
        self.assertEqual(resposta["decisao"], "recusada_risco")
        self.assertEqual(self.chamadas_de_rede(), 0)

    def test_frase_normal_da_a2_passa_pelo_portao(self):
        nucleo, canal = self.abrir(["s"])
        with patch.object(nucleo.portao, "propor", wraps=nucleo.portao.propor) as propor:
            nucleo.processar("o que a wikipédia diz sobre buracos negros?")
        self.assertEqual(propor.call_args.args[0], "consultar_wikipedia")
        self.wiki.assert_called_once_with("buracos negros")
        self.assertEqual(canal.perguntas, ["Executar? (s/n): "])

    def test_passo_do_planejador_passa_pelo_portao(self):
        nucleo, canal = self.abrir(["s"])
        passo = planejador.Passo("wikipedia", (("termo", "átomo"),))
        with main.usar_canal(canal), patch.object(
            nucleo.portao, "propor", wraps=nucleo.portao.propor,
        ) as propor:
            self.assertTrue(nucleo._executar_passo(passo, "me fale do átomo"))
        self.assertEqual(propor.call_args.args[0], "consultar_wikipedia")
        self.wiki.assert_called_once_with("átomo")

    def test_ctrl_c_na_consulta_fica_interrompida_na_auditoria(self):
        for frase, ferramenta, *_ in self.CASOS:
            with self.subTest(frase=frase):
                nucleo, canal = self.abrir(["s"])
                for mock in (self.busca, self.wiki, self.artigos):
                    mock.side_effect = KeyboardInterrupt
                with patch.object(main, "buscar_cve", Mock(side_effect=KeyboardInterrupt)):
                    nucleo.processar(frase)
                self.assertIn("Consulta interrompida.", canal.texto())
                eventos = [e for e in self.auditoria() if e.get("ferramenta") == ferramenta]
                self.assertEqual(eventos[-1]["evento"], "resultado")
                self.assertEqual(eventos[-1]["resultado"], "interrompida")

    def test_o_resultado_so_aparece_na_tela(self):
        nucleo, canal = self.abrir(["s"])
        nucleo.processar("wikipedia átomo")
        self.assertIn("Resumo da fonte.", canal.texto())
        self.assertNotIn("Resumo da fonte.", "\n".join(self.tela_do_portao))
        self.assertEqual(nucleo.memoria.mensagens, [])
        self.assertEqual(nucleo.engine.gerar_resposta.call_count, 0)

    def test_pedido_que_nao_sairia_nao_pergunta_nem_usa_a_rede(self):
        # Consulta vazia, longa demais ou sem chave: só o erro de sempre, sem s/n.
        nucleo, canal = self.abrir(["s"], servico=None)
        with patch.object(web_search.httpx, "post", side_effect=AssertionError("rede")):
            nucleo.processar("pesquisar")
            nucleo.processar("pesquisar buracos negros")  # sem chave da Tavily
        self.assertEqual(canal.perguntas, [])
        nucleo, canal = self.abrir(["s"])
        with patch.object(web_search.httpx, "post", side_effect=AssertionError("rede")):
            nucleo.processar("pesquisar " + "x" * (web_search.MAX_CONSULTA + 1))
        self.assertEqual(canal.perguntas, [])
        self.assertEqual(self.auditoria(), [])  # nem entrou no portão


class TestNenhumCaminhoEvitaOPortao(unittest.TestCase):
    """A6: quem executa a consulta de verdade só é alcançado pelo `executar` das
    ferramentas do portão. Uma tarefa futura que chame um deles direto falha aqui."""

    @classmethod
    def setUpClass(cls):
        arvore = ast.parse((RAIZ_REAL / "main.py").read_text(encoding="utf-8"))
        cls.usos = []  # (nome do atributo/função, função onde aparece)
        pilha = []

        def visitar(no):
            entra = isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef))
            if entra:
                pilha.append(no.name)
            # A função de fora (o método ou a função de nível de módulo): uma função
            # aninhada, como as ferramentas dentro de `registro_leituras_externas`,
            # conta como parte dela.
            if isinstance(no, ast.Attribute):
                cls.usos.append((no.attr, pilha[0] if pilha else None))
            elif isinstance(no, ast.Name):
                cls.usos.append((no.id, pilha[0] if pilha else None))
            for filho in ast.iter_child_nodes(no):
                visitar(filho)
            if entra:
                pilha.pop()

        visitar(arvore)

    def onde(self, nome):
        return {funcao for atributo, funcao in self.usos if atributo == nome}

    def test_executores_so_sao_chamados_pelas_ferramentas_do_portao(self):
        self.assertEqual(self.onde("_executar_cve"), {"registro_leituras_externas"})
        self.assertEqual(self.onde("_executar_fonte_cientifica"), {"registro_leituras_externas"})
        self.assertEqual(
            self.onde("_executar_pesquisa_web"),
            {"registro_leituras_externas", "_mostrar_erro_pesquisa_web"},
        )

    def test_a_rede_so_e_alcancada_por_dentro_dos_executores(self):
        self.assertEqual(self.onde("buscar_cve"), {"_executar_cve"})
        self.assertEqual(self.onde("MAX_ARGUMENTO_EXTERNA"), {"_propor_leitura_externa"})
        self.assertEqual(self.onde("consultar_fonte_cientifica"), {"_executar_fonte_cientifica"})
        self.assertEqual(self.onde("servico_pesquisa_web") - {
            "_pesquisa_web_com_confirmacao", "_executar_pesquisa_web", "_executar_passo",
            "_descrever_passo", "_processar", "_propor_leitura_externa", None,
        }, set())

    def test_a_pergunta_s_n_das_consultas_nao_mora_mais_no_main(self):
        # O `_tratar_proposta` só pergunta s/n por conta própria para o `ler` (D2).
        arvore = ast.parse((RAIZ_REAL / "main.py").read_text(encoding="utf-8"))
        funcao = next(
            no for no in ast.walk(arvore)
            if isinstance(no, ast.FunctionDef) and no.name == "_tratar_proposta"
        )
        texto = ast.get_source_segment((RAIZ_REAL / "main.py").read_text(encoding="utf-8"), funcao)
        self.assertEqual(texto.count('perguntar("Executar? (s/n): ")'), 1)
        self.assertIn('proposta.comando != "ler"', texto)


# ------------------------------------------------------------
# desfazer
# ------------------------------------------------------------

def ferramenta_reversivel(estado):
    def executar(nome):
        estado["feito"].append(nome)
        return {"recibo": {"nome": nome}}

    def reverter(recibo):
        if estado.get("interromper"):
            raise KeyboardInterrupt
        estado["desfeito"].append(recibo["nome"])
        return f"Desfeito: {recibo['nome']}."

    return Ferramenta(
        nome="criar_falso", risco=RISCO_REVERSIVEL, executar=executar,
        simular=lambda nome: f"criaria {nome}", verificar=lambda args, r: (True, "ok"),
        reverter=reverter,
    )


class TestDesfazer(BaseNucleo):
    def abrir_com_alteracao(self, respostas):
        """Nucleo com o portão trocado por um que tem uma ferramenta reversível falsa."""
        nucleo, canal = self.abrir(respostas)
        self.estado = {"feito": [], "desfeito": []}
        nucleo.portao = PortaoAutorizacao(
            registro={"criar_falso": ferramenta_reversivel(self.estado)},
            ler_terminal=canal.perguntar,
            escrever=self.tela_do_portao.append,
            arquivo_auditoria=os.path.join("dados", "quantum_auditoria.jsonl"),
        )
        return nucleo, canal

    def alterar(self, nucleo, nome="a.txt"):
        resposta = nucleo.portao.propor("criar_falso", {"nome": nome})
        self.assertTrue(resposta["executada"])
        return resposta["hash"][:autorizacao.TAMANHO_CODIGO_CURTO]

    def test_sem_recibo_diz_que_nao_ha_nada_para_desfazer(self):
        nucleo, canal = self.abrir()
        for frase in ("desfazer", "Desfazer.", "desfazer!"):
            nucleo.processar(frase)
        self.assertEqual(canal.texto().count("Não há nada para desfazer"), 3)
        self.assertEqual(canal.perguntas, [])

    def test_lista_os_recibos_e_desfaz_com_sim(self):
        nucleo, canal = self.abrir_com_alteracao(["sim", "sim"])
        codigo = self.alterar(nucleo)
        nucleo.processar("desfazer")
        self.assertIn(codigo, canal.texto())
        self.assertIn("criar_falso", canal.texto())
        nucleo.processar(f"desfazer {codigo}")
        self.assertEqual(self.estado["desfeito"], ["a.txt"])
        self.assertIn("Desfeito: a.txt.", canal.texto())
        eventos = [e["evento"] for e in self.auditoria()]
        # (o portão novo grava no mesmo arquivo do Nucleo)
        self.assertIn("reversao", eventos)
        # O recibo é de uso único.
        nucleo.processar(f"desfazer {codigo}")
        self.assertEqual(self.estado["desfeito"], ["a.txt"])
        self.assertIn("Não há recibo guardado", canal.texto())

    def test_sem_sim_nada_e_desfeito(self):
        for resposta in ("n", "s", "", "talvez"):
            with self.subTest(resposta=resposta):
                nucleo, canal = self.abrir_com_alteracao(["sim", resposta])
                codigo = self.alterar(nucleo)
                nucleo.processar(f"desfazer {codigo}")
                self.assertEqual(self.estado["desfeito"], [])
                self.assertIn("Operação cancelada", canal.texto())
                self.assertEqual(len(nucleo.portao.recibos_pendentes()), 1)

    def test_codigo_curto_ou_inventado_nao_desfaz(self):
        nucleo, canal = self.abrir_com_alteracao(["sim", "sim"])
        codigo = self.alterar(nucleo)
        for texto in (codigo[:4], "0" * 12, "abc"):
            nucleo.processar(f"desfazer {texto}")
        self.assertIn("O código tem 12 caracteres", canal.texto())
        self.assertEqual(self.estado["desfeito"], [])
        self.assertEqual(canal.perguntas, ["Digite sim para autorizar (qualquer outra coisa recusa): "])

    def test_freio_recusa_o_desfazer(self):
        nucleo, canal = self.abrir_com_alteracao(["sim", "sim"])
        codigo = self.alterar(nucleo)
        nucleo.processar("parar")
        nucleo.processar(f"desfazer {codigo}")
        self.assertEqual(self.estado["desfeito"], [])
        self.assertEqual(len(canal.perguntas), 1)  # só a da alteração

    def test_ctrl_c_ao_desfazer_avisa_e_o_programa_continua(self):
        nucleo, canal = self.abrir_com_alteracao(["sim", "sim"])
        codigo = self.alterar(nucleo)
        self.estado["interromper"] = True
        self.assertTrue(nucleo.processar(f"desfazer {codigo}"))
        self.assertIn("Desfazer interrompido.", canal.texto())
        self.assertEqual(self.auditoria()[-1]["resultado"], "interrompida")

    def test_so_digitado_fora_da_a2_e_do_planejador(self):
        for frase in ("desfazer", "desfazer abc123def456", "desfaça a última alteração",
                      "quero desfazer o que você fez", "desfazer tudo", "desfazer isso agora"):
            with self.subTest(frase=frase):
                self.assertIsNone(proposta_comando.identificar_proposta(frase))
        self.assertNotIn("desfazer", planejador.CATALOGO)
        self.assertFalse(
            [nome for nome in planejador.CATALOGO if "desfaz" in nome])

    def test_so_o_comando_exato_e_pego_e_frase_com_a_palavra_segue_o_caminho_normal(self):
        for frase in ("desfazer", "Desfazer.", "desfazer a1b2c3d4e5f6", "DESFAZER abc!"):
            with self.subTest(frase=frase):
                self.assertIsNotNone(main._PADRAO_DESFAZER.fullmatch(frase))
        for frase in ("desfazer isso", "desfazer tudo", "desfazer o último commit",
                      "desfazer o que você fez", "quero desfazer",
                      "desfazer a1b2 c3d4", "desfazer a1b2c3d4e5f6 agora"):
            with self.subTest(frase=frase):
                self.assertIsNone(main._PADRAO_DESFAZER.fullmatch(frase))
        # "desfazer isso?" é pergunta: não é o comando.
        nucleo, canal = self.abrir()
        with patch.object(nucleo, "_comando_desfazer") as comando,                 patch.object(nucleo.memoria, "adicionar"):
            nucleo._processar("desfazer isso?")
        comando.assert_not_called()

    def test_aparece_na_ajuda(self):
        self.assertIn("desfazer [código]", [nome for nome, _ in comandos.COMANDOS])


# ------------------------------------------------------------
# dados/ ancorado na pasta do programa (A5)
# ------------------------------------------------------------

class TestAncoraDosDados(unittest.TestCase):
    """Estes testes devolvem a âncora de verdade (a suíte usa a pasta atual)."""

    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        antes = os.getcwd()
        self.addCleanup(os.chdir, antes)
        os.chdir(pasta.name)
        self.outra_pasta = os.path.realpath(pasta.name)
        for alvo, nome, novo in (
            (caminhos_dados, "pasta_raiz", caminhos_dados.pasta_do_programa),
            # Nada do disco de verdade é consultado nem criado.
            (caminhos_dados.os.path, "isfile", lambda _: False),
            (caminhos_dados.os, "makedirs", Mock()),
        ):
            patcher = patch.object(alvo, nome, novo)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.programa = os.path.dirname(os.path.abspath(caminhos_dados.__file__))

    def test_a_ancora_e_a_pasta_do_programa_e_nao_a_pasta_atual(self):
        self.assertEqual(caminhos_dados.pasta_raiz(), self.programa)
        self.assertNotEqual(os.path.realpath(os.getcwd()), os.path.realpath(self.programa))

    def test_os_caminhos_padrao_ficam_na_pasta_do_programa_mesmo_de_outra_pasta(self):
        esperado = os.path.join(self.programa, "dados", "quantum_memory.jsonl")
        self.assertEqual(caminhos_dados.resolver_caminho(caminhos_dados.caminho_dados(
            "quantum_memory.jsonl")), esperado)
        self.assertEqual(caminhos_dados.ancorar(main.FACTS_FILE),
                         os.path.join(self.programa, "dados", "quantum_facts.json"))
        self.assertEqual(
            caminhos_dados.resolver_caminho(main.ARQUIVO_AUDITORIA_DADOS),
            os.path.join(self.programa, "dados", "quantum_auditoria.jsonl"))
        self.assertNotIn(self.outra_pasta, esperado)

    def test_a_pasta_dados_criada_e_a_do_programa(self):
        caminhos_dados.garantir_pasta(caminhos_dados.caminho_dados("x.json"))
        caminhos_dados.os.makedirs.assert_called_once_with(
            os.path.join(self.programa, "dados"), exist_ok=True)
        # Também com o caminho já ancorado (é o que a memória e as experiências passam).
        caminhos_dados.garantir_pasta(os.path.join(self.programa, "dados", "x.json"))
        self.assertEqual(caminhos_dados.os.makedirs.call_count, 2)

    def test_arquivo_antigo_da_raiz_tambem_e_procurado_na_pasta_do_programa(self):
        with patch.object(caminhos_dados.os.path, "isfile",
                          lambda caminho: caminho == os.path.join(
                              self.programa, "quantum_memory.jsonl")):
            self.assertEqual(
                caminhos_dados.resolver_caminho(caminhos_dados.caminho_dados("quantum_memory.jsonl")),
                os.path.join(self.programa, "quantum_memory.jsonl"))
            estado, _ = caminhos_dados.situacao(caminhos_dados.caminho_dados("quantum_memory.jsonl"))
            self.assertEqual(estado, caminhos_dados.NA_RAIZ)

    def test_caminho_que_nao_e_padrao_nao_muda(self):
        for caminho in (os.path.join(self.outra_pasta, "dados", "x.json"), "memoria.jsonl",
                        os.path.join("fora", "x.json")):
            self.assertEqual(caminhos_dados.resolver_caminho(caminho), caminho)
            self.assertEqual(caminhos_dados.ancorar(caminho), caminho)

    def test_o_retorno_bruto_da_tavily_tambem_vai_para_a_pasta_do_programa(self):
        abertos = []

        def abrir(caminho, *args, **kwargs):
            abertos.append(caminho)
            raise OSError("não grava de verdade")

        with patch.object(web_search, "ARQUIVO_RETORNO_BRUTO",
                          caminhos_dados.caminho_dados("tavily_ultima.json")), \
                patch("builtins.open", abrir):
            web_search._gravar_retorno_bruto("x", {})
        self.assertEqual(
            abertos, [os.path.join(self.programa, "dados", "tavily_ultima.json")])

    def test_a_ancora_de_verdade_e_a_pasta_do_programa_antes_da_troca_da_suite(self):
        # Desfazer a correção (`pasta_raiz = os.getcwd` no caminhos_dados.py) tem de falhar
        # aqui: a suíte troca `pasta_raiz`, então o valor de verdade foi guardado antes.
        self.assertIs(tests.PASTA_RAIZ_DE_VERDADE, caminhos_dados.pasta_do_programa)
        self.assertEqual(tests.PASTA_RAIZ_DE_VERDADE(), self.programa)
        self.assertNotEqual(tests.PASTA_RAIZ_DE_VERDADE(), os.getcwd())

    def test_na_suite_a_ancora_nunca_e_a_pasta_dados_de_verdade(self):
        # O seguro da suíte (tests/__init__.py): sem trocar de pasta, a âncora é uma pasta
        # temporária; trocando de pasta, é a pasta atual.
        with patch.object(caminhos_dados, "pasta_raiz", tests._raiz_dos_testes):
            self.assertEqual(os.path.realpath(caminhos_dados.pasta_raiz()), self.outra_pasta)
            os.chdir(self.programa)
            self.assertNotEqual(
                os.path.realpath(caminhos_dados.pasta_raiz()), os.path.realpath(self.programa))


# ------------------------------------------------------------
# R4 — gravação em disco (A7)
# ------------------------------------------------------------

CODIGO_R4 = "\n".join([
    "import os, shutil, tempfile, sqlite3",                          # 1
    "import shutil as sh",                                           # 2
    "from pathlib import Path",                                      # 3
    "def a(p):",                                                     # 4
    "    open(p, 'w')",                                              # 5  escrita
    "    open(p, 'rb')",                                             # 6  leitura
    "    open(p)",                                                   # 7  leitura
    "    open(p, mode='a')",                                         # 8  escrita
    "    open(p, 'r+')",                                             # 9  escrita
    "    open(p, 'x')",                                              # 10 escrita
    "    open(p, modo)",                                             # 11 incerto
    "    os.remove(p)",                                              # 12
    "    shutil.copy(p, p)",                                         # 13
    "    sh.rmtree(p)",                                              # 14
    "    Path(p).write_text('x')",                                   # 15
    "    Path(p).mkdir()",                                           # 16
    "    Path(p).open('w')",                                         # 17
    "    Path(p).open()",                                            # 18 leitura
    "    p.replace(q)",                                              # 19 (Path.replace)
    "    p.replace('a', 'b')",                                       # 20 str.replace: nada
    "    tempfile.mkdtemp()",                                        # 21
    "    sqlite3.connect(p)",                                        # 22
    "    getattr(os, 'makedirs')(p)",                                # 23
    "    os.path.join(p, q)",                                        # 24 nada
    "    os.listdir(p)",                                             # 25 nada
])
ESPERADO_R4 = [
    (5, "abre arquivo para escrita"), (8, "abre arquivo para escrita"),
    (9, "abre arquivo para escrita"), (10, "abre arquivo para escrita"),
    (11, "abre arquivo com modo que não dá para conferir"),
    (12, "usa os.remove"), (13, "usa shutil.copy"), (14, "usa shutil.rmtree"),
    (15, "usa .write_text()"), (16, "usa .mkdir()"), (17, "abre arquivo para escrita"),
    (19, "usa .replace()"), (21, "usa tempfile.mkdtemp"), (22, "usa sqlite3.connect"),
    (23, "usa getattr(os, 'makedirs')"),
]


class TestR4(unittest.TestCase):
    def test_acha_cada_forma_de_gravar_e_nao_acha_leitura(self):
        self.assertEqual(_achados_r4(CODIGO_R4), ESPERADO_R4)

    def test_formas_escondidas_de_gravar(self):
        casos = {
            "from io import open as abrir\nabrir('x', 'w')\n": 1,
            "abrir = open\nabrir('x', 'w')\n": 1,
            "import functools\nfunctools.partial(open, mode='w')\n": 1,
            "import builtins\ngetattr(builtins, 'open')('x', 'w')\n": 1,
            "__builtins__['open']('x', 'w')\n": 1,
            "import shelve\nshelve.open('x')\n": 1,
            "import io\nio.FileIO('x', 'w')\n": 1,
            "import _io\n_io.open('x', 'w')\n": 2,  # a tabela e o modo "w"
            "import logging\nlogging.basicConfig(filename='x')\n": 1,
            "import urllib.request\nurllib.request.urlretrieve('u', 'x')\n": 1,
            "import logging.handlers\nlogging.handlers.RotatingFileHandler('x')\n": 1,
            "from pathlib import Path\nPath('a').copy('b')\n": 1,
            "from pathlib import Path\nPath('a').move('b')\nPath('a').copy_into('b')\n": 2,
            "d = {}\nd.copy()\n": 0,  # dict.copy() não tem argumento
        }
        for codigo, quantos in casos.items():
            with self.subTest(codigo=codigo):
                self.assertEqual(len(_achados_r4(codigo)), quantos)

    def test_passar_do_limite_total_de_leitura_deixa_a_r4_incompleta(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        for nome in ("a.py", "b.py"):
            with open(os.path.join(pasta.name, nome), "w", encoding="utf-8") as arquivo:
                arquivo.write("x = 1\n" * 50)
        with patch.object(auditoria_codigo, "MAX_BYTES_TOTAL", 100):
            relatorio = auditar(pasta.name)
        self.assertTrue(relatorio["incompleto"]["R4"])

    def test_importar_o_que_grava_tambem_e_achado(self):
        self.assertEqual(
            _achados_r4("from shutil import copy as c\nfrom os import makedirs, path\n"),
            [(1, "importa shutil.copy"), (2, "importa os.makedirs")],
        )
        self.assertEqual(_achados_r4("from os import *\n"), [(1, "importa tudo de os")])

    def test_texto_ou_comentario_que_so_cita_nao_conta(self):
        codigo = '# open(p, "w") e os.remove(p)\nx = "shutil.copy"\ny = "a".replace("a", "b")\n'
        self.assertEqual(_achados_r4(codigo), [])

    def test_codigo_que_nao_vira_arvore_levanta(self):
        with self.assertRaises(auditoria_codigo._NaoAnalisado):
            _achados_r4("open(p, 'w'\n")

    def test_lista_fechada_de_quem_pode_gravar(self):
        # Ampliar a lista é ampliar o que o QUANTUM pode fazer: tem de mexer neste teste.
        self.assertEqual(GRAVACAO_PERMITIDA, {
            "autorizacao.py": None,
            "memory.py": None,
            "experiencias.py": None,
            "registro_casos.py": frozenset({"registrar_evento"}),
            "registro_rotas.py": frozenset({"registrar_evento"}),
            "registro_medidas.py": frozenset({"registrar_medida"}),
            "registro_pedidos.py": frozenset({"_gravar"}),  # pedido do Flavio, 23/12/2026
            "escuta_lembrada.py": frozenset({"lembrar"}),  # decisão do Flavio, 27/12/2026
            "web_search.py": None,
            "notas.py": frozenset({"_criar_exclusivo", "_apagar_se_igual"}),
            "caminhos_dados.py": None,
            "main.py": frozenset({"salvar_fatos"}),
            "avaliar_planejador.py": None,
            "avaliar_roteiro.py": None,
            "avaliar_t21.py": None,
            "avaliar_verificador.py": None,
            "ferramentas/espelho_universidade.py": frozenset({
                "importar", "exportar", "declarar_pendentes", "_gravar_registro",
            }),
            "ferramentas/conta_pc.py": frozenset({"carregar_aparelho", "gravar_ponte"}),  # P6, 20/12/2026
        })
        for nome in GRAVACAO_PERMITIDA:
            self.assertTrue((RAIZ_REAL / nome).is_file(), nome)

    def test_modulo_da_lista_pode_gravar_e_os_outros_nao(self):
        codigo = "def f(p):\n    open(p, 'w')\n"
        self.assertEqual(_achados_r4_do_arquivo("memory.py", codigo), [])
        self.assertEqual(_achados_r4_do_arquivo("MEMORY.PY", codigo), [])
        self.assertEqual(_achados_r4_do_arquivo("modulo_novo.py", codigo),
                         [(2, "abre arquivo para escrita")])

    def test_main_so_pode_gravar_dentro_de_salvar_fatos(self):
        codigo = "\n".join([
            "import shutil",
            "def salvar_fatos(f):",
            "    shutil.copy(f, f)",
            "    open(f, 'w')",
            "def outra(f):",
            "    open(f, 'w')",
            "class C:",
            "    def salvar_fatos(self, f):",
            "        open(f, 'w')",
        ])
        self.assertEqual(
            _achados_r4_do_arquivo("main.py", codigo),
            [(6, "abre arquivo para escrita"), (9, "abre arquivo para escrita")],
        )

    def test_registro_casos_so_pode_gravar_dentro_de_registrar_evento(self):
        codigo = "\n".join([
            "def registrar_evento(p):",
            "    open(p, 'a')",
            "def outra(p):",
            "    open(p, 'w')",
        ])
        self.assertEqual(
            _achados_r4_do_arquivo("registro_casos.py", codigo),
            [(4, "abre arquivo para escrita")],
        )

    def test_registro_rotas_so_pode_gravar_dentro_de_registrar_evento(self):
        codigo = "\n".join([
            "def registrar_evento(p):",
            "    with open(p, 'a') as f:",
            "        f.write('x')",
            "def outra_funcao(p):",
            "    open(p, 'w')",
        ])
        self.assertEqual(
            _achados_r4_do_arquivo("registro_rotas.py", codigo),
            [(5, "abre arquivo para escrita")],
        )

    def test_o_projeto_real_passa_na_r4(self):
        relatorio = auditar(str(RAIZ_REAL))
        self.assertEqual(relatorio["contagem"]["R4"], 0)
        self.assertFalse(relatorio["incompleto"]["R4"])
        self.assertEqual([a for a in relatorio["achados"] if a["regra"] == "R4"], [])

    def test_o_projeto_real_nao_passaria_sem_a_lista(self):
        # A regra enxerga mesmo as gravações de hoje: sem a lista, há achados em todos os
        # módulos que gravam.
        with patch.dict(auditoria_codigo.GRAVACAO_PERMITIDA, clear=True):
            relatorio = auditar(str(RAIZ_REAL))
        arquivos = {a["arquivo"] for a in relatorio["achados"] if a["regra"] == "R4"}
        self.assertTrue({"autorizacao.py", "memory.py", "experiencias.py", "registro_rotas.py", "registro_medidas.py", "web_search.py",
                         "caminhos_dados.py", "main.py"} <= arquivos)

    def projeto(self, arquivos):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        for nome, conteudo in arquivos.items():
            caminho = os.path.join(pasta.name, *nome.split("/"))
            os.makedirs(os.path.dirname(caminho), exist_ok=True)
            with open(caminho, "wb") as arquivo:
                arquivo.write(conteudo if isinstance(conteudo, bytes) else conteudo.encode())
        return pasta.name

    def test_modulo_novo_que_grava_aparece_na_raiz_e_em_ferramentas_mas_nao_em_tests(self):
        gravar = "def f(p):\n    open(p, 'w')\n"
        raiz = self.projeto({
            "novo.py": gravar, "ferramentas/script.py": gravar, "tests/teste.py": gravar,
            "memory.py": gravar,
        })
        relatorio = auditar(raiz)
        achados = {(a["arquivo"], a["linha"]) for a in relatorio["achados"] if a["regra"] == "R4"}
        self.assertEqual(achados, {("novo.py", 2), ("ferramentas/script.py", 2)})
        self.assertEqual(relatorio["contagem"]["R4"], 2)

    def test_arquivo_que_nao_foi_analisado_deixa_a_r4_incompleta(self):
        raiz = self.projeto({"quebrado.py": "def f(:\n", "latin.py": b"x = '\xe9'\n"})
        relatorio = auditar(raiz)
        self.assertTrue(relatorio["incompleto"]["R4"])
        self.assertTrue(any("R4 não verificada" in aviso for aviso in relatorio["nao_verificado"]))
        tela = "\n".join(auditoria_codigo.linhas_do_relatorio(relatorio))
        self.assertIn('R4 gravação em disco: nenhum achado — INCOMPLETO: veja "Não verificado"', tela)

    def test_aparece_na_tela(self):
        raiz = self.projeto({"novo.py": "import os\nos.remove('x')\n"})
        tela = "\n".join(auditoria_codigo.linhas_do_relatorio(auditar(raiz)))
        self.assertIn("R4 gravação em disco: 1 achado", tela)
        self.assertIn("novo.py:2 — usa os.remove", tela)


# ------------------------------------------------------------
# PROJETO.md: as quatro gravações aceitas (A7)
# ------------------------------------------------------------

class TestDocumentacao(unittest.TestCase):
    def test_projeto_nomeia_as_gravacoes_em_disco_aceitas(self):
        texto = (RAIZ_REAL / "PROJETO.md").read_text(encoding="utf-8")
        self.assertIn("Gravações em disco aceitas", texto)
        for nome in ("memory.py", "experiencias.py", "registro_casos.py", "registro_rotas.py",
                     "quantum_casos_rotas.jsonl",
                     "quantum_casos.jsonl", "metadados", "web_search.py",
                     "salvar_fatos", "tavily_ultima.json", "R4"):
            self.assertIn(nome, texto)

    def test_projeto_lista_este_teste_entre_os_que_governam_o_sistema(self):
        texto = (RAIZ_REAL / "PROJETO.md").read_text(encoding="utf-8")
        self.assertIn("tests/test_item11b2_ligacao.py", texto)


if __name__ == "__main__":
    unittest.main()
