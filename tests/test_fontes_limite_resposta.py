"""Fontes externas: resposta grande demais ou aninhada demais vira erro, não trava (tudo simulado)."""
import unittest
from unittest.mock import Mock

import fontes_cientificas as fc


def resposta(conteudo=b"{}", dados=None, erro_json=None):
    r = Mock()
    r.status_code = 200
    r.content = conteudo
    if erro_json:
        r.json.side_effect = erro_json
    else:
        r.json.return_value = dados if dados is not None else {}
    return r


def baixar(r):
    return fc._baixar_json(Mock(return_value=r), "https://x.test", {}, "a fonte")


class TestLimiteDaResposta(unittest.TestCase):
    def test_resposta_normal_passa(self):
        self.assertEqual(baixar(resposta(b'{"a":1}', {"a": 1})), {"a": 1})

    def test_resposta_grande_demais_e_recusada_sem_ler_json(self):
        r = resposta(b"x" * (fc.MAX_BYTES_RESPOSTA + 1), {"a": 1})
        with self.assertRaises(fc.ErroFonte) as contexto:
            baixar(r)
        self.assertIn("grande demais", str(contexto.exception))
        r.json.assert_not_called()

    def test_no_limite_exato_ainda_passa(self):
        self.assertEqual(baixar(resposta(b"x" * fc.MAX_BYTES_RESPOSTA, {"a": 1})), {"a": 1})

    def test_json_aninhado_demais_vira_resposta_invalida(self):
        with self.assertRaises(fc.ErroFonte) as contexto:
            baixar(resposta(erro_json=RecursionError("fundo demais")))
        self.assertIn("inválida", str(contexto.exception))

    def test_json_de_verdade_muito_aninhado(self):
        import httpx
        fundo = b"[" * 200000 + b"]" * 200000
        real = httpx.Response(200, content=fundo)
        with self.assertRaises(fc.ErroFonte):
            baixar(real)

    def test_conteudo_que_nao_e_bytes_nao_quebra(self):
        r = resposta(conteudo=Mock(), dados={"a": 1})
        self.assertEqual(baixar(r), {"a": 1})


if __name__ == "__main__":
    unittest.main()
