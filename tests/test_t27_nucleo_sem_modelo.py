"""T27 — O núcleo que não precisa de modelo continua funcionando quando
nenhum modelo responde.

Roda o `main.main()` de verdade, com o `AIEngine` e os três provedores
reais, mas com o "fio" de cada provedor trocado por uma peça simulada que
CONTA as chamadas e sempre falha. Nada de rede, nada de Ollama, nada de
chaves reais. Uma guarda de soquete falha o teste se algo tentar abrir uma
conexão de rede de verdade.

Propriedades provadas:
1. `versao`, `ajuda`, `fatos`, `sistema` e a calculadora funcionam e
   NÃO fazem nenhuma chamada a modelo nem à rede (nem sequer a sonda de
   `status`: só a abertura do programa a faz). `status` e `provedores`
   funcionam e só fazem essa sonda local de estado, nunca geram resposta.
2. Pergunta que precisa de modelo mostra erro tratado e o programa segue
   (a calculadora continua respondendo depois).
3. Nenhuma chamada inesperada: provedor que não é o escolhido nunca é
   chamado, e a pesquisa web nunca é acionada.

O caso B2 (resultado anterior por regra) não faz parte desta tarefa.
"""

import json
import os
import socket
import tempfile
import unittest
from unittest.mock import patch

import httpx

import main
from tests import entradas_aprovando_envios
from ai_engine import AIEngine
from memory import MEMORY_FILE

CHAVES_DE_SERVICO = (
    "OLLAMA_API_KEY",
    "GROQ_API_KEY",
    "TAVILY_API_KEY",
    "JINA_API_KEY",
    "OLLAMA_NUVEM_MODELO",
    "GROQ_MODELO",
)
CHAVE_FALSA = "chave-falsa-t27-0000"
MARCA_FATO = "azul-t27"


class Chamadas:
    """Contador compartilhado por todas as peças simuladas."""

    def __init__(self):
        self.local_chat = 0
        self.local_sonda = 0  # list(): só confere o estado do Ollama local
        self.nuvem_chat = 0
        self.groq_post = 0
        self.pesquisa_web = 0
        self.rede = []  # tentativas reais de abrir conexão (nunca deve haver)

    @property
    def geracoes(self):
        """Chamadas que pedem resposta a algum modelo (local ou nuvem)."""
        return self.local_chat + self.nuvem_chat + self.groq_post

    def resumo(self):
        return (
            f"local_chat={self.local_chat} local_sonda={self.local_sonda} "
            f"nuvem_chat={self.nuvem_chat} groq_post={self.groq_post} "
            f"pesquisa_web={self.pesquisa_web} rede={self.rede}"
        )


class ClienteOllamaLocalFalho:
    """Faz as vezes do `ollama.Client` local: tudo falha, tudo é contado."""

    def __init__(self, chamadas):
        self._chamadas = chamadas

    def chat(self, **_):
        self._chamadas.local_chat += 1
        raise ConnectionError("simulado: Ollama local fechado")

    def list(self, **_):
        self._chamadas.local_sonda += 1
        raise ConnectionError("simulado: Ollama local fechado")


class ClienteOllamaNuvemFalho:
    def __init__(self, chamadas, erro):
        self._chamadas = chamadas
        self._erro = erro

    def chat(self, **_):
        self._chamadas.nuvem_chat += 1
        raise self._erro


class Cenario:
    """Executa o `main.main()` com todos os provedores falhando."""

    def __init__(self, caso, fatos=None):
        self.caso = caso
        self.chamadas = Chamadas()
        self.fatos = fatos if fatos is not None else {
            "usuario": {"cor": MARCA_FATO},
            "quantum": {"nome": "QUANTUM"},
        }

    def executar(self, entradas, com_chaves=False, erro_nuvem=None):
        chamadas = self.chamadas
        erro_nuvem = erro_nuvem or ConnectionError("simulado: sem internet")

        def montar_engine():
            engine = AIEngine()
            engine.provedores["local"].cliente = ClienteOllamaLocalFalho(chamadas)
            engine.provedores["local"].cliente_status = (
                ClienteOllamaLocalFalho(chamadas)
            )
            engine.provedores["ollama_nuvem"]._cliente = (
                ClienteOllamaNuvemFalho(chamadas, erro_nuvem)
            )

            def post_falho(*_, **__):
                chamadas.groq_post += 1
                raise httpx.ConnectError("simulado: sem internet")

            engine.provedores["groq"]._post = post_falho
            return engine

        def pesquisa_falha(*_, **__):
            chamadas.pesquisa_web += 1
            raise AssertionError("pesquisa web não deveria ser acionada")

        def conexao_proibida(*args, **kwargs):
            chamadas.rede.append("conexão")
            raise OSError("T27: rede proibida no teste")

        def resolucao_proibida(*args, **kwargs):
            chamadas.rede.append("dns")
            raise OSError("T27: rede proibida no teste")

        pasta = tempfile.TemporaryDirectory()
        self.caso.addCleanup(pasta.cleanup)
        antes = os.getcwd()
        self.caso.addCleanup(os.chdir, antes)
        os.chdir(pasta.name)  # memória, fatos e auditoria ficam só aqui
        # T24b: os dados pessoais ficam em dados/ (nesta pasta temporária).
        os.makedirs(os.path.dirname(main.FACTS_FILE), exist_ok=True)
        with open(main.FACTS_FILE, "w", encoding="utf-8") as arquivo:
            json.dump(self.fatos, arquivo, ensure_ascii=False)

        ambiente = {nome: "" for nome in CHAVES_DE_SERVICO}
        if com_chaves:
            ambiente["OLLAMA_API_KEY"] = CHAVE_FALSA
            ambiente["GROQ_API_KEY"] = CHAVE_FALSA

        with (
            patch.dict(os.environ, ambiente),
            patch.object(main, "AIEngine", side_effect=montar_engine),
            patch.object(main, "pesquisar_web", side_effect=pesquisa_falha),
            patch.object(socket.socket, "connect", conexao_proibida),
            patch.object(socket, "create_connection", conexao_proibida),
            patch.object(socket, "getaddrinfo", resolucao_proibida),
            patch("builtins.input", side_effect=entradas_aprovando_envios(list(entradas))),
            patch("builtins.print") as imprimir,
        ):
            main.main()

        self.saida = "\n".join(
            " ".join(str(parte) for parte in chamada.args)
            for chamada in imprimir.call_args_list
        )
        self.memoria = []
        if os.path.exists(MEMORY_FILE):  # só existe se algo foi gravado
            with open(MEMORY_FILE, "r", encoding="utf-8") as arquivo:
                self.memoria = [
                    json.loads(linha) for linha in arquivo if linha.strip()
                ]
        return self



class TestNucleoSemModelo(unittest.TestCase):
    def cenario(self, entradas, **opcoes):
        return Cenario(self).executar(entradas, **opcoes)

    def assertSemRede(self, cenario):
        self.assertEqual(
            cenario.chamadas.rede, [],
            "o programa tentou abrir conexão de rede: " + cenario.chamadas.resumo(),
        )

    # ---- guardas do próprio teste: provam que os contadores funcionam ----

    def test_guarda_de_rede_e_contadores_estao_vivos(self):
        """Controle positivo: se o contador não enxergasse nada, o teste
        inteiro não provaria nada."""
        cenario = self.cenario(
            ["Qual é a capital da França?", "sair"],
        )
        self.assertEqual(cenario.chamadas.local_chat, 1, cenario.chamadas.resumo())

        # A guarda de rede registra e bloqueia uma tentativa real.
        cenario = Cenario(self)
        cenario.executar(["sair"])
        with (
            patch.object(
                socket.socket, "connect",
                side_effect=lambda *a, **k: cenario.chamadas.rede.append("x"),
            ),
        ):
            with socket.socket() as soquete:
                soquete.connect(("127.0.0.1", 9))
        self.assertEqual(cenario.chamadas.rede, ["x"])

    # ---- 1. o núcleo funciona sem modelo ----

    def test_nucleo_funciona_com_todos_os_provedores_falhando(self):
        cenario = self.cenario([
            "versao",
            "ajuda",
            "status",
            "provedores",
            "fatos",
            "sistema",
            "2 + 2",
            "quanto é 15 * 7?",
            "sair",
        ])
        saida = cenario.saida

        self.assertIn(f"QUANTUM v{main.VERSAO}", saida)
        # `ajuda` imprime o texto completo, com todos os comandos da lista única
        # (o nome do comando também aparece em outras linhas da tela, por isso
        # a conferência é feita no texto da ajuda, não na saída inteira).
        texto_ajuda = main.texto_ajuda()
        self.assertIn(texto_ajuda, saida)
        for comando, _descricao in main.COMANDOS:
            self.assertIn(comando, texto_ajuda, f"ajuda sem o comando {comando}")
        # `status` e `provedores` dizem a verdade: nada ativo, com o motivo.
        self.assertIn("Ativo: não", saida)
        self.assertIn("Ollama não respondeu", saida)
        self.assertEqual(saida.count("INATIVO"), 3, saida)
        # `fatos` mostra a memória estruturada.
        self.assertIn(MARCA_FATO, saida)
        # `sistema` mostra o estado do computador (leitura local pelo portão).
        self.assertIn("Estado do computador", saida)
        self.assertIn("CPU:", saida)
        self.assertIn("RAM:", saida)
        # Calculadora.
        self.assertIn("QUANTUM: 4", saida)
        self.assertIn("QUANTUM: 105", saida)

        # Nenhuma geração, nenhuma rede, nenhuma pesquisa.
        self.assertEqual(cenario.chamadas.geracoes, 0, cenario.chamadas.resumo())
        self.assertEqual(cenario.chamadas.pesquisa_web, 0)
        self.assertSemRede(cenario)

    def test_comandos_do_nucleo_nao_chamam_nem_a_sonda_do_provedor(self):
        """`versao`, `ajuda`, `fatos`, `sistema` e a calculadora não pedem
        nada a provedor algum: a única sonda é a da abertura do programa."""
        so_abertura = self.cenario(["sair"])
        nucleo = self.cenario([
            "versao", "ajuda", "fatos", "sistema", "2 + 2", "sair",
        ])

        self.assertGreaterEqual(so_abertura.chamadas.local_sonda, 1)
        self.assertEqual(
            nucleo.chamadas.local_sonda,
            so_abertura.chamadas.local_sonda,
            "um comando do núcleo consultou o provedor: "
            + nucleo.chamadas.resumo(),
        )
        self.assertEqual(nucleo.chamadas.geracoes, 0)
        self.assertEqual(nucleo.chamadas.nuvem_chat, 0)
        self.assertEqual(nucleo.chamadas.groq_post, 0)
        self.assertSemRede(nucleo)

    def test_status_e_provedores_so_fazem_a_sonda_local_de_estado(self):
        so_abertura = self.cenario(["sair"])
        com_status = self.cenario(["status", "provedores", "sair"])

        # status = 1 sonda; provedores = 1 sonda (só o local usa sonda).
        self.assertEqual(
            com_status.chamadas.local_sonda,
            so_abertura.chamadas.local_sonda + 2,
            com_status.chamadas.resumo(),
        )
        self.assertEqual(com_status.chamadas.geracoes, 0)
        self.assertEqual(com_status.chamadas.nuvem_chat, 0)
        self.assertEqual(com_status.chamadas.groq_post, 0)
        self.assertSemRede(com_status)

    def test_nada_do_nucleo_vai_para_a_memoria_de_conversa_como_resposta_de_modelo(self):
        cenario = self.cenario(["versao", "fatos", "2 + 2", "sair"])
        produtores = {registro.get("producer") for registro in cenario.memoria}
        self.assertNotIn("modelo", produtores)
        for registro in cenario.memoria:
            if registro.get("role") == "quantum":
                self.assertEqual(registro.get("producer"), "calculadora")

    # ---- 2. pergunta que precisa de modelo: erro tratado, programa segue ----

    def test_pergunta_ao_modelo_local_mostra_erro_tratado_e_o_programa_segue(self):
        cenario = self.cenario([
            "Qual é a capital da França?",
            "2 + 2",
            "versao",
            "sair",
        ])
        saida = cenario.saida

        self.assertIn("Não consegui conectar ao Ollama", saida)
        self.assertNotIn("Traceback", saida)
        # O programa seguiu: calculadora e versão responderam depois do erro.
        posicao_erro = saida.index("Não consegui conectar ao Ollama")
        self.assertIn("QUANTUM: 4", saida[posicao_erro:])
        self.assertIn(f"QUANTUM v{main.VERSAO}", saida[posicao_erro:])
        # O modelo foi tentado uma vez (sem repetição) e mais nada.
        self.assertEqual(cenario.chamadas.local_chat, 1, cenario.chamadas.resumo())
        self.assertEqual(cenario.chamadas.nuvem_chat, 0)
        self.assertEqual(cenario.chamadas.groq_post, 0)
        self.assertSemRede(cenario)
        # Resposta que não existiu não vira registro de resposta.
        respostas = [
            registro for registro in cenario.memoria
            if registro.get("role") == "quantum"
            and registro.get("producer") != "calculadora"
        ]
        self.assertEqual(respostas, [], cenario.memoria)

    def test_nuvem_falhando_mostra_erro_tratado_e_o_programa_segue(self):
        for modo, esperado in (
            ("nuvem", "Falha de conexão com o Ollama Cloud"),
            ("groq", "Falha de conexão com o Groq"),
        ):
            with self.subTest(modo=modo):
                cenario = self.cenario(
                    [f"usar {modo}", "Qual é a capital da França?", "2 + 2", "sair"],
                    com_chaves=True,
                )
                saida = cenario.saida
                self.assertIn(esperado, saida, saida)
                self.assertNotIn("Traceback", saida)
                posicao_erro = saida.index(esperado)
                self.assertIn("QUANTUM: 4", saida[posicao_erro:])
                self.assertNotIn(CHAVE_FALSA, saida)
                self.assertEqual(cenario.chamadas.local_chat, 0)
                self.assertSemRede(cenario)

    def test_falha_temporaria_na_nuvem_tenta_o_plano_b_e_tudo_falhando_o_programa_segue(self):
        cenario = self.cenario(
            ["usar nuvem", "Qual é a capital da França?", "2 + 2", "sair"],
            com_chaves=True,
            erro_nuvem=httpx.ReadTimeout("simulado: demorou"),
        )
        saida = cenario.saida

        self.assertNotIn("Traceback", saida)
        self.assertIn("QUANTUM: 4", saida)
        # Nuvem tentada uma vez; o plano B (Groq) uma vez; o local nunca.
        self.assertEqual(cenario.chamadas.nuvem_chat, 1, cenario.chamadas.resumo())
        self.assertEqual(cenario.chamadas.groq_post, 1, cenario.chamadas.resumo())
        self.assertEqual(cenario.chamadas.local_chat, 0)
        self.assertSemRede(cenario)
        # Quando tudo falha, nenhuma resposta é gravada.
        respostas = [
            registro for registro in cenario.memoria
            if registro.get("role") == "quantum"
            and registro.get("producer") != "calculadora"
        ]
        self.assertEqual(respostas, [], cenario.memoria)

    # ---- 3. nenhuma chamada fora do lugar ----

    def test_calculadora_e_comandos_nunca_acionam_pesquisa_web_nem_modelo_com_chaves(self):
        """Mesmo com chaves de nuvem presentes, o núcleo não chama ninguém."""
        cenario = self.cenario(
            ["versao", "ajuda", "fatos", "sistema", "3 * 4", "sair"],
            com_chaves=True,
        )
        self.assertIn("QUANTUM: 12", cenario.saida)
        self.assertEqual(cenario.chamadas.geracoes, 0, cenario.chamadas.resumo())
        self.assertEqual(cenario.chamadas.pesquisa_web, 0)
        self.assertSemRede(cenario)


if __name__ == "__main__":
    unittest.main()
