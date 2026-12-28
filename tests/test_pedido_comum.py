"""Pedidos do dia a dia que viram comando (`pedido_comum`)."""

import unittest
from datetime import datetime
from unittest import mock

import pedido_comum
from tests.test_caso_recente import BaseNucleo

AGORA = datetime(2026, 12, 28, 14, 30)


class TestEntender(unittest.TestCase):
    def test_hora_e_data(self):
        for frase in ("Que horas são?", "quantum, que horas são", "me diga as horas", "Qual é a hora?"):
            self.assertEqual(pedido_comum.entender(frase, AGORA), ("dizer", "São 14 horas e 30 minutos."), frase)
        for frase in ("Que dia é hoje?", "Hoje é que dia", "qual a data de hoje", "que dia da semana é hoje"):
            self.assertEqual(pedido_comum.entender(frase, AGORA), ("dizer", "Hoje é segunda-feira, 28 de dezembro de 2026."), frase)
        for hora, minuto, texto in ((1, 1, "É 1 hora e 1 minuto."), (12, 0, "É meio-dia."), (0, 5, "É meia-noite e 5 minutos.")):
            self.assertEqual(pedido_comum.entender("que horas são", AGORA.replace(hour=hora, minute=minuto)), ("dizer", texto))

    def test_abrir_e_mexer(self):
        for frase, linha in {
            "Abra o Google Chrome.": "agir programa Google Chrome", "Pode abrir o Bloco de Notas, por favor?": "agir programa Bloco de Notas",
            "clique em Arquivo": "agir tarefa clique em Arquivo", "digite Olá no campo Nome": "agir tarefa digite Olá no campo Nome",
        }.items():
            self.assertEqual(pedido_comum.entender(frase, AGORA), ("comando", linha), frase)

    def test_na_duvida_segue_o_caminho_de_sempre(self):
        for frase in ("abra a biblioteca", "abra o arquivo aula.md", "abra sua mente", "escreva um poema", "abre https://a.com", "iniciar", "abrir", "",
                      "abra a porta e entre", "que horas são em Tóquio?", "que dia é o Natal?", "como abrir o Chrome", "abra o QUANTUM Estudar",
                      "abra um caminho novo para a paz mundial"):
            self.assertIsNone(pedido_comum.entender(frase, AGORA), frase)


class TestNoNucleo(BaseNucleo):
    def test_pedido_do_celular_nao_mexe_na_tela(self):
        nucleo, _ = self.abrir()
        with mock.patch.object(nucleo, "_pedido_acao_tela") as agir:
            nucleo._processar_do_celular("clique em Arquivo")
            agir.assert_not_called()
            nucleo._processar_do_celular("que horas são?")

    def test_vira_o_mesmo_comando_e_nao_vai_ao_modelo(self):
        nucleo, _ = self.abrir()
        with mock.patch.object(nucleo, "_pedido_acao_tela") as agir, mock.patch.object(nucleo, "_guardar_pedido_teia") as coleta:
            nucleo.processar("Abra o Google Chrome.")
            nucleo.processar("Abra o Bloco de Notas e escreva Lista de Compras")
            nucleo.processar("abre o Chrome, depois pesquise gatos")
            agir.assert_not_called()
            nucleo.processar("clique em Arquivo")
            agir.assert_called_once_with("tarefa clique em Arquivo")
            nucleo.processar("que horas são?")
            coleta.assert_not_called()


if __name__ == "__main__":
    unittest.main()
