"""C2 (revisão de 11/11/2026, erro 6.1): a sugestão por casos nunca troca para a nuvem.

A simulação do portão chama `decidir_rota` de novo e exige "nuvem"; como a
frase é uma pergunta comum, a simulação sempre falhava. Agora a C2 só escolhe
entre local rápido e local inteligente.
"""
import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import MagicMock, patch

import reaproveitamento_casos


def _montar_nucleo():
    from main import Nucleo

    engine = MagicMock()
    engine.gerar_resposta.return_value = "resposta de teste"
    engine.provedor_atual = "local"
    engine.provedores = {"local": engine, "ollama_nuvem": MagicMock(api_key="chave-falsa")}

    nucleo = Nucleo.__new__(Nucleo)
    nucleo.fatos = {}
    nucleo.engine = engine
    nucleo.memoria = MagicMock()
    nucleo.planejador_ligado = False
    nucleo._caso_rota_pendente = None
    nucleo.pesquisas_sessao = []
    nucleo._proxima_pesquisa = 1
    nucleo._cves_mostrados = 0
    nucleo.ultimo_caso = None
    nucleo._caso_da_fonte = None
    nucleo._avisos_registro_casos = set()
    nucleo._avisos_registro_rotas = set()
    nucleo._banco_casos_c2 = []
    nucleo.estado_automatico = MagicMock()
    nucleo.estado_automatico.ligado = True
    nucleo.estado_automatico.subida_suspensa = False
    nucleo.estado_automatico.freio_acionado = False
    nucleo.estado_automatico.subidas_realizadas = 0
    nucleo.estado_automatico.limite_subidas = 20
    nucleo.estado_automatico.ultimo_modelo_local = "gemma4:e2b"
    nucleo.estado_verificacao_sessao = MagicMock()
    nucleo.estado_verificacao_sessao.ligada = False
    nucleo.modelo_local_fixo = False
    nucleo.interrupcao_confirmacao = {"ocorreu": False}
    nucleo.portao = MagicMock()
    nucleo.envios_reserva = MagicMock()  # 02.1
    nucleo.orquestrador = MagicMock()
    nucleo._gravar_evento_rota = MagicMock()
    return nucleo


class TestC2NaoSugereNuvem(unittest.TestCase):
    def test_sugestao_nuvem_fica_no_local_inteligente_sem_chamar_o_portao(self):
        from modo_automatico import PORTA_LOCAL_INTELIGENTE

        nucleo = _montar_nucleo()
        capturado = {}

        def orquestrador_falso(entrada, ctx_factory, roteador):
            res = roteador(entrada, "contexto")
            capturado.update(res)
            return {"success": True, "tool": "model", "answer": "ok", "provedor": "local", **res}

        nucleo.orquestrador.executar.side_effect = orquestrador_falso
        nucleo.orquestrador.is_web_search_request.return_value = False

        with redirect_stdout(io.StringIO()) as saida:
            with patch("caminho_modelo.decidir_rota", return_value=(PORTA_LOCAL_INTELIGENTE, "pergunta comum")), \
                 patch("reaproveitamento_casos.sugerir_rota_por_casos",
                       return_value={"rota": "nuvem_automatica", "motivo": "ok"}), \
                 patch("caminho_modelo.verificar_resposta", return_value=("nao_verificada", None)):
                nucleo._processar("explique a relatividade geral em detalhes")

        self.assertEqual(capturado.get("porta"), PORTA_LOCAL_INTELIGENTE)
        self.assertNotIn("subida à nuvem", capturado.get("motivo", ""))
        self.assertNotIn("Vai subir", saida.getvalue())
        nucleo.portao.propor.assert_not_called()
        self.assertEqual(nucleo.portao.mock_calls, [])


class TestBancoCasosLimiteMaisRecentes(unittest.TestCase):
    def test_depois_do_limite_ficam_os_casos_mais_novos(self):
        import json
        import os
        import tempfile

        with tempfile.TemporaryDirectory() as pasta:
            rotas = os.path.join(pasta, "rotas.jsonl")
            memoria = os.path.join(pasta, "memoria.jsonl")
            with open(rotas, "w", encoding="utf-8") as fr, open(memoria, "w", encoding="utf-8") as fm:
                for i in range(6):
                    cid = f"caso{i}"
                    fr.write(json.dumps({"evento": "desfecho", "caso_id": cid,
                                         "rota_usada": "local_inteligente",
                                         "data_utc": f"2026-01-0{i + 1}"}) + "\n")
                    fm.write(json.dumps({"role": "user", "caso_id": cid,
                                         "content": f"pergunta sobre termodinâmica {i}"}) + "\n")
            casos = reaproveitamento_casos.carregar_banco_casos(rotas, memoria, limite=3)
        self.assertEqual([c.caso_id for c in casos], ["caso3", "caso4", "caso5"])


class TestModeloFixoDaClassificacao(unittest.TestCase):
    def _provedor(self):
        import ai_engine
        classe = ai_engine.OllamaProvider
        prov = classe.__new__(classe)
        prov.modelo = "gemma3:1b"
        prov.cliente = MagicMock()
        prov.cliente.chat.return_value = {"message": {"content": "local_rapido"}}
        return prov

    def test_classificacao_usa_gemma4_e_nao_o_modelo_carregado(self):
        from modo_automatico import MODELO_LOCAL_INTELIGENTE
        prov = self._provedor()
        engine = MagicMock()
        engine.provedores = {"local": prov}
        reaproveitamento_casos.sugerir_rota_por_casos(
            "o que é entropia?", engine,
            casos=[reaproveitamento_casos.CasoHistorico(
                caso_id="a", pergunta="o que é entropia?", rota="local_rapido",
                origem="desfecho", data_utc="2026-01-01")],
        )
        self.assertEqual(prov.cliente.chat.call_args.kwargs["model"], MODELO_LOCAL_INTELIGENTE)
        self.assertEqual(prov.modelo, "gemma3:1b")

    def test_modelo_de_nuvem_na_analise_local_e_recusado(self):
        import ai_engine
        prov = self._provedor()
        with self.assertRaises(ai_engine.ErroProvedor):
            prov.gerar_analise("x", modelo="gemma4:31b-cloud")


if __name__ == "__main__":
    unittest.main()
