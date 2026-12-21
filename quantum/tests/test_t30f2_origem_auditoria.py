"""T30 fase 2, baixo (b): a auditoria diz se o s/n veio do terminal ou da janela."""
import unittest

from autorizacao import PortaoAutorizacao
from tests.test_item11b_portao_v2 import Base


class TestOrigemDaResposta(Base):
    def portao_com(self, **opcoes):
        return PortaoAutorizacao(
            registro=self.registro, ler_terminal=self.ler,
            escrever=lambda *a: self.telas.append(" ".join(map(str, a))),
            arquivo_auditoria=self.auditoria, **opcoes)

    def test_padrao_e_terminal_na_proposta_com_pergunta(self):
        self.ler.return_value = "s"
        portao = self.portao_com()
        portao.propor("alterar_falso", {})
        proposta = self.linhas_auditoria()[0]
        self.assertEqual(proposta["origem_resposta"], "terminal")

    def test_janela_vai_para_a_auditoria(self):
        portao = self.portao_com(origem_resposta="janela")
        portao.propor("apagar_falso", {})
        self.assertEqual(self.linhas_auditoria()[0]["origem_resposta"], "janela")

    def test_leitura_externa_tem_o_campo(self):
        self.ler.return_value = "n"
        portao = self.portao_com(origem_resposta="janela")
        portao.propor("buscar_falso", {"consulta": "x"})
        proposta = self.linhas_auditoria()[0]
        self.assertEqual(proposta["origem_resposta"], "janela")
        self.assertIn("destino", proposta)

    def test_leitura_local_nao_tem_pergunta_nem_campo(self):
        portao = self.portao_com(origem_resposta="janela")
        portao.propor("ler_falso", {})
        self.assertNotIn("origem_resposta", self.linhas_auditoria()[0])

    def test_reversao_registra_a_origem(self):
        self.ler.return_value = "sim"
        portao = self.portao_com(origem_resposta="janela")
        resultado = portao.propor("alterar_falso", {})
        portao.desfazer(resultado["hash"][:12])
        rev = [l for l in self.linhas_auditoria() if l["evento"] == "proposta_reversao"]
        self.assertEqual(rev[0]["origem_resposta"], "janela")

    def test_origem_invalida_e_recusada(self):
        for ruim in ("modelo", "", None, "Janela"):
            with self.assertRaises(ValueError):
                self.portao_com(origem_resposta=ruim)


if __name__ == "__main__":
    unittest.main()
