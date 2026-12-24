"""Tarefa 5a (fatia 1): tabela única dos comandos simples.

Prova que:
1. as formas aceitas são as mesmas de antes (exatas em minúsculas; `ajuda` e
   `versao` também com acento, maiúscula e ponto ou "!" no fim; pergunta não conta);
2. a tabela de formas (`comandos.py`) e a tabela de ações (`main.py`) têm os mesmos
   nomes, e todo nome aparece na `ajuda`;
3. o `Nucleo` usa a tabela: trocar a ação na tabela muda o que o comando faz;
4. nenhum comando simples vai ao modelo, ao planejador nem à memória.
"""

import json
import os
import tempfile
import unittest
from unittest.mock import patch

import comandos
import main
from comandos import comando_simples
from tests import abrir_nucleo


class TestFormasAceitas(unittest.TestCase):
    def test_formas_exatas(self):
        casos = {
            "status": "status",
            "STATUS": "status",
            "provedores": "provedores",
            "fatos": "fatos",
            "sistema": "sistema",
            "audio": "audio",
            "audio status": "audio",
            "diagnostico audio": "audio",
            "audio explicar": "audio explicar",
            "Diagnostico Audio Explicar": "audio explicar",
        }
        for entrada, esperado in casos.items():
            with self.subTest(entrada=entrada):
                self.assertEqual(comando_simples(entrada), esperado)

    def test_formas_soltas_de_ajuda_e_versao(self):
        casos = {
            "ajuda": "ajuda",
            "Ajuda!": "ajuda",
            "ajuda.  ": "ajuda",
            "versao": "versao",
            "versão": "versao",
            "VERSÃO!!": "versao",
        }
        for entrada, esperado in casos.items():
            with self.subTest(entrada=entrada):
                self.assertEqual(comando_simples(entrada), esperado)

    def test_o_que_nao_e_comando_simples(self):
        # Mantém o comportamento de antes: as formas exatas não aceitam pontuação,
        # acento nem palavra a mais; pergunta nunca é comando.
        for entrada in (
            "status.", "status agora", "o status", "fatos?", "sistema operacional",
            "diagnóstico audio", "audio  explicar", "ajuda?", "ajuda me", "versao 2",
            "versões", "", "   ", "fila", "tela", "usar local",
        ):
            with self.subTest(entrada=entrada):
                self.assertIsNone(comando_simples(entrada))


class TestTabelasEmSincronia(unittest.TestCase):
    def test_formas_e_acoes_tem_os_mesmos_nomes(self):
        nomes_das_formas = set(comandos.COMANDOS_SIMPLES_EXATOS.values()) | set(
            comandos.COMANDOS_SIMPLES_SOLTOS
        )
        self.assertEqual(nomes_das_formas, set(main.ACOES_COMANDOS_SIMPLES))

    def test_todo_comando_simples_aparece_na_ajuda(self):
        # Lista explícita: nome da ação -> linha da `ajuda` que o documenta.
        linha_da_ajuda = {
            "status": "status", "provedores": "provedores", "fatos": "fatos",
            "sistema": "sistema", "audio": "audio [explicar]",
            "audio explicar": "audio [explicar]", "ajuda": "ajuda", "versao": "versao",
        }
        self.assertEqual(set(linha_da_ajuda), set(main.ACOES_COMANDOS_SIMPLES))
        nomes_da_ajuda = {comando for comando, _ in comandos.COMANDOS}
        for nome, linha in linha_da_ajuda.items():
            with self.subTest(nome=nome):
                self.assertIn(linha, nomes_da_ajuda)


class TestNucleoUsaATabela(unittest.TestCase):
    def setUp(self):
        # Pasta temporária: nenhum teste grava nos arquivos reais de dados/.
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(pasta.name)
        os.makedirs(os.path.dirname(main.FACTS_FILE), exist_ok=True)
        with open(main.FACTS_FILE, "w", encoding="utf-8") as arquivo:
            json.dump({"usuario": {}, "quantum": {"nome": "QUANTUM"}}, arquivo)
        self.canal = main.CanalColetor()
        self.nucleo = abrir_nucleo(self.canal)

    def test_acao_trocada_na_tabela_muda_o_comando(self):
        chamadas = []
        acao_falsa = lambda nucleo: chamadas.append(nucleo)  # noqa: E731
        with patch.dict(main.ACOES_COMANDOS_SIMPLES, {"fatos": acao_falsa}):
            self.assertTrue(self.nucleo.processar("fatos"))
        self.assertEqual(chamadas, [self.nucleo])

    def test_versao_e_ajuda_pela_tabela(self):
        self.nucleo.processar("versão!")
        self.nucleo.processar("ajuda")
        saida = self.canal.texto()
        self.assertIn(f"QUANTUM v{main.VERSAO}", saida)
        self.assertIn(main.texto_ajuda(), saida)

    def test_formas_soltas_e_apelidos_chegam_a_tabela_pelo_nucleo(self):
        # Trava a ORDEM: nenhum tratamento anterior (usar, sugestão, pesquisa...) pode
        # roubar estas formas antes da tabela.
        chamadas = []
        falsas = {nome: (lambda n, nome=nome: chamadas.append(nome))
                  for nome in main.ACOES_COMANDOS_SIMPLES}
        with patch.dict(main.ACOES_COMANDOS_SIMPLES, falsas):
            for entrada in ("Ajuda!", "VERSÃO.", "diagnostico audio explicar",
                            "audio status", "STATUS"):
                self.assertTrue(self.nucleo.processar(entrada))
        self.assertEqual(
            chamadas, ["ajuda", "versao", "audio explicar", "audio", "status"]
        )

    def test_comando_simples_nao_vai_ao_modelo_nem_a_memoria(self):
        with patch.object(self.nucleo.engine, "gerar_resposta") as gerar, \
                patch.object(self.nucleo.memoria, "adicionar") as adicionar, \
                patch.object(main, "mostrar_estado_sistema"), \
                patch.object(main, "mostrar_provedores"), \
                patch.object(main, "mostrar_estado_audio"):
            for entrada in ("status", "provedores", "fatos", "sistema", "audio",
                            "audio explicar", "ajuda", "versao"):
                with self.subTest(entrada=entrada):
                    self.assertTrue(self.nucleo.processar(entrada))
        gerar.assert_not_called()
        adicionar.assert_not_called()


if __name__ == "__main__":
    unittest.main()
