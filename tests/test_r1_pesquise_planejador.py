"""R1: com `planejar ligado`, "pesquise…" e afins (linguagem natural) passam pelo
planejador antes da regra fixa `_pesquisa_web_com_confirmacao`.

Regras provadas aqui:
- planejador ligado + frase natural: o planejador é consultado primeiro e o plano
  seguro executa (s/n do portão a cada passo que sai do computador);
- sem plano seguro (plano vazio, inválido, erro do modelo), cai na regra antiga,
  com a consulta mostrada "exatamente assim" e o mesmo s/n;
- o comando exato `pesquisar <consulta>` continua direto, sem modelo;
- planejador desligado: nada muda (o modelo de plano nunca é chamado);
- o freio `parar`, o modelo fixo e o pedido longo não consultam o planejador e
  a regra antiga continua valendo;
- a queda para a regra antiga preserva o último caso.
"""

import json
import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch

import main
import web_search
from ai_engine import ErroProvedor
from tests import abrir_nucleo


def plano(passos, entendi="Entendi o pedido."):
    return {"texto": json.dumps({"entendi": entendi, "passos": passos}, ensure_ascii=False)}


def passo(ferramenta, **args):
    return {"ferramenta": ferramenta, "args": args}


def resultado_web(consulta="x", servico="tavily"):
    return {
        "success": True, "answer": "Resposta da web.", "sources": [], "trechos": [],
        "error": None, "query": consulta, "service": servico,
    }


class BaseR1(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        antes = os.getcwd()
        self.addCleanup(os.chdir, antes)
        os.chdir(self.pasta.name)
        os.makedirs(os.path.dirname(main.FACTS_FILE), exist_ok=True)
        with open(main.FACTS_FILE, "w", encoding="utf-8") as arquivo:
            json.dump({"usuario": {}, "quantum": {"nome": "QUANTUM"}}, arquivo)

    def abrir(self, respostas=(), ligado=True):
        canal = main.CanalColetor(respostas)
        nucleo = abrir_nucleo(canal)
        nucleo.planejador_ligado = ligado
        busca = MagicMock(side_effect=lambda engine, consulta, servico=None, **_: resultado_web(consulta, servico))
        nucleo.orquestrador.web_searcher = busca
        patcher = patch.object(main, "servico_pesquisa_web", return_value="tavily")
        patcher.start()
        self.addCleanup(patcher.stop)
        return nucleo, canal, busca


class TestPlanejadorPrimeiro(BaseR1):
    FRASES = (
        "Pesquise sobre o permafrost",
        "procure na internet a cotação do dólar hoje",
        "pesquisa quem foi Marie Curie",
    )

    def test_planejador_ligado_e_consultado_antes_da_regra_fixa(self):
        for frase in self.FRASES:
            with self.subTest(frase=frase):
                nucleo, canal, busca = self.abrir()
                with patch.object(nucleo.engine, "gerar_plano", return_value=plano([])) as planejar:
                    nucleo.processar(frase)
                planejar.assert_called_once()

    def test_plano_seguro_executa_no_lugar_da_regra_fixa(self):
        nucleo, canal, busca = self.abrir(["s"])
        pedido = "Pesquise sobre o permafrost"
        with patch.object(nucleo.engine, "gerar_plano", return_value=plano(
                [passo("pesquisar", consulta="permafrost")])):
            nucleo.processar(pedido)
        texto = canal.texto()
        self.assertIn("Plano (1 passo):", texto)
        self.assertIn("A consulta será enviada à Tavily.", texto)
        self.assertEqual(canal.perguntas, ["Executar? (s/n): "])
        busca.assert_called_once()
        # a consulta é a do plano ("permafrost"), não a frase inteira
        self.assertEqual(busca.call_args.args[1], "permafrost")

    def test_plano_com_n_nada_sai_do_computador(self):
        nucleo, canal, busca = self.abrir(["n"])
        with patch.object(nucleo.engine, "gerar_plano", return_value=plano(
                [passo("pesquisar", consulta="permafrost")])):
            nucleo.processar("Pesquise sobre o permafrost")
        busca.assert_not_called()
        self.assertEqual(len(canal.perguntas), 1)


class TestQuedaParaRegraAntiga(BaseR1):
    def test_plano_vazio_cai_na_regra_antiga_com_s_n(self):
        nucleo, canal, busca = self.abrir(["s"])
        with patch.object(nucleo.engine, "gerar_plano", return_value=plano([])):
            nucleo.processar("Pesquise quem descobriu o elétron")
        texto = canal.texto()
        self.assertIn("→ Proposta: pesquisar quem descobriu o elétron", texto)
        self.assertEqual(canal.perguntas, ["Executar? (s/n): "])
        busca.assert_called_once()
        self.assertEqual(busca.call_args.args[1], "quem descobriu o elétron")

    def test_plano_invalido_cai_na_regra_antiga(self):
        for texto_plano in ("isto não é json", json.dumps({"entendi": "x", "passos": [passo("rm", x="1")]})):
            with self.subTest(texto=texto_plano[:20]):
                nucleo, canal, busca = self.abrir(["s"])
                with patch.object(nucleo.engine, "gerar_plano", return_value={"texto": texto_plano}):
                    nucleo.processar("Pesquise quem descobriu o elétron")
                self.assertIn("Não consegui montar um plano seguro", canal.texto())
                busca.assert_called_once()
                self.assertEqual(canal.perguntas, ["Executar? (s/n): "])

    def test_erro_do_modelo_de_plano_cai_na_regra_antiga(self):
        nucleo, canal, busca = self.abrir(["s"])
        with patch.object(nucleo.engine, "gerar_plano", side_effect=ErroProvedor("fora do ar")):
            nucleo.processar("Pesquise quem descobriu o elétron")
        self.assertIn("O planejador não está disponível agora", canal.texto())
        busca.assert_called_once()

    def test_sem_s_a_regra_antiga_nao_envia(self):
        nucleo, canal, busca = self.abrir(["n"])
        with patch.object(nucleo.engine, "gerar_plano", return_value=plano([])):
            nucleo.processar("Pesquise quem descobriu o elétron")
        busca.assert_not_called()
        self.assertIn("Operação cancelada.", canal.texto())

    def test_a_queda_preserva_o_ultimo_caso(self):
        nucleo, canal, busca = self.abrir(["n"])
        caso = object()
        nucleo.ultimo_caso = caso
        with patch.object(nucleo.engine, "gerar_plano", return_value=plano([])):
            nucleo.processar("Pesquise quem descobriu o elétron")
        self.assertIs(nucleo.ultimo_caso, caso)

    def test_freio_acionado_nao_consulta_o_planejador_e_a_regra_antiga_recusa(self):
        nucleo, canal, busca = self.abrir()
        nucleo.processar("parar")
        with patch.object(nucleo.engine, "gerar_plano") as planejar:
            nucleo.processar("Pesquise quem descobriu o elétron")
        planejar.assert_not_called()
        busca.assert_not_called()

    def test_modelo_fixo_nao_consulta_o_planejador(self):
        nucleo, canal, busca = self.abrir(["s"])
        nucleo.modelo_local_fixo = True
        with (
            patch.object(nucleo, "_modelo_local_atual", return_value="outro:1b"),
            patch.object(nucleo.engine, "gerar_plano") as planejar,
        ):
            nucleo.processar("Pesquise quem descobriu o elétron")
        planejar.assert_not_called()
        busca.assert_called_once()


class TestSemMudanca(BaseR1):
    def test_comando_exato_pesquisar_vai_direto_sem_modelo(self):
        for frase in ("pesquisar buracos negros", "Pesquisar buracos negros", "  PESQUISAR buracos negros"):
            with self.subTest(frase=frase):
                nucleo, canal, busca = self.abrir(["s"])
                with patch.object(nucleo.engine, "gerar_plano") as planejar:
                    nucleo.processar(frase)
                planejar.assert_not_called()
                busca.assert_called_once()
                self.assertEqual(busca.call_args.args[1], "buracos negros")

    def test_planejador_desligado_nada_muda(self):
        for frase in ("Pesquise quem descobriu o elétron", "procure na internet o clima de Marte"):
            with self.subTest(frase=frase):
                nucleo, canal, busca = self.abrir(["s"], ligado=False)
                with patch.object(nucleo.engine, "gerar_plano") as planejar:
                    nucleo.processar(frase)
                planejar.assert_not_called()
                busca.assert_called_once()
                self.assertEqual(canal.perguntas, ["Executar? (s/n): "])

    def test_wikipedia_e_artigos_continuam_antes_do_planejador(self):
        nucleo, canal, busca = self.abrir(["n"])
        with patch.object(nucleo.engine, "gerar_plano") as planejar:
            nucleo.processar("pesquise na wikipédia sobre supercondutores")
        planejar.assert_not_called()
        busca.assert_not_called()

    def test_frase_que_so_cita_pesquisa_segue_o_caminho_normal_do_planejador(self):
        nucleo, canal, busca = self.abrir()
        falso = MagicMock(return_value={"success": True, "tool": "model", "answer": "ok", "error": None})
        with (
            patch.object(nucleo.orquestrador, "executar", falso),
            patch.object(nucleo.engine, "gerar_plano", return_value=plano([])) as planejar,
        ):
            nucleo.processar("Minha pesquisa de TCC é sobre átomos.")
        planejar.assert_called_once()  # uma só vez: o caminho normal, não o da R1
        busca.assert_not_called()


class TestTravasDaRevisao(BaseR1):
    def test_invisivel_ou_controle_nao_chega_ao_planejador(self):
        for invisivel in ("\u200b", "\u202e", "\x1b[31m", "\x00"):
            with self.subTest(invisivel=repr(invisivel)):
                nucleo, canal, busca = self.abrir(["s"])
                with patch.object(nucleo.engine, "gerar_plano") as planejar:
                    nucleo.processar(f"Pesquise quem desco{invisivel}briu o elétron")
                planejar.assert_not_called()
                busca.assert_not_called()
                self.assertEqual(canal.perguntas, [])
                self.assertIn("nada foi enviado", canal.texto())

    def test_dado_sensivel_nao_chega_ao_planejador_e_a_p1_recusa(self):
        for frase in ("Pesquise fulano@gmail.com", "pesquise o cpf 123.456.789-09"):
            with self.subTest(frase=frase):
                nucleo, canal, busca = self.abrir(["s"])
                with patch.object(nucleo.engine, "gerar_plano") as planejar:
                    nucleo.processar(frase)
                planejar.assert_not_called()
                busca.assert_not_called()
                self.assertEqual(canal.perguntas, [])
                self.assertIn("nada foi enviado", canal.texto())

    def test_pesquise_sem_consulta_nao_chama_o_planejador(self):
        nucleo, canal, _ = self.abrir()
        nucleo.orquestrador.web_searcher = web_search.pesquisar_web  # recusa a consulta vazia
        with (
            patch.object(nucleo.engine, "gerar_plano") as planejar,
            patch.object(web_search.httpx, "post") as post,
        ):
            nucleo.processar("pesquise")
        planejar.assert_not_called()
        post.assert_not_called()
        self.assertEqual(canal.perguntas, [])
        self.assertIn("Pesquisa web indisponível", canal.texto())


if __name__ == "__main__":
    unittest.main()
