"""Testes da 22i: autorização do guardião pelo celular, com a digital. Sem rede: ponte e celular simulados."""

import base64
import hashlib
import json
import os
import secrets
import tempfile
import threading
import time
import unittest
from unittest import mock

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, padding, rsa
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature, encode_dss_signature
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

import autorizacao as AZ
import celular_guardiao as CG
import iniciar_guardiao as IG
import porta_guardiao as PG
from ferramentas import cadastrar_celular as CC
from ferramentas import conta_pc
from guardiao import assinatura as AS
from guardiao import celular as C
from guardiao import protocolo as P
from tests.test_022e_aprovacao import FAMILIA, SEM_CANAL, TerminalRoteirizado, endereco_teste, esperar

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PERGUNTA = "=== Pedido ===\nLer a página exemplo\n\nDigite sim para autorizar (qualquer outra coisa recusa): "
IRREVERSIVEL = "=== Pedido ===\nApagar\n\nPara executar, digite exatamente: %s\n> " % AZ.FRASE_CONFIRMACAO
N = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551


def b64url(dados):
    return base64.urlsafe_b64encode(dados).rstrip(b"=").decode()


class CelularFalso:
    """O que o app faz: guarda duas chaves, decifra o pedido e assina o corpo exato."""

    def __init__(self):
        self.assina = ec.generate_private_key(ec.SECP256R1())
        self.cifra = rsa.generate_private_key(65537, 2048)
        self.publica = self.assina.public_key().public_bytes(serialization.Encoding.X962,
                                                             serialization.PublicFormat.UncompressedPoint)

    def cadastro(self):
        der = self.cifra.public_key().public_bytes(serialization.Encoding.DER,
                                                   serialization.PublicFormat.SubjectPublicKeyInfo)
        return {"v": C.VERSAO, "assina": b64url(self.publica), "cifra": b64url(der)}

    def assinar(self, corpo, prefixo=C.PREFIXO):
        r, s = decode_dss_signature(self.assina.sign((prefixo + corpo).encode(), ec.ECDSA(hashes.SHA256())))
        return b64url(r.to_bytes(32, "big") + s.to_bytes(32, "big"))

    def abrir(self, dados):
        de = conta_pc.de_b64url
        chave = self.cifra.decrypt(de(dados["k"]), padding.OAEP(padding.MGF1(hashes.SHA1()), hashes.SHA256(), None))
        return AESGCM(chave).decrypt(de(dados["iv"]), de(dados["c"]), dados["f"].encode()).decode()


CEL = CelularFalso()


class TestAssinatura(unittest.TestCase):
    def test_igual_ao_cryptography_em_certas_e_erradas(self):
        for i in range(25):
            chave = ec.generate_private_key(ec.SECP256R1())
            publica = chave.public_key().public_bytes(serialization.Encoding.X962,
                                                      serialization.PublicFormat.UncompressedPoint)
            msg = secrets.token_bytes(i)
            r, s = decode_dss_signature(chave.sign(msg, ec.ECDSA(hashes.SHA256())))
            casos = [(msg, r, s), (msg, r, N - s), (msg + b"x", r, s), (msg, s, r), (msg, r ^ 1, s),
                     (msg, secrets.randbelow(N - 1) + 1, secrets.randbelow(N - 1) + 1)]
            for m, a, b in casos:
                try:
                    chave.public_key().verify(encode_dss_signature(a, b), m, ec.ECDSA(hashes.SHA256()))
                    esperado = True
                except InvalidSignature:
                    esperado = False
                self.assertEqual(AS.confere(publica, m, a.to_bytes(32, "big") + b.to_bytes(32, "big")), esperado)
            self.assertTrue(AS.confere(publica, msg, r.to_bytes(32, "big") + s.to_bytes(32, "big")))

    def test_vetor_da_rfc_6979(self):
        publica = bytes.fromhex("0460FED4BA255A9D31C961EB74C6356D68C049B8923B61FA6CE669622E60F29FB6"
                                "7903FE1008B8BC99A41AE9E95628BC64F2F1B20C2D7E9F5177A3C294D4462299")
        assinatura = bytes.fromhex("EFD48B2AACB6A8FD1140DD9CD45E81D69D2C877B56AAF991C34D0EA84EAF3716"
                                   "F7CB1C942D657C41D436C7A1B6E29F65F3E900DBB9AFF4064DC4AB2F843ACDA8")
        self.assertTrue(AS.confere(publica, b"sample", assinatura))
        self.assertFalse(AS.confere(publica, b"test", assinatura))

    def test_valores_de_borda_e_chave_fora_da_curva(self):
        bom = secrets.token_bytes(32)
        for r, s in ((0, 1), (1, 0), (N, 1), (1, N), (0, 0), (2 ** 256 - 1, 1)):
            self.assertFalse(AS.confere(CEL.publica, b"m", r.to_bytes(32, "big") + s.to_bytes(32, "big")))
        torta = CEL.publica[:-1] + bytes([CEL.publica[-1] ^ 1])
        for publica in (torta, b"\x04" + b"\0" * 64, b"\x02" + CEL.publica[1:], CEL.publica[:-1], b"", None,
                        b"\x04" + b"\xff" * 64):
            self.assertIsNone(AS.ler_publica(publica))
            self.assertFalse(AS.confere(publica, b"m", bom + bom))
        for ruim in (b"", bom, bom + bom + b"\0", None, "x" * 64):
            self.assertFalse(AS.confere(CEL.publica, b"m", ruim))


class TestCelular(unittest.TestCase):
    def setUp(self):
        self.agora = 100.0
        self.enviados, self.registros, self.respostas = [], [], []
        self.auditoria_ok = True
        self.celular = C.Celular(CEL.publica, AZ.FRASE_CONFIRMACAO, self.enviados.append, self._registrar,
                                 relogio=lambda: self.agora, hora=lambda: 1000 + self.agora)

    def _registrar(self, tipo, dados):
        self.registros.append((tipo, dados))
        return self.auditoria_ok

    def _responder(self, valor):
        self.respostas.append(valor)
        return True

    def abrir(self, texto=PERGUNTA):
        self.celular.abrir(texto, self._responder)
        return self.enviados[-1] if self.enviados else None

    @staticmethod
    def numero(corpo):
        return json.loads(corpo)["n"]

    def test_digital_autoriza_uma_vez(self):
        corpo = self.abrir()
        dados = json.loads(corpo)
        self.assertEqual((dados["texto"], dados["passos"], dados["ate"]), ("=== Pedido ===\nLer a página exemplo", 1, 1220))
        self.assertTrue(self.celular.receber(dados["n"], CEL.assinar(corpo)))
        self.assertFalse(self.celular.receber(dados["n"], CEL.assinar(corpo)))
        self.assertEqual(self.respostas, ["sim"])
        self.assertEqual(self.registros, [("celular_autorizou", {"numero": dados["n"]})])

    def test_irreversivel_devolve_a_frase_e_avisa_dois_passos(self):
        corpo = self.abrir(IRREVERSIVEL)
        self.assertEqual(json.loads(corpo)["passos"], 2)
        self.celular.receber(self.numero(corpo), CEL.assinar(corpo))
        self.assertEqual(self.respostas, [AZ.FRASE_CONFIRMACAO])

    def test_recusa_nao_precisa_de_assinatura(self):
        self.celular.receber(self.numero(self.abrir()), None)
        self.assertEqual(self.respostas, [""])

    def test_assinatura_errada_nunca_autoriza_e_tem_teto(self):
        corpo = self.abrir()
        numero = self.numero(corpo)
        outro = CelularFalso()
        ruins = [outro.assinar(corpo), CEL.assinar(corpo.replace("exemplo", "outra")), CEL.assinar(corpo, prefixo=""),
                 "A" * 86, "curta"]
        for ruim in ruins:
            self.assertFalse(self.celular.receber(numero, ruim))
        self.assertFalse(self.celular.receber(numero, CEL.assinar(corpo)))       # estourou o teto: só a janela
        self.assertEqual(self.respostas, [])
        self.assertEqual(len(self.registros), C.MAX_TENTATIVAS)

    def test_assinatura_de_um_pedido_nao_serve_para_outro_igual(self):
        velho = self.abrir()
        self.celular.fechar()
        novo = self.abrir()
        self.assertNotEqual(self.numero(velho), self.numero(novo))
        self.assertFalse(self.celular.receber(self.numero(velho), CEL.assinar(velho)))
        self.assertFalse(self.celular.receber(self.numero(novo), CEL.assinar(velho)))
        self.assertEqual(self.respostas, [])

    def test_prazo_vencido_recusa_e_sai_numero_novo(self):
        corpo = self.abrir()
        self.agora += C.VALIDADE_S
        self.assertFalse(self.celular.receber(self.numero(corpo), CEL.assinar(corpo)))
        self.celular.tique()
        self.assertEqual(len(self.enviados), 2)
        self.celular.tique()
        self.assertEqual(len(self.enviados), 2)
        self.assertTrue(self.celular.receber(self.numero(self.enviados[1]), CEL.assinar(self.enviados[1])))

    def test_prazo_que_acaba_durante_a_auditoria_devolve_a_janela(self):
        corpo = self.abrir()
        self.celular.levado = True

        def registrar_devagar(tipo, dados):
            self.agora += C.VALIDADE_S  # a gravação demorou mais que o prazo
            self.registros.append((tipo, dados))
            return True

        self.celular._registrar = registrar_devagar
        self.assertFalse(self.celular.receber(self.numero(corpo), CEL.assinar(corpo)))
        self.assertEqual(self.respostas, [])
        self.assertFalse(self.celular.levado)
        self.assertEqual([tipo for tipo, _ in self.registros], ["celular_autorizou", "celular_ignorado"])

    def test_depois_de_fechar_nada_vale(self):
        corpo = self.abrir()
        self.celular.fechar()
        self.assertIsNone(self.enviados[-1])
        self.assertFalse(self.celular.receber(self.numero(corpo), CEL.assinar(corpo)))
        self.assertEqual(self.respostas, [])

    def test_pergunta_desconhecida_ou_enorme_fica_so_na_janela(self):
        self.assertIsNone(self.abrir("Pode? (s/n)"))
        self.assertIsNone(self.abrir(PERGUNTA.replace("exemplo", "א" * 7000)))
        self.celular.tique()
        self.assertEqual(self.enviados, [])

    def test_sem_auditoria_a_digital_nao_vale(self):
        corpo = self.abrir()
        self.auditoria_ok = False
        self.celular.receber(self.numero(corpo), CEL.assinar(corpo))
        self.assertEqual(self.respostas, [""])

    def test_ler_chaves(self):
        with tempfile.TemporaryDirectory() as pasta:
            self.assertIsNone(C.ler_chaves(pasta))
            bom = CEL.cadastro()
            casos = [("não é json", False), (json.dumps(bom), True), (json.dumps(dict(bom, extra=1)), False),
                     (json.dumps(dict(bom, v="x")), False), (json.dumps(dict(bom, assina=b64url(b"\4" + b"\1" * 64))), False),
                     (json.dumps([bom]), False), (json.dumps(dict(bom, cifra="a=")), False)]
            for texto, vale in casos:
                with open(os.path.join(pasta, C.ARQUIVO), "w", encoding="utf-8") as f:
                    f.write(texto)
                self.assertEqual(C.ler_chaves(pasta) is not None, vale, texto[:40])


class PonteFalsa:
    """Faz o papel da ponte e do celular: `decidir(corpo)` devolve a resposta do app (None = ninguém respondeu)."""

    def __init__(self, decidir):
        self.decidir = decidir
        self.pedidos, self.acoes = {}, []

    def chamar(self, corpo):
        self.acoes.append(corpo["acao"])
        if corpo["acao"] == "pedir":
            self.pedidos[corpo["id"]] = corpo["dados"]
        elif corpo["acao"] == "retirar":
            self.pedidos.pop(corpo["id"], None)
        elif corpo["acao"] == "buscar":
            return {"resposta": self.decidir(CEL.abrir(self.pedidos[corpo["id"]]))}
        return {}


def autoriza(corpo):
    return {"decisao": "autorizado", "assinatura": CEL.assinar(corpo)}


@unittest.skipIf(SEM_CANAL, "sem pipe local neste sistema")
class TestCaminhoInteiro(unittest.TestCase):
    """Agente → guardião → agente → ponte → celular e de volta, com o canal de verdade."""

    def montar(self, decidir, respostas=(), cadastrado=True):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        pasta = self.pasta.name
        self.terminal = TerminalRoteirizado(respostas)
        endereco = endereco_teste(pasta)
        self.guardiao, self.executor = IG.montar(self.terminal.terminal, pasta, endereco, FAMILIA, registro={},
                                                 arquivo_auditoria=os.path.join(pasta, "a.jsonl"))
        self.terminal.terminal._ao_frear = lambda: self.guardiao.acionar_freio("terminal")
        if cadastrado:
            with open(os.path.join(pasta, C.ARQUIVO), "w", encoding="utf-8") as f:
                json.dump(CEL.cadastro(), f)

            def registrar(tipo, dados):
                self.guardiao.auditoria.registrar(tipo, dados)
                return True
            IG.ligar_celular(self.terminal.terminal, self.guardiao, C.ler_chaves(pasta)["assina"], registrar)
        self.guardiao.iniciar()
        self.terminal.fio.start()
        self.ponte = PonteFalsa(decidir)
        self.avisos = []
        mensageiro = CG.Mensageiro(self.avisos.append, self.ponte, pasta, intervalo=0.02, duracao=5)
        self.porta = PG.PortaGuardiao({}, endereco, FAMILIA, pasta, escrever=lambda t: None, tempo_resposta=5,
                                      tempo_acao=8, arquivo_auditoria=os.path.join(pasta, "p.jsonl"), celular=mensageiro)
        self.addCleanup(self.encerrar)

    def perguntar(self, texto=PERGUNTA):
        self.porta._fio_local.ferramenta = "ler_pagina"
        return self.porta._aprovar_no_guardiao(texto)

    def encerrar(self):
        self.porta.fechar() if hasattr(self.porta, "fechar") else None
        self.guardiao.parar()
        self.terminal.fila.put(EOFError())
        self.terminal.fio.join(5)

    def test_a_digital_responde_no_pc(self):
        self.montar(autoriza)
        self.assertEqual(self.perguntar(), "sim")
        self.assertIn("Autorizado pelo celular", self.terminal.texto())
        self.assertEqual(self.avisos, [CG.AVISO_ENVIADO])
        self.assertTrue(esperar(lambda: self.ponte.acoes[-1] == "retirar" and not self.ponte.pedidos))
        self.assertEqual(self.perguntar(IRREVERSIVEL), AZ.FRASE_CONFIRMACAO)

    def test_recusa_no_celular(self):
        self.montar(lambda corpo: {"decisao": "recusado"})
        self.assertEqual(self.perguntar(), "")

    def test_ponte_mentirosa_nao_autoriza_e_a_janela_continua(self):
        self.montar(lambda corpo: {"decisao": "autorizado", "assinatura": CelularFalso().assinar(corpo)})
        caixa = {}
        fio = threading.Thread(target=lambda: caixa.update(r=self.perguntar()))
        fio.start()
        time.sleep(0.6)
        self.assertEqual(caixa, {})
        self.terminal.fila.put("nao")
        fio.join(5)
        self.assertEqual(caixa, {"r": "nao"})

    def test_a_porta_diz_onde_o_pedido_espera_e_so_pede_o_cartao(self):
        self.montar(lambda corpo: None)
        self.assertIsNone(self.porta.pedido_esperando())
        self.assertFalse(self.porta.mostrar_no_pc())                   # sem pedido, nada sai
        caixa = {}
        fio = threading.Thread(target=lambda: caixa.update(r=self.perguntar()))
        fio.start()
        self.assertTrue(esperar(lambda: (self.porta.pedido_esperando() or ("",))[0] == "celular"))
        _onde, pedido = self.porta.pedido_esperando()
        canal = self.porta._canal
        with mock.patch.object(canal, "enviar") as enviar:
            self.assertTrue(self.porta.mostrar_no_pc())
        enviar.assert_called_once_with("mostrar", id=pedido)           # nenhum campo que pudesse levar uma resposta
        self.assertEqual(caixa, {})                                    # e o pedido continua esperando
        self.terminal.fila.put("nao")
        fio.join(5)
        self.assertEqual(caixa, {"r": "nao"})
        self.assertIsNone(self.porta.pedido_esperando())

    def test_janela_responde_primeiro_e_o_celular_e_retirado(self):
        self.montar(lambda corpo: None)
        caixa = {}
        fio = threading.Thread(target=lambda: caixa.update(r=self.perguntar()))
        fio.start()
        self.assertTrue(esperar(lambda: self.ponte.pedidos))
        self.terminal.fila.put("nao")
        fio.join(5)
        self.assertEqual(caixa, {"r": "nao"})
        self.assertTrue(esperar(lambda: self.ponte.acoes and self.ponte.acoes[-1] == "retirar"))

    def test_freio_vence_a_digital(self):
        self.montar(lambda corpo: None)
        caixa = {}
        fio = threading.Thread(target=lambda: caixa.update(r=self.perguntar()))
        fio.start()
        self.assertTrue(esperar(lambda: self.ponte.pedidos))
        corpo = CEL.abrir(next(iter(self.ponte.pedidos.values())))
        self.terminal.fila.put("parar")
        fio.join(5)
        self.assertEqual(caixa, {"r": ""})
        self.assertFalse(self.guardiao.ao_celular(json.loads(corpo)["n"], CEL.assinar(corpo)))

    def test_com_o_freio_dado_a_assinatura_certa_nao_chega_a_pergunta(self):
        self.montar(lambda corpo: None)
        fio = threading.Thread(target=self.perguntar)
        fio.start()
        self.assertTrue(esperar(lambda: self.ponte.pedidos))
        corpo = CEL.abrir(next(iter(self.ponte.pedidos.values())))
        msg = {"id": self.guardiao._em_curso[0], "numero": json.loads(corpo)["n"], "assinatura": CEL.assinar(corpo)}
        recebidas = []
        original, self.guardiao.ao_celular = self.guardiao.ao_celular, lambda *a: recebidas.append(a)
        self.guardiao.freio.set()                            # a pergunta ainda não foi retirada
        self.guardiao._do_celular(msg)
        self.assertEqual(recebidas, [])
        self.guardiao.freio.clear()
        self.guardiao._do_celular(dict(msg, id="0" * 32))    # outro pedido
        self.assertEqual(recebidas, [])
        self.guardiao.ao_celular = original
        self.guardiao._do_celular(msg)
        fio.join(5)
        self.assertFalse(fio.is_alive())
        self.assertIn("Autorizado pelo celular", self.terminal.texto())

    def test_autorizar_neste_pc_so_mostra(self):
        self.montar(lambda corpo: None)
        mostras = []
        self.guardiao.ao_mostrar = lambda: mostras.append(1)
        caixa = {}
        fio = threading.Thread(target=lambda: caixa.update(r=self.perguntar()))
        fio.start()
        self.assertTrue(esperar(lambda: self.porta.pedido_esperando()))
        self.assertTrue(self.porta.mostrar_no_pc())
        self.assertTrue(esperar(lambda: mostras == [1]))
        self.porta._canal.enviar("mostrar", id="0" * 32)         # outro pedido: ignorado, e a conexão continua
        time.sleep(0.2)
        self.assertEqual((mostras, caixa), ([1], {}))
        self.terminal.fila.put("nao")
        fio.join(5)
        self.assertEqual(caixa, {"r": "nao"})

    def test_agente_que_nao_le_nao_prende_a_janela(self):
        self.montar(lambda corpo: None, ["nao"])
        preso = threading.Event()
        self.addCleanup(preso.set)
        original = self.guardiao._enviar
        self.guardiao._enviar = lambda con, tipo, **c: preso.wait(10) if tipo == "celular" else original(con, tipo, **c)
        inicio = time.monotonic()
        self.assertEqual(self.perguntar(), "nao")
        self.assertLess(time.monotonic() - inicio, 5)

    def test_sem_ponte_a_pergunta_fica_na_janela(self):
        def cai(corpo):
            raise CG.ErroCelular("sem conexão com a ponte")
        self.montar(cai, [])
        self.ponte.chamar = cai
        threading.Timer(0.4, lambda: self.terminal.fila.put("sim")).start()
        self.assertEqual(self.perguntar(), "sim")
        self.assertEqual(self.avisos, [CG.AVISO_FALHOU % "sem conexão com a ponte"])

    def test_sem_cadastro_nada_vai_ao_celular(self):
        self.montar(autoriza, ["sim"], cadastrado=False)
        self.assertEqual(self.perguntar(), "sim")
        self.assertEqual(self.ponte.acoes, [])


class TestMensageiro(unittest.TestCase):
    def test_pedido_velho_e_atrasado_nao_chega_depois_do_novo(self):
        with tempfile.TemporaryDirectory() as pasta:
            with open(os.path.join(pasta, C.ARQUIVO), "w", encoding="utf-8") as f:
                json.dump(CEL.cadastro(), f)
            ponte = PonteFalsa(lambda corpo: None)
            m = CG.Mensageiro(None, ponte, pasta, intervalo=0.02, duracao=5)
            m._ordem.acquire()                               # a rede está ocupada enquanto a primeira espera a vez
            m.levar(json.dumps({"n": "1" * 32}), lambda *a: None)
            m.levar(json.dumps({"n": "2" * 32}), lambda *a: None)
            m._ordem.release()
            self.assertTrue(esperar(lambda: ponte.pedidos))
            time.sleep(0.2)
            self.assertEqual((list(ponte.pedidos), ponte.acoes.count("pedir")), (["2" * 32], 1))
            m.retirar()
            self.assertTrue(esperar(lambda: not ponte.pedidos))


class TestRegras(unittest.TestCase):
    def test_guardiao_isolado_e_cadastrado_liga_o_celular(self):
        with tempfile.TemporaryDirectory() as pasta:
            with open(os.path.join(pasta, C.ARQUIVO), "w", encoding="utf-8") as f:
                json.dump(CEL.cadastro(), f)
            t = TerminalRoteirizado()
            with mock.patch.object(IG, "isolado", return_value=True):
                guardiao, _e = IG.montar(t.terminal, pasta, endereco_teste(pasta), None if SEM_CANAL else FAMILIA,
                                         registro={}, arquivo_auditoria=os.path.join(pasta, "a.jsonl"))
            self.addCleanup(guardiao.parar)
            self.assertEqual(guardiao.ao_celular, t.terminal.celular.receber)
            self.assertIn("Celular cadastrado", t.texto())

    def test_codigo_do_cadastro_e_o_mesmo_do_app(self):
        """O app tem este mesmo exemplo em GuardiaoTest.codigoDoCadastro. O PowerShell não roda aqui: só a fonte é conferida."""
        h = hashlib.sha256(b"quantum-guardiao/cadastro/1\nAAA\nBBB").hexdigest()[:20]
        self.assertEqual(" ".join(h[i:i + 4] for i in range(0, 20, 4)), "a933 9da7 918f d56f ff72")
        with open(os.path.join(RAIZ, "ferramentas", "cadastrar-celular-guardiao.ps1"), encoding="utf-8-sig") as f:
            texto = f.read()
        self.assertIn('"quantum-guardiao/cadastro/1`n" + $Assina + "`n" + $Cifra', texto)
        self.assertIn("ToString($sha, 0, 10)", texto)
        # A parte de administrador não usa Python, rede nem mostra o código certo.
        administrador = texto.split("\ntry {", 1)[1]
        for proibido in ("python", "Invoke-", "$raiz", "WebClient", "Write-Host $certo", "Get-Location"):
            self.assertNotIn(proibido, administrador)
        self.assertNotIn("$certo", administrador.split("Read-Host", 1)[0].split("$certo =", 1)[0])

    def test_preparar_separa_o_que_outra_conta_pode_ter_plantado(self):
        with open(os.path.join(RAIZ, "ferramentas", "preparar-conta-guardiao.ps1"), encoding="utf-8-sig") as f:
            bloco = f.read().split("if (-not $donoConfiavel) {", 1)[1].split("if ($estranhos.Count", 1)[0]
        for nome in ("$recibos", "$celular", "$delegacoes"):
            self.assertIn(nome, bloco)

    def test_so_o_guardiao_isolado_le_o_cadastro(self):
        with tempfile.TemporaryDirectory() as pasta:
            with open(os.path.join(pasta, C.ARQUIVO), "w", encoding="utf-8") as f:
                json.dump(CEL.cadastro(), f)
            t = TerminalRoteirizado()
            guardiao, _e = IG.montar(t.terminal, pasta, endereco_teste(pasta), None if SEM_CANAL else FAMILIA, registro={},
                                     arquivo_auditoria=os.path.join(pasta, "a.jsonl"))
            try:
                self.assertIsNone(t.terminal.celular)
                self.assertIsNone(guardiao.ao_celular)
            finally:
                guardiao.parar()

    def test_protocolo(self):
        s = P.nova_sessao()
        P.montar("do_celular", s, 1, id=s, numero=s, assinatura=None)
        P.montar("do_celular", s, 1, id=s, numero=s, assinatura="A" * 86)
        P.montar("celular", s, 1, id=s, corpo=None)
        for ruim in ({"numero": "x", "assinatura": None}, {"numero": s, "assinatura": "A" * 85}, {"numero": s, "assinatura": 1}):
            with self.assertRaises(P.MensagemInvalida):
                P.montar("do_celular", s, 1, id=s, **ruim)

    def test_cadastro_busca_so_chaves_validas(self):
        class Ponte:
            def __init__(self, chaves):
                self.chaves = chaves

            def chamar(self, corpo):
                return {"chaves": self.chaves}
        bom = {k: v for k, v in CEL.cadastro().items() if k != "v"}
        self.assertEqual(CC.buscar(Ponte(bom)), CEL.cadastro())
        for ruim in (None, {}, dict(bom, assina="A" * 87), dict(bom, cifra="TUlJ"), dict(bom, cifra=None)):
            saida = []
            self.assertEqual(CC.main(Ponte(ruim), saida.append), 1)
            self.assertNotIn("{", saida[0])

    def test_o_pc_sem_ligacao_com_a_ponte_nao_cria_chave(self):
        with tempfile.TemporaryDirectory() as pasta:
            with self.assertRaises(CG.ErroCelular):
                CG.Ponte(cliente=object(), pasta=pasta).chamar({"acao": "ver"})
            self.assertEqual(os.listdir(pasta), [])


if __name__ == "__main__":
    unittest.main()
