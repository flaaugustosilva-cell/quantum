"""C1: registro local de desfechos e correções de rota, em arquivo temporário."""

import json
import os
import tempfile
import unittest
from unittest.mock import patch

import registro_rotas


CASO_ID = "2d83ee62-8d3a-4d85-9b27-1069362ddcf4"


class TestRegistroRotas(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        self.caminho = os.path.join(self.pasta.name, "quantum_casos_rotas.jsonl")
        self.patch_destino = patch("registro_rotas.ARQUIVO_ROTAS", self.caminho)
        self.patch_destino.start()
        self.addCleanup(self.patch_destino.stop)

    def evento_desfecho(self, **mudancas):
        evento = {
            "versao": 1,
            "caso_id": CASO_ID,
            "data_utc": "2026-10-28",
            "evento": "desfecho",
            "rota_proposta": "local_inteligente",
            "rota_usada": "local_inteligente",
            "verificacao": "nao_verificada",
        }
        evento.update(mudancas)
        return evento

    def test_esquema_fecha_campos_rotas_e_estados(self):
        evento = registro_rotas.validar_evento(self.evento_desfecho())
        self.assertEqual(evento["rota_proposta"], "local_inteligente")
        self.assertEqual(evento["verificacao"], "nao_verificada")

        correcao = registro_rotas.validar_evento({
            "versao": 1,
            "caso_id": CASO_ID,
            "data_utc": "2026-10-28",
            "evento": "correcao",
            "rota_corrigida": "nuvem_automatica",
        })
        self.assertEqual(correcao["rota_corrigida"], "nuvem_automatica")

    def test_recusa_texto_livre_campos_extra_e_valores_invalidos(self):
        casos = (
            self.evento_desfecho(pergunta="TEXTO_PRIVADO_SENTINELA"),
            self.evento_desfecho(rota_proposta="TEXTO_PRIVADO_SENTINELA"),
            self.evento_desfecho(verificacao="TEXTO_PRIVADO_SENTINELA"),
            self.evento_desfecho(caso_id="id-nao-uuid"),
            self.evento_desfecho(data_utc="28/10/2026"),
        )
        for evento in casos:
            with self.subTest(evento=evento):
                with self.assertRaises(ValueError):
                    registro_rotas.validar_evento(evento)

    def test_montadores_nao_recebem_nem_serializam_textos_da_conversa(self):
        desfecho = registro_rotas.montar_evento_desfecho(
            CASO_ID, "nuvem_automatica", "local_inteligente", "nao_verificada",
        )
        correcao = registro_rotas.montar_evento_correcao(
            CASO_ID, "local_rapido",
        )
        serializados = json.dumps([desfecho, correcao], ensure_ascii=True)
        for campo_proibido in (
            "pergunta", "resposta", "diagnostico", "motivo", "provedor", "modelo", "hash",
        ):
            self.assertNotIn(campo_proibido, serializados)

    def test_acrescenta_desfecho_e_correcao_sem_reescrever_linhas(self):
        desfecho = registro_rotas.montar_evento_desfecho(
            CASO_ID, "nuvem_automatica", "local_inteligente", "nao_verificada",
        )
        correcao = registro_rotas.montar_evento_correcao(CASO_ID, "local_rapido")

        self.assertEqual(registro_rotas.registrar_evento(desfecho), registro_rotas.REGISTRO_GRAVADO)
        with open(self.caminho, "r", encoding="utf-8") as arquivo:
            linha_original = arquivo.readline()
        self.assertEqual(registro_rotas.registrar_evento(correcao), registro_rotas.REGISTRO_GRAVADO)

        with open(self.caminho, "r", encoding="utf-8") as arquivo:
            linhas = arquivo.read().splitlines()
        self.assertEqual(len(linhas), 2)
        self.assertEqual(linhas[0], linha_original.rstrip("\n"))
        self.assertEqual(json.loads(linhas[0])["caso_id"], CASO_ID)
        self.assertEqual(json.loads(linhas[1])["caso_id"], CASO_ID)
        self.assertEqual(json.loads(linhas[1])["evento"], "correcao")

    def test_limites_pausam_gravacao_sem_apagar_dados(self):
        evento = registro_rotas.montar_evento_desfecho(
            CASO_ID, "local_inteligente", "local_inteligente", "ok",
        )
        with patch.object(registro_rotas, "LIMITE_ARQUIVO_BYTES", 1):
            self.assertEqual(registro_rotas.registrar_evento(evento), registro_rotas.REGISTRO_LIMITE)
        self.assertFalse(os.path.exists(self.caminho))

        with patch.object(registro_rotas, "LIMITE_LINHA_BYTES", 1):
            self.assertEqual(registro_rotas.registrar_evento(evento), registro_rotas.REGISTRO_INVALIDO)
        self.assertFalse(os.path.exists(self.caminho))


if __name__ == "__main__":
    unittest.main()
