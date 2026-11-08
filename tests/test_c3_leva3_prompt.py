"""C3 Leva 3: regra 14 do prompt do chat, tom de conversa (docs/c3_conversa_natural.md, D3).

A regra 14 é TEXTO FIXO (sem dado do usuário), igual nos dois prompts idênticos
(main.SYSTEM_PROMPT e modo_automatico.SYSTEM_PROMPT). As regras 1 a 13 não podem mudar:
o hash SHA-256 delas foi fixado ANTES de editar o prompt (08/11/2026) e não muda nesta tarefa.
"""

import hashlib
import unittest
from types import SimpleNamespace

import main
import modo_automatico

# SHA-256 do prompt até o fim da regra 13 (sem a quebra de linha final), calculado
# sobre o prompt do main no commit 08576c5, antes de acrescentar a regra 14.
HASH_REGRAS_1_A_13 = "f5f94f833571e3368a1b3ea059c5e956a624c5dbc9a813562366816af5b9d6dc"

REGRA_14 = (
    '14. Escreva como numa conversa entre pessoas, em português natural e cordial, '
    'falando com o usuário por "você". Prefira frases completas a listas e títulos '
    'quando poucas frases bastam. Isso não muda o tamanho nem o formato que o usuário pedir.'
)


def _ate_regra_13(prompt):
    return prompt.split("\n14. ")[0]


class TestRegra14(unittest.TestCase):
    def test_regras_1_a_13_nao_mudaram(self):
        for nome, prompt in (("main", main.SYSTEM_PROMPT), ("modo_automatico", modo_automatico.SYSTEM_PROMPT)):
            with self.subTest(prompt=nome):
                parte = _ate_regra_13(prompt)
                self.assertTrue(parte.endswith("nem invente resultados."))
                self.assertEqual(hashlib.sha256(parte.encode("utf-8")).hexdigest(), HASH_REGRAS_1_A_13)

    def test_regra_14_esta_nos_dois_prompts_e_eles_continuam_identicos(self):
        self.assertEqual(main.SYSTEM_PROMPT.count(REGRA_14), 1)
        self.assertEqual(modo_automatico.SYSTEM_PROMPT.count(REGRA_14), 1)
        self.assertEqual(main.SYSTEM_PROMPT, modo_automatico.SYSTEM_PROMPT)

    def test_regra_14_e_a_ultima_e_so_ha_uma(self):
        prompt = main.SYSTEM_PROMPT
        self.assertEqual(prompt.count("\n14. "), 1)
        self.assertNotIn("\n15. ", prompt)
        self.assertTrue(prompt.rstrip("\n").endswith(REGRA_14))

    def test_regra_14_e_texto_fixo_sem_dado_nem_marcador(self):
        for nome, prompt in (("main", main.SYSTEM_PROMPT), ("modo_automatico", modo_automatico.SYSTEM_PROMPT)):
            regra = prompt.split("\n14. ")[1]
            with self.subTest(prompt=nome):
                for trecho in ("{", "}", "<", ">", "%s"):
                    self.assertNotIn(trecho, regra)
                self.assertNotIn("emoji", regra.lower())  # D4: a regra não fala de emojis

    def test_chega_ao_contexto_local_de_nuvem_e_ao_envio_canonico(self):
        for provedor in ("local", "ollama_nuvem", "groq", None):
            with self.subTest(provedor=provedor):
                contexto = main.preparar_contexto(
                    "Pergunta.", {"usuario": {}, "quantum": {}},
                    SimpleNamespace(mensagens=[]), provedor=provedor,
                )
                self.assertIn(REGRA_14, contexto)
        self.assertIn(REGRA_14, modo_automatico.montar_prompt_nuvem("explique a fotossíntese"))

    def test_o_inicio_do_contexto_continua_sem_dado_do_usuario(self):
        def contexto(fatos, mensagens):
            return main.preparar_contexto(
                "Pergunta.", fatos, SimpleNamespace(mensagens=mensagens), provedor="local"
            )

        vazio = contexto({"usuario": {}, "quantum": {}}, [])
        com_dados = contexto(
            {"usuario": {"nome": "Flavio Teste"}, "quantum": {"nome": "QUANTUM"}},
            [{"role": "user", "content": "meu nome é Flavio", "provider": "local", "producer": "usuario"}],
        )
        # O prompt inteiro (com a regra 14) abre o contexto, igual nos dois casos.
        self.assertTrue(vazio.startswith(main.SYSTEM_PROMPT + "\n\n"))
        self.assertTrue(com_dados.startswith(main.SYSTEM_PROMPT + "\n\n"))
        self.assertNotIn("Flavio", main.SYSTEM_PROMPT)


if __name__ == "__main__":
    unittest.main()
