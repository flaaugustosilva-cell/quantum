"""T6: cada serviço de nuvem é um domínio de privacidade separado.

Os testes usam um provedor de nuvem falso, "nuvem2", colocado na lista
PROVEDORES_NUVEM só durante o teste. Nada usa rede nem Ollama.
"""

import os
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import ai_engine
import main
from tests import entradas_aprovando_envios
from ai_engine import AIEngine, ErroProvedor
from memory import MAX_MENSAGENS_RECENTES, Memory


NUVENS_COM_NUVEM2 = frozenset({"ollama_nuvem", "nuvem2"})

REGISTROS = [
    {"role": "user", "content": "Segredo local.", "provider": "local", "producer": "usuario"},
    {"role": "quantum", "content": "Resposta local secreta.", "provider": "local", "producer": "quantum"},
    {"role": "user", "content": "Conversa do Ollama Cloud.", "provider": "ollama_nuvem", "producer": "usuario"},
    {"role": "quantum", "content": "Resposta do Ollama Cloud.", "provider": "ollama_nuvem", "producer": "quantum", "verificacao": "ok"},
    {"role": "user", "content": "Registro antigo sem provider."},
    {"role": "system", "content": "Registro de origem desconhecida.", "provider": "unknown"},
    {"role": "user", "content": "Conversa da nuvem2.", "provider": "nuvem2", "producer": "usuario"},
    {"role": "quantum", "content": "Resposta da nuvem2.", "provider": "nuvem2", "producer": "quantum"},
]

TEXTOS_LOCAL = ("Segredo local.", "Resposta local secreta.")
TEXTOS_OLLAMA = ("Conversa do Ollama Cloud.", "Resposta do Ollama Cloud.")
TEXTOS_NUVEM2 = ("Conversa da nuvem2.", "Resposta da nuvem2.")
TEXTOS_SEM_ORIGEM = ("Registro antigo sem provider.", "Registro de origem desconhecida.")


def com_nuvem2():
    """Coloca o provedor falso 'nuvem2' na lista de nuvem durante o teste."""
    return patch.object(ai_engine, "PROVEDORES_NUVEM", NUVENS_COM_NUVEM2)


def fatos_com_nome(origem):
    return {
        "usuario": {"nome": "Joana Prado"},
        "quantum": {"nome": "QUANTUM"},
        main.FACTS_PRIVACY_ORIGIN_KEY: {"usuario.nome": origem},
    }


def contexto(provedor, fatos=None, registros=REGISTROS, **kwargs):
    if provedor is not None:
        kwargs["provedor"] = provedor
    return main.preparar_contexto(
        "Pergunta atual.",
        fatos or {"usuario": {}, "quantum": {"nome": "QUANTUM"}},
        SimpleNamespace(mensagens=list(registros)),
        **kwargs,
    )



def sem_chave_tavily(caso):
    """Ignora a TAVILY_API_KEY do computador."""
    ambiente = patch.dict(os.environ)
    ambiente.start()
    caso.addCleanup(ambiente.stop)
    os.environ.pop("TAVILY_API_KEY", None)

class TestListaProvedoresNuvem(unittest.TestCase):
    def test_lista_atual_de_servicos_de_nuvem(self):
        self.assertEqual(
            ai_engine.PROVEDORES_NUVEM,
            frozenset({"ollama_nuvem", "groq"}),
        )
        self.assertNotIn(ai_engine.PROVEDOR_LOCAL, ai_engine.PROVEDORES_NUVEM)

    def test_eh_provedor_nuvem(self):
        self.assertTrue(ai_engine.eh_provedor_nuvem("ollama_nuvem"))
        for nome in ("local", "nuvem2", "Ollama Cloud", "", None, ["ollama_nuvem"]):
            with self.subTest(nome=nome):
                self.assertFalse(ai_engine.eh_provedor_nuvem(nome))
        with com_nuvem2():
            self.assertTrue(ai_engine.eh_provedor_nuvem("nuvem2"))

    def test_engine_diz_se_o_provedor_atual_e_local_ou_nuvem(self):
        engine = AIEngine.__new__(AIEngine)
        engine.provedores = {"local": Mock(), "ollama_nuvem": Mock(), "nuvem2": Mock()}

        engine.provedor_atual = "local"
        self.assertTrue(engine.provedor_atual_eh_local())
        self.assertFalse(engine.provedor_atual_eh_nuvem())

        engine.provedor_atual = "ollama_nuvem"
        self.assertFalse(engine.provedor_atual_eh_local())
        self.assertTrue(engine.provedor_atual_eh_nuvem())

        engine.provedor_atual = "nuvem2"
        self.assertFalse(engine.provedor_atual_eh_nuvem())
        with com_nuvem2():
            self.assertTrue(engine.provedor_atual_eh_nuvem())
            self.assertFalse(engine.provedor_atual_eh_local())


class TestHistoricoPorDominio(unittest.TestCase):
    def test_nuvem2_so_recebe_o_proprio_historico(self):
        with com_nuvem2():
            texto = contexto("nuvem2")

        for trecho in TEXTOS_NUVEM2:
            self.assertIn(trecho, texto)
        for trecho in TEXTOS_LOCAL + TEXTOS_OLLAMA + TEXTOS_SEM_ORIGEM:
            self.assertNotIn(trecho, texto)

    def test_ollama_nuvem_nao_recebe_historico_da_nuvem2(self):
        with com_nuvem2():
            texto = contexto("ollama_nuvem")

        for trecho in TEXTOS_OLLAMA:
            self.assertIn(trecho, texto)
        for trecho in TEXTOS_LOCAL + TEXTOS_NUVEM2 + TEXTOS_SEM_ORIGEM:
            self.assertNotIn(trecho, texto)

    def test_local_continua_vendo_todo_o_historico(self):
        with com_nuvem2():
            texto = contexto("local")

        for trecho in TEXTOS_LOCAL + TEXTOS_OLLAMA + TEXTOS_NUVEM2 + TEXTOS_SEM_ORIGEM:
            self.assertIn(trecho, texto)

    def test_nuvem2_filtra_antes_da_janela(self):
        registros = [
            {"role": "user", "content": "Mensagem antiga da nuvem2.", "provider": "nuvem2"},
        ] + [
            {"role": "user", "content": f"Outra {i}.", "provider": ("local", "ollama_nuvem")[i % 2]}
            for i in range(MAX_MENSAGENS_RECENTES * 2)
        ]
        with com_nuvem2():
            texto = contexto("nuvem2", registros=registros)

        self.assertIn("Mensagem antiga da nuvem2.", texto)
        self.assertNotIn("Outra ", texto)

    def test_servico_fora_da_lista_nao_recebe_historico(self):
        # Sem estar em PROVEDORES_NUVEM, 'nuvem2' é tratado como desconhecido.
        texto = contexto("nuvem2", fatos=fatos_com_nome("nuvem2"))

        for trecho in TEXTOS_LOCAL + TEXTOS_OLLAMA + TEXTOS_NUVEM2 + TEXTOS_SEM_ORIGEM:
            self.assertNotIn(trecho, texto)
        self.assertNotIn("Joana Prado", texto)


class TestNomePorDominio(unittest.TestCase):
    def test_nome_so_vai_ao_servico_de_onde_veio(self):
        casos = [
            # (origem do nome, provedor, nome pode aparecer?)
            ("local", "local", True),
            ("local", "ollama_nuvem", False),
            ("local", "nuvem2", False),
            ("ollama_nuvem", "ollama_nuvem", True),
            ("ollama_nuvem", "nuvem2", False),
            ("nuvem2", "nuvem2", True),
            ("nuvem2", "ollama_nuvem", False),
            ("unknown", "nuvem2", False),
            ("unknown", "ollama_nuvem", False),
        ]
        with com_nuvem2():
            for origem, provedor, permitido in casos:
                with self.subTest(origem=origem, provedor=provedor):
                    texto = contexto(provedor, fatos=fatos_com_nome(origem))
                    if permitido:
                        self.assertIn('Nome do usuário: "Joana Prado"', texto)
                    else:
                        self.assertNotIn("Joana Prado", texto)
                        self.assertIn("Nome do usuário: desconhecido", texto)

    def test_nome_sem_origem_nao_vai_a_nuvem2(self):
        fatos = {"usuario": {"nome": "Joana Prado"}, "quantum": {"nome": "QUANTUM"}}
        with com_nuvem2():
            self.assertNotIn("Joana Prado", contexto("nuvem2", fatos=fatos))

    def test_atualizar_fatos_guarda_a_nuvem_de_origem(self):
        with patch.object(main, "salvar_fatos"):
            with com_nuvem2():
                fatos = {"usuario": {}, "quantum": {}}
                main.atualizar_fatos("Meu nome é Joana Prado", fatos, provider="nuvem2")
                self.assertEqual(
                    fatos[main.FACTS_PRIVACY_ORIGIN_KEY]["usuario.nome"], "nuvem2"
                )

            # Serviço fora da lista: origem desconhecida.
            fatos = {"usuario": {}, "quantum": {}}
            main.atualizar_fatos("Meu nome é Joana Prado", fatos, provider="nuvem3")
            self.assertEqual(
                fatos[main.FACTS_PRIVACY_ORIGIN_KEY]["usuario.nome"], "unknown"
            )


class TestPadraoSeguro(unittest.TestCase):
    def test_sem_provedor_nao_envia_historico_nem_nome(self):
        for origem in ("local", "ollama_nuvem", "unknown"):
            with self.subTest(origem=origem):
                texto = contexto(None, fatos=fatos_com_nome(origem))

                for trecho in TEXTOS_LOCAL + TEXTOS_OLLAMA + TEXTOS_NUVEM2 + TEXTOS_SEM_ORIGEM:
                    self.assertNotIn(trecho, texto)
                self.assertNotIn("Joana Prado", texto)
                self.assertIn("Nome do usuário: desconhecido", texto)
                self.assertIn("- Nenhuma mensagem anterior.", texto)
                # A pergunta atual continua indo.
                self.assertIn("- Usuário: Pergunta atual.", texto)

    def test_provedor_desconhecido_tambem_e_seguro(self):
        for provedor in ("nuvem3", "", "LOCAL", "Ollama Cloud"):
            with self.subTest(provedor=provedor):
                texto = contexto(provedor, fatos=fatos_com_nome("local"))
                for trecho in TEXTOS_LOCAL + TEXTOS_OLLAMA + TEXTOS_NUVEM2:
                    self.assertNotIn(trecho, texto)
                self.assertNotIn("Joana Prado", texto)


class EngineNuvem:
    """Engine falso que aceita qualquer provedor, inclusive 'nuvem2'."""

    def __init__(self, provedor):
        self.provedor_atual = provedor
        self.contextos = []
        self.verificar_com_outra_nuvem = Mock(
            return_value='{"status":"ok","resumo":"Correto.","problemas":[]}'
        )

    def status(self):
        return {"provedor": self.provedor_atual, "modelo": "fake", "ativo": True, "motivo": "Teste"}

    def status_todos(self):
        return {}

    def selecionar_provedor(self, nome):
        self.provedor_atual = nome
        return True

    def gerar_resposta(self, contexto):
        self.contextos.append((self.provedor_atual, contexto))
        return f"Resposta {self.provedor_atual} {len(self.contextos)}."


class TestFluxoMainComNuvem2(unittest.TestCase):
    def setUp(self):
        diretorio = tempfile.TemporaryDirectory()
        self.addCleanup(diretorio.cleanup)
        self.caminho = os.path.join(diretorio.name, "memoria.jsonl")
        self.fatos = {"usuario": {}, "quantum": {"nome": "QUANTUM"}}

    def sessao(self, provedor, entradas):
        """Abre o QUANTUM uma vez, com a mesma memória e os mesmos fatos."""
        engine = EngineNuvem(provedor)
        with (
            com_nuvem2(),
            patch.object(main, "Memory", side_effect=lambda: Memory(self.caminho)),
            patch.object(main, "AIEngine", return_value=engine),
            patch.object(main, "carregar_fatos", return_value=self.fatos),
            patch.object(main, "salvar_fatos"),
            patch("builtins.input", side_effect=entradas_aprovando_envios([*entradas, "sair"])),
            patch("builtins.print"),
        ):
            main.main()
        return engine

    def test_nuvem2_nao_recebe_nada_de_local_nem_de_ollama_nuvem(self):
        self.sessao("local", [
            "Meu nome é Joana Prado",
            "Pergunta local secreta.",
            "usar nuvem",
            "Pergunta só do Ollama Cloud.",
        ])
        engine = self.sessao("nuvem2", ["Pergunta da nuvem2."])

        self.assertEqual(len(engine.contextos), 1)
        provedor, texto = engine.contextos[0]
        self.assertEqual(provedor, "nuvem2")
        for trecho in (
            "Joana Prado",
            "Pergunta local secreta.",
            "Resposta local 1.",
            "Pergunta só do Ollama Cloud.",
            "Resposta ollama_nuvem 2.",
            "Usuário definiu o nome",
        ):
            self.assertNotIn(trecho, texto)
        self.assertIn("Pergunta da nuvem2.", texto)

        # A resposta da nuvem2 não é verificada por ninguém.
        engine.verificar_com_outra_nuvem.assert_not_called()
        registros = Memory(self.caminho).carregar()
        resposta = registros[-1]
        self.assertEqual(resposta["provider"], "nuvem2")
        self.assertEqual(resposta["verificacao"], "nao_verificada")

    def test_nome_dito_na_nuvem2_fica_na_nuvem2(self):
        self.sessao("nuvem2", ["Meu nome é Joana Prado", "Pergunta da nuvem2."])
        self.assertEqual(
            self.fatos[main.FACTS_PRIVACY_ORIGIN_KEY]["usuario.nome"], "nuvem2"
        )
        engine = self.sessao("ollama_nuvem", ["Pergunta do Ollama Cloud."])

        texto = engine.contextos[0][1]
        self.assertNotIn("Joana Prado", texto)
        self.assertNotIn("Pergunta da nuvem2.", texto)

    def test_resposta_de_memoria_com_nome_local_nao_vai_a_nuvem(self):
        # "Qual é o meu nome?" é respondido pela memória, sem modelo. O
        # registro dessa resposta tem o nome e não pode entrar no contexto
        # de uma nuvem se o nome foi dito no modo local.
        self.sessao("local", ["Meu nome é Joana Prado"])
        self.sessao("ollama_nuvem", ["Qual é o meu nome?"])
        engine = self.sessao("ollama_nuvem", ["Explique o átomo."])

        texto = engine.contextos[0][1]
        self.assertNotIn("Joana Prado", texto)

    def test_resposta_de_memoria_nao_cruza_nuvens(self):
        self.sessao("nuvem2", ["Meu nome é Joana Prado"])
        self.sessao("ollama_nuvem", ["Qual é o meu nome?"])
        engine = self.sessao("ollama_nuvem", ["Explique o átomo."])
        self.assertNotIn("Joana Prado", engine.contextos[0][1])

    def test_resposta_de_memoria_continua_no_proprio_dominio(self):
        self.sessao("ollama_nuvem", ["Meu nome é Joana Prado"])
        self.sessao("ollama_nuvem", ["Qual é o meu nome?"])
        engine = self.sessao("ollama_nuvem", ["Explique o átomo."])
        self.assertIn("Seu nome é Joana Prado.", engine.contextos[0][1])

        self.sessao("local", ["Qual é o meu nome?"])
        engine = self.sessao("local", ["Explique o átomo."])
        self.assertIn("Seu nome é Joana Prado.", engine.contextos[0][1])


class TestAvisoPesquisaWeb(unittest.TestCase):
    def setUp(self):
        sem_chave_tavily(self)
        os.environ["TAVILY_API_KEY"] = "CHAVE-FALSA-DE-TESTE"
        diretorio = tempfile.TemporaryDirectory()
        self.addCleanup(diretorio.cleanup)
        self.caminho = os.path.join(diretorio.name, "memoria.jsonl")

    def executar(self, provedor):
        eventos = []
        engine = Mock()
        engine.provedor_atual = provedor
        engine.status.return_value = {
            "provedor": provedor, "modelo": "m", "ativo": True, "motivo": "Ok",
        }

        def registrar_pesquisa(engine, consulta, **_):
            eventos.append(("pesquisa", consulta))
            return {"success": True, "answer": "Resumo.", "sources": [], "error": None, "query": consulta}

        with (
            com_nuvem2(),
            patch.object(main, "Memory", side_effect=lambda: Memory(self.caminho)),
            patch.object(main, "AIEngine", return_value=engine),
            patch.object(main, "carregar_fatos", return_value={"usuario": {}, "quantum": {}}),
            patch.object(main, "pesquisar_web", side_effect=registrar_pesquisa),
            # 02.1: um "s" que vire conversa na nuvem leva à verificação cruzada, que
            # agora pede s/n; o Flavio a aprova aqui.
            patch("builtins.input", side_effect=entradas_aprovando_envios(["pesquisar consulta", "s", "sair"])),
            patch("builtins.print", side_effect=lambda *a, **k: eventos.append(("print", " ".join(map(str, a))))),
        ):
            main.main()
        return eventos

    def test_avisa_na_nuvem2_dizendo_o_servico_antes_de_enviar(self):
        eventos = self.executar("nuvem2")

        indice_aviso = next(
            indice for indice, (tipo, texto) in enumerate(eventos)
            if tipo == "print" and "A pesquisa web enviará a consulta à Tavily." in texto
        )
        self.assertLess(indice_aviso, eventos.index(("pesquisa", "consulta")))

    def test_sem_chave_da_tavily_nao_avisa_porque_nada_e_enviado(self):
        os.environ.pop("TAVILY_API_KEY")
        eventos = self.executar("ollama_nuvem")

        self.assertIn(("pesquisa", "consulta"), eventos)
        self.assertFalse(any(
            "enviará a consulta" in texto for tipo, texto in eventos if tipo == "print"
        ))


class TestVerificacaoSoEntreNuvensConhecidas(unittest.TestCase):
    def test_main_nao_verifica_na_nuvem2(self):
        engine = Mock()
        engine.provedor_atual = "nuvem2"
        with com_nuvem2():
            resultado = main.verificar_resposta(engine, "Pergunta.", "Resposta.")

        self.assertEqual(resultado, ("nao_verificada", None))
        engine.verificar_com_outra_nuvem.assert_not_called()

    def test_engine_recusa_verificar_na_nuvem2(self):
        engine = AIEngine.__new__(AIEngine)
        ollama_nuvem = Mock()
        engine.provedores = {"local": Mock(), "ollama_nuvem": ollama_nuvem, "nuvem2": Mock()}
        engine.provedor_atual = "nuvem2"

        with com_nuvem2():
            with self.assertRaisesRegex(ErroProvedor, "provedor nuvem2"):
                engine.verificar_com_outra_nuvem("prompt")

        ollama_nuvem.gerar_verificacao.assert_not_called()


if __name__ == "__main__":
    unittest.main()
