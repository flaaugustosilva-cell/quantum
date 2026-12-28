"""Somente dados de ensaio. Nenhum sensor, conta ou modelo real."""
import json
import threading
import unittest
from unittest.mock import Mock, patch

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding

from guardiao.hello import Hello
from guardiao.celular import Celular
from tests import test_022h_botoes as B
from tests import test_tela_etapa3_tarefa as TT
from tests.test_022i_celular import CEL
from tests.test_rodada008 import com, CARRO, V1, V2
import revisao_fontes as R
import tarefa_tela as T


class Fontes(unittest.TestCase):
    def test_orcamento_antes_do_localizador(self):
        localizar = Mock()
        for n in (0, 1):
            self.assertIsNone(com(V1, V2, orcamento=n, localizador=localizar).responder(CARRO).valor)
        localizar.assert_not_called()

    def test_ordem_nao_muda_conta_ou_historico(self):
        a = "O carrinho percorreu 60 m em 10 s."
        m = com(V1, a, localizador=lambda *_: [1, 0])
        self.assertEqual(m.responder(CARRO), com(V1, a).responder(CARRO))
        p = "Qual a duração do carrinho?"
        self.assertEqual(m.responder(p).estado, R.CONTESTADA)
        m.registrar(R.Fonte("F2", 2, V2))
        self.assertEqual(m.responder(p).valor, 20)
        self.assertEqual(m.responder(CARRO).estado, R.CONTESTADA)
        m.registrar(R.Fonte("F2", 3, "O carrinho percorreu 2 km em 3 min."))
        self.assertIsNone(m.responder(p).valor)
        self.assertEqual(m.historico(p)[1].unidade, "s")

    def test_perguntas(self):
        for texto in ["antivelocidade", "velocidade + velocidade", "velocidade ≠ média"]:
            self.assertIsNone(com(V1).responder(texto).valor)
        self.assertIsNone(com(V1 + " Medida descartada.").responder(CARRO).valor)
        r = com("O barco percorreu 2 km em 3 min.").responder("Qual foi a duração do barco?")
        self.assertEqual((r.valor, r.unidade), (180, "s"))
        self.assertIn("Confere", R.conferir_palpite(r, "180 s"))
        self.assertNotIn("Confere", R.conferir_palpite(r, "180 m/s"))


class Plano(unittest.TestCase):
    def test_so_o_previsto(self):
        self.assertFalse(T.PLANO_UNICO)
        def botao(nome):
            return dict(acao="clicar", tipo="botão", nome=nome)
        for nome in ("Apagar", "Enviar", "Publicar", "Instalar", "Salvar", "Compartilhar dados",
                     "Mudar permissões", "Nova ação"):
            passos = [botao(x) for x in ("1", "2", nome, "3")]
            lotes = T.plano_revisado(passos, "calc.exe")
            self.assertEqual(list(map(len, lotes)), [2, 1, 1])
            passos[0]["nome"] = "Outro"
            self.assertEqual(lotes[0][0]["nome"], "1")
            with patch.object(T, "PLANO_UNICO", True):
                with self.assertRaises(T.ListaInvalida):
                    T.validar_lote(T.argumentos_dos_passos(passos), "calc.exe", 5)


class PlanoComSelecao(unittest.TestCase):
    def test_selecionar_tudo_e_o_texto_ficam_no_mesmo_pedido_com_o_aviso(self):
        passos = [TT.clicar("1"), TT.clicar("Editar", "item de menu"), TT.clicar("Selecionar tudo", "item de menu"),
                  TT.digitar("novo"), TT.clicar("2")]
        lotes = T.plano_revisado(passos, "notepad.exe")
        junto = next(lote for lote in lotes if lote[-1]["acao"] == "digitar")
        self.assertEqual([p.get("nome") for p in junto][:1], ["Selecionar tudo"])
        self.assertIn("troca tudo", T.aviso_do_lote(lotes, lotes.index(junto), "notepad.exe"))
        self.assertEqual(sum(len(lote) for lote in lotes), len(passos))


class ViaPC(B.Base):
    @classmethod
    def setUpClass(cls):
        cls.chave = rsa.generate_private_key(65537, 2048)
        cls.der = cls.chave.public_key().public_bytes(serialization.Encoding.DER,
                                                       serialization.PublicFormat.SubjectPublicKeyInfo)

    def assinar(self, msg):
        return self.chave.sign(msg, padding.PKCS1v15(), hashes.SHA256())

    def iniciar(self, assinador=None, texto=B.SIM, auditoria=True, celular=False):
        self.montar()
        self.eventos = []
        def registrar(tipo, dados):
            self.eventos.append(tipo)
            return auditoria
        self.t.hello = Hello(self.der, assinador or self.assinar, registrar)
        if celular:
            self.enviados = []
            self.t.celular = Celular(CEL.publica, B.FRASE, self.enviados.append, registrar)
        self.perguntar(texto)
        self.passar(2)

    def aguardar(self):
        for _ in range(500):
            if not self.t.hello._ocupado:
                return
            threading.Event().wait(0.01)
        self.fail("Assinatura não voltou")

    def test_desligado(self):
        self.montar()
        self.perguntar(B.SIM)
        self.assertNotIn("hello", self.rotulos())

    def test_dois_passos_e_codigo(self):
        self.iniciar(texto=B.IRREVERSIVEL)
        self.assertNotIn("hello", self.rotulos())
        self.clicar("autorizar")
        self.passar(2)
        self.assertIn(self.t.hello._codigo, self.t._tela()[2].texto)
        self.clicar("hello")
        self.assertEqual(self.resposta(), B.FRASE)
        self.assertEqual(self.eventos, ["hello_assinatura_valida"])

    def test_falhou_mantem_manual(self):
        for f, ok in [(lambda _: None, True), (Mock(side_effect=OSError), True),
                      (lambda _: self.assinar(b"outro"), True), (self.assinar, False)]:
            self.iniciar(f, auditoria=ok)
            self.clicar("hello")
            self.aguardar()
            self.sem_resposta()
            self.passar(2)
            self.clicar("autorizar")
            self.assertEqual(self.resposta(), "sim")

    def test_falha_fica_registrada_com_o_codigo_do_pedido(self):
        anotado = []
        self.iniciar(Mock(side_effect=OSError))
        registrar = self.t.hello._registrar
        self.t.hello._registrar = lambda tipo, dados: (anotado.append((tipo, dados)), registrar(tipo, dados))[1]
        codigo = self.t.hello._codigo
        self.clicar("hello")
        self.aguardar()
        self.assertEqual([(tipo, dados["codigo"]) for tipo, dados in anotado], [("hello_falhou", codigo)])

    def test_expirou_ou_mudou(self):
        for expirar in (True, False):
            def atrasar(msg):
                if expirar:
                    self.agora += 120
                else:
                    self.t._pergunta.texto = B.SN
                return self.assinar(msg)
            self.iniciar(atrasar)
            self.clicar("hello")
            self.aguardar()
            self.sem_resposta()
            self.t.cancelar_pergunta()
            self.assertEqual(self.resposta(), "")

    def test_mesmo_pedido_e_freio(self):
        for freio in (True, False):
            soltar = threading.Event()
            def aguardar(msg):
                soltar.wait(5)
                return self.assinar(msg)
            self.iniciar(aguardar, celular=True)
            corpo = self.enviados[0]
            numero = json.loads(corpo)["n"]
            self.clicar("hello")
            if freio:
                self.t.cancelar_pergunta()
            else:
                self.assertTrue(self.t.celular.receber(numero, CEL.assinar(corpo)))
            soltar.set()
            self.aguardar()
            self.assertEqual(self.resposta(), "" if freio else "sim")
            self.assertFalse(self.t.celular.receber(numero, CEL.assinar(corpo)))
            self.assertNotIn("hello_assinatura_valida", self.eventos)

    def test_pc_primeiro(self):
        self.iniciar(celular=True)
        corpo = self.enviados[0]
        self.clicar("hello")
        self.assertEqual(self.resposta(), "sim")
        self.assertFalse(self.t.celular.receber(json.loads(corpo)["n"], CEL.assinar(corpo)))

    def test_falha_ao_preparar_ou_iniciar_preserva_manual(self):
        self.iniciar()
        with patch("guardiao.hello.secrets.token_hex", side_effect=OSError):
            self.t.hello._atual = None
            self.assertNotIn("hello", self.rotulos())
        self.passar(2)
        with patch("guardiao.hello.threading.Thread.start", side_effect=RuntimeError):
            self.clicar("hello")
        self.passar(2)
        self.clicar("autorizar")
        self.assertEqual(self.resposta(), "sim")

    def test_assinador_preso_nao_prende_os_proximos_pedidos(self):
        soltar, feitas = threading.Event(), []

        def preso(msg):
            feitas.append(msg)
            if len(feitas) == 1:
                soltar.wait(5)
            return self.assinar(msg)
        self.iniciar(preso)
        self.clicar("hello")
        self.t.cancelar_pergunta()
        self.assertEqual(self.resposta(), "")
        self.agora += 121  # o prazo do primeiro pedido acabou e o Windows Hello dele continua aberto
        self.perguntar(B.SIM)
        self.passar(2)
        self.clicar("hello")
        self.assertEqual(self.resposta(), "sim")
        soltar.set()
        for _ in range(500):  # o primeiro termina por conta própria, sem autorizar nada
            if "hello_ignorado" in self.eventos:
                break
            threading.Event().wait(0.01)
        self.assertEqual(self.eventos.count("hello_assinatura_valida"), 1)
        self.assertIn("hello_ignorado", self.eventos)

    def test_disputa_simultanea(self):
        barreira = threading.Barrier(2, timeout=5)
        def assinar(msg):
            assinatura = self.assinar(msg)
            barreira.wait()
            return assinatura
        self.iniciar(assinar, celular=True)
        corpo = self.enviados[0]
        self.clicar("hello")
        self.assertIn(self.t.hello._codigo, self.t._tela()[2].texto)
        barreira.wait()
        recusou = self.t.celular.receber(json.loads(corpo)["n"], None)
        self.aguardar()
        self.assertEqual(self.resposta(), "" if recusou else "sim")


class IntegracaoPlano(TT.BaseTarefa):
    @patch.object(T, "PLANO_UNICO", True)
    def test_grupo_unico_e_salvar_recusado(self):
        self.leitor.elementos = [TT.JANELA, TT.com_caixa(TT.BOTAO, "1"),
                                 TT.com_caixa(TT.BOTAO, "2", 300), TT.com_caixa(TT.BOTAO, "Salvar", 500)]
        self.pedir(TT.lista(TT.clicar("1"), TT.clicar("2"), TT.clicar("Salvar")),
                   respostas=("s", TT.FRASE, "n"))
        self.assertEqual(len(self.entrada.feito), 2)
        self.assertIn("Plano completo", self.tela())
        self.assertIn("Parte 2:", self.tela())

    @patch.object(T, "PLANO_UNICO", True)
    def test_pagina_nova_interrompe_sem_outro_envio(self):
        botoes = self.leitor.elementos[1:]
        self.entrada.ao_clicar = lambda: setattr(self.leitor, "elementos", [TT.elemento(50032, "Outra página"), *botoes])
        self.pedir(TT.lista(TT.clicar("Negrito"), TT.clicar("Salvar")))
        self.assertEqual(len(self.entrada.feito), 1)
        self.assertEqual(len(self.pedidos), 1)
