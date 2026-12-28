"""Regressões da rodada 007. Dados artificiais e transporte desligado."""
import hashlib
import os
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import Mock, patch

from tests.test_rodada006 import _memoria, _sem_sdk_carregado
import ai_engine as ai
import celular_guardiao as cg
import contexto_modelo as cm


class Test007(unittest.TestCase):
    def test_sem_isolamento_nao_le_nem_envia(self):
        with patch.object(cg.A, "PASTA_PADRAO", "alternativa"), patch.object(cg.C, "ler_chaves") as ler, \
                patch.object(cg, "Ponte") as ponte, patch.object(cg, "cifrar") as cifra:
            for pasta in (None, "alternativa"):
                responder = Mock()
                cg.Mensageiro(pasta=pasta)._rodar('{"n":3}', responder, threading.Event())
                responder.assert_not_called()
            ler.assert_not_called()
            cifra.assert_not_called()
            ponte.assert_not_called()

    def test_ponte_de_producao_recusa_pasta_injetada(self):
        with patch.object(cg.A, "PASTA_PADRAO", "alternativa"):
            m = cg.Mensageiro(ponte=cg.Ponte(cliente=Mock()), pasta="alternativa")
            self.assertIsNone(m._pasta)

    def test_cadastro_so_na_isolada(self):
        with patch.object(cg, "os", Mock(name="sistema")) as sistema, \
                patch.object(cg.A, "PASTA_PADRAO", cg.A.PASTA_ISOLADA), \
                patch.object(cg.C, "ler_chaves", return_value=None) as ler:
            sistema.name = "nt"
            cg.Mensageiro(pasta="alternativa")._rodar("{}", Mock(), threading.Event())
            ler.assert_called_once_with(cg.A.PASTA_ISOLADA)

    def test_tres_clientes_sem_credencial(self):
        with patch.dict(os.environ, {"OLLAMA_API_KEY": "ficticia"}):
            local = ai.OllamaProvider()
            with patch.object(ai.ollama.Client, "chat", return_value={"message": {"content": "{}"}}):
                local.gerar_plano("ensaio")
            for c in (local.cliente, local.cliente_status, local._cliente_plano):
                self.addCleanup(c.close)
                self.assertNotIn("authorization", c._client.build_request("POST", "/api/chat").headers.keys())
            nuvem = ai.OllamaNuvemProvider.__new__(ai.OllamaNuvemProvider)
            nuvem.api_key, nuvem._cliente = "outra-ficticia", None
            c = nuvem._obter_cliente()
            self.addCleanup(c.close)
            self.assertTrue(c._client.headers.get("authorization") == "Bearer outra-ficticia")

    def test_duas_importacoes(self):
        barreira = threading.Barrier(2)
        def abrir():
            barreira.wait(timeout=10)
            return ai._Ollama().Client
        with patch.dict(os.environ, {"ALL_PROXY": "ruim://falso.invalid", "NO_PROXY": "exemplo.invalid",
                                     "OLLAMA_HOST": "http://a:porta"}), _sem_sdk_carregado():
            antes = dict(os.environ)
            with ThreadPoolExecutor(2) as fila:
                a, b = [fila.submit(abrir) for _ in range(2)]
                self.assertIs(a.result(), b.result())
            self.assertTrue(antes == dict(os.environ))

    def test_conferidor_avalia_cada_regra(self):
        ps = Path(__file__).resolve().parents[1] / "ferramentas" / "conferir-tudo.ps1"
        texto = ps.read_text(encoding="utf-8-sig")
        for campo in ("incompleto", "contagem"):
            self.assertIn(f"any(r[''{campo}''].values())", texto)

    def test_ponte_compartilha_navegador(self):
        gancho = Path(__file__).resolve().parents[1] / "ferramentas" / "navegador-teste.cjs"
        texto = gancho.read_text(encoding="utf-8")
        self.assertIn("path.basename(pasta) === 'ponte'", texto)
        self.assertIn("path.join(pasta, '..', 'universidade')", texto)

    def test_fronteira(self):
        def contexto(n, provedor):
            return cm.preparar_contexto("Agora?", {}, _memoria(("user", "a" * n), provider=provedor), provedor=provedor)
        base = len(contexto(1, "local")) - 1
        # Hashes de contexto_modelo.py em 4ca373b.
        hashes = {'groq': '60cab11c941a57b94a88d7246aaff9a12befa0f2617cdcf2d138467bae59160a', 'ollama_nuvem': '60cab11c941a57b94a88d7246aaff9a12befa0f2617cdcf2d138467bae59160a'}
        for tamanho in (9999, 10000, 10001, 100000):
            n = tamanho - base
            local = contexto(n, "local")
            if tamanho <= 10000:
                self.assertEqual(len(local), tamanho)
            else:
                self.assertLessEqual(len(local), 8000)
            self.assertIn("Agora?", local)
            for p in ("groq", "ollama_nuvem"):
                self.assertIn("a" * n, contexto(n, p))
                alheia = _memoria(("user", "privado-ficticio"), provider="local")
                self.assertNotIn("privado-ficticio", cm.preparar_contexto("Agora?", {}, alheia, provedor=p))
                if tamanho == 100000:
                    self.assertEqual(hashlib.sha256(contexto(n, p).encode()).hexdigest(), hashes[p])
