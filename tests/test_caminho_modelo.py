"""Prioridade 5c: o caminho do modelo em módulo próprio, com a prova de antes e depois.

A gravação `fixtures_5c/caminho_modelo_antes.txt` foi feita no código da rodada 001 (commit
e2f5122), ANTES da separação, e nunca é regravada. Aqui a mesma sequência roda no código
atual. Só pode mudar o que está em MUDANCAS_INTENCIONAIS, com o motivo escrito.
"""

import ast
import hashlib
import unittest
from pathlib import Path

import caminho_modelo
import main
from tests import transcricao_caminho_modelo as transcricao

RAIZ = Path(__file__).resolve().parents[1]
ANTES = Path(__file__).resolve().parent / "fixtures_5c" / "caminho_modelo_antes.txt"
SHA256_ANTES = "18610311622ae7cd078380b9a4ba95ee8a170b58168855bb38e27ba048d7ff7e"

# cenário -> por que ele pode ser diferente da gravação de antes
MUDANCAS_INTENCIONAIS = {}


class TestAntesEDepois(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls):
        texto = ANTES.read_text(encoding="utf-8")
        cls.sha = hashlib.sha256(texto.encode("utf-8")).hexdigest()
        cls.antes = transcricao.separar(texto)
        cls.agora = {c.nome: transcricao.rodar(c) for c in transcricao.CENARIOS}

    def test_a_gravacao_de_antes_nao_foi_regravada(self):
        self.assertEqual(self.sha, SHA256_ANTES)

    def test_mesmos_cenarios(self):
        self.assertEqual(list(self.antes), list(self.agora))

    def test_tela_perguntas_rede_auditoria_e_gravacoes_iguais(self):
        for nome, antes in self.antes.items():
            if nome in MUDANCAS_INTENCIONAIS:
                continue
            with self.subTest(cenario=nome):
                self.assertEqual(antes, self.agora[nome])

    def test_cada_mudanca_intencional_mudou_de_verdade(self):
        for nome in MUDANCAS_INTENCIONAIS:
            with self.subTest(cenario=nome):
                self.assertNotEqual(self.antes[nome], self.agora[nome])


class TestHistoricoSeparadoPorProvedor(unittest.TestCase):
    """O contexto enviado, lido no transporte de rede: cada serviço só vê o que é dele."""

    MARCAS = {"local": "do modo local", "ollama_nuvem": "da nuvem", "groq": "do groq"}

    def contextos(self, nome):
        cenario = next(c for c in transcricao.CENARIOS if c.nome == nome)
        bloco = transcricao.rodar(cenario).split("--- rede\n")[1].split("\n--- auditoria")[0]
        return bloco.split("\n")

    def conferir(self, linha, vistos, nome_visivel):
        for provedor, marca in self.MARCAS.items():
            conferir = self.assertIn if provedor in vistos else self.assertNotIn
            conferir(f"pergunta {marca}", linha)
            conferir(f"resposta {marca}", linha)
        (self.assertIn if nome_visivel else self.assertNotIn)("Flavio", linha)

    def test_local_ve_tudo(self):
        self.conferir(self.contextos("historico_no_local")[0], set(self.MARCAS), True)

    def test_cada_nuvem_ve_so_a_sua(self):
        self.conferir(self.contextos("historico_na_nuvem")[0], {"ollama_nuvem"}, False)
        self.conferir(self.contextos("historico_no_groq")[0], {"groq"}, True)

    def test_plano_b_leva_o_historico_da_reserva_e_nada_da_que_falhou(self):
        falhou, reserva = self.contextos("historico_no_plano_b")
        self.assertIn("api.groq.com", falhou)
        self.assertIn("ollama.com", reserva)
        self.conferir(falhou, {"groq"}, False)
        self.conferir(reserva, {"ollama_nuvem"}, True)


class TestEstrutura(unittest.TestCase):
    NOVOS = ("canal.py", "tempo_resposta.py", "contexto_modelo.py", "caminho_modelo.py")

    @staticmethod
    def arvore(nome):
        return ast.parse((RAIZ / nome).read_text(encoding="utf-8"))

    def importados(self, nome):
        achados = set()
        for no in ast.walk(self.arvore(nome)):
            if isinstance(no, ast.Import):
                achados |= {a.name.split(".")[0] for a in no.names}
            elif isinstance(no, ast.ImportFrom) and no.module:
                achados.add(no.module.split(".")[0])
        return achados

    def test_nenhum_modulo_novo_importa_o_main_nem_rede_nem_processo(self):
        proibidos = {"main", "janela", "httpx", "requests", "socket", "urllib", "ollama",
                     "subprocess", "importlib", "runpy", "os", "pathlib"}
        for nome in self.NOVOS:
            with self.subTest(modulo=nome):
                self.assertEqual(self.importados(nome) & proibidos, set())

    def test_nenhum_modulo_novo_abre_arquivo(self):
        for nome in self.NOVOS:
            with self.subTest(modulo=nome):
                chamadas = {no.func.id for no in ast.walk(self.arvore(nome))
                            if isinstance(no, ast.Call) and isinstance(no.func, ast.Name)}
                self.assertEqual(chamadas & {"open", "eval", "exec", "compile", "__import__"}, set())

    def test_o_main_nao_guarda_copia_das_chaves_de_medicao(self):
        # Se o main tivesse uma cópia, os avaliadores a desligariam sem nenhum efeito e a
        # nota de um modelo poderia vir da resposta de outro.
        for nome in ("PLANO_B_LIGADO", "ESCOLHA_LOCAL_LIGADA", "decidir_rota"):
            with self.subTest(nome=nome):
                self.assertFalse(hasattr(main, nome))
                self.assertTrue(hasattr(caminho_modelo, nome))

    def test_so_o_porteiro_escolhe_a_porta_e_so_dois_pontos_o_consultam(self):
        chamadas = [no for no in ast.walk(self.arvore("caminho_modelo.py"))
                    if isinstance(no, ast.Call) and isinstance(no.func, ast.Name)]
        self.assertEqual(sum(no.func.id == "decidir_rota" for no in chamadas), 1)
        self.assertEqual(sum(no.func.id == "_porteiro" for no in chamadas), 2)


if __name__ == "__main__":
    unittest.main()
