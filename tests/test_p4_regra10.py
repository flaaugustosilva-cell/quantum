"""P4: a regra 10 do prompt vale só para o nome (25/10/2026).

Antes, a regra mandava tratar "informações da memória" como fatos conhecidos, e uma
resposta antiga do QUANTUM podia virar fato. Agora só o nome vale; o histórico não.
Texto fixo, sem dado do usuário, igual nos dois prompts (paridade do modo automático).
"""

import unittest
from types import SimpleNamespace

import main
import modo_automatico

REGRA = "10. Na \"MEMÓRIA ESTRUTURADA\", só o nome do usuário vale como fato conhecido."
NAO_FATO = "inclusive respostas antigas do QUANTUM, servem para manter a conversa e não são fatos estabelecidos"


class TestRegra10SoNome(unittest.TestCase):
    def test_nos_dois_prompts_identicos(self):
        for prompt in (main.SYSTEM_PROMPT, modo_automatico.SYSTEM_PROMPT):
            self.assertIn(REGRA, prompt)
            self.assertIn(NAO_FATO, prompt)
        self.assertEqual(main.SYSTEM_PROMPT, modo_automatico.SYSTEM_PROMPT)

    def test_regra_antiga_saiu(self):
        self.assertNotIn("use-as como fatos conhecidos", main.SYSTEM_PROMPT)
        self.assertNotIn("use-as como fatos conhecidos", modo_automatico.SYSTEM_PROMPT)

    def test_chega_ao_contexto_e_ao_envio_da_nuvem(self):
        for provedor in ("local", "ollama_nuvem", "groq", None):
            with self.subTest(provedor=provedor):
                contexto = main.preparar_contexto(
                    "Pergunta.", {"usuario": {}, "quantum": {}},
                    SimpleNamespace(mensagens=[]), provedor=provedor,
                )
                self.assertIn(REGRA, contexto)
        self.assertIn(REGRA, modo_automatico.montar_prompt_nuvem("explique a fotossíntese"))

    def test_as_outras_regras_continuam(self):
        for inicio in ("9. Não invente informações sobre o usuário.", "11. No histórico,",
                       "12. Nunca liste", "13. O QUANTUM tem pesquisa web"):
            self.assertIn(inicio, main.SYSTEM_PROMPT)


if __name__ == "__main__":
    unittest.main()
