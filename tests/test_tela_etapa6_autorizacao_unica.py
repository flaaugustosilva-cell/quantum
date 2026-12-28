"""Etapa 6 da tela: um sim para o pedido inteiro, menos o que não tem volta (`pedido_unico`)."""

import json
import unittest

import pedido_unico as pu
import porta_acao
import tarefa_tela as tt
from tests.test_tela_etapa3_tarefa import FRASE, BaseTarefa, clicar, digitar, lista, tecla
from tests.test_tela_etapa5_programas import ABRIR_CHROME, BaseProgramas


class Unica:
    def unica(self, *da_ia, respostas=(FRASE,), objetivo="escreva um bilhete"):
        return self.pedir(*da_ia, respostas=respostas, objetivo=objetivo, unica=True)

    def eventos(self):
        with open(self.auditoria, encoding="utf-8") as arquivo:
            return [json.loads(linha) for linha in arquivo]


class TestNaJanela(Unica, BaseTarefa):
    def test_um_sim_faz_varias_listas(self):
        texto = self.unica(lista(clicar("Negrito"), concluido=False), lista(digitar("oi")))
        self.assertIn("Lista terminada: 2 passos", texto)
        self.assertEqual(self.entrada.feito[-2:], ["o", "i"])
        self.assertEqual(self.respostas, [])
        self.assertEqual(self.tela().count("Pedido de autorização"), 1)
        self.assertEqual(len(self.pedidos), 2)

    def test_sem_o_sim_nada_sai_e_nada_acontece(self):
        for respostas in (("n",), ("s",), ("sim",), ()):
            with self.subTest(respostas=respostas):
                self.assertIn("Nenhum passo", self.unica(lista(clicar("Negrito")), respostas=respostas))
        self.assertEqual((self.pedidos, self.entrada.feito), ([], []))

    def test_o_pedido_diz_o_que_cobre_e_o_que_nao(self):
        self.unica(lista(clicar("Negrito")), respostas=("n",))
        tela = self.tela()
        for parte in ("FAZER O PEDIDO INTEIRO", "«escreva um bilhete»", tt.DESTINO, "NÃO está incluído", "apagar, enviar, publicar, instalar, salvar"):
            self.assertIn(parte, tela)

    def test_o_que_nao_tem_volta_pede_outro_sim(self):
        passos = lista(digitar("oi"), clicar("Salvar"))
        self.assertIn("Parei antes do passo sem volta", self.unica(passos, respostas=(FRASE, "n")))
        self.assertEqual(self.entrada.feito[-2:], ["o", "i"])
        self.entrada.feito.clear()
        self.assertIn("Lista terminada: 2 passos", self.unica(passos, respostas=(FRASE, FRASE)))
        self.assertEqual(self.entrada.feito[-1], ("clicar", 320, 110))
        self.assertIn("não tem volta", self.tela())

    def test_nenhum_nome_delicado_passa_no_sim_do_pedido(self):
        for nome in ("Excluir", "Enviar", "Publicar", "Instalar", "Salvar", "Fechar", "OK", "Botão que não conheço"):
            argumentos = {"programa": "chrome.exe", **tt.argumentos_dos_passos([clicar("Negrito"), clicar(nome)])}
            self.assertTrue(tt.AgenteTarefa._sem_volta(argumentos), nome)
        tudo = [clicar("Selecionar tudo", "item de menu"), digitar("x")]
        self.assertTrue(tt.AgenteTarefa._sem_volta({"programa": "notepad.exe", **tt.argumentos_dos_passos(tudo)}))
        self.assertTrue(tt.AgenteTarefa._sem_volta({"programa": "chrome.exe", **tt.argumentos_dos_passos([tecla("enter")])}))
        self.assertFalse(tt.AgenteTarefa._sem_volta({"programa": "notepad.exe", **tt.argumentos_dos_passos([digitar("x"), tecla("enter", tipo="área de texto")])}))
        self.assertTrue(tt.AgenteTarefa._sem_volta({"programa": "notepad.exe", **tt.argumentos_dos_passos([tecla("enter")])}))
        self.assertTrue(tt.AgenteTarefa._sem_volta({"programa": "chrome.exe", **tt.argumentos_dos_passos([clicar("Permitir tudo", "caixa de marcar")])}))

    def test_o_que_falta_depois_do_passo_sem_volta_pede_outro_sim(self):
        primeira = lista(clicar("Salvar"), clicar("Negrito"))
        texto = self.unica(primeira, lista(clicar("Negrito")), respostas=(FRASE, FRASE, "n"))
        self.assertIn("Parei com 1 passos", texto)
        self.assertEqual(self.entrada.feito, [("clicar", 320, 110)])
        self.assertIn("preciso de mais um sim", self.tela())

    def test_cada_lista_fica_na_auditoria_antes_de_acontecer(self):
        self.unica(lista(digitar("oi")))
        propostas = [e["ferramenta"] for e in self.eventos() if e["evento"] == "proposta"]
        self.assertEqual([p for p in propostas if p == pu.NOME_PEDIDO], [pu.NOME_PEDIDO])
        anotadas = [e["argumentos"] for e in self.eventos() if e["evento"] == "proposta" and e["ferramenta"] == pu.NOME_ANOTAR]
        self.assertEqual([a["acao"] for a in anotadas], ["enviar_nomes_tela"] * 2 + ["tarefa_tela"] * 2)
        self.assertEqual(anotadas[2]["detalhes"]["passo_01"], digitar("oi"))
        self.assertEqual(anotadas[3]["detalhes"], {"fim": "1 de 1 passos"})

    def test_freio_ou_esc_no_meio_param(self):
        self.entrada.ao_clicar = lambda: self.p.acionar_freio()
        self.assertIn("Freio", self.unica(lista(clicar("Negrito"), digitar("oi"))))
        self.assertEqual(len(self.entrada.feito), 1)

    def esc_como_o_windows(self):
        """GetAsyncKeyState guarda o toque até alguém ler; o falso comum fica apertado para sempre."""
        def ler():
            porta_acao.exigir_autorizacao("agir_tela", tt.NOME_TAREFA, "abrir_programa_tela")
            apertado, self.entrada.esc = self.entrada.esc, False
            return apertado
        self.entrada.esc_apertado = ler

    def test_esc_enquanto_a_ia_responde_para(self):
        self.esc_como_o_windows()
        for rodada in (1, 2):
            with self.subTest(rodada=rodada):
                self.entrada.feito.clear()
                self.pedidos.clear()
                enviar = self.tarefa._enviar

                def com_esc(mensagens, imagem):
                    resposta = enviar(mensagens, imagem)
                    if len(self.pedidos) == rodada:
                        self.entrada.esc = True
                    return resposta
                self.tarefa._enviar = com_esc
                texto = self.unica(lista(clicar("Negrito"), concluido=False), *([lista(digitar("oi"))] if rodada == 2 else []))
                self.tarefa._enviar = enviar
                self.assertIn("Esc", texto + self.tela())
                self.assertEqual(len(self.entrada.feito), rodada - 1)

    def test_esc_de_antes_do_sim_nao_para(self):
        self.esc_como_o_windows()
        self.entrada.esc = True
        self.assertIn("Lista terminada", self.unica(lista(clicar("Negrito"))))

    def test_sem_o_guardiao_nada_mais_acontece(self):
        aberto = [True]
        self.p.guardiao_aberto = lambda: aberto[0]
        self.entrada.ao_clicar = lambda: aberto.__setitem__(0, False)
        self.assertIn("guardião", self.unica(lista(clicar("Negrito"), concluido=False), lista(digitar("oi"))) + self.tela())
        self.assertEqual(len(self.entrada.feito), 1)

    def test_senha_e_compra_continuam_bloqueadas(self):
        self.assertIn("Bloqueado", self.unica(objetivo="digite a senha do banco"))
        self.assertIn("Bloqueado", self.unica(lista(digitar("minha senha"))))
        self.assertEqual(self.entrada.feito, [])

    def test_sem_a_escolha_unica_continua_lista_por_lista(self):
        self.pedir(lista(clicar("Negrito")))
        self.assertEqual(self.tela().count("Pedido de autorização"), 1)
        self.assertNotIn("FAZER O PEDIDO INTEIRO", self.tela())


class TestComProgramas(Unica, BaseProgramas):
    def test_um_sim_abre_o_programa_e_escreve_nele(self):
        texto = self.unica(lista(ABRIR_CHROME, concluido=False), lista(digitar("gatos", "Pesquisa")), objetivo="abra o chrome e escreva gatos")
        self.assertIn("Lista terminada", texto)
        self.assertEqual(self.entrada.feito[0], ("clicar", 527, 1050))
        self.assertEqual("".join(x for x in self.entrada.feito if isinstance(x, str)), "gatos")
        self.assertEqual(self.tela().count("Pedido de autorização"), 1)
        self.assertIn("Google Chrome", self.tela())

    def test_programa_que_nao_estava_no_pedido_nao_abre(self):
        self.assertNotIn("Lista terminada", self.unica(lista({"acao": "abrir", "nome": "Bloco de notas"}), objetivo="abra o chrome"))
        self.assertEqual(self.entrada.feito, [])


class TestPorta(unittest.TestCase):
    def porta(self, anota=True, relogio=lambda: 0, **portao):
        feitas = []

        class Portao:
            freio_acionado = False

            def propor(self, nome, argumentos=None, motivo=""):
                feitas.append(nome)
                return {"executada": anota, "erro": None if anota else "sem auditoria"}
        for nome, valor in portao.items():
            setattr(Portao, nome, staticmethod(valor))
        executar = {n: lambda _n=n, **a: feitas.append("fez " + _n) for n in porta_acao.ACOES_DO_PEDIDO[pu.NOME_PEDIDO]}
        return pu.PortaDoPedido(Portao(), executar, lambda a: False, ["A"], relogio), feitas

    def test_fora_do_pedido_em_execucao_nada_roda(self):
        porta, feitas = self.porta()
        resposta = porta.propor("tarefa_tela", {"programa": "x"})
        self.assertFalse(resposta["executada"])
        self.assertNotIn("fez tarefa_tela", feitas)
        with self.assertRaises(porta_acao.AcaoNaoAutorizada):
            porta_acao.executar_no_pedido("tarefa_tela", lambda: feitas.append("furou"), {})
        self.assertNotIn("furou", feitas)

    def dentro(self, funcao):
        return porta_acao._dentro_da_autorizacao(pu.NOME_PEDIDO, funcao)()

    def test_lista_fechada_de_acoes(self):
        porta, feitas = self.porta()
        self.assertTrue(self.dentro(lambda: porta.propor("tarefa_tela", {"programa": "x"}))["executada"])
        for outra in ("criar_nota", "pesquisar_web", "agir_tela", pu.NOME_PEDIDO):
            self.assertFalse(self.dentro(lambda: porta.propor(outra))["executada"])
            with self.assertRaises(porta_acao.AcaoNaoAutorizada):
                self.dentro(lambda: porta_acao.executar_no_pedido(outra, feitas.append, {}))
        self.assertEqual(feitas, [pu.NOME_ANOTAR, "fez tarefa_tela", pu.NOME_ANOTAR])

    def test_sem_auditoria_programa_de_fora_ou_prazo_vencido_nada_roda(self):
        porta, feitas = self.porta(anota=False)
        self.assertFalse(self.dentro(lambda: porta.propor("tarefa_tela", {}))["executada"])
        porta, outras = self.porta()
        self.assertFalse(self.dentro(lambda: porta.propor("abrir_programa_tela", {"nome": "B"}))["executada"])
        agora = [0]
        porta, tarde = self.porta(relogio=lambda: agora[0])
        agora[0] = pu.MAX_SEGUNDOS_PEDIDO
        self.assertFalse(self.dentro(lambda: porta.propor("tarefa_tela", {}))["executada"])
        self.assertFalse([f for f in feitas + outras + tarde if f.startswith("fez")])

    def test_o_contato_com_o_guardiao_continua_conferido(self):
        self.assertFalse(hasattr(self.porta()[0], "guardiao_aberto"))
        self.assertIs(self.porta(guardiao_aberto=lambda: False)[0].guardiao_aberto(), False)


if __name__ == "__main__":
    unittest.main()
