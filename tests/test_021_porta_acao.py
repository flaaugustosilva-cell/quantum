"""Etapa 02, pacote 02.1: contrato da porta de ação e caminhos que passam por ela.

T4 — contrato da `PortaLocal` (o que devolve, recusas, falhas sem plano B, freio).
T5 — estrutura: só `porta_acao.py` cria o `PortaoAutorizacao`; o `main.py` não faz envio
     à outra nuvem fora das ferramentas do portão.
T6 — os executores de rede recusam fora da execução aprovada; a pesquisa web fora da
     porta não envia; plano B e verificação sem porta, com recusa ou com freio não enviam.
"""

import ast
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import autorizacao
import envios_reserva
import main
import porta_acao
from autorizacao import Ferramenta, hash_pergunta_nuvem
from tests import abrir_nucleo, porta_de_envios

RAIZ = Path(__file__).resolve().parent.parent
CAMPOS = {"executada", "decisao", "resultado", "erro", "hash", "verificacao"}


def _registro(executar=None, risco="leitura", **extra):
    executar = executar or (lambda: {"ok": True})
    return {"acao": Ferramenta(nome="acao", risco=risco, executar=executar, **extra)}


class BasePorta(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.auditoria = os.path.join(pasta.name, "auditoria.jsonl")

    def porta(self, registro, resposta="s"):
        return porta_acao.PortaLocal(
            registro=registro, ler_terminal=lambda _p="": resposta,
            escrever=lambda *_a, **_k: None, arquivo_auditoria=self.auditoria)


class TestContratoDaPorta(BasePorta):
    def test_e_uma_porta_de_acao_com_versao_do_contrato(self):
        porta = self.porta(_registro())
        self.assertIsInstance(porta, porta_acao.PortaDeAcao)
        self.assertEqual(porta.versao_contrato, "1")
        for metodo in ("propor", "desfazer", "recibos_pendentes", "acionar_freio",
                       "preparar_envio_nuvem", "auditar_envio_nuvem", "ferramentas"):
            self.assertTrue(callable(getattr(porta, metodo)))

    def test_propor_devolve_sempre_os_mesmos_campos(self):
        porta = self.porta(_registro())
        for nome in ("acao", "inexistente", 123):
            with self.subTest(nome=nome):
                self.assertEqual(set(porta.propor(nome, {})), CAMPOS)

    def test_executa_dentro_do_contexto_autorizado_e_sai_dele(self):
        visto = []
        porta = self.porta(_registro(lambda: visto.append(porta_acao.acao_em_curso()) or {}))
        self.assertIsNone(porta_acao.acao_em_curso())
        resultado = porta.propor("acao", {})
        self.assertTrue(resultado["executada"])
        self.assertEqual(visto, ["acao"])
        self.assertIsNone(porta_acao.acao_em_curso())

    def test_recusa_nao_executa(self):
        executar = Mock(return_value={})
        simular = Mock(return_value="faria algo")
        porta = self.porta(_registro(executar, risco="leitura_externa", destino="X",
                                     simular=simular), resposta="n")
        resultado = porta.propor("acao", {})
        self.assertFalse(resultado["executada"])
        self.assertEqual(resultado["decisao"], "negada")
        executar.assert_not_called()

    def test_falha_do_portao_vira_recusa_sem_plano_b(self):
        executar = Mock(return_value={})
        porta = self.porta(_registro(executar))
        with patch.object(porta._portao, "propor", side_effect=RuntimeError("quebrou")):
            resultado = porta.propor("acao", {})
        self.assertFalse(resultado["executada"])
        self.assertEqual(resultado["decisao"], porta_acao.DECISAO_FALHA_PORTA)
        executar.assert_not_called()

    def test_resposta_invalida_do_portao_vira_recusa(self):
        porta = self.porta(_registro())
        for invalida in (None, "ok", {"executada": "sim"}, {}):
            with self.subTest(invalida=invalida):
                with patch.object(porta._portao, "propor", return_value=invalida):
                    resultado = porta.propor("acao", {})
                self.assertFalse(resultado["executada"])
                self.assertEqual(resultado["decisao"], porta_acao.DECISAO_FALHA_PORTA)

    def test_ctrl_c_sobe_para_quem_chamou(self):
        porta = self.porta(_registro())
        with patch.object(porta._portao, "propor", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                porta.propor("acao", {})

    def test_auditoria_que_falha_nao_executa(self):
        executar = Mock(return_value={})
        porta = porta_acao.PortaLocal(registro=_registro(executar), ler_terminal=lambda _p="": "s",
                                      escrever=lambda *_a, **_k: None,
                                      arquivo_auditoria=os.path.dirname(self.auditoria))
        resultado = porta.propor("acao", {})
        self.assertFalse(resultado["executada"])
        executar.assert_not_called()

    def test_freio_recusa_tudo(self):
        executar = Mock(return_value={})
        porta = self.porta(_registro(executar))
        self.assertFalse(porta.freio_acionado)
        porta.acionar_freio()
        self.assertTrue(porta.freio_acionado)
        self.assertFalse(porta.propor("acao", {})["executada"])
        executar.assert_not_called()
        with self.assertRaises(RuntimeError):
            porta.preparar_envio_nuvem("plano_b", "Groq", hash_pergunta_nuvem("x"), "m")

    def test_desfazer_falho_nao_desfaz(self):
        porta = self.porta(_registro())
        with patch.object(porta._portao, "desfazer", side_effect=OSError("disco")):
            resultado = porta.desfazer("abc")
        self.assertFalse(resultado["executada"])
        self.assertEqual(resultado["decisao"], porta_acao.DECISAO_FALHA_PORTA)

    def test_ferramentas_e_somente_leitura_e_nao_amplia_o_registro(self):
        registro = _registro()
        porta = self.porta(registro)
        self.assertEqual(set(porta.ferramentas()), set(registro))
        with self.assertRaises(TypeError):
            porta.ferramentas()["outra"] = registro["acao"]

    def test_exigir_autorizacao_fora_da_porta_recusa(self):
        with self.assertRaises(porta_acao.AcaoNaoAutorizada):
            porta_acao.exigir_autorizacao("acao")


class TestEstrutura(unittest.TestCase):
    MODULOS = sorted(p for p in RAIZ.glob("*.py"))

    def _nomes(self, caminho):
        arvore = ast.parse(caminho.read_text(encoding="utf-8-sig"))
        return {no.id for no in ast.walk(arvore) if isinstance(no, ast.Name)} | {
            alias.asname or alias.name for no in ast.walk(arvore)
            if isinstance(no, ast.ImportFrom) for alias in no.names}

    def test_so_a_porta_cria_o_portao(self):
        usam = [p.name for p in self.MODULOS
                if "PortaoAutorizacao" in self._nomes(p)
                and p.name not in ("autorizacao.py", "porta_acao.py")
                and not p.name.startswith("avaliar_")]
        self.assertEqual(usam, [])

    def test_main_nao_envia_a_outra_nuvem_por_fora_do_portao(self):
        arvore = ast.parse((RAIZ / "main.py").read_text(encoding="utf-8"))
        chamadas = sorted({no.func.attr for no in ast.walk(arvore)
                           if isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute)
                           and no.func.attr in ("verificar_com_outra_nuvem", "gerar_resposta_em")})
        self.assertEqual(chamadas, [])

    def test_orquestrador_do_nucleo_usa_a_pesquisa_pela_porta(self):
        texto = (RAIZ / "main.py").read_text(encoding="utf-8")
        self.assertIn("Orchestrator(engine, web_searcher=_pesquisar_web_pela_porta)", texto)
        self.assertNotIn("Orchestrator(engine, web_searcher=pesquisar_web)", texto)


class TestCaminhosDeRede(unittest.TestCase):
    def test_executores_de_fonte_e_cve_recusam_fora_da_porta(self):
        nucleo = abrir_nucleo(main.CanalColetor())
        buscar = Mock()
        with patch.object(main, "buscar_cve", buscar), \
                patch.object(main, "consultar_fonte_cientifica", buscar):
            for chamada in (lambda: nucleo._executar_cve("CVE-2021-44228"),
                            lambda: nucleo._executar_fonte_cientifica("wikipedia", "átomo"),
                            lambda: nucleo._executar_fonte_cientifica("artigos", "átomo")):
                with self.assertRaises(porta_acao.AcaoNaoAutorizada):
                    chamada()
        buscar.assert_not_called()

    def test_pesquisa_fora_da_porta_nao_envia(self):
        post = Mock()

        def pesquisar(engine, consulta, servico=None, post=None):
            post_usado = post
            post_usado("https://api.tavily.com/search")  # tentaria enviar
            return {"success": True}

        with patch.object(main, "pesquisar_web", side_effect=pesquisar):
            resultado = main._pesquisar_web_pela_porta(Mock(), "fotossíntese", servico="tavily")
        self.assertFalse(resultado["success"])
        self.assertIn("porta de ação", resultado["error"])
        post.assert_not_called()

    def test_pesquisa_dentro_da_porta_usa_o_envio_normal(self):
        pesquisar = Mock(return_value={"success": True})
        with patch.object(main, "pesquisar_web", pesquisar):
            marca = porta_acao._acao_em_curso.set(main.NOME_PESQUISAR_WEB)
            try:
                main._pesquisar_web_pela_porta("engine", "fotossíntese", servico="tavily")
            finally:
                porta_acao._acao_em_curso.reset(marca)
        pesquisar.assert_called_once_with("engine", "fotossíntese", servico="tavily")


class TestPlanoBEVerificacaoPeloPortao(unittest.TestCase):
    def setUp(self):
        self.engine = Mock()
        self.engine.provedor_atual = "groq"
        self.engine.verificar_com_outra_nuvem.return_value = (
            '{"status":"ok","resumo":"ok","problemas":[]}')
        self.engine.gerar_resposta_em.return_value = "Resposta da reserva."
        self.estado = main.EstadoVerificacao()
        self.estado.avisados.add("groq")
        self.fatos = {"usuario": {}, "quantum": {}}

    def verificar(self, **porta):
        canal = main.CanalColetor()
        with main.usar_canal(canal):
            return main.verificar_resposta(self.engine, "Explique o próton.", "Carga +1.",
                                           self.estado, self.fatos, **porta)

    def plano_b(self, **porta):
        canal = main.CanalColetor()
        memoria = Mock()
        memoria.carregar.return_value = []
        with main.usar_canal(canal), patch.object(main, "preparar_contexto", return_value="ctx"):
            return main.responder_pelo_plano_b(self.engine, "ollama_nuvem", "Pergunta?",
                                               self.fatos, memoria, self.estado, **porta), canal

    def test_sem_porta_nada_sai(self):
        self.assertEqual(self.verificar(), ("nao_verificada", None))
        resposta, canal = self.plano_b()
        self.assertIsNone(resposta)
        self.assertIn("porta de ação", canal.texto())
        self.engine.verificar_com_outra_nuvem.assert_not_called()
        self.engine.gerar_resposta_em.assert_not_called()

    def test_recusa_nada_sai(self):
        porta, envios = porta_de_envios(self.engine, resposta="n")
        self.assertEqual(self.verificar(portao=porta, envios=envios), ("nao_verificada", None))
        resposta, canal = self.plano_b(portao=porta, envios=envios)
        self.assertIsNone(resposta)
        self.assertIn("não autorizado", canal.texto())
        self.engine.verificar_com_outra_nuvem.assert_not_called()
        self.engine.gerar_resposta_em.assert_not_called()

    def test_freio_nada_sai(self):
        porta, envios = porta_de_envios(self.engine)
        porta.acionar_freio()
        self.assertEqual(self.verificar(portao=porta, envios=envios), ("nao_verificada", None))
        self.assertIsNone(self.plano_b(portao=porta, envios=envios)[0])
        self.engine.verificar_com_outra_nuvem.assert_not_called()
        self.engine.gerar_resposta_em.assert_not_called()

    def test_aprovado_envia_o_texto_exato(self):
        porta, envios = porta_de_envios(self.engine)
        status, _ = self.verificar(portao=porta, envios=envios)
        self.assertEqual(status, "ok")
        self.engine.verificar_com_outra_nuvem.assert_called_once_with(
            main.montar_prompt_verificacao("Explique o próton.", "Carga +1."))
        resposta, _ = self.plano_b(portao=porta, envios=envios)
        self.assertEqual(resposta, "Resposta da reserva.")
        self.engine.gerar_resposta_em.assert_called_once_with("ollama_nuvem", "ctx")

    def test_ferramenta_sem_envio_pendente_nao_envia(self):
        envios = envios_reserva.EnviosReserva(self.engine)
        ferramenta = envios.registro()["verificacao_cruzada_ollama_nuvem"]
        with self.assertRaises(ValueError):
            ferramenta.executar(hash_pergunta_nuvem("x"))
        self.engine.verificar_com_outra_nuvem.assert_not_called()

    def test_verificador_trocado_nao_envia(self):
        envios = envios_reserva.EnviosReserva(self.engine)
        porta = porta_acao.PortaLocal(
            registro=envios.registro(), ler_terminal=lambda _p="": "s",
            escrever=lambda *_a, **_k: None,
            arquivo_auditoria=os.path.join(tempfile.mkdtemp(), "a.jsonl"))
        # Aprovado para o Groq, mas o verificador do modo atual é o Ollama Cloud.
        resposta = envios.enviar(porta, "verificacao_cruzada_groq", hash_pergunta_nuvem("x"),
                                 "texto", "x", "motivo")
        self.assertFalse(resposta["resultado"]["success"])
        self.engine.verificar_com_outra_nuvem.assert_not_called()

    def test_registro_tem_destino_fixo_e_simulacao(self):
        registro = envios_reserva.EnviosReserva(self.engine).registro()
        self.assertEqual(sorted(registro), sorted([
            "plano_b_groq", "plano_b_ollama_nuvem",
            "verificacao_cruzada_groq", "verificacao_cruzada_ollama_nuvem"]))
        for nome, definicao in registro.items():
            with self.subTest(nome=nome):
                self.assertEqual(definicao.risco, autorizacao.RISCO_LEITURA_EXTERNA)
                self.assertIn(definicao.destino, ("Groq", "Ollama Cloud"))
                self.assertTrue(callable(definicao.simular))
                self.assertIsNone(autorizacao.problema_na_definicao(definicao))


if __name__ == "__main__":
    unittest.main()
