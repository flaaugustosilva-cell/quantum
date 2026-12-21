"""Regra 13 do prompt: o modelo sabe que as ferramentas existem (decisão do Flavio, 23/10/2026).

Origem: no log de 23/10, depois de uma pesquisa, o modelo disse "não possuo acesso a
informações em tempo real", o que contradiz o próprio QUANTUM, que tem pesquisa web.
A regra é TEXTO FIXO: não tem dado do usuário nem conteúdo de fonte externa. Ela fica
igual nos dois prompts idênticos (main.SYSTEM_PROMPT e modo_automatico.SYSTEM_PROMPT),
para a paridade do envio à nuvem do modo automático continuar valendo.
"""

import unittest
from types import SimpleNamespace

import main
import modo_automatico

TRECHO = "você não recebe o resultado delas nesta conversa"


class TestRegra13(unittest.TestCase):
    def test_esta_nos_dois_prompts_e_eles_continuam_identicos(self):
        self.assertIn("13. O QUANTUM tem pesquisa web", main.SYSTEM_PROMPT)
        self.assertIn(TRECHO, main.SYSTEM_PROMPT)
        self.assertEqual(main.SYSTEM_PROMPT, modo_automatico.SYSTEM_PROMPT)

    def test_chega_ao_contexto_local_e_de_nuvem(self):
        for provedor in ("local", "ollama_nuvem", "groq", None):
            with self.subTest(provedor=provedor):
                contexto = main.preparar_contexto(
                    "Pergunta.", {"usuario": {}, "quantum": {}},
                    SimpleNamespace(mensagens=[]), provedor=provedor,
                )
                self.assertIn(TRECHO, contexto)

    def test_envio_canonico_da_nuvem_tambem_tem_a_regra(self):
        self.assertIn(TRECHO, modo_automatico.montar_prompt_nuvem("explique a fotossíntese"))

    def test_proibe_dizer_que_pesquisou_e_nao_usa_dupla_negacao(self):
        # Revisão de 23/10: modelo pequeno perde o "não" de frases como "não diga
        # que não tem acesso"; e precisava proibir "pesquisei e…" / resultado inventado.
        self.assertIn("Nunca diga que pesquisou nem invente resultados.", main.SYSTEM_PROMPT)
        self.assertIn("sugira digitar: pesquise <assunto>", main.SYSTEM_PROMPT)
        self.assertNotIn("não diga que o QUANTUM não tem", main.SYSTEM_PROMPT)

    def test_o_inicio_do_contexto_nao_depende_dos_dados_do_usuario(self):
        # Tudo antes de "MEMÓRIA ESTRUTURADA" (prompt com a regra 13) é texto fixo:
        # fatos e histórico diferentes não mudam nada ali.
        def inicio(fatos, mensagens):
            contexto = main.preparar_contexto(
                "Pergunta.", fatos, SimpleNamespace(mensagens=mensagens), provedor="local"
            )
            return contexto[:contexto.index("MEMÓRIA ESTRUTURADA")]

        vazio = inicio({"usuario": {}, "quantum": {}}, [])
        com_dados = inicio(
            {"usuario": {"nome": "Flavio Teste"}, "quantum": {"nome": "QUANTUM"}},
            [{"role": "user", "content": "meu nome é Flavio", "provider": "local", "producer": "usuario"}],
        )
        self.assertEqual(vazio, com_dados)
        self.assertNotIn("Flavio", vazio)


if __name__ == "__main__":
    unittest.main()
