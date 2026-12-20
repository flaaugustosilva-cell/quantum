"""P6: o PC lê a cópia central, só leitura (ferramentas/conta_pc.py). Sem rede: cliente simulado."""
import ast
import json
import os
import tempfile
import unittest

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature

from ferramentas import conta_pc as C

CODIGO = "ABCD-EFGH-JKLM-NPQR-STUV-WXYZ-2345-6789"
# Bloco gerado pelo app (WebCrypto + CompressionStream, mesmos parâmetros do conta.js), iv fixo.
BLOCO_DO_APP = {"f": "qc/1", "iv": "BwcHBwcHBwcHBwcH", "z": 1, "c": (
    "kT8lIA_7pElYE19_GzbDYFqXybZp6UFbPVRW7HnALZNbsuJ_h3aYfVlwRFxKxuNH6LH8r0euSL_6qXlVn_CaqCQveSDQdVMON4HK-DPUg8b4oYQy"
    "QUtT24gAI-s2aVgIWXRbnHsuGANQcn1inlsTOc6XNnsPj9EBMMimHub4C_g")}


class Resposta:
    def __init__(self, status, corpo):
        self.status_code = status
        self.content = json.dumps(corpo).encode()

    def json(self):
        return json.loads(self.content)


class Cliente:
    def __init__(self, status, corpo):
        self.resposta = Resposta(status, corpo)
        self.pedidos = []

    def get(self, url, headers):
        self.pedidos.append((url, headers))
        return self.resposta

    def __getattr__(self, nome):  # post, put, delete... não podem existir
        raise AssertionError(f"método proibido: {nome}")


class TestCifra(unittest.TestCase):
    def test_decifra_bloco_criado_pelo_app(self):
        texto = C.decifrar(BLOCO_DO_APP, C.derivar_chave(CODIGO.lower()))
        self.assertEqual(json.loads(texto)["resumo"]["up_universidade_v1"]["cartoes"], 3)

    def test_codigo_errado_ou_invalido(self):
        with self.assertRaises(C.ErroConta):
            C.decifrar(BLOCO_DO_APP, C.derivar_chave("ABCD-EFGH-JKLM-NPQR-STUV-WXYZ-2345-6788"))
        with self.assertRaises(C.ErroConta):
            C.derivar_chave("curto")
        with self.assertRaises(C.ErroConta):
            C.decifrar({"f": "outro"}, b"0" * 32)


class TestAssinatura(unittest.TestCase):
    def test_cabecalho_qp2_valido(self):
        chave = ec.generate_private_key(ec.SECP256R1())
        cab = C.assinar(chave, "GET", "/v1/cofre", "", agora=1000)
        pub, seg, nonce, sig = cab[4:].split(".")
        self.assertEqual((len(pub), seg, len(nonce), len(sig)), (87, "1000", 22, 86))
        self.assertEqual(C.de_b64url(pub), C.publica_crua(chave))
        texto = C.texto_assinado("GET", "/v1/cofre", seg, C.hashlib.sha256(b"").hexdigest(), nonce)
        bruto = C.de_b64url(sig)
        der = encode_dss_signature(int.from_bytes(bruto[:32], "big"), int.from_bytes(bruto[32:], "big"))
        chave.public_key().verify(der, texto.encode(), ec.ECDSA(hashes.SHA256()))


class TestFluxo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.pasta = os.path.join(self.tmp.name, "conta")

    def rodar(self, cliente, codigo=CODIGO, url="https://ponte.exemplo.invalid/"):
        saida = []
        rc = C.main(entrada=lambda _: url, senha=lambda _: codigo, mostrar=saida.append, pasta=self.pasta, cliente=cliente)
        return rc, saida

    def test_le_e_mostra_resumo_sem_gravar_conteudo(self):
        cli = Cliente(200, {"cofre": {"versao": "v1", "em": "x", "dados": BLOCO_DO_APP}})
        rc, saida = self.rodar(cli)
        self.assertEqual(rc, 0)
        self.assertTrue(any("cartoes: 3" in s for s in saida))
        self.assertEqual(sorted(os.listdir(self.pasta)), ["aparelho.pem", "ponte.json"])
        url, cab = cli.pedidos[0]
        self.assertEqual(url, "https://ponte.exemplo.invalid/v1/cofre")
        self.assertEqual(cab["origin"], C.ORIGEM_APP)
        for nome in os.listdir(self.pasta):
            with open(os.path.join(self.pasta, nome), "rb") as f:
                conteudo = f.read()
            self.assertNotIn(b"cartoes", conteudo)
            self.assertNotIn(b"ABCD", conteudo)  # o código nunca é gravado
        # Segunda vez: reusa a chave e o endereço.
        imp1 = saida[0]
        rc, saida = self.rodar(cli, url="nao deve perguntar")
        self.assertEqual((rc, saida[0]), (0, imp1))

    def test_nao_autorizado_mostra_o_que_fazer(self):
        rc, saida = self.rodar(Cliente(401, {"erro": "nao_autorizado"}))
        self.assertEqual(rc, 1)
        self.assertIn("TOKENS_SHA256", saida[-1])

    def test_endereco_inseguro_recusado(self):
        rc, saida = self.rodar(Cliente(200, {}), url="http://x.exemplo")
        self.assertEqual(rc, 1)
        self.assertFalse(os.path.exists(os.path.join(self.pasta, "ponte.json")))

    def test_sem_copia_central(self):
        rc, saida = self.rodar(Cliente(200, {"cofre": None}))
        self.assertEqual(rc, 0)
        self.assertIn("Ainda não há cópia central", saida[-1])


class TestSoLeitura(unittest.TestCase):
    def test_fonte_nao_envia_nem_executa(self):
        caminho = os.path.join(os.path.dirname(C.__file__), "conta_pc.py")
        with open(caminho, encoding="utf-8") as f:
            fonte = f.read()
        arvore = ast.parse(fonte)
        chamadas = {n.func.attr for n in ast.walk(arvore) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
        for proibido in ("post", "put", "patch", "delete", "system", "popen", "run"):
            self.assertNotIn(proibido, chamadas)
        for proibido in ("subprocess", "eval(", "exec(", "API_KEY", "environ"):
            self.assertNotIn(proibido, fonte)


if __name__ == "__main__":
    unittest.main()
