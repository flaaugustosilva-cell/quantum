"""Testes dos botões do guardião (guardiao/botoes.py e janela_windows.py; 24/12/2026). A janela é falsa: nenhum mouse,
nenhuma tela. O Windows de verdade é conferido à parte (docs/item22h_botoes_guardiao.md)."""

import ast
import os
import re
import tempfile
import threading
import time
import unittest
from unittest import mock

import agir_tela
import auditoria_codigo as AC
import autorizacao as AZ
import iniciar_guardiao as IG
from guardiao import auditoria as A
from guardiao import botoes as B
from guardiao import janela_windows as JW

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRASE = AZ.FRASE_CONFIRMACAO
SN = "Ferramenta: x\nExecutar? (s/n): "
SIM = "Ferramenta: x\nDigite sim para autorizar (qualquer outra coisa recusa): "
IRREVERSIVEL = "Ferramenta: x\nPara executar, digite exatamente: %s\n> " % FRASE


class JanelaFalsa:
    def __init__(self, medidas=(800, 600, 10, 20)):
        self._medidas = medidas
        self.onde = (0, 0, 800, 600)
        self.coberta = False
        self.desenha = True
        self.inteira = True
        self.desenho = None
        self.pronto = None
        self.desenhos = 0
        self.chamadas = []
        self.eventos = []

    def abrir(self, titulo):
        self.chamadas.append("abrir")

    def fechar(self):
        self.chamadas.append("fechar")

    def chamar(self):
        self.chamadas.append("chamar")

    def soltar(self):
        self.chamadas.append("soltar")

    def esconder(self):
        self.chamadas.append("esconder")

    def medidas(self):
        return self._medidas

    def lugar(self):
        return self.onde

    def descoberto(self, pontos):
        return not (self.coberta(pontos) if callable(self.coberta) else self.coberta)

    def cabe(self, linha):
        return True

    def pede_desenho(self):
        return False

    def desenhar(self, desenho, pronto):
        if not self.desenha:
            return False, False
        self.desenho, self.pronto, self.desenhos = desenho, pronto, self.desenhos + 1
        return True, self.inteira

    def esperar(self):
        evento = self.eventos.pop(0) if self.eventos else ("fechou", 0, 0, "")
        return evento if len(evento) == 5 else (*evento, 0.0)


class Base(unittest.TestCase):
    def montar(self, **opcoes):
        self.agora = 100.0
        self.janela = JanelaFalsa(**opcoes)
        self.freios, self.comandos, self.recusas = [], [], []
        self.t = B.TerminalBotoes(self.janela, FRASE, ao_frear=lambda: self.freios.append(1),
                                  ao_comando=lambda c: self.comandos.append(c) or "ok", relogio=lambda: self.agora)
        self.t.ao_recusar_clique = self.recusas.append
        self.t.abrir()

    def perguntar(self, texto):
        self.resultado = {}
        cancelado = threading.Event()
        fio = threading.Thread(target=lambda: self.resultado.update(r=self.t.perguntar(texto, cancelado)), daemon=True)
        fio.start()
        fim = time.monotonic() + 5
        while (self.t._pergunta is None or self.t._pergunta.mostrada_em is None) and time.monotonic() < fim:
            time.sleep(0.005)
        self.fio = fio
        self.t._atualizar()

        def encerrar():
            cancelado.set()
            fio.join(5)
        self.addCleanup(encerrar)
        return cancelado

    def passar(self, segundos):
        self.t._atualizar()
        self.agora += segundos
        return self.t._atualizar()

    def rotulos(self):
        self.t._atualizar()
        return [b.acao for b, _r in self.janela.desenho.botoes]

    def meio(self, acao):
        for b, r in self.janela.desenho.botoes:
            if b.acao == acao:
                return B.TerminalBotoes._meio(r)
        raise AssertionError("sem o botão %s" % acao)

    def clicar(self, acao, desce="mao", sobe="mao", em=None):
        x, y = em or self.meio(acao)
        for tipo, origem in (("desce", desce), ("sobe", sobe)):
            atual = self.t._atualizar()
            segue = self.t._clique(tipo, x, y, origem, atual)
        self.t._atualizar()
        return segue

    def resposta(self):
        self.fio.join(5)
        return self.resultado.get("r")

    def sem_resposta(self):
        self.assertFalse(self.t._pergunta is None or self.t._pergunta.pronta.is_set())


class TestAutorizar(Base):
    def test_cada_pergunta_do_portao_recebe_a_resposta_que_o_portao_espera(self):
        for texto, esperado in ((SN, "s"), (SIM, "sim")):
            with self.subTest(texto=texto):
                self.montar()
                self.perguntar(texto)
                self.passar(2)
                self.clicar("autorizar")
                self.assertEqual(self.resposta(), esperado)
                self.assertEqual(self.janela.chamadas, ["abrir", "chamar", "soltar"])

    def test_irreversivel_pede_dois_botoes_em_lugares_trocados(self):
        self.montar()
        self.perguntar(IRREVERSIVEL)
        self.passar(2)
        lugar = self.meio("autorizar")
        self.clicar("autorizar")
        self.sem_resposta()
        self.assertEqual(lugar, self.meio("recusar"))        # clique duplo cai em Recusar
        self.clicar("autorizar")                             # cedo demais no segundo passo
        self.sem_resposta()
        self.passar(2)
        self.clicar("autorizar")
        self.assertEqual(self.resposta(), FRASE)

    def test_recusar_e_parar(self):
        self.montar()
        self.perguntar(SN)
        self.clicar("recusar")                               # recusar vale na hora
        self.assertEqual(self.resposta(), "nao")
        self.perguntar(SN)
        self.clicar("parar")
        self.assertEqual(self.resposta(), "")
        self.assertEqual(self.freios, [1])

    def test_clique_de_programa_nunca_autoriza_mas_pode_parar(self):
        self.montar()
        self.perguntar(SN)
        self.passar(2)
        for desce, sobe in (("programa", "programa"), ("mao", "programa"), ("programa", "mao"),
                            ("desconhecida", "desconhecida"), ("sistema", "sistema"), ("", "")):
            with self.subTest(desce=desce, sobe=sobe):
                self.clicar("autorizar", desce, sobe)
                self.sem_resposta()
        self.assertIn("programa", self.recusas)
        self.assertIn("não veio do seu mouse", self.janela.desenho.aviso)
        self.clicar("parar", "programa", "programa")
        self.assertEqual(self.resposta(), "")
        self.assertEqual(self.freios, [1])

    def test_recusas_registradas_tem_limite(self):
        self.montar()
        self.perguntar(SN)
        self.passar(2)
        for _ in range(B.MAX_RECUSAS_REGISTRADAS + 15):
            self.clicar("autorizar", "programa", "programa")
        self.assertEqual(len(self.recusas), B.MAX_RECUSAS_REGISTRADAS)

    def test_clique_cedo_demais_nao_vale(self):
        self.montar()
        self.perguntar(SN)
        self.clicar("autorizar")
        self.sem_resposta()
        self.assertFalse(self.janela.pronto)
        self.passar(2)
        self.passar(0.1)
        self.assertTrue(self.janela.pronto)

    def test_aperto_antes_da_hora_e_soltura_depois_nao_vale(self):
        self.montar()
        self.perguntar(SN)
        atual = self.t._atualizar()
        x, y = self.meio("autorizar")
        self.t._clique("desce", x, y, "mao", atual)
        atual = self.passar(2)
        self.t._clique("sobe", x, y, "mao", atual)
        self.sem_resposta()

    def test_janela_que_se_mexe_ou_e_coberta_zera_a_espera(self):
        self.montar()
        self.perguntar(SN)
        self.passar(2)
        self.janela.onde = (5, 0, 805, 600)
        self.clicar("autorizar")
        self.sem_resposta()
        self.passar(2)
        self.janela.coberta = True
        self.t._atualizar()
        self.janela.coberta = False
        self.clicar("autorizar")
        self.sem_resposta()
        self.passar(2)
        self.clicar("autorizar")
        self.assertEqual(self.resposta(), "s")

    def test_minimizada_ou_sem_desenho_nao_autoriza(self):
        for defeito in ("onde", "desenha", "inteira"):
            with self.subTest(defeito=defeito):
                self.montar()
                self.perguntar(SN)
                self.t._atualizar()
                setattr(self.janela, defeito, None if defeito == "onde" else False)
                self.passar(5)
                self.passar(5)
                self.clicar("autorizar")
                self.sem_resposta()
                if defeito != "desenha":                     # recusar vale sempre que o botão está na tela
                    self.clicar("recusar")
                    self.assertEqual(self.resposta(), "nao")

    def test_coberta_ainda_da_para_parar_e_recusar(self):
        for acao, esperado in (("recusar", "nao"), ("parar", "")):
            self.montar()
            self.perguntar(SN)
            self.janela.coberta = True
            self.clicar(acao)
            self.assertEqual(self.resposta(), esperado)

    def test_texto_coberto_nao_autoriza(self):
        self.montar()
        self.perguntar(SN)
        self.janela.coberta = lambda pontos: any(y < 60 for _x, y in pontos)      # só as primeiras linhas
        self.passar(5)
        self.passar(5)
        self.clicar("autorizar")
        self.sem_resposta()
        self.assertIn("sem outra por cima", self.janela.desenho.aviso)

    def test_sem_desenho_os_botoes_velhos_nao_valem(self):
        self.montar()
        lugar = self.meio("revogar tudo")
        self.janela.desenha = False
        self.perguntar(SN)
        self.clicar(None, em=lugar)
        self.assertEqual(self.comandos, [])
        self.sem_resposta()

    def test_linha_larga_demais_mostra_os_botoes_do_pedido(self):
        self.montar()
        self.janela.inteira = False
        self.perguntar(SN)
        self.clicar("recusar")
        self.assertEqual(self.resposta(), "nao")
        self.t._entregar(None, "nao")                        # sem pedido: não faz nada

    def test_rolagem_de_programa_nao_conta(self):
        self.montar()
        self.perguntar("\n".join("linha %d" % i for i in range(60)) + "\nExecutar? (s/n): ")
        antes = self.janela.desenho.linhas
        for _ in range(10):
            self.clicar("descer", "programa", "programa")
        self.assertEqual(self.janela.desenho.linhas, antes)
        self.janela.eventos = [("roda", 0, -500, "programa")]
        self.t.laco()
        self.assertEqual(self.t._rolagem, 0)

    def test_roda_nao_pula_linhas(self):
        self.montar()
        self.perguntar("\n".join("linha %d" % i for i in range(60)) + "\nExecutar? (s/n): ")
        self.t._rolar(500)
        self.t._atualizar()
        self.assertLess(self.t._rolagem, self.janela.desenho.visiveis)
        self.t._rolagem = 10 ** 6                            # salto direto ao fim: as do meio não foram vistas
        self.passar(5)
        self.passar(5)
        self.assertFalse(self.t._pronto(self.agora))

    def test_clicar_sem_parar_nao_autoriza(self):
        self.montar()
        self.perguntar(SN)
        for _ in range(10):
            self.agora += 0.5
            self.clicar("autorizar")
        self.sem_resposta()

    def test_texto_longo_so_libera_depois_de_chegar_ao_fim(self):
        self.montar()
        linhas = ["linha %d" % i for i in range(60)]
        self.perguntar("\n".join(linhas) + "\nExecutar? (s/n): ")
        self.passar(5)
        self.clicar("autorizar")
        self.sem_resposta()
        vistas = set(self.janela.desenho.linhas)
        for _ in range(10):
            self.passar(0.6)
            self.clicar("descer")
            vistas |= set(self.janela.desenho.linhas)
        self.assertLessEqual(set(linhas), vistas)            # nenhuma linha foi pulada
        self.passar(2)
        self.clicar("autorizar")
        self.assertEqual(self.resposta(), "s")

    def test_pergunta_desconhecida_so_da_para_recusar(self):
        self.montar()
        for texto in ("Digite sua senha: ", "x\nExecutar? (s/n): \nmais", "Executar? (s/n): ",
                      "x\nPara executar, digite exatamente: OUTRA\n> "):
            with self.subTest(texto=texto):
                self.assertIsNone(B.interpretar_pergunta(texto, FRASE))
        cancelado = self.perguntar("Digite sua senha: ")
        self.assertEqual(self.rotulos(), ["recusar", "parar"])
        cancelado.set()
        self.assertEqual(self.resposta(), "")

    def test_clique_numa_pergunta_nao_responde_a_seguinte(self):
        self.montar()
        cancelado = self.perguntar(SN)
        self.passar(2)
        x, y = self.meio("autorizar")
        velha = self.t._atualizar()
        self.t._clique("desce", x, y, "mao", velha)
        cancelado.set()
        self.resposta()
        self.perguntar(SIM)
        self.t._fazer("autorizar", velha[0], velha[1])
        self.sem_resposta()
        self.t._clique("sobe", x, y, "mao", self.t._atualizar())
        self.sem_resposta()


class TestLaco(Base):
    def test_pedido_trocado_entre_o_desenho_e_o_clique(self):
        self.montar()
        primeiro = self.perguntar(SN)
        self.passar(2)
        x, y = self.meio("autorizar")
        passos = iter(["desce", "sobe"])

        def esperar():
            tipo = next(passos, None)
            if tipo == "sobe":                               # o pedido muda depois do último desenho
                primeiro.set()
                self.fio.join(5)
                nova = B.T._Pergunta(SIM)
                nova.mostrada_em = self.agora
                self.t._pergunta = nova
                self.nova = nova
            return (tipo, x, y, "mao", 0.0) if tipo else ("fechou", 0, 0, "", 0.0)
        self.janela.esperar = esperar
        with mock.patch.object(self.t, "_clique", wraps=self.t._clique) as clique:
            self.t.laco()
        self.assertEqual([c.args[0] for c in clique.call_args_list], ["desce"])
        self.assertEqual(self.nova.resposta, "")

    def test_clique_no_laco_e_janela_fechada(self):
        self.montar()
        self.perguntar(SN)
        self.passar(2)
        x, y = self.meio("autorizar")
        self.janela.eventos = [("desce", x, y, "mao"), ("sobe", x, y, "mao")]
        self.t.laco()
        self.assertEqual(self.resposta(), "s")

    def test_janela_fechada_ou_com_defeito_recusa_e_encerra(self):
        self.montar()
        self.perguntar(SN)
        self.t.laco()                                        # sem eventos: "fechou"
        self.assertEqual(self.resposta(), "")
        self.assertEqual(self.t.perguntar(SN, threading.Event()), "")
        self.montar()
        self.perguntar(SN)
        self.janela.esperar = mock.Mock(side_effect=OSError)
        with self.assertRaises(OSError):
            self.t.laco()
        self.assertEqual(self.resposta(), "")

    def test_o_x_recusa_e_minimiza_sem_fechar_o_guardiao(self):
        self.montar()
        self.perguntar(SN)
        self.janela.eventos = [("esconder", 0, 0, ""), ("tique", 0, 0, ""), ("esconder", 0, 0, ""), ("tique", 0, 0, "")]
        self.t.laco()
        self.assertEqual(self.resposta(), "nao")
        self.assertEqual(self.janela.chamadas.count("esconder"), 2)
        self.assertEqual(self.janela.eventos, [])                # o laço seguiu até a janela deixar de existir

    def test_fechar_guardiao(self):
        self.montar()
        self.assertFalse(self.clicar("sair"))


class TestCelularPrimeiro(Base):
    """22l: com o pedido no celular, a janela do PC só aparece se o Flavio pedir."""

    def montar_com(self, levado):
        self.montar()
        self.t.celular = mock.Mock(levado=levado)
        self.perguntar(SN)
        self.assertTrue(self.t._pergunta.oferecida or self.esperar_oferta())
        self.t._atualizar()

    def esperar_oferta(self):
        fim = time.monotonic() + 5
        while not self.t._pergunta.oferecida and time.monotonic() < fim:
            time.sleep(0.005)
        return self.t._pergunta.oferecida

    def test_so_aparece_quando_ele_pede_e_some_ao_responder(self):
        self.montar_com(True)
        self.assertNotIn("chamar", self.janela.chamadas)
        self.t.mostrar()
        self.assertEqual(self.t._pergunta.resposta, "")          # aparecer não responde
        self.t._atualizar()
        self.t._atualizar()
        self.assertEqual(self.janela.chamadas.count("chamar"), 1)
        self.sem_resposta()
        self.t.mostrar()                                         # repetido na hora: ignorado
        self.t._atualizar()
        self.assertEqual(self.janela.chamadas.count("chamar"), 1)
        self.agora += 2
        self.t.mostrar()                                         # minimizou e clicou de novo
        self.t._atualizar()
        self.assertEqual(self.janela.chamadas.count("chamar"), 2)
        self.passar(2)
        self.clicar("autorizar")
        self.assertEqual(self.resposta(), "s")
        self.t._atualizar()
        self.assertEqual(self.janela.chamadas[-1], "soltar")

    def test_pedido_que_nao_foi_ao_celular_aparece_logo(self):
        self.montar_com(False)
        self.assertEqual(self.janela.chamadas.count("chamar"), 1)

    def test_celular_que_deixou_de_valer_traz_a_janela(self):
        self.montar_com(True)
        self.t.celular.levado = False
        self.t._atualizar()
        self.assertIn("chamar", self.janela.chamadas)

    def test_mostrar_sem_pedido_nao_faz_nada(self):
        self.montar()
        self.t.celular = mock.Mock(levado=True)
        self.t.mostrar()
        self.t._atualizar()
        self.assertNotIn("chamar", self.janela.chamadas)
        self.perguntar(SN)                                       # nem vale para o pedido seguinte
        self.t._atualizar()
        self.assertNotIn("chamar", self.janela.chamadas)

    def test_mostrada_continua_exigindo_o_mouse_de_verdade(self):
        self.montar_com(True)
        self.t.mostrar()
        self.passar(2)
        self.clicar("autorizar", desce="programa", sobe="programa")
        self.sem_resposta()

    def test_escondida_nao_autoriza_e_a_espera_comeca_so_ao_aparecer(self):
        self.montar_com(True)
        self.janela.coberta = True                               # escondida, nenhum ponto está descoberto
        self.passar(30)
        self.clicar("autorizar")
        self.sem_resposta()
        self.t.mostrar()
        self.janela.coberta = False
        self.clicar("autorizar")                                 # acabou de aparecer: os 30 s escondida não contam
        self.sem_resposta()
        self.passar(2)
        self.clicar("autorizar")
        self.assertEqual(self.resposta(), "s")

    def test_pedido_seguinte_no_celular_esconde_a_janela_do_anterior(self):
        self.montar_com(True)
        self.t.mostrar()
        self.t._atualizar()
        self.t._entregar(self.t._pergunta, "nao")
        self.fio.join(5)
        self.perguntar(SN)                                       # sem a tela passar por "parado"
        self.assertEqual(self.janela.chamadas, ["abrir", "chamar", "soltar"])
        self.sem_resposta()

    def test_aviso_importante_traz_a_janela_depois_do_pedido(self):
        self.montar_com(True)
        self.t.chamar_atencao()                                  # pode vir de outro fio: só deixa o sinal
        self.t._atualizar()
        self.assertNotIn("chamar", self.janela.chamadas)
        self.t._entregar(self.t._pergunta, "nao")
        self.fio.join(5)
        self.t._atualizar()
        self.t._atualizar()
        self.assertEqual(self.janela.chamadas[-2:], ["soltar", "chamar"])


class TestUltimoAviso(Base):
    def avisar(self, eventos):
        self.montar()
        with mock.patch("builtins.print"):
            self.janela.eventos = eventos
            horas = iter(range(1000, 9000))
            self.t._relogio = lambda: next(horas)
            self.t.avisar_e_sair("deu erro")

    def test_fica_na_janela_ate_fechar_e_nao_autoriza(self):
        self.avisar([("tique", 0, 0, ""), ("roda", 0, 1, "mao"), ("desce", 1, 1, "mao")])
        self.assertIn("chamar", self.janela.chamadas)
        self.assertEqual([b.acao for b, _r in self.janela.desenho.botoes], ["sair"])
        self.assertIn("deu erro", self.janela.desenho.linhas)
        self.assertEqual(self.janela.eventos, [])

    def test_aparece_por_ultimo_mesmo_com_um_pedido_que_acabou_de_sair(self):
        self.montar()
        cancelado = self.perguntar(SN)
        cancelado.set()
        self.fio.join(5)
        with mock.patch("builtins.print"):
            self.janela.eventos = [("fechou", 0, 0, "")]         # X que já estava na fila
            horas = iter([100.0] * 12 + list(range(200, 9000)))
            self.t._relogio = lambda: next(horas)
            self.t.avisar_e_sair("deu erro")
        self.assertEqual([c for c in self.janela.chamadas if c in ("soltar", "chamar")][-2:], ["soltar", "chamar"])

    def test_botao_fechar(self):
        self.montar()
        self.t._fim = "x"
        self.t._atualizar()
        x, y = self.meio("sair")
        self.t._fim = None
        self.janela.eventos = [("tique", 0, 0, ""), ("desce", x, y, "mao"), ("sobe", x, y, "mao"), ("tique", 0, 0, "")]
        with mock.patch("builtins.print"):
            self.t.avisar_e_sair("deu erro")
        self.assertEqual(len(self.janela.eventos), 1)            # saiu no clique, sem esperar o resto

    def test_janela_que_ja_nao_existe_nao_prende_o_programa(self):
        self.montar()
        self.janela.medidas = mock.Mock(side_effect=B.ErroJanela("GetClientRect"))
        self.janela.esperar = mock.Mock(side_effect=AssertionError("esperou por uma janela que não existe"))
        with mock.patch("builtins.print"):
            self.t.avisar_e_sair("deu erro")
        self.janela.esperar.assert_not_called()


class TestComandos(Base):
    def test_ordens_do_guardiao_viram_botoes(self):
        self.montar()
        for acao in ("conferir auditoria", "delegacoes", "revogar tudo"):
            self.clicar(acao)
        self.assertEqual(self.comandos, ["conferir auditoria", "delegacoes", "revogar tudo"])
        self.clicar("parar")
        self.assertEqual(self.freios, [1])

    def test_delegar_so_com_o_mouse_de_verdade(self):
        self.montar()
        self.clicar("abrir_delegar", "programa", "programa")
        self.passar(2)
        acao = "delegar notas.criar 1 10"
        self.clicar(acao, "programa", "programa")
        self.assertEqual(self.comandos, [])
        self.clicar(acao)
        self.assertEqual(self.comandos, [acao])
        self.assertIn("conferir auditoria", self.rotulos())

    def test_botoes_de_delegar_sao_aceitos_pela_delegacao(self):
        from guardiao import delegacao as D
        with tempfile.TemporaryDirectory() as tmp:
            for dias, teto in B.DELEGACOES_PRONTAS:
                item = D.Delegacoes(tmp).conceder(sorted(D.CATEGORIAS)[0], dias, teto, lambda t, d: True)
                self.assertEqual(item["teto"], teto)


class TestDesenho(unittest.TestCase):
    def test_quebrar_respeita_a_largura_da_letra_de_verdade(self):
        linhas = B.quebrar("★" * 50, 40, cabe=lambda x: len(x) <= 13)
        self.assertEqual("".join(linhas), "★" * 50)
        self.assertTrue(all(len(x) <= 13 for x in linhas))

    def test_letra_que_embaralha_a_linha_vira_codigo(self):
        self.assertEqual(B.visivel("ação ⚠\ufe0f é"), "ação ⚠ é")
        self.assertEqual(B.visivel("a\u05d0b\u0338"), "a<U+05D0>b<U+0338>")

    def test_quebrar_nao_perde_texto(self):
        for texto in ("a" * 95, "palavra " * 30, "https://exemplo/" + "x" * 80 + " fim", "漢字" * 40, "", "a\n\nb",
                      " " * 50 + "x"):
            with self.subTest(texto=texto[:10]):
                linhas = B.quebrar(texto, 20)
                self.assertEqual("".join(linhas), texto.replace("\n", ""))
                self.assertTrue(all(sum(map(B._largura, x)) <= 20 for x in linhas))

    def test_botoes_nao_se_sobrepoem_nem_cobrem_o_texto(self):
        tela = B.Tela("x", "a\n" * 200, ((B.RECUSAR, B.SUBIR), (B.FREIO,)))
        for medidas in ((800, 600, 10, 20), (400, 300, 8, 16), (1200, 900, 12, 26)):
            _r, d = B.compor(tela, medidas, 0)
            base = medidas[2] * 2 + d.visiveis * medidas[3]
            caixas = [r for _b, r in d.botoes]
            self.assertTrue(all(r[1] >= base and r[3] <= medidas[1] and r[2] <= medidas[0] for r in caixas))
            for i, a in enumerate(caixas):
                for b in caixas[i + 1:]:
                    self.assertFalse(a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3])


class TestPortaoDeVerdade(unittest.TestCase):
    """As perguntas saem do portão real: se o texto dele mudar, estes testes falham."""

    def responder(self, risco):
        vistas = []

        def ler(pergunta):
            vistas.append(pergunta)
            pedido = B.interpretar_pergunta("Pedido\n" + pergunta, FRASE)
            return pedido.resposta if pedido else ""
        extras = {}
        if risco == AZ.RISCO_REVERSIVEL:
            extras = {"reverter": lambda recibo: "desfeito"}
        elif risco == AZ.RISCO_LEITURA_EXTERNA:
            extras = {"destino": "teste"}
        ferramenta = AZ.Ferramenta(nome="teste", risco=risco, verificar=lambda args, r: (True, "ok"),
                                   executar=lambda: {"recibo": {"a": "b"}}, simular=lambda: "faria x", **extras)
        with tempfile.TemporaryDirectory() as tmp:
            portao = AZ.PortaoAutorizacao({"teste": ferramenta}, ler_terminal=ler, escrever=lambda t: None,
                                          arquivo_auditoria=os.path.join(tmp, "a.jsonl"))
            r = portao.propor("teste", {})
            if risco == AZ.RISCO_REVERSIVEL:
                self.assertTrue(portao.desfazer(r["hash"])["executada"])
        return r["executada"], vistas

    def test_riscos(self):
        for risco in (AZ.RISCO_LEITURA_EXTERNA, AZ.RISCO_REVERSIVEL, AZ.RISCO_IRREVERSIVEL):
            with self.subTest(risco=risco):
                executada, vistas = self.responder(risco)
                self.assertTrue(executada, vistas)


class TestInicio(unittest.TestCase):
    def test_sem_janela_nao_volta_sozinho_para_o_texto(self):
        janela = JanelaFalsa()
        janela.abrir = mock.Mock(side_effect=OSError)
        with self.assertRaises(B.ErroJanela):
            IG.criar_terminal(lambda: None, (), janela)
        with mock.patch.object(IG, "criar_terminal", side_effect=B.ErroJanela("x")), \
                mock.patch.object(IG, "montar") as montar, mock.patch("builtins.print") as tela:
            self.assertEqual(IG.principal([]), 1)
        montar.assert_not_called()
        self.assertIn("digitar", tela.call_args[0][0])

    def test_escolha_do_modo(self):
        self.assertIsInstance(IG.criar_terminal(lambda: None, (), JanelaFalsa()), B.TerminalBotoes)
        with mock.patch("builtins.print"):
            self.assertNotIsInstance(IG.criar_terminal(lambda: None, ("digitar",), JanelaFalsa()), B.TerminalBotoes)

    def test_guardiao_liga_o_aviso_de_clique_a_auditoria(self):
        terminal, guardiao = mock.Mock(), mock.Mock()
        with mock.patch.object(IG, "montar", return_value=(guardiao, None)):
            IG._atender(terminal, {})
        terminal.ao_recusar_clique("programa")
        guardiao._registrar.assert_called_with("clique_recusado", {"origem": "programa"})

    def test_parada_que_nao_terminou_avisa_fora_da_janela(self):
        for terminou, codigo in ((True, 0), (False, IG.JA_AVISADO)):
            terminal, guardiao = mock.Mock(), mock.Mock()
            guardiao.parar.return_value = terminou
            with self.subTest(terminou=terminou), mock.patch.object(IG, "montar", return_value=(guardiao, None)):
                self.assertEqual(IG._atender(terminal, {}), codigo)
                self.assertEqual(terminal.avisar_e_sair.called, not terminou)
                self.assertEqual(mock.call("Guardião encerrado.") in terminal.escrever.call_args_list, terminou)

    def test_nenhum_terminal_sobra_na_conta_do_guardiao(self):
        with open(os.path.join(RAIZ, "ferramentas", "guardiao-isolado.cmd"), encoding="utf-8") as f:
            runas = [x for x in f if x.startswith("runas")]
        self.assertEqual(len(runas), 1)
        self.assertIn('"cmd /c ', runas[0])

    def test_caixa_de_senha(self):
        """O PowerShell não roda aqui: só a fonte é conferida."""
        def ler(nome):
            with open(os.path.join(RAIZ, "ferramentas", nome), encoding="utf-8-sig") as f:
                return f.read()
        caixa = ler("abrir-guardiao.ps1")
        codigo = "\n".join(x.split("     #")[0] for x in caixa.splitlines() if not x.startswith("#"))
        # A senha só sai da caixa para o Windows, sempre para a mesma conta e o mesmo programa.
        self.assertEqual(re.findall(r"\$c\b.*", codigo), [
            "$c = $null", "$c = Get-Credential -UserName 'quantum-exec' -Message $pedido } catch { $c = $null }",
            "$c) {", "$c.Password"])
        self.assertIn("$inicio.UserName = 'quantum-exec'", codigo)
        self.assertEqual(re.findall(r"FileName = (.*)", codigo), ['"$pasta\\python\\pythonw.exe"'])
        for proibido in ("savecred", "ConvertFrom-SecureString", "GetNetworkCredential", "SecureStringTo", "Export-", "Out-File",
                         "Set-Content", "Write-", "$PSScriptRoot", "Environment"):
            self.assertNotIn(proibido, codigo)
        # Roda da pasta que a conta do Flavio não altera.
        self.assertIn("-File C:\\QuantumExec\\abrir-guardiao.ps1", ler("guardiao-isolado.cmd"))
        self.assertIn("'ferramentas\\abrir-guardiao.ps1') -Destination $destino", ler("preparar-conta-guardiao.ps1"))

    def test_erro_aparece_na_janela(self):
        terminal = mock.Mock()
        with mock.patch.object(IG, "criar_terminal", return_value=terminal), \
                mock.patch.object(IG, "_atender", side_effect=ValueError("segredo")):
            self.assertEqual(IG.principal([]), IG.JA_AVISADO)
        self.assertIn("ValueError", terminal.avisar_e_sair.call_args[0][0])
        self.assertNotIn("segredo", terminal.avisar_e_sair.call_args[0][0])
        terminal.fechar.assert_called_once_with()

    def test_clique_recusado_vai_para_a_auditoria(self):
        with tempfile.TemporaryDirectory() as tmp:
            aud = A.Auditoria(tmp)
            aud.registrar("clique_recusado", {"origem": "programa"})
            self.assertEqual(A.conferir_somente_leitura(tmp)["cadeia_quebrada"], [])


class TestJanelaWindows(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(RAIZ, "guardiao", "janela_windows.py"), encoding="utf-8") as f:
            self.texto = f.read()

    def test_lista_fechada_de_funcoes(self):
        self.assertTrue(AC._so_ctypes_estreito(self.texto, None, "guardiao/janela_windows.py"))
        for biblioteca, lista in (("user32", AC._CTYPES_FUNCOES_JANELA), ("gdi32", AC._CTYPES_FUNCOES_DESENHO)):
            self.assertEqual(set(re.findall(biblioteca + r"\.(\w+)", self.texto)), set(lista))

    def test_nada_que_aja_em_outra_janela(self):
        proibidas = {"SendInput", "mouse_event", "keybd_event", "SetWindowsHookExW", "GetAsyncKeyState", "SetCursorPos",
                     "PostMessageW", "SendMessageW", "FindWindowW", "GetForegroundWindow", "SetForegroundWindow"}
        self.assertFalse(proibidas & (AC._CTYPES_FUNCOES_JANELA | AC._CTYPES_FUNCOES_DESENHO))
        for nome in sorted(proibidas):
            ruim = self.texto.replace("user32.MessageBeep(", "user32.%s(" % nome)
            self.assertFalse(AC._so_ctypes_estreito(ruim, None, "guardiao/janela_windows.py"), nome)

    def esperar_com(self, mensagem, fonte, wparam=0):
        """`esperar()` de verdade, com um Windows de mentira que entrega uma mensagem."""
        ctypes = mock.Mock(byref=lambda objeto: objeto)
        ctypes.WinDLL.return_value.GetTickCount.return_value = 200        # deu a volta: o contador é de 32 bits
        wintypes = mock.Mock()
        wintypes.DWORD = mock.MagicMock()
        wintypes.DWORD.__mul__.return_value = lambda: [0, 0]
        user32 = mock.Mock()

        def entregar(ref, *_):
            ref.time = (200 - 1500) & 0xFFFFFFFF
            ref.hWnd, ref.message, ref.wParam, ref.lParam = 77, mensagem, wparam, (20 << 16) | 10
            return 1

        def origem(ref):
            if fonte is None:
                return 0
            ref[0], ref[1] = fonte
            return 1
        user32.GetMessageW.side_effect = entregar
        user32.GetCurrentInputMessageSource.side_effect = origem
        janela = JW.JanelaWindows()
        janela._janela = mock.Mock(value=77)
        with mock.patch.object(JW, "_bibliotecas", return_value=(ctypes, wintypes, user32, mock.Mock())):
            return janela.esperar()

    def test_origem_de_cada_clique(self):
        for fonte, esperada in (((2, 1), "mao"), ((16, 1), "mao"), ((4, 1), "toque"), ((8, 1), "toque"), ((0, 1), "toque"),
                                ((2, 2), "programa"), ((16, 2), "programa"), ((2, 4), "sistema"), ((0, 0), "desconhecida"),
                                (None, "desconhecida")):
            with self.subTest(fonte=fonte):
                self.assertEqual(self.esperar_com(0x201, fonte), ("desce", 10, 20, esperada, 1.5))
                self.assertEqual(self.esperar_com(0x202, fonte), ("sobe", 10, 20, esperada, 1.5))
                self.assertEqual(self.esperar_com(0x20A, fonte, 0xFF880000), ("roda", 0, -3, esperada, 0.0))

    def test_so_mexe_na_propria_janela(self):
        for no in ast.walk(ast.parse(self.texto)):
            if isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute) and no.func.attr in (
                    "SetWindowPos", "ShowWindow", "DestroyWindow", "FlashWindow"):
                self.assertEqual(ast.unparse(no.args[0]), "self._janela")

    def test_fica_escondida_e_so_aparece_no_pedido(self):
        user32 = mock.Mock()
        user32.CreateWindowExW.return_value = 77
        gdi32 = mock.Mock()
        gdi32.GetDeviceCaps.return_value = 96
        user32.GetSystemMetrics.return_value = 1000
        ctypes = mock.Mock(byref=lambda objeto: objeto)
        wintypes = mock.Mock(SIZE=lambda: mock.Mock(cx=160, cy=16))
        wintypes.HANDLE.side_effect = lambda valor: mock.Mock(value=valor)

        def tique(ref, *_):
            ref.hWnd, ref.message = 77, 0x113
            return 1
        janela = JW.JanelaWindows()
        with mock.patch.object(JW, "_bibliotecas", return_value=(ctypes, wintypes, user32, gdi32)):
            janela.abrir("x")
            self.assertEqual([c.args[1] for c in user32.ShowWindow.call_args_list], [0])
            for escondida, esperado in ((True, [4, 4, 0]), (False, [4, 4])):     # aberta pelo Flavio, continua aberta
                with self.subTest(escondida=escondida):
                    user32.ShowWindow.reset_mock()
                    user32.IsIconic.return_value = False
                    user32.ShowWindow.return_value = not escondida
                    janela.chamar()
                    user32.ShowWindow.return_value = True
                    janela.soltar()
                    janela.chamar()                        # outro pedido em seguida: não some no meio dele
                    self.assertIsNone(janela._guardar_em)
                    janela.soltar()
                    self.assertNotIn(0, [c.args[1] for c in user32.ShowWindow.call_args_list])
                    user32.GetMessageW.side_effect = tique
                    for _ in range(JW._ESPERA_GUARDAR):
                        self.assertNotIn(0, [c.args[1] for c in user32.ShowWindow.call_args_list])
                        janela.esperar()
                    self.assertEqual([c.args[1] for c in user32.ShowWindow.call_args_list], esperado)

    def test_so_aparelho_de_verdade_e_mao(self):
        self.assertEqual([k for k, v in JW._ORIGENS.items() if v == B.ORIGEM_MAO], [1])    # IMO_HARDWARE

    def test_agir_recusa_a_janela_do_guardiao(self):
        self.assertIsNotNone(agir_tela.programa_proibido(
            {"programa": "python.exe", "processo": 5, "classe": "#32770"}))


if __name__ == "__main__":
    unittest.main()
