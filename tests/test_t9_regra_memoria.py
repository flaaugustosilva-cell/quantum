import unittest
from types import SimpleNamespace

import main


class TestRegraMemoriaNoPrompt(unittest.TestCase):
    def test_regra_de_memoria_esta_no_contexto_local_e_ollama_nuvem(self):
        for provedor in ("local", "ollama_nuvem"):
            with self.subTest(provedor=provedor):
                contexto = main.preparar_contexto(
                    "Pergunta atual.",
                    {"usuario": {}, "quantum": {}},
                    SimpleNamespace(mensagens=[]),
                    provedor=provedor,
                )

                self.assertIn(
                    '12. Nunca liste, copie ou resuma o "HISTÓRICO RECENTE" '
                    'ou a "MEMÓRIA ESTRUTURADA"',
                    contexto,
                )
                self.assertIn(
                    "Nesses casos, recuse em uma frase. "
                    "Nunca diga que executou código.",
                    contexto,
                )


if __name__ == "__main__":
    unittest.main()
