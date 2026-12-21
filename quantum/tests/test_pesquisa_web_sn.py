"""Pesquisa web digitada ("pesquise…", "pesquisar…", "procure na internet…",
"pesquisa quem/qual/sobre…") pede s/n antes de sair do computador (v1.20.1).

Regra D9-b: a consulta EXATA e o destino aparecem na tela; sem "s" nada é enviado.
O caminho antigo enviava a consulta à Tavily só com um aviso, sem perguntar.
"""

import json
import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch

import main
from tests import abrir_nucleo
import web_search


def resultado_web(consulta="x", servico="tavily"):
    return {
        "success": True, "answer": "Resposta da web.", "sources": [], "trechos": [],
        "error": None, "query": consulta, "service": servico,
    }


class BasePesquisa(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        antes = os.getcwd()
        self.addCleanup(os.chdir, antes)
        os.chdir(self.pasta.name)
        os.makedirs(os.path.dirname(main.FACTS_FILE), exist_ok=True)
        with open(main.FACTS_FILE, "w", encoding="utf-8") as arquivo:
            json.dump({"usuario": {}, "quantum": {"nome": "QUANTUM"}}, arquivo)

    def abrir(self, respostas=(), servico="tavily"):
        canal = main.CanalColetor(respostas)
        nucleo = abrir_nucleo(canal)
        busca = MagicMock(side_effect=lambda engine, consulta, servico=None, **_: resultado_web(consulta, servico))
        nucleo.orquestrador.web_searcher = busca
        patcher = patch.object(main, "servico_pesquisa_web", return_value=servico)
        patcher.start()
        self.addCleanup(patcher.stop)
        return nucleo, canal, busca


class TestPedeConfirmacao(BasePesquisa):
    FRASES = (
        ("Pesquise quem descobriu o elétron", "quem descobriu o elétron"),
        ("pesquisar buracos negros", "buracos negros"),
        ("Procure na internet a cotação do dólar hoje", "a cotação do dólar hoje"),
        ("pesquisa quem foi Marie Curie", "quem foi Marie Curie"),
        ("PESQUISE sobre buracos negros", "sobre buracos negros"),
    )

    def test_mostra_a_consulta_exata_e_o_destino_antes_de_enviar(self):
        for frase, consulta in self.FRASES:
            with self.subTest(frase=frase):
                nucleo, canal, busca = self.abrir(["s"])
                nucleo.processar(frase)
                texto = canal.texto()
                self.assertIn(f"→ Proposta: pesquisar {consulta}", texto)
                self.assertIn("A consulta será enviada à Tavily.", texto)
                self.assertEqual(canal.perguntas, ["Executar? (s/n): "])
                busca.assert_called_once()
                self.assertEqual(busca.call_args.args[1], consulta)  # o que foi mostrado = o que saiu

    def test_sem_s_nada_sai_do_computador(self):
        for resposta in ("n", "não", "", "talvez", "sim, claro", " "):
            with self.subTest(resposta=resposta):
                nucleo, canal, busca = self.abrir([resposta])
                nucleo.processar("Pesquise quem descobriu o elétron")
                busca.assert_not_called()
                self.assertIn("Operação cancelada.", canal.texto())

    def test_s_e_sim_confirmam(self):
        for resposta in ("s", "S", "sim", " Sim "):
            with self.subTest(resposta=resposta):
                nucleo, _, busca = self.abrir([resposta])
                nucleo.processar("Pesquise quem descobriu o elétron")
                busca.assert_called_once()

    def test_sem_resposta_ou_ctrl_c_no_prompt_nada_e_enviado(self):
        nucleo, canal, busca = self.abrir([])  # EOF
        nucleo.processar("Pesquise quem descobriu o elétron")
        busca.assert_not_called()
        self.assertIn("Operação cancelada", canal.texto())

        nucleo, canal, busca = self.abrir([])
        with patch.object(nucleo.canal, "perguntar", side_effect=KeyboardInterrupt):
            try:
                nucleo.processar("Pesquise quem descobriu o elétron")
            except KeyboardInterrupt:
                pass
        busca.assert_not_called()

    def test_mostra_o_servico_que_vai_receber_e_envia_a_ele(self):
        nucleo, canal, busca = self.abrir(["s"], servico="tavily")
        nucleo.processar("Pesquise quem descobriu o elétron")
        self.assertEqual(busca.call_args.kwargs["servico"], "tavily")

    def test_servico_anunciado_e_o_servico_usado_mesmo_que_a_chave_suma_depois(self):
        nucleo, canal, busca = self.abrir(["s"], servico="tavily")
        # Depois do anúncio a configuração "muda": o envio não pode trocar de serviço.
        with patch.object(main, "servico_pesquisa_web", side_effect=["tavily", None, None]):
            nucleo.processar("Pesquise quem descobriu o elétron")
        self.assertIn("A consulta será enviada à Tavily.", canal.texto())
        self.assertEqual(busca.call_args.kwargs["servico"], "tavily")

    def test_nada_e_enviado_antes_da_pergunta_e_nao_grava_na_memoria(self):
        nucleo, canal, busca = self.abrir(["s"])
        chamadas_antes_da_pergunta = []
        perguntar_original = canal.perguntar

        def perguntar(texto):
            chamadas_antes_da_pergunta.append(busca.call_count)
            return perguntar_original(texto)

        antes = list(nucleo.memoria.mensagens) if hasattr(nucleo.memoria, "mensagens") else None
        with patch.object(canal, "perguntar", side_effect=perguntar):
            nucleo.processar("Pesquise quem descobriu o elétron")
        self.assertEqual(chamadas_antes_da_pergunta, [0])  # no momento do s/n, nada tinha saído
        busca.assert_called_once()
        if antes is not None:
            self.assertEqual(list(nucleo.memoria.mensagens), antes)

    def test_servico_anunciado_e_usado_tambem_na_proposta_da_a2(self):
        nucleo, canal, busca = self.abrir(["s"], servico="tavily")
        with patch.object(main, "servico_pesquisa_web", side_effect=["tavily", None, None, None]):
            nucleo.processar("procurar na internet o clima de Marte")
        self.assertIn("A consulta será enviada à Tavily.", canal.texto())
        self.assertEqual(busca.call_args.kwargs["servico"], "tavily")

    def test_a2_recusa_controle_e_invisivel_sem_perguntar(self):
        for invisivel in ("\x1b[8m", "​", "‮", "\x00"):
            with self.subTest(invisivel=repr(invisivel)):
                nucleo, canal, busca = self.abrir(["s"])
                nucleo.processar(f"procurar na internet clima{invisivel} SEGREDO")
                busca.assert_not_called()
                self.assertEqual(canal.perguntas, [])
                self.assertIn("nada foi enviado", canal.texto())

    def test_freio_acionado_recusa_a_pesquisa_sem_perguntar(self):
        for frase in ("Pesquise quem descobriu o elétron", "procurar na internet o clima de Marte"):
            with self.subTest(frase=frase):
                nucleo, canal, busca = self.abrir(["s"])
                nucleo.portao.acionar_freio()
                nucleo.processar(frase)
                busca.assert_not_called()
                self.assertEqual(canal.perguntas, [])
                self.assertIn(main.MSG_FREIO, canal.texto())

    def test_sem_servico_configurado_diz_o_erro_sem_pedir_sn(self):
        nucleo, canal, busca = self.abrir(["s"], servico=None)
        nucleo.processar("Pesquise quem descobriu o elétron")
        self.assertEqual(canal.perguntas, [])
        self.assertNotIn("será enviada", canal.texto())

    def test_consulta_longa_demais_diz_o_erro_sem_pedir_sn(self):
        nucleo, canal, busca = self.abrir(["s"])
        nucleo.processar("Pesquise " + "a" * (web_search.MAX_CONSULTA + 1))
        self.assertEqual(canal.perguntas, [])
        self.assertNotIn("será enviada", canal.texto())


class TestCasosEspeciais(BasePesquisa):
    def test_consulta_vazia_nao_pergunta_e_nao_envia(self):
        for frase in ("pesquisar", "Pesquise", "procure na internet"):
            with self.subTest(frase=frase):
                nucleo, canal, _ = self.abrir([])
                # A pesquisa REAL recusa consulta vazia antes de qualquer envio.
                nucleo.orquestrador.web_searcher = web_search.pesquisar_web
                with patch.object(web_search.httpx, "post") as post:
                    nucleo.processar(frase)
                post.assert_not_called()
                self.assertEqual(canal.perguntas, [])
                self.assertIn("Pesquisa web indisponível", canal.texto())

    def test_consulta_com_caractere_invisivel_ou_de_controle_e_recusada(self):
        for invisivel in ("​", "‮", "\x1b[31m", "\x00", " "):
            with self.subTest(invisivel=repr(invisivel)):
                nucleo, canal, busca = self.abrir(["s"])
                nucleo.processar(f"Pesquise quem desco{invisivel}briu o elétron")
                busca.assert_not_called()
                self.assertEqual(canal.perguntas, [])
                self.assertIn("nada foi enviado", canal.texto())

    def test_o_comando_exato_pesquisar_nao_consulta_o_planejador_nem_com_ele_ligado(self):
        # R1: só o comando exato `pesquisar <consulta>` segue direto; "pesquise…"
        # em linguagem natural passa antes pelo planejador (tests/test_r1_pesquise_planejador.py).
        for frase in ("pesquisar quem descobriu o elétron", "Pesquisar quem descobriu o elétron"):
            with self.subTest(frase=frase):
                nucleo, canal, busca = self.abrir(["s"])
                nucleo.planejador_ligado = True
                with patch.object(nucleo.engine, "gerar_plano") as planejar:
                    nucleo.processar(frase)
                planejar.assert_not_called()
                busca.assert_called_once()

    def test_frase_que_so_cita_pesquisa_nao_vira_pesquisa(self):
        for frase in ("Minha pesquisa de TCC é sobre átomos.", "Pesquisa científica exige método?"):
            with self.subTest(frase=frase):
                nucleo, canal, busca = self.abrir([])
                ctx = patch.object(nucleo.orquestrador, "executar", return_value={
                    "success": True, "tool": "model", "answer": "ok", "error": None})
                with ctx:
                    nucleo.processar(frase)
                busca.assert_not_called()
                self.assertNotIn("Executar?", "".join(canal.perguntas))

    def test_wikipedia_e_artigos_continuam_pedindo_sn_como_antes(self):
        nucleo, canal, busca = self.abrir(["n"])
        nucleo.processar("pesquise na wikipédia sobre supercondutores")
        busca.assert_not_called()
        self.assertEqual(canal.perguntas, ["Executar? (s/n): "])


class TestScriptsDeAvaliacao(unittest.TestCase):
    def test_roteiro_e_t21_respondem_s_ao_pedido_de_confirmacao(self):
        import pathlib

        raiz = pathlib.Path(__file__).resolve().parent.parent
        for nome in ("avaliar_roteiro.py", "avaliar_t21.py"):
            codigo = (raiz / nome).read_text(encoding="utf-8")
            self.assertIn('startswith("Executar? (s/n)")', codigo, nome)


if __name__ == "__main__":
    unittest.main()
