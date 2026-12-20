"""P4 (20/12/2026): modelos experimentais em sandbox (só consulta) e comparação lado a lado."""

import unittest

import modelos_experimentais as me
from ai_engine import AIProvider, ErroProvedor


class Fixo(AIProvider):
    nome = "fixo"

    def __init__(self, texto=None, erro=None):
        self.texto, self.erro, self.recebido = texto, erro, None

    def gerar_resposta(self, contexto):
        self.recebido = contexto
        if self.erro:
            raise self.erro
        return self.texto


class TestTeia(unittest.TestCase):
    def test_nao_conectado_por_padrao(self):
        t = me.ProvedorTeia()
        self.assertFalse(t.status()["ativo"])
        with self.assertRaises(ErroProvedor):
            t.gerar_resposta([{"role": "user", "content": "gato possui pelo?"}])

    def test_so_consulta_sem_acoes(self):
        t = me.ProvedorTeia(lambda p: "sim")
        self.assertTrue(t.experimental)
        self.assertFalse(t.pode_agir)
        self.assertEqual(t.gerar_resposta("gato possui pelo?"), "sim")

    def test_recebe_so_a_ultima_pergunta_limitada(self):
        recebidas = []
        t = me.ProvedorTeia(lambda p: recebidas.append(p) or "ok")
        ctx = [{"role": "system", "content": "SEGREDO"}, {"role": "user", "content": "antiga"},
               {"role": "assistant", "content": "x"}, {"role": "user", "content": "nova " + "a" * 9000}]
        t.gerar_resposta(ctx)
        self.assertTrue(recebidas[0].startswith("nova"))
        self.assertEqual(len(recebidas[0]), me.TAMANHO_MAXIMO_PERGUNTA)
        self.assertNotIn("SEGREDO", recebidas[0])

    def test_falha_vira_erro_de_provedor(self):
        def quebra(_):
            raise RuntimeError("detalhe interno")
        with self.assertRaises(ErroProvedor) as c:
            me.ProvedorTeia(quebra).gerar_resposta("x")
        self.assertNotIn("detalhe interno", str(c.exception))
        with self.assertRaises(ErroProvedor):
            me.ProvedorTeia(lambda p: 3).gerar_resposta("x")

    def test_pergunta_vazia(self):
        with self.assertRaises(ErroProvedor):
            me.ProvedorTeia(lambda p: "ok").gerar_resposta([])


class TestComparar(unittest.TestCase):
    def test_lado_a_lado_com_erros_isolados(self):
        tempos = iter([0.0, 0.5, 1.0, 1.0, 2.0, 2.25])
        c = me.comparar("gato possui pelo?", {
            "a": Fixo("sim"), "b": Fixo(erro=ErroProvedor("limite")), "teia": me.ProvedorTeia(lambda p: "não sei"),
        }, relogio=lambda: next(tempos))
        r = {x.provedor: x for x in c.resultados}
        self.assertEqual(r["a"].resposta, "sim")
        self.assertEqual(r["a"].segundos, 0.5)
        self.assertEqual(r["b"].erro, "limite")
        self.assertIsNone(r["b"].resposta)
        self.assertTrue(r["teia"].experimental)
        self.assertEqual(r["teia"].resposta, "não sei")

    def test_defeito_inesperado_nao_derruba(self):
        c = me.comparar("x", {"q": Fixo(erro=ValueError("y")), "ok": Fixo("z")})
        self.assertEqual(c.resultados[0].erro, "ValueError")
        self.assertEqual(c.resultados[1].resposta, "z")

    def test_criterios_fixados_antes(self):
        self.assertIsInstance(me.CRITERIOS_FASE_B, tuple)
        self.assertTrue(all(0 < c.limiar for c in me.CRITERIOS_FASE_B))
        self.assertEqual(len({c.classe for c in me.CRITERIOS_FASE_B}), len(me.CRITERIOS_FASE_B))


if __name__ == "__main__":
    unittest.main()
