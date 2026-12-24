"""Regressões da revisão externa do guardião (24/12/2026): clique velho, texto coberto, parada perdida, resposta fora do prazo,
auditoria que falha e delegação. Sem Windows, sem rede; janela falsa e pasta temporária."""

import datetime
import os
import tempfile
import threading
import unittest
from unittest import mock

import autorizacao as AZ
import iniciar_guardiao as IG
import porta_guardiao as PG
from guardiao import botoes as B
from guardiao import delegacao as D
from guardiao import servidor as S
from guardiao import terminal as T
from tests.test_022e_aprovacao import FAMILIA, SEM_CANAL, TerminalRoteirizado, endereco_teste, esperar
from tests.test_022h_botoes import SIM, SN, Base

LONGO = "\n".join("linha %d" % i for i in range(60)) + "\nExecutar? (s/n): "


class TestBotoes(Base):
    def test_clique_que_ficou_na_fila_nao_vale_para_o_pedido_novo(self):
        self.montar()
        self.perguntar(SN)
        self.passar(2)
        x, y = self.meio("autorizar")
        atual = self.t._atualizar()
        for tipo in ("desce", "sobe"):                       # clicou há 10 s, antes de este pedido aparecer
            self.t._clique(tipo, x, y, "mao", atual, 10.0)
        self.sem_resposta()
        for tipo in ("desce", "sobe"):                       # apareceu há 2 s; o clique, 1 s depois de aparecer, foi cedo
            self.t._clique(tipo, x, y, "mao", atual, 1.0)
        self.sem_resposta()
        x, y = self.meio("recusar")                          # nem para recusar: era outra tela
        for tipo in ("desce", "sobe"):
            self.t._clique(tipo, x, y, "mao", atual, 10.0)
        self.sem_resposta()

    def test_desenho_demorado_nao_conta_como_tempo_de_leitura(self):
        self.montar()
        original = self.janela.desenhar

        def lento(desenho, pronto):
            self.agora += 3
            return original(desenho, pronto)
        self.janela.desenhar = lento
        self.perguntar(SN)
        self.assertEqual((self.t._desde, self.t._desenhada_em), (self.agora, self.agora))

    def test_cada_letra_do_texto_precisa_estar_descoberta(self):
        self.montar()
        self.perguntar("Apagar o arquivo importante\nExecutar? (s/n): ")
        lw, lh = 10, 20
        cobre = (2 * lw + 9 * lw, 2 * lw, 2 * lw + 10 * lw, 2 * lw + lh)       # só a 10ª letra da 1ª linha
        self.janela.coberta = lambda pontos: any(cobre[0] <= x < cobre[2] and cobre[1] <= y < cobre[3] for x, y in pontos)
        self.passar(5)
        self.passar(5)
        self.clicar("autorizar")
        self.sem_resposta()

    def test_parar_nao_se_perde_quando_chega_um_pedido(self):
        self.montar()
        x, y = self.meio("parar")
        nova = B.T._Pergunta(SIM)

        def chegar():
            nova.mostrada_em = self.agora
            self.t._pergunta = nova
        eventos = [("desce", x, y, "mao", 0.0), ("sobe", x, y, "mao", 0.0)]

        def proximo():
            if len(eventos) == 2:
                chegar()                                     # o pedido chega entre o desenho e o aperto
            return eventos.pop(0) if eventos else ("fechou", 0, 0, "", 0.0)
        self.janela.esperar = proximo
        self.t.laco()
        self.assertEqual(self.freios, [1])
        self.assertTrue(nova.pronta.is_set())
        self.assertEqual(nova.resposta, "")

    def test_parte_do_texto_so_conta_depois_de_parada_na_tela(self):
        self.montar()
        self.perguntar(LONGO)
        parte = self.janela.desenho.visiveis
        for volta in range(1, 21):                           # clica em Descer sem parar, a cada 0,1 s
            self.clicar("descer")
            self.assertLessEqual(self.t._rolagem, parte * int(volta * 0.1 / B.ATRASO_PAGINA_S))
            self.agora += 0.1
        self.assertGreater(self.t._rolagem, 0)

    def test_textos_diferentes_nao_ficam_iguais(self):
        pares = (("a\u00a0b", "a b"), ("a\u200bb", "ab"), ("e\u0301", "\u00e9"), ("a\ufe0f", "a"), ("a\u2028b", "a b"), ("a\tb", "a    b"),
                 ("a\u3164", "a"))
        for um, outro in pares:
            with self.subTest(um=ascii(um)):
                self.assertNotEqual(B.visivel(um), B.visivel(outro))
        self.assertEqual(B.visivel("⚠️ ação\tç\n"), "⚠ ação→   ç\n")

    def test_roda_que_nao_sai_do_lugar_nao_recomeca_a_espera(self):
        self.montar()
        self.perguntar(LONGO)
        for _ in range(8):                                   # gesto contínuo no touchpad, a cada 0,1 s
            self.t._rolar(0)
            self.t._rolar(3)
            self.agora += 0.1
            self.t._atualizar()
        self.t._rolar(3)
        self.assertGreater(self.t._rolagem, 0)
        self.montar()
        self.perguntar(SN)
        self.passar(1)
        self.t._rolar(5)                                     # texto que cabe inteiro
        self.passar(0.3)
        self.passar(0.1)
        self.assertTrue(self.t._pronto(self.agora))

    def test_o_laco_repassa_a_idade_do_clique(self):
        self.montar()
        self.perguntar(SN)
        self.passar(2)
        x, y = self.meio("autorizar")
        self.janela.eventos = [("desce", x, y, "mao", 10.0), ("sobe", x, y, "mao", 10.0)]
        self.t.laco()
        self.assertEqual(self.resposta(), "")


class TestTextoDoPortao(unittest.TestCase):
    def test_espacos_e_quebras_aparecem(self):
        self.assertEqual(AZ._texto_exato("a  b\nc\u200b", 80), "a  b⏎ c<U+200B>")
        self.assertEqual(AZ._texto_exato("abcdef", 3), "abc…")
        self.assertNotEqual(AZ._texto_exato("a  b", 80), AZ._texto_exato("a b", 80))


class TestPrazo(unittest.TestCase):
    def test_resposta_depois_do_prazo_nao_vale(self):
        agora = [9.9]
        t = T.Terminal(ler=None, escrever=lambda texto: None, relogio=lambda: agora[0])
        for hora, vale in ((9.9, True), (10.0, False)):
            t._pergunta = T._Pergunta("?")
            t._pergunta.limite = 10.0
            agora[0] = hora
            self.assertEqual(t._fechar_pergunta(t._pergunta, "sim"), vale)
        self.assertTrue(t._fechar_pergunta(t._pergunta, ""))         # recusar vale sempre
        agora[0] = 0.0
        t._pergunta = None
        saida = {}
        fio = threading.Thread(target=lambda: saida.update(r=t.perguntar("?", threading.Event(), 10)))
        fio.start()
        self.assertTrue(esperar(lambda: t._pergunta is not None and t._pergunta.limite is not None))
        agora[0] = 10.0
        fio.join(5)
        self.assertEqual(saida["r"], "")


@unittest.skipIf(SEM_CANAL, "sem canal local neste sistema")
class TestServidor(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.pasta = os.path.join(tmp.name, "dados_guardiao")
        self.avisos = []
        self.guardiao = S.Guardiao(endereco_teste(tmp.name), None, None, list, self.pasta, familia=FAMILIA,
                                   avisar=self.avisos.append, aprovar=lambda msg, cancelado: "sim")
        self.guardiao.iniciar()
        self.addCleanup(self.guardiao.parar)
        self.enviadas = []

    def aprovar(self, falha):
        registrar = self.guardiao._registrar
        self.guardiao._registrar = lambda tipo, dados=None: False if tipo == falha else registrar(tipo, dados)
        self.guardiao._enviar = lambda con, tipo, **campos: self.enviadas.append((tipo, campos))
        con = object()
        self.guardiao._ativa = con
        self.addCleanup(setattr, self.guardiao, "_ativa", None)
        self.guardiao._aprovar_pedido(con, {"id": "a" * 32, "pergunta": "x", "ferramenta": "cve"}, threading.Event())
        self.guardiao._ativa = None
        return self.enviadas[0][1]["texto"]

    def test_aprovacao_sem_registro_nao_vale(self):
        self.assertEqual(self.aprovar("resultado"), "")
        self.assertTrue(self.avisos)

    def test_aprovacao_registrada_vale(self):
        self.assertEqual(self.aprovar("nenhum"), "sim")

    def test_freio_avisa_o_agente_antes_da_auditoria_e_nao_trava(self):
        ordem = []
        self.guardiao._registrar = lambda tipo, dados=None: ordem.append(tipo) or True
        self.guardiao._enviar = lambda con, tipo, **campos: ordem.append("aviso")
        self.guardiao._ativa = object()
        self.guardiao.acionar_freio("terminal")
        self.assertEqual(ordem, ["aviso", "freio"])
        preso = threading.Event()
        self.addCleanup(preso.set)
        self.guardiao._enviar = lambda con, tipo, **campos: preso.wait(30)
        fio = threading.Thread(target=self.guardiao.acionar_freio, args=("terminal",), daemon=True)
        fio.start()
        fio.join(5)
        self.assertFalse(fio.is_alive())
        self.guardiao._ativa = None

    def test_fechar_com_envio_preso(self):
        bruta = mock.Mock()
        con = S._Conexao(bruta)
        con.envio.acquire()
        fio = threading.Thread(target=con.fechar, daemon=True)
        fio.start()
        fio.join(5)
        self.assertFalse(fio.is_alive())
        bruta.close.assert_called_once()


@unittest.skipIf(SEM_CANAL, "sem canal local neste sistema")
class TestGuardiaoMontado(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = tmp.name
        self.r = TerminalRoteirizado()
        self.guardiao, self.executor = IG.montar(
            self.r.terminal, os.path.join(tmp.name, "g"), endereco=endereco_teste(tmp.name), familia=FAMILIA, registro={},
            arquivo_auditoria=os.path.join(tmp.name, "a.jsonl"))
        self.addCleanup(self.guardiao.parar)

    def test_com_o_freio_nada_e_delegado(self):
        self.guardiao.freio.set()
        self.assertIn("nada pode ser delegado", self.r.terminal.ao_comando("Delegar notas.criar 1 10"))
        self.assertEqual(self.executor.delegacoes.listar(), [])
        self.assertIn("evogad", self.r.terminal.ao_comando("revogar tudo"))            # retirar continua valendo

    def test_delegacao_que_vence_durante_o_registro_nao_aprova(self):
        agora = [datetime.datetime(2026, 12, 24, 12, tzinfo=datetime.timezone.utc)]
        delegacoes = D.Delegacoes(self.tmp, agora=lambda: agora[0])
        delegacoes.conceder("notas.criar", 1, 5, lambda *_: True)
        demora = [datetime.timedelta(0)]

        def registrar(_tipo, _dados):
            agora[0] += demora[0]
        self.executor.ligar_delegacoes(delegacoes, registrar, threading.Event())
        self.assertEqual(self.executor._delegada("criar_nota", "h"), "notas.criar")
        demora[0] = datetime.timedelta(days=2)
        self.assertIsNone(self.executor._delegada("criar_nota", "h"))

    def test_pedido_sem_resposta_fecha_o_canal(self):
        porta = PG.PortaGuardiao({}, tempo_acao=0.01)
        canal = mock.Mock(**{"aguardar.return_value": None})
        with mock.patch.object(porta, "_conectar", return_value=canal):
            dados = porta._acao_com_trava("desfazer", "desfeito", {"codigo": "abc"})
        self.assertEqual(dados["estado_execucao"], "indeterminada")
        canal.fechar.assert_called_once()


if __name__ == "__main__":
    unittest.main()
