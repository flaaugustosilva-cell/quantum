"""Motivo do planejador na auditoria das consultas externas (pesquisar, wikipedia,
artigos, cve). Governa o sistema (`_propor_leitura_externa`): só muda o TEXTO do
motivo gravado (a mesma ferramenta, destino e argumentos seguem iguais)."""

import unittest

import main
from proposta_comando import PropostaComando
from tests.test_item11b2_ligacao import CODIGO_CVE, BaseNucleo

CASOS = (
    ("pesquisar", "buracos negros", "Tavily"),
    ("wikipedia", "eletron", "Wikipédia"),
    ("artigos", "grafeno", "OpenAlex"),
    ("cve", CODIGO_CVE, "NVD"),
)



class TestMotivoDoPlano(BaseNucleo):
    def _auditoria_de(self, comando, argumento, destino, motivo_ler):
        nucleo, _ = self.abrir(["s"])
        nucleo._tratar_proposta(PropostaComando(
            comando=comando, argumento=argumento, nivel=2, destino=destino,
            comando_completo=f"{comando} {argumento}",
        ), motivo_ler=motivo_ler)
        return self.auditoria()

    def test_consulta_vinda_do_plano_grava_o_motivo_do_planejador(self):
        for comando, argumento, destino in CASOS:
            with self.subTest(comando=comando):
                linhas = self._auditoria_de(
                    comando, argumento, destino, main.MOTIVO_LER_PLANO)
                motivos = [e["motivo"] for e in linhas if "motivo" in e]
                self.assertIn(main.MOTIVO_LEITURA_EXTERNA_PLANO, motivos)
                self.assertFalse(any(m.startswith("Comando ") for m in motivos))

    def test_comando_digitado_continua_com_o_motivo_de_sempre(self):
        for comando, argumento, destino in CASOS:
            with self.subTest(comando=comando):
                linhas = self._auditoria_de(
                    comando, argumento, destino, main.MOTIVO_LER_COMANDO)
                motivos = [e["motivo"] for e in linhas if "motivo" in e]
                self.assertTrue(any(f"Comando '{comando}' digitado pelo Flavio" in m
                                    for m in motivos))
                self.assertNotIn(main.MOTIVO_LEITURA_EXTERNA_PLANO, motivos)

    def test_o_motivo_do_plano_nao_leva_dado_do_usuario(self):
        self.assertNotIn("{", main.MOTIVO_LEITURA_EXTERNA_PLANO)
        self.assertIn("planejador", main.MOTIVO_LEITURA_EXTERNA_PLANO)


if __name__ == "__main__":
    unittest.main()
