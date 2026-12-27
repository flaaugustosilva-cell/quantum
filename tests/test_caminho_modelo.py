"""Prioridade 5c: o caminho do modelo em módulo próprio, com a prova de antes e depois.

A gravação `fixtures_5c/caminho_modelo_antes.txt` foi feita no código da rodada 001 (commit
e2f5122), ANTES da separação, e nunca é regravada. Aqui a mesma sequência roda no código
atual. Só pode mudar o que está em MUDANCAS_INTENCIONAIS, com o motivo escrito.
"""

import ast
import hashlib
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import caminho_modelo
import envios_reserva
import main
import percurso_resposta
import porta_acao
from modo_automatico import hash_pergunta_nuvem
from tests import transcricao_caminho_modelo as transcricao

RAIZ = Path(__file__).resolve().parents[1]
ANTES = Path(__file__).resolve().parent / "fixtures_5c" / "caminho_modelo_antes.txt"
SHA256_ANTES = "18610311622ae7cd078380b9a4ba95ee8a170b58168855bb38e27ba048d7ff7e"

# cenário -> por que ele pode ser diferente da gravação de antes
MUDANCAS_INTENCIONAIS = {
    "plano_b_nome_dito_no_historico": (
        "Rodada 002, só reforça a privacidade: o plano B passou a olhar também as mensagens "
        "recentes, como a verificação cruzada já fazia. Antes propunha mandar à outra nuvem uma "
        "pergunta com um nome que o Flavio só tinha dito ao serviço atual."),
}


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

    def test_plano_b_nao_propoe_mandar_nome_dito_no_historico(self):
        antes = self.antes["plano_b_nome_dito_no_historico"]
        agora = self.agora["plano_b_nome_dito_no_historico"]
        self.assertIn("proponho enviar só esta pergunta", antes)
        self.assertNotIn("proponho enviar", agora)
        self.assertIn("a pergunta parece repetir um nome que você disse numa mensagem recente", agora)
        # Nada foi perguntado e nenhum pedido chegou à outra nuvem.
        self.assertIn("--- perguntas\n--- rede\n", agora)
        self.assertNotIn("ollama.com", agora.split("--- rede\n")[1])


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


class TestPercursoDaResposta(unittest.TestCase):
    """O `status` diz o que saiu do computador: a prova é a rede simulada, não o próprio texto."""

    DESTINOS = {"ollama.com": "Ollama Cloud", "api.groq.com": "Groq"}

    @classmethod
    def setUpClass(cls):
        cls.vistos = []  # (cenário, entrada, percurso, serviços que receberam algum pedido)

        for cenario in transcricao.CENARIOS:
            anteriores = [None]

            def olhar(nucleo, entrada, pedidos, nome=cenario.nome, anterior=anteriores):
                percurso = nucleo.ultimo_percurso
                servicos = {s for host, s in cls.DESTINOS.items()
                            if any(f"//{host}/" in p for p in pedidos)}
                if percurso is not None and percurso is not anterior[0]:
                    cls.vistos.append((nome, entrada, percurso, servicos))
                anterior[0] = percurso

            transcricao.rodar(cenario, ao_responder=olhar)

    def test_o_que_saiu_bate_com_a_rede_em_todos_os_cenarios(self):
        self.assertGreaterEqual(len(self.vistos), len(transcricao.CENARIOS))
        for nome, entrada, percurso, servicos in self.vistos:
            with self.subTest(cenario=nome, entrada=entrada):
                ditos = {e.servico for e in percurso.envios
                         if e.situacao != percurso_resposta.NAO_AUTORIZADO}
                self.assertEqual(ditos, servicos)
                self.assertEqual("nada." in percurso.linhas()[-1 if not percurso.conferencia else -2],
                                 not percurso.envios)

    def test_nunca_guarda_a_pergunta_nem_a_resposta(self):
        for nome, entrada, percurso, _ in self.vistos:
            with self.subTest(cenario=nome, entrada=entrada):
                texto = "\n".join(percurso.linhas())
                self.assertNotIn(entrada, texto)
                for proibido in ("Beatriz", "Flavio", "529.982", "resposta simulada"):
                    self.assertNotIn(proibido, texto)

    def ultimo(self, nome):
        return [p for n, _, p, _ in self.vistos if n == nome][-1]

    def test_textos_por_situacao(self):
        casos = {
            "local_rapido": ("neste computador", "O que saiu do computador nessa pergunta: nada."),
            "nuvem_verificada": ("na nuvem, pelo Ollama Cloud", "o Groq não apontou problemas"),
            "nuvem_dois_problemas": ("o Groq apontou 2 problemas",),
            "nuvem_verificacao_recusada": ("não saiu: não houve autorização",),
            "nuvem_verificacao_desligada": ("desligada por você",),
            "plano_b_sim": ("(plano B)", "o Groq falhou e você autorizou o plano B"),
            "plano_b_nao": ("ninguém; não houve resposta", "não saiu: não houve autorização"),
            "plano_b_ctrl_c_no_envio": ("o envio não terminou bem; pode ter saído",),
            "calculadora": ("a calculadora do QUANTUM, sem modelo", "O que saiu do computador nessa pergunta: nada."),
            "recusa_fixa": ("uma regra fixa do QUANTUM, sem modelo", "O que saiu do computador nessa pergunta: nada."),
        }
        for nome, trechos in casos.items():
            texto = "\n".join(self.ultimo(nome).linhas())
            for trecho in trechos:
                with self.subTest(cenario=nome, trecho=trecho):
                    self.assertIn(trecho, texto)

    def test_status_mostra_so_depois_da_primeira_resposta_e_nao_envia_nada(self):
        cenario = transcricao.Cenario("status", ("status", transcricao.CURTA, "status"))
        vistos = []
        bloco = transcricao.rodar(cenario, lambda n, e, pedidos: vistos.append(len(pedidos)))
        partes = bloco.split("» ")
        self.assertNotIn("Última pergunta", partes[1])
        self.assertIn("Última pergunta da conversa", partes[3])
        self.assertIn("Quem respondeu:", partes[3])
        self.assertEqual((vistos[0], vistos[2]), (0, 0))

    def test_ctrl_c_na_resposta_da_nuvem_diz_que_pode_ter_saido(self):
        cenario = transcricao.Cenario("ctrl_c_na_nuvem", transcricao.NO_GROQ,
                                      rede=((transcricao.GROQ, (transcricao.CTRL_C,)),))
        vistos = []
        transcricao.rodar(cenario, lambda n, e, pedidos: vistos.append((n.ultimo_percurso, pedidos)))
        percurso, pedidos = vistos[-1]
        self.assertEqual(len(pedidos), 1)
        texto = "\n".join(percurso.linhas())
        self.assertIn("ninguém; não houve resposta", texto)
        self.assertIn("o envio não terminou bem; pode ter saído", texto)

    def test_envio_desconhecido_e_erro(self):
        percurso = percurso_resposta.Percurso()
        with self.assertRaises(ValueError):
            percurso.abrir_envio("Groq", "outra coisa")
        terminou = percurso.abrir_envio("Groq", "conversa")
        with self.assertRaises(ValueError):
            terminou("talvez")

    def test_diz_que_o_nome_vai_junto_quando_ele_foi(self):
        for cenario in transcricao.CENARIOS:
            vistos = []
            transcricao.rodar(cenario, lambda n, e, pedidos: vistos.append((n.ultimo_percurso, pedidos)))
            for percurso, pedidos in vistos:
                for host, servico in self.DESTINOS.items():
                    if any(f"//{host}/" in p and "Flavio" in p for p in pedidos):
                        with self.subTest(cenario=cenario.nome, servico=servico):
                            linha = next(l for l in percurso.linhas() if f"- {servico}:" in l)
                            self.assertIn("nome", linha)

    def test_erro_inesperado_depois_do_envio_nunca_vira_nada_saiu(self):
        # O serviço respondeu num formato que derruba a leitura: a pergunta já tinha saído.
        cenario = transcricao.Cenario("erro", transcricao.NO_GROQ)
        vistos = []
        with patch("ai_engine.ProvedorCompativelOpenAI._extrair_texto", side_effect=TypeError("x")):
            bloco = transcricao.rodar(
                cenario, lambda n, e, pedidos: vistos.append((n.ultimo_percurso, pedidos)))
        self.assertIn("!! EXCEÇÃO TypeError", bloco)
        percurso, pedidos = vistos[-1]
        self.assertEqual(len(pedidos), 1)
        texto = "\n".join(percurso.linhas())
        self.assertIn("Groq: sua pergunta", texto)
        self.assertIn("pode ter saído", texto)
        self.assertNotIn("nada", texto)

    def test_pesquisa_depois_da_conversa_nao_parece_que_nada_saiu(self):
        cenario = transcricao.Cenario(
            "pesquisa", (transcricao.CURTA, "pesquisar buracos negros", "status"), respostas=("n",))
        final = transcricao.rodar(cenario).split("» status")[1]
        self.assertIn("pesquisas, análises e outros comandos não entram aqui", final)
        self.assertIn("O que saiu do computador nessa pergunta: nada.", final)


class TestEnviosExigemAPorta(unittest.TestCase):
    """Chamar a função que envia sem passar pelo portão recusa antes da rede (rodada 002)."""

    def test_subida_automatica_fora_da_porta_recusa(self):
        sessao = Mock()
        sessao.engine.provedores = {"ollama_nuvem": Mock()}
        with self.assertRaises(porta_acao.AcaoNaoAutorizada):
            caminho_modelo.SubidaAutomatica(sessao).executar("qualquer")
        sessao.engine.provedores["ollama_nuvem"].gerar_resposta.assert_not_called()

    def test_com_o_freio_nada_e_proposto_nem_a_reserva_nem_a_conferencia(self):
        # O portão também recusa com o freio; aqui nem a proposta aparece.
        portao, envios = Mock(freio_acionado=True), Mock()
        engine = Mock(provedor_atual="groq")
        estado = caminho_modelo.EstadoVerificacao()
        estado.ligada = True
        estado.avisados.add("groq")
        self.assertIsNone(caminho_modelo.responder_pelo_plano_b(
            engine, "ollama_nuvem", "x", {}, [], estado, portao=portao, envios=envios))
        self.assertEqual(caminho_modelo.verificar_resposta(
            engine, "x", "y", estado, {}, portao=portao, envios=envios), ("nao_verificada", None))
        envios.enviar.assert_not_called()

    def test_plano_b_e_verificacao_fora_da_porta_recusam(self):
        engine = Mock(provedor_atual="groq")
        for nome in (*envios_reserva.NOME_PLANO_B.values(), *envios_reserva.NOME_VERIFICACAO.values()):
            engine.reset_mock()
            engine.provedor_atual = "groq" if "ollama" in nome else "ollama_nuvem"
            envios = envios_reserva.EnviosReserva(engine)
            ferramenta = envios.registro()[nome]
            erros = []

            def propor(_nome, argumentos, motivo=None):
                try:
                    ferramenta.executar(**argumentos)  # direto, sem o portão
                except porta_acao.AcaoNaoAutorizada as erro:
                    erros.append(erro)

            with self.subTest(ferramenta=nome):
                envios.enviar(Mock(propor=propor), nome, hash_pergunta_nuvem("x"), "texto", "x", "teste")
                self.assertEqual(len(erros), 1)
                engine.gerar_resposta_em.assert_not_called()
                engine.verificar_com_outra_nuvem.assert_not_called()


class TestEstrutura(unittest.TestCase):
    NOVOS = ("percurso_resposta.py", "canal.py", "tempo_resposta.py", "contexto_modelo.py", "caminho_modelo.py")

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
