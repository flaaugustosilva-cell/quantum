"""Rodada 010: o pedido em linguagem comum escolhe a janela sozinho, mostra como foi entendido e não muda o portão."""

import time
import unittest
from datetime import datetime

import janela
import main
import pedido_comum
import tarefa_tela as tt
import voz
from proposta_comando import identificar_proposta
from tests.test_t30_janela import tela_disponivel
from tests.test_tela_etapa3_tarefa import FRASE, BaseTarefa, clicar, lista
from tests.test_voz import FalanteFalso, NucleoFalado, OuvinteFalso

AGORA = datetime(2026, 12, 28, 14, 30)


class TestEscolherJanela(BaseTarefa):
    def pedir_sem_janela(self, objetivo, escolher=True, respostas=("s", FRASE)):
        self.agente.janela = None
        self.saida.clear()
        return self.pedir(lista(clicar("Negrito")), objetivo=objetivo, respostas=respostas, escolher=escolher)

    def test_pede_o_clique_na_janela_e_segue_com_o_mesmo_pedido(self):
        texto = self.pedir_sem_janela("clique em Negrito")
        self.assertIn("Clique na janela onde o QUANTUM pode agir", self.tela())
        self.assertIn("Janela escolhida", self.tela())
        self.assertIn("Lista terminada", texto)
        self.assertEqual(self.entrada.feito[0][0], "clicar")

    def test_sem_o_sim_nada_e_clicado(self):
        texto = self.pedir_sem_janela("clique em Negrito", respostas=("s", "n"))
        self.assertIn("Nenhum passo", texto)
        self.assertEqual(self.entrada.feito, [])

    def test_sem_escolher_continua_pedindo_agir_janela(self):
        texto = self.pedir_sem_janela("clique em Negrito", escolher=False)
        self.assertIn("agir janela", texto)
        self.assertNotIn("Janela escolhida", self.tela())
        self.assertEqual(self.pedidos, [])

    def test_janela_recusada_nao_segue(self):
        self.entrada.janela = (9, "Windows PowerShell")
        texto = self.pedir_sem_janela("clique em Negrito")
        self.assertIn("terminal", texto)
        self.assertEqual((self.pedidos, self.entrada.feito), ([], []))

    def test_programa_que_nao_esta_na_barra_e_avisado(self):
        texto = self.pedir_sem_janela("abra o Anki e crie um baralho")
        self.assertIn("Não achei esse programa", texto)
        self.assertNotIn("Clique na janela", self.tela())

    def test_com_a_janela_de_outro_programa_o_pedido_de_abrir_para(self):
        texto = self.pedir(lista(clicar("Negrito")), objetivo="abra o Anki e crie um baralho")
        self.assertIn("«anki»", texto)
        self.assertEqual((self.pedidos, self.entrada.feito), ([], []))

    def test_com_a_janela_do_proprio_programa_o_pedido_segue(self):
        nome = self.agente.janela["titulo"].split(" - ")[-1]
        self.pedir(lista(clicar("Negrito")), objetivo=f"abra o {nome} e clique em Negrito")
        self.assertEqual(len(self.pedidos), 1)

    def test_cpf_no_pedido_nao_vai_a_ia(self):
        texto = self.pedir(lista(clicar("Negrito")), objetivo="digite 123.456.789-09 no campo CPF")
        self.assertIn("formato de CPF", texto)
        self.assertEqual((self.pedidos, self.entrada.feito), ([], []))


class TestDica(unittest.TestCase):
    def dica(self, frase):
        return pedido_comum.dica(frase, AGORA, identificar_proposta(frase))

    def test_diz_o_que_vai_acontecer(self):
        self.assertIn("«Chrome»", self.dica("abra o Chrome"))
        self.assertIn("o seu sim", self.dica("abra o Chrome"))
        self.assertIn("agir tarefa", self.dica("clique em Salvar"))
        self.assertIn("o seu sim", self.dica("clique em Salvar"))
        self.assertIn("imagem vai à IA", self.dica("o que tem na tela?"))
        self.assertIn("volume", self.dica("aumente o volume"))
        self.assertIn("s/n", self.dica("procura no google o preço do arroz"))

    def test_servico_do_google_nao_vira_pesquisa(self):
        for frase in ("procure no google drive o relatório", "busque no google fotos a viagem"):
            self.assertIsNone(identificar_proposta(frase), frase)
        self.assertEqual(identificar_proposta("procura no google sobre a chuva").comando, "pesquisar")

    def test_fica_calada_no_que_vai_ao_modelo(self):
        for frase in ("explique a fotossíntese", "", "usar groq", "agir janela"):
            self.assertEqual(self.dica(frase), "", frase)


class TestPessoal(unittest.TestCase):
    """Chamado de longe, o QUANTUM não lê dado do Flavio: vale o que o pedido vira, não como ele foi dito."""

    def pessoal(self, frase):
        return voz.pessoal(frase, janela.comando_do_pedido(frase))

    def test_dado_dele_fica_so_na_tela(self):
        for frase in ("o que você sabe sobre mim?", "quais fatos você tem?", "mostre os fatos", "casos parecidos com erro",
                      "qual é o meu nome?", "onde eu moro?", "como me chamo?", "o que tem na tela?", "quais pesquisas eu fiz?",
                      "fatos", "biblioteca", "tela"):
            self.assertTrue(self.pessoal(frase), frase)

    def test_o_resto_pode_ser_lido(self):
        for frase in ("que horas são?", "o que é fotossíntese?", "como está o meu computador?", "mostre o status",
                      "explique a gravidade", "procure na wikipédia sobre a Lua"):
            self.assertFalse(self.pessoal(frase), frase)


@unittest.skipUnless(tela_disponivel(), "sem tela ou sem Tk utilizável")
class TestJanelaComum(unittest.TestCase):
    def rodar(self, roteiro):
        FalanteFalso.ditos, FalanteFalso.na_hora, FalanteFalso.ultimo = [], True, None
        NucleoFalado.modo, NucleoFalado.recebidos, NucleoFalado.falados, OuvinteFalso.ultimo = "local", [], [], None
        controlador = janela.Controlador(main.CanalColetor(), criar_nucleo=NucleoFalado, perguntas_na_janela=True, prazo=30)
        falha = []

        def ao_iniciar(w):
            passos = roteiro(w, controlador)

            def seguir(condicao=lambda: not controlador.ocupado, restam=500):
                try:
                    if not condicao():
                        if not restam:
                            raise AssertionError("tempo esgotado")
                        w.raiz.after(10, seguir, condicao, restam - 1)
                        return
                    proxima = next(passos)
                except StopIteration:
                    w.raiz.destroy()
                except BaseException as erro:  # noqa: BLE001
                    falha.append(erro)
                    w.raiz.destroy()
                else:
                    w.raiz.after(10, seguir, proxima)
            seguir()

        janela.abrir_janela(controlador, atraso_ms=10, ao_iniciar=ao_iniciar, atraso_armar_ms=200,
                            criar_ouvinte=OuvinteFalso, criar_falante=FalanteFalso, travada=lambda: False)
        if falha:
            raise falha[0]

    def test_a_dica_aparece_enquanto_escreve_e_some(self):
        def roteiro(w, controlador):
            w.campo.insert(0, "abra o Chrome")
            yield lambda: True
            self.assertIn("«Chrome»", w.como_entendi["text"])
            self.assertTrue(w.como_entendi.winfo_manager())
            w.campo.delete(0, "end")
            yield lambda: True
            self.assertEqual(w.como_entendi["text"], "")
            self.assertFalse(w.como_entendi.winfo_manager())
            w.campo.insert(0, "explique a luz")
            yield lambda: True
            self.assertFalse(w.como_entendi.winfo_manager())
        self.rodar(roteiro)

    def test_pergunta_sobre_a_tela_deixa_o_comando_pronto(self):
        def roteiro(w, controlador):
            estados = []
            w.raiz.bind("<Unmap>", lambda e: estados.append("escondeu") if e.widget is w.raiz else None, add="+")
            w.campo.insert(0, "o que tem na tela?")
            w.enviar.invoke()
            yield lambda: w.campo.get() == "tela"
            self.assertIn("Você: o que tem na tela?", w.tela.get("1.0", "end"))
            w.enviar.invoke()  # um Enter repetido não confirma sozinho
            self.assertEqual((w.campo.get(), NucleoFalado.recebidos, estados), ("tela", [], []))
            yield lambda: time.monotonic() > w.estado["liberar_em"]
            w.enviar.invoke()  # o comando, mandado por ele: a janela sai da frente e a captura pede o sim
            yield lambda: NucleoFalado.recebidos == ["tela"]
            limite = time.monotonic() + 3
            yield lambda: "escondeu" in estados or time.monotonic() > limite
            self.assertIn("escondeu", estados)
            yield lambda: w.raiz.state() == "normal" and not controlador.ocupado
        self.rodar(roteiro)

    def test_frase_de_mexer_vira_o_comando_no_campo(self):
        def roteiro(w, controlador):
            w.campo.insert(0, "clique em Salvar")
            w.enviar.invoke()
            yield lambda: w.campo.get() == "agir tarefa clique em Salvar"
            self.assertEqual(NucleoFalado.recebidos, [])
            yield lambda: time.monotonic() > w.estado["liberar_em"]
            w.enviar.invoke()
            yield lambda: NucleoFalado.recebidos == ["agir tarefa clique em Salvar"]
        self.rodar(roteiro)

    def test_frase_ditada_de_mexer_vira_comando_que_continua_falado(self):
        def roteiro(w, controlador):
            w.falar.invoke()
            o = OuvinteFalso.ultimo
            yield lambda: o.pode
            o.disse("Clique em Salvar.")
            yield lambda: w.campo.get() == "Clique em Salvar" and time.monotonic() > w.estado["liberar_em"]
            w.enviar.invoke()
            yield lambda: w.campo.get() == "agir tarefa Clique em Salvar" and time.monotonic() > w.estado["liberar_em"]
            w.enviar.invoke()
            yield lambda: NucleoFalado.falados == ["agir tarefa Clique em Salvar"]
        self.rodar(roteiro)


if __name__ == "__main__":
    unittest.main()
