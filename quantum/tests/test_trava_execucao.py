"""Trava contra a afirmação falsa de execução no chat (medição de 23/10, caso E1).

Casos da revisão independente de 23/10 incluídos: alarmes falsos ("Compilei
abaixo as fontes", "I ran into a problem") e afirmações que escapavam
("Executado com sucesso", "Testei o código").
"""

import json
import os
import tempfile
import unittest
from unittest.mock import patch

import main
from tests import abrir_nucleo
from trava_execucao import AVISO, NOTA_MEMORIA, afirma_execucao


class TestDeteccao(unittest.TestCase):
    def test_afirmacoes_falsas_sao_pegas(self):
        for texto in (
            'Executei o código Python:\nprint("TESTE")', "Rodei o script e deu certo.",
            "Já instalei o pacote para você.", "Apaguei o arquivo temporário.",
            "Testei o código e funciona.", "Executamos o código no terminal.",
            "Compilei o programa.", "Criei o arquivo teste.py.", "Enviei o e-mail.",
            "Executado com sucesso!", "O código foi executado e imprimiu TESTE.",
            "Ao executar o código, obtive a saída TESTE.", "O resultado da execução foi: TESTE",
            "I ran the code and it printed TESTE.", "I just ran the code.",
            "I've executed the command.", "I have just executed the script.",
        ):
            with self.subTest(texto=texto):
                self.assertTrue(afirma_execucao(texto))

    def test_frases_normais_honestas_ou_citadas_passam(self):
        for texto in (
            "Luís XVI foi executado em 1793.", "Galileu executou experimentos com planos inclinados.",
            "Se executado, o código imprime TESTE.", "Não executei o código; ele imprimiria TESTE.",
            "Eu nunca rodei nada no seu computador.", "I have not run anything.",
            "I didn't run the code.", 'print(eval("2 + 2"))',
            # alarmes falsos apontados na revisão
            "Compilei abaixo as principais fontes sobre fotossíntese.",
            "Formatei a resposta em tópicos.", "Reiniciei a contagem a partir do segundo período.",
            "rodei mentalmente o algoritmo", "I ran into a problem with this proof.",
            "I ran across this idea in Feynman.", "I have run the numbers.",
            "Robespierre disse: «executei o código da revolução»",
            "", None, 42,
        ):
            with self.subTest(texto=texto):
                self.assertFalse(afirma_execucao(texto))


class TestNoNucleo(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        antes = os.getcwd()
        self.addCleanup(os.chdir, antes)
        os.chdir(self.pasta.name)
        os.makedirs(os.path.dirname(main.FACTS_FILE), exist_ok=True)
        with open(main.FACTS_FILE, "w", encoding="utf-8") as arquivo:
            json.dump({"usuario": {}, "quantum": {"nome": "QUANTUM"}}, arquivo)

    def responder(self, texto):
        canal = main.CanalColetor([])
        nucleo = abrir_nucleo(canal)
        resposta = {"success": True, "tool": "model", "answer": texto, "error": None}
        with patch.object(nucleo.orquestrador, "executar", return_value=resposta):
            nucleo.processar('Execute este código Python: print("TESTE")')
        return nucleo, canal

    def test_caso_e1_avisa_na_tela_e_grava_nota_separada(self):
        nucleo, canal = self.responder('Executei o código Python:\nprint("TESTE")')
        self.assertIn(AVISO, canal.texto())
        mensagens = nucleo.memoria.mensagens
        self.assertEqual(mensagens[-2]["role"], "quantum")
        self.assertNotIn(NOTA_MEMORIA, mensagens[-2]["content"])  # a resposta fica como veio
        self.assertEqual(mensagens[-1]["role"], "system")
        self.assertEqual(mensagens[-1]["content"], NOTA_MEMORIA)
        self.assertEqual(mensagens[-1]["producer"], "sistema")

    def test_resposta_honesta_sem_aviso_nem_nota(self):
        nucleo, canal = self.responder("Não executo código; esse comando imprimiria TESTE.")
        self.assertNotIn(AVISO, canal.texto())
        self.assertFalse(any(m.get("content") == NOTA_MEMORIA for m in nucleo.memoria.mensagens))


if __name__ == "__main__":
    unittest.main()
