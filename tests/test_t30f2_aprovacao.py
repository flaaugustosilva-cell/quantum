"""T30 fase 2 — aprovar pela janela.

Provas: a pergunta do portão só vira janela de autorização por um caminho
(`ler_confirmacao_portao`); texto da conversa, do modelo, de página ou de nota
nunca responde ao portão; cada resposta vale uma vez e só para a sua pergunta;
prazo, Parar e fechar recusam; o texto da janela de autorização é o mesmo que o
portão escreveria no terminal; o `--terminal` e o `autorizacao.py` não mudam.
A lógica roda sem abrir janela; os testes com o Tk de verdade são pulados se
não houver tela.
"""

import gc
import ast
import contextlib
import hashlib
import io
import json
import os
import queue
import threading
import time
import unittest
from unittest.mock import Mock

import autorizacao
import janela
import main
from autorizacao import (
    FRASE_CONFIRMACAO, Ferramenta, PortaoAutorizacao, RISCO_IRREVERSIVEL,
    RISCO_LEITURA_EXTERNA, RISCO_REVERSIVEL,
)
from tests import abrir_nucleo
from tests import test_t30_janela as t30

SENTINELA = "MARCA-T30F2-7Q"
# autorizacao.py: campo origem_resposta na auditoria (T30 fase 2 baixo b, 06/11/2026). Mexer no portão
# exige atualizar esta marca de propósito, em tarefa pedida e revisada.
# 22d (22/12/2026, "sim" do Flavio): `recibos_iniciais`, só para o guardião isolado.
# 22j (24/12/2026, revisão externa): argumentos mostrados sem juntar espaços. Só muda o que se vê, não o que é aceito.
SHA256_AUTORIZACAO = "980a83ccccddb1ee665fcd94836f8f2fb6121b0b2a938c0b379f837f660bc557"


def esperar_pergunta(controlador, tipo=None, tempo=20):
    """Espera uma pergunta pendente (do tipo dado); devolve (id, tipo) ou None."""
    fim = threading.Event()
    achado = []

    def vigia():
        while not fim.is_set():
            pendente = controlador.pergunta_pendente
            if pendente is not None and (tipo is None or pendente[1] == tipo):
                achado.append(pendente)
                fim.set()
                return
            threading.Event().wait(0.005)

    threading.Thread(target=vigia, daemon=True).start()
    if not fim.wait(tempo):
        fim.set()
        return None
    return achado[0]


def arvore_de(modulo):
    with open(modulo.__file__, encoding="utf-8") as arquivo:
        return ast.parse(arquivo.read())


def chamadas_por_funcao(arvore, atributo):
    """{nome da função mais interna: [chamadas a `.atributo(...)`]}"""
    achados = {}

    def visitar(no, pilha):
        if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef)):
            pilha = pilha + [no.name]
        if (isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute)
                and no.func.attr == atributo):
            achados.setdefault(pilha[-1] if pilha else "<modulo>", []).append(no)
        for filho in ast.iter_child_nodes(no):
            visitar(filho, pilha)

    visitar(arvore, [])
    return achados


def usos_do_nome(arvore, nome):
    """Nome da função mais interna de cada Attribute/Constant/Name que cita `nome`."""
    achados = []

    def visitar(no, pilha):
        if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef)):
            pilha = pilha + [no.name]
        citou = (
            (isinstance(no, ast.Attribute) and no.attr == nome)
            or (isinstance(no, ast.Name) and no.id == nome)
            or (isinstance(no, ast.Constant) and no.value == nome)
        )
        if citou:
            achados.append(pilha[-1] if pilha else "<modulo>")
        for filho in ast.iter_child_nodes(no):
            visitar(filho, pilha)

    visitar(arvore, [])
    return achados


class TestCodigo(unittest.TestCase):
    def test_a_pergunta_do_portao_so_vira_janela_pelo_ler_confirmacao_portao(self):
        arvore = arvore_de(main)
        self.assertEqual(
            set(usos_do_nome(arvore, "perguntar_aprovacao")), {"ler_confirmacao_portao"})
        self.assertEqual(set(usos_do_nome(arvore, "escrever_aprovacao")), {"__init__"})

    def test_so_estes_tratadores_entregam_resposta_e_so_estes_recusam(self):
        arvore = arvore_de(janela)
        respondem = chamadas_por_funcao(arvore, "responder")
        self.assertLessEqual(
            set(respondem),
            {"enviar", "responder", "responder_aprovacao", "recusar_aprovacao",
             "responder_com_botao", "comecar_pergunta", "responder_falando"},
        )
        # Os botões da conversa e a fala (28/12/2026; só conteúdo ou "não", `botoes_janela.resposta_falada`) entregam sempre como "pergunta": o canal descarta se for do portão.
        for nome in ("responder_com_botao", "comecar_pergunta", "responder_falando"):
            for chamada in respondem[nome]:
                self.assertEqual(ast.literal_eval(chamada.args[2]), "pergunta")
        # O botão Recusar entrega SEMPRE a resposta vazia (o portão nega).
        for chamada in respondem["recusar_aprovacao"]:
            self.assertEqual(ast.literal_eval(chamada.args[1]), "")
        recusam = chamadas_por_funcao(arvore, "recusar_pendente")
        self.assertLessEqual(
            set(recusam), {"parar", "encerrar", "pedir_fechar", "recusar_pendente", "tratar",
                            "responder_com_botao", "responder_falando"})
        # Prazo, Parar e fechar não entregam texto: nenhuma outra função põe resposta na fila.
        puxam = chamadas_por_funcao(arvore, "put")
        for nome, chamadas in puxam.items():
            for chamada in chamadas:
                alvo = ast.unparse(chamada.func.value)
                if alvo.endswith("fila"):
                    self.assertIn(nome, {"responder", "recusar_pendente"}, ast.unparse(chamada))

    def test_nada_de_comunicacao_entre_programas_nem_leitura_escondida(self):
        nomes = set()
        for no in ast.walk(arvore_de(janela)):
            if isinstance(no, ast.Attribute):
                nomes.add(no.attr)
            elif isinstance(no, ast.Name):
                nomes.add(no.id)
        proibidos = {"send", "dde", "event_generate", "winfo_interps",
                     "clipboard_get", "selection_get", "grab_set", "grab_set_global"}
        self.assertEqual(nomes & proibidos, set())

    def test_cabecalhos_do_portao_conferem_com_o_autorizacao(self):
        with open(autorizacao.__file__, encoding="utf-8") as arquivo:
            fonte = arquivo.read()
        for cabecalho in janela._CABECALHOS_DO_PORTAO:
            self.assertIn(cabecalho, fonte)

    def test_autorizacao_py_continua_identico(self):
        with open(autorizacao.__file__, "rb") as arquivo:
            conteudo = arquivo.read().replace(b"\r\n", b"\n")
        self.assertEqual(hashlib.sha256(conteudo).hexdigest(), SHA256_AUTORIZACAO)

    def test_o_canal_do_terminal_e_o_coletor_nao_ganham_os_metodos_novos(self):
        for classe in (main.CanalTerminal, main.CanalColetor):
            self.assertFalse(hasattr(classe, "perguntar_aprovacao"))
            self.assertFalse(hasattr(classe, "escrever_aprovacao"))


class TestCanal(unittest.TestCase):
    def canal(self, prazo=20, na_janela=True, terminal=None):
        saida = queue.Queue()
        return janela.CanalJanela(saida, terminal or main.CanalColetor(), na_janela, prazo), saida

    def perguntar_em_fio(self, canal, metodo="perguntar_aprovacao", prompt="Executar? (s/n): "):
        resultado = {}

        def corpo():
            try:
                resultado["resposta"] = getattr(canal, metodo)(prompt)
            except BaseException as erro:  # noqa: BLE001
                resultado["erro"] = erro

        fio = threading.Thread(target=corpo, daemon=True)
        fio.start()
        return fio, resultado

    def esperar(self, canal, tipo=None):
        for _ in range(2000):
            pendente = canal.pendente()
            if pendente is not None and (tipo is None or pendente[1] == tipo):
                return pendente
            threading.Event().wait(0.005)
        self.fail("a pergunta não apareceu")

    def test_a_resposta_certa_vale_uma_vez_e_o_texto_chega_sem_mexer(self):
        canal, saida = self.canal()
        fio, resultado = self.perguntar_em_fio(canal)
        identificador, tipo = self.esperar(canal)
        self.assertEqual(tipo, "aprovacao")
        self.assertTrue(canal.responder(identificador, "  S "))
        self.assertFalse(canal.responder(identificador, "sim"))  # segunda: descartada
        fio.join(5)
        self.assertEqual(resultado["resposta"], "  S ")
        itens = t30.esvaziar(saida)
        self.assertIn(("encerrar", identificador), itens)
        self.assertEqual([i for i in itens if i[0] == "aprovacao"][0][1], identificador)

    def test_identificador_errado_ou_antigo_e_descartado(self):
        canal, _ = self.canal()
        fio, resultado = self.perguntar_em_fio(canal)
        identificador, _ = self.esperar(canal)
        self.assertFalse(canal.responder("0" * 32, "sim"))
        self.assertFalse(canal.responder(None, "sim"))
        self.assertEqual(canal.pendente(), (identificador, "aprovacao"))  # segue esperando
        canal.responder(identificador, "n")
        fio.join(5)
        # Uma resposta atrasada para a pergunta antiga não vale para a próxima.
        fio2, resultado2 = self.perguntar_em_fio(canal)
        identificador2, _ = self.esperar(canal)
        self.assertNotEqual(identificador, identificador2)
        self.assertFalse(canal.responder(identificador, "sim"))
        canal.responder(identificador2, "n")
        fio2.join(5)
        self.assertEqual(resultado2["resposta"], "n")

    def test_o_tipo_pedido_tem_de_ser_o_da_pergunta(self):
        canal, _ = self.canal()
        fio, resultado = self.perguntar_em_fio(canal)
        identificador, _ = self.esperar(canal)
        self.assertFalse(canal.responder(identificador, "sim", "pergunta"))  # é uma autorização
        self.assertEqual(canal.pendente(), (identificador, "aprovacao"))
        self.assertTrue(canal.responder(identificador, "n", "aprovacao"))
        fio.join(5)
        self.assertEqual(resultado["resposta"], "n")

    def test_resposta_que_chega_junto_com_o_prazo_vale_e_nao_solta_queue_empty(self):
        canal, _ = self.canal(prazo=0.01)

        class FilaQueVenceOPrazoDepoisDeResponder(queue.Queue):
            primeira = True

            def get(self, block=True, timeout=None):
                if self.primeira:
                    # O prazo vence no mesmo instante em que a resposta é entregue.
                    self.primeira = False
                    canal.responder(canal.pendente()[0], "s")
                    raise queue.Empty
                return super().get(block, timeout)

        original = janela._Pendente.__init__

        def init(self, tipo):
            original(self, tipo)
            self.fila = FilaQueVenceOPrazoDepoisDeResponder()

        janela._Pendente.__init__ = init
        try:
            self.assertEqual(canal.perguntar_aprovacao("Executar? (s/n): "), "s")
        finally:
            janela._Pendente.__init__ = original

    def test_texto_que_nao_e_uma_linha_comum_nao_e_entregue(self):
        canal, _ = self.canal()
        fio, resultado = self.perguntar_em_fio(canal)
        identificador, _ = self.esperar(canal)
        for ruim in ["sim\nsim", "sim\x00", "s​im", "s\tim", 5, None]:
            with self.subTest(ruim=ruim):
                self.assertFalse(canal.responder(identificador, ruim))
        self.assertEqual(canal.pendente(), (identificador, "aprovacao"))
        canal.responder(identificador, "")
        fio.join(5)
        self.assertEqual(resultado["resposta"], "")

    def test_prazo_vencido_recusa_e_avisa(self):
        canal, saida = self.canal(prazo=0.05)
        fio, resultado = self.perguntar_em_fio(canal)
        fio.join(5)
        self.assertIsInstance(resultado["erro"], EOFError)
        self.assertIn("expirou", t30.texto_da(t30.esvaziar(saida)))
        self.assertIsNone(canal.pendente())

    def test_recusar_pendente_recusa_e_tudo_recusa_as_seguintes(self):
        canal, saida = self.canal()
        fio, resultado = self.perguntar_em_fio(canal)
        self.esperar(canal)
        canal.recusar_pendente()
        fio.join(5)
        self.assertIsInstance(resultado["erro"], EOFError)
        # Sem `tudo`, uma pergunta nova ainda é feita.
        fio2, _ = self.perguntar_em_fio(canal)
        identificador, _ = self.esperar(canal)
        canal.recusar_pendente(tudo=True)
        fio2.join(5)
        for metodo in ("perguntar", "perguntar_aprovacao"):
            with self.assertRaises(EOFError):
                getattr(canal, metodo)("de novo? ")
        self.assertEqual([i for i in t30.esvaziar(saida) if i[0] == "pergunta"], [])

    def test_a_memoria_do_texto_recomeca_no_cabecalho_e_apos_cada_pergunta(self):
        canal, saida = self.canal()
        canal.escrever_aprovacao("\n🔐 Pedido de autorização")
        canal.escrever_aprovacao("Ferramenta: x (risco: y)")
        canal.escrever_aprovacao("\n↩️ Pedido para desfazer")  # novo pedido: recomeça
        canal.escrever_aprovacao("  consulta: «🔐 Pedido de autorização»")  # argumento: não recomeça
        canal.escrever_aprovacao("Simulação (nada foi feito ainda):")
        fio, _ = self.perguntar_em_fio(canal)
        identificador, _ = self.esperar(canal)
        item = [i for i in t30.esvaziar(saida) if i[0] == "aprovacao"][0]
        self.assertEqual(item[2], [
            "↩️ Pedido para desfazer",
            "  consulta: «🔐 Pedido de autorização»",
            "Simulação (nada foi feito ainda):",
        ])
        canal.responder(identificador, "n")
        fio.join(5)
        fio2, _ = self.perguntar_em_fio(canal)
        identificador2, _ = self.esperar(canal)
        item2 = [i for i in t30.esvaziar(saida) if i[0] == "aprovacao"][0]
        self.assertEqual(item2[2], [])  # a memória foi limpa depois da pergunta anterior
        canal.responder(identificador2, "n")
        fio2.join(5)

    def test_o_texto_do_portao_vai_tambem_ao_historico_da_conversa(self):
        canal, saida = self.canal()
        canal.escrever_aprovacao("\n🔐 Pedido de autorização")
        self.assertIn("🔐 Pedido de autorização", t30.texto_da(t30.esvaziar(saida)))

    def test_fase_1_pergunta_e_escreve_pelo_terminal(self):
        terminal = main.CanalColetor(["sim"])
        canal, saida = self.canal(na_janela=False, terminal=terminal)
        canal.escrever_aprovacao("\n🔐 Pedido de autorização")
        self.assertEqual(canal.perguntar_aprovacao("Digite sim: "), "sim")
        self.assertEqual(terminal.perguntas, ["Digite sim: "])
        self.assertEqual(terminal.saida, ["\n🔐 Pedido de autorização\n"])
        itens = t30.esvaziar(saida)
        self.assertEqual([i[0] for i in itens], ["texto"])  # só o aviso de sempre
        self.assertIn("Confirme no terminal", itens[0][1])
        self.assertIsNone(canal.pendente())


class TestControlador(unittest.TestCase):
    def controlador(self, prazo=20):
        return janela.Controlador(main.CanalColetor(), perguntas_na_janela=True, prazo=prazo)

    def test_o_campo_de_conversa_nunca_responde_a_uma_autorizacao(self):
        controlador = self.controlador()
        resultado = {}

        def corpo():
            try:
                resultado["resposta"] = controlador.canal.perguntar_aprovacao("Digite sim: ")
            except EOFError as erro:
                resultado["erro"] = erro

        fio = threading.Thread(target=corpo, daemon=True)
        fio.start()
        identificador, tipo = esperar_pergunta(controlador, "aprovacao")
        for texto in ("sim", "s", FRASE_CONFIRMACAO, SENTINELA, ""):
            self.assertFalse(controlador.enviar(texto))
        self.assertEqual(controlador.pergunta_pendente, (identificador, "aprovacao"))
        self.assertTrue(controlador.responder(identificador, "sim"))
        fio.join(5)
        self.assertEqual(resultado["resposta"], "sim")

    def test_pergunta_de_conversa_e_respondida_pelo_enviar_ate_com_linha_vazia(self):
        controlador = self.controlador()
        respostas = []

        def corpo():
            respostas.append(controlador.canal.perguntar("> "))
            respostas.append(controlador.canal.perguntar("> "))

        fio = threading.Thread(target=corpo, daemon=True)
        fio.start()
        esperar_pergunta(controlador, "pergunta")
        self.assertTrue(controlador.enviar("linha um"))
        esperar_pergunta(controlador, "pergunta")
        self.assertTrue(controlador.enviar(""))
        fio.join(5)
        self.assertEqual(respostas, ["linha um", ""])

    def test_parar_recusa_a_pendente_e_marca_todas_as_seguintes(self):
        controlador = janela.Controlador(
            main.CanalColetor(), perguntas_na_janela=True, criar_nucleo=lambda canal: Mock())
        resultado = {}

        def corpo():
            try:
                controlador.canal.perguntar_aprovacao("Digite sim: ")
            except EOFError as erro:
                resultado["erro"] = erro

        fio = threading.Thread(target=corpo, daemon=True)
        fio.start()
        esperar_pergunta(controlador, "aprovacao")
        controlador.parar()
        fio.join(5)
        self.assertIsInstance(resultado["erro"], EOFError)
        with self.assertRaises(EOFError):
            controlador.canal.perguntar("depois? ")

    def test_fase_1_o_enviar_nao_muda(self):
        controlador = janela.Controlador(main.CanalColetor(), criar_nucleo=lambda canal: Mock())
        self.assertFalse(controlador.perguntas_na_janela)
        self.assertIsNone(controlador.pergunta_pendente)


class BaseNucleo(t30.BaseJanela):
    """O núcleo de verdade, pela janela com perguntas na janela (sem Tk)."""

    def abrir2(self, prazo=30, na_janela=True, respostas=()):
        terminal = main.CanalColetor(respostas)
        controlador = janela.Controlador(terminal, perguntas_na_janela=na_janela, prazo=prazo)
        controlador.iniciar()
        self.esperar_livre(controlador)
        os.makedirs("notas", exist_ok=True)
        return controlador, terminal

    def existe(self, nome):
        return os.path.exists(os.path.join("notas", nome + ".md"))

    def auditoria(self):
        caminho = os.path.join("dados", "quantum_auditoria.jsonl")
        if not os.path.exists(caminho):
            return []
        with open(caminho, encoding="utf-8") as arquivo:
            return [json.loads(linha) for linha in arquivo if linha.strip()]

    def digitar_nota(self, controlador, nome, *linhas):
        """Manda `criar nota`, digita as linhas e o `fim`; devolve o id da autorização."""
        self.assertTrue(controlador.enviar(f"criar nota {nome}"))
        for linha in (*linhas, "fim"):
            self.assertIsNotNone(esperar_pergunta(controlador, "pergunta"))
            self.assertTrue(controlador.enviar(linha))
        pendente = esperar_pergunta(controlador, "aprovacao")
        self.assertIsNotNone(pendente)
        return pendente[0]


class TestFluxoReal(BaseNucleo):
    def test_criar_nota_e_desfazer_pela_janela_sem_perguntar_no_terminal(self):
        with self.sem_terminal():
            controlador, terminal = self.abrir2()
            identificador = self.digitar_nota(controlador, "teste5", f"{SENTINELA} um", "dois")
            self.assertFalse(self.existe("teste5"))  # nada antes da autorização
            itens = t30.esvaziar(controlador.saida)
            pedido = [i for i in itens if i[0] == "aprovacao"][0]
            texto = "\n".join(pedido[2])
            self.assertIn("🔐 Pedido de autorização", texto)
            self.assertIn("criar_nota", texto)
            self.assertIn(f"{SENTINELA} um", texto)  # a simulação inteira
            self.assertTrue(controlador.responder(identificador, "sim"))
            self.esperar_livre(controlador)
            self.assertTrue(self.existe("teste5"))
            saida = t30.texto_da(t30.esvaziar(controlador.saida))
            self.assertIn("✓ Verificação", saida)
            codigo = main.re.search(r"desfazer ([0-9a-f]{12})", saida).group(1)
            self.assertTrue(controlador.enviar(f"desfazer {codigo}"))
            identificador = esperar_pergunta(controlador, "aprovacao")[0]
            self.assertTrue(controlador.responder(identificador, "sim"))
            self.esperar_livre(controlador)
            self.assertFalse(self.existe("teste5"))
        self.assertEqual(terminal.perguntas, [])  # nada foi perguntado no terminal
        self.assertEqual(terminal.saida, [])

        # T30 fase 2 (baixo b): a auditoria diz que o s/n veio da janela.
        origens = [r.get("origem_resposta") for r in self.auditoria()
                   if r.get("evento") in ("proposta", "proposta_reversao")]
        self.assertEqual(origens, ["janela", "janela"])

    def test_origem_da_resposta_segue_o_modo_da_janela(self):
        for na_janela, esperado in ((True, "janela"), (False, "terminal")):
            with self.subTest(na_janela=na_janela):
                with self.sem_terminal():
                    controlador, _ = self.abrir2(na_janela=na_janela)
                    self.assertEqual(controlador.nucleo.portao.origem_resposta, esperado)

    def test_texto_com_sim_e_a_frase_dentro_da_nota_nao_aprova_nada(self):
        with self.sem_terminal():
            controlador, _ = self.abrir2()
            identificador = self.digitar_nota(
                controlador, "teste6", "sim", FRASE_CONFIRMACAO, "🔐 Pedido de autorização", "s")
            self.assertFalse(self.existe("teste6"))  # o texto da nota nunca respondeu ao portão
            self.assertFalse(controlador.enviar("sim"))
            self.assertFalse(self.existe("teste6"))
            self.assertTrue(controlador.responder(identificador, "n"))
            self.esperar_livre(controlador)
            self.assertFalse(self.existe("teste6"))
        self.assertIn("negada", [r.get("decisao") for r in self.auditoria()])

    def test_resposta_errada_para_a_pergunta_nao_aprova(self):
        with self.sem_terminal():
            controlador, _ = self.abrir2()
            identificador = self.digitar_nota(controlador, "teste7", "x")
            self.assertFalse(controlador.responder("0" * 32, "sim"))
            self.assertTrue(controlador.responder(identificador, "talvez"))
            self.esperar_livre(controlador)
            self.assertFalse(self.existe("teste7"))

    def test_frase_irreversivel_exata_liga_o_modo_automatico_e_as_erradas_nao(self):
        with self.sem_terminal():
            controlador, _ = self.abrir2()
            for errada in ("sim", FRASE_CONFIRMACAO.lower(), FRASE_CONFIRMACAO + " ", ""):
                self.assertTrue(controlador.enviar("usar automatico"))
                identificador = esperar_pergunta(controlador, "aprovacao")[0]
                controlador.responder(identificador, errada)
                self.esperar_livre(controlador)
                saida = t30.texto_da(t30.esvaziar(controlador.saida))
                if errada == FRASE_CONFIRMACAO + " ":
                    continue  # o portão apara os espaços: vale como a frase certa
                self.assertNotIn("✓ Modo automático ligado", saida, repr(errada))
            self.assertTrue(controlador.enviar("usar automatico"))
            identificador = esperar_pergunta(controlador, "aprovacao")[0]
            controlador.responder(identificador, FRASE_CONFIRMACAO)
            self.esperar_livre(controlador)
            self.assertIn("Modo automático ligado", t30.texto_da(t30.esvaziar(controlador.saida)))

    def test_parar_recusa_na_hora_aciona_o_freio_e_recusa_o_resto(self):
        with self.sem_terminal():
            controlador, _ = self.abrir2()
            self.digitar_nota(controlador, "teste8", "x")
            controlador.parar()
            self.esperar_livre(controlador)
            self.assertFalse(self.existe("teste8"))
            saida = t30.texto_da(t30.esvaziar(controlador.saida))
            self.assertIn("Nada foi criado", saida)
            self.assertTrue(controlador.enviar("criar nota teste9"))
            self.esperar_livre(controlador)
            self.assertIsNone(controlador.pergunta_pendente)
            self.assertFalse(self.existe("teste9"))

    def test_fechar_com_pergunta_pendente_recusa_e_o_portao_audita_negada(self):
        with self.sem_terminal():
            controlador, _ = self.abrir2()
            self.digitar_nota(controlador, "teste10", "x")
            controlador.recusar_pendente()  # é o que o fechar da janela faz
            self.esperar_livre(controlador)
            self.assertFalse(self.existe("teste10"))
        decisoes = [r.get("decisao") for r in self.auditoria() if r.get("evento") == "decisao"]
        self.assertIn("negada", decisoes)

    def test_prazo_vencido_no_nucleo_nao_cria_nada(self):
        with self.sem_terminal():
            controlador, _ = self.abrir2(prazo=0.3)
            self.assertTrue(controlador.enviar("criar nota teste11"))
            esperar_pergunta(controlador, "pergunta")
            self.assertTrue(controlador.enviar("x"))
            esperar_pergunta(controlador, "pergunta")
            self.assertTrue(controlador.enviar("fim"))
            self.esperar_livre(controlador)  # a autorização expira sozinha
            self.assertFalse(self.existe("teste11"))
            self.assertIn("expirou", t30.texto_da(t30.esvaziar(controlador.saida)))

    def test_pergunta_do_registro_de_experiencia_vai_ao_campo_de_conversa(self):
        with self.sem_terminal():
            controlador, terminal = self.abrir2()
            self.assertTrue(controlador.enviar("registrar experiencia"))
            identificador = esperar_pergunta(controlador, "pergunta")[0]
            self.assertTrue(controlador.responder(identificador, "cancelar"))
            self.esperar_livre(controlador)
        self.assertEqual(terminal.perguntas, [])
        self.assertIn("Registro cancelado; nada foi gravado.",
                      t30.texto_da(t30.esvaziar(controlador.saida)))

    def test_modo_terminal_continua_perguntando_no_terminal(self):
        with self.sem_terminal():
            controlador, terminal = self.abrir2(na_janela=False, respostas=["x", "fim", "sim"])
            self.assertTrue(controlador.enviar("criar nota teste12"))
            self.esperar_livre(controlador)
            self.assertTrue(self.existe("teste12"))
        self.assertEqual(terminal.perguntas[:2], ["> ", "> "])
        self.assertTrue(any("sim" in p for p in terminal.perguntas))
        self.assertTrue(any("🔐 Pedido de autorização" in linha for linha in terminal.saida))
        self.assertEqual([i for i in t30.esvaziar(controlador.saida) if i[0] == "aprovacao"], [])


class CanalDuplo(main.CanalColetor):
    """Canal com os dois ganchos da fase 2, para ver QUEM usa cada um."""

    def __init__(self, respostas):
        super().__init__(respostas)
        self.aprovacoes = []
        self.texto_do_portao = []

    def perguntar_aprovacao(self, prompt=""):
        self.aprovacoes.append(prompt)
        return self._respostas.pop(0)

    def escrever_aprovacao(self, *args, sep=" ", end="\n", **_):
        self.texto_do_portao.append(sep.join(str(parte) for parte in args) + end)


class TestRoteamento(t30.BaseJanela):
    def test_so_o_portao_usa_os_ganchos_da_autorizacao(self):
        os.makedirs("notas", exist_ok=True)
        canal = CanalDuplo(["linha um", "fim", "sim"])
        with self.sem_terminal():
            nucleo = abrir_nucleo(canal)
            with main.usar_canal(canal):
                nucleo._processar("criar nota teste13")
        self.assertTrue(os.path.exists(os.path.join("notas", "teste13.md")))
        # As linhas da nota vão ao campo de conversa; só a autorização vai à janela de autorização.
        self.assertEqual(canal.perguntas, ["> ", "> "])
        self.assertEqual(len(canal.aprovacoes), 1)
        self.assertIn("sim", canal.aprovacoes[0])
        texto_portao = "".join(canal.texto_do_portao)
        self.assertIn("🔐 Pedido de autorização", texto_portao)
        self.assertIn("linha um", texto_portao)  # a simulação inteira
        self.assertNotIn("🔐 Pedido de autorização", canal.texto())  # o portão não escreve pelo canal comum

    def test_canal_sem_os_ganchos_usa_o_caminho_de_antes(self):
        os.makedirs("notas", exist_ok=True)
        canal = main.CanalColetor(["linha um", "fim", "sim"])
        with contextlib.redirect_stdout(io.StringIO()), self.sem_terminal():
            nucleo = abrir_nucleo(canal)
            with main.usar_canal(canal):
                nucleo._processar("criar nota teste14")
        self.assertTrue(os.path.exists(os.path.join("notas", "teste14.md")))
        self.assertEqual(len(canal.perguntas), 3)  # as duas linhas e o "sim" do portão


class TestFidelidade(unittest.TestCase):
    """O texto da janela de autorização é o que o portão escreveria no terminal."""

    def setUp(self):
        import tempfile
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.auditoria = os.path.join(pasta.name, "auditoria.jsonl")
        linhas_longas = "\n".join(f"linha {i}" for i in range(30))
        self.registro = {
            "buscar": Ferramenta("buscar", RISCO_LEITURA_EXTERNA, Mock(return_value="ok"),
                                 simular=Mock(return_value="Mandaria a consulta."), destino="Serviço X"),
            "alterar": Ferramenta(
                "alterar", RISCO_REVERSIVEL,
                Mock(return_value={"recibo": {"caminho": "a.txt", "sha256": "abc"}}),
                simular=Mock(return_value=linhas_longas),
                verificar=Mock(return_value=(True, "confere")),
                reverter=Mock(return_value="a.txt apagado")),
            "apagar": Ferramenta("apagar", RISCO_IRREVERSIVEL, Mock(return_value="apagado"),
                                 simular=Mock(return_value="Apagaria tudo")),
        }

    def executar(self, acao, na_janela):
        """Roda `acao(portao)` e devolve (linhas vistas na pergunta, resposta dada ao portão)."""
        telas = []
        visto = {}
        if na_janela:
            saida = queue.Queue()
            canal = janela.CanalJanela(saida, main.CanalColetor(), True, 20)
            escrever, ler = canal.escrever_aprovacao, canal.perguntar_aprovacao
        else:
            def escrever(*a):
                telas.append(" ".join(map(str, a)))

            def ler(prompt):
                # Cada cenário é UM pedido: tudo o que o portão escreveu até a pergunta, desde o
                # começo da chamada, sem regra de cabeçalho (a janela não pode ter perdido nada).
                visto["linhas"] = [
                    parte for texto in telas for parte in texto.strip("\n").split("\n")]
                return "sim" if "sim" in prompt else ("s" if "s/n" in prompt else FRASE_CONFIRMACAO)
        portao = PortaoAutorizacao(self.registro, ler_terminal=ler, escrever=escrever,
                                   arquivo_auditoria=self.auditoria)
        if not na_janela:
            acao(portao)
            return visto["linhas"]
        fio = threading.Thread(target=acao, args=(portao,), daemon=True)
        fio.start()
        for _ in range(2000):
            pendente = canal.pendente()
            if pendente:
                break
            threading.Event().wait(0.005)
        item = [i for i in t30.esvaziar(saida) if i[0] == "aprovacao"][0]
        canal.responder(item[1], "n")
        fio.join(5)
        return item[2]

    def conferir(self, acao):
        self.assertEqual(self.executar(acao, True), self.executar(acao, False))

    def test_leitura_externa(self):
        self.conferir(lambda p: p.propor("buscar", {"consulta": "fotossíntese"}))

    def test_alteracao_reversivel_com_simulacao_de_30_linhas(self):
        self.conferir(lambda p: p.propor("alterar", {"nome": "a"}, motivo="teste"))

    def test_irreversivel(self):
        self.conferir(lambda p: p.propor("apagar", {"alvo": "x"}))

    def test_desfazer(self):
        def acao(portao):
            # Um recibo da sessão, posto à mão (o desfazer só olha os recibos da memória).
            codigo = autorizacao.hash_acao("alterar", {"nome": "a"})
            portao._recibos[codigo] = ("alterar", {"caminho": "a.txt", "sha256": "abc"})
            portao.desfazer(codigo[:12])
        self.conferir(acao)


def tela_disponivel():
    return t30.tela_disponivel()


class NucleoAutoriza:
    """Núcleo de mentira: escreve um pedido do portão e pergunta pela janela."""

    caixa = {}
    linhas = 3

    def __init__(self, canal):
        self.canal = canal

    def processar(self, texto):
        canal = self.canal
        canal.escrever_aprovacao("\n🔐 Pedido de autorização")
        for i in range(self.linhas):
            canal.escrever_aprovacao(f"  │ linha {i}")
        evento = self.caixa.get("antes")
        if evento is not None:
            evento.wait(20)
        try:
            resposta = canal.perguntar_aprovacao("Digite sim para autorizar: ")
        except EOFError:
            resposta = "EOF"
        self.caixa["resposta"] = resposta
        canal.escrever(f"recebido: {resposta}")
        try:
            canal.perguntar_aprovacao("Outra? ")
        except EOFError:
            self.caixa["segunda"] = "EOF"
        return True


class NucleoPergunta:
    caixa = {}

    def __init__(self, canal):
        self.canal = canal

    def processar(self, texto):
        try:
            self.caixa["resposta"] = self.canal.perguntar("Nome? ")
        except EOFError:
            self.caixa["resposta"] = "EOF"
        self.canal.escrever(f"recebido: {self.caixa['resposta']}")
        return True


@unittest.skipUnless(tela_disponivel(), "sem tela ou sem Tk utilizável")
class TestJanelaTkDeVerdade(unittest.TestCase):
    ARMAR_MS = 250

    def rodar(self, roteiro, nucleo):
        nucleo.caixa.clear()
        controlador = janela.Controlador(
            main.CanalColetor(), criar_nucleo=nucleo, perguntas_na_janela=True, prazo=30)
        registro = {"erro": None, "caixa": nucleo.caixa}

        def ao_iniciar(w):
            def esperar_ate(condicao, depois, tentativas=600):
                def tick(n=tentativas):
                    try:
                        if condicao():
                            depois()
                        elif n <= 0:
                            registro["erro"] = "tempo esgotado"
                            w.raiz.destroy()
                        else:
                            w.raiz.after(10, tick, n - 1)
                    except Exception as erro:  # noqa: BLE001
                        registro["erro"] = repr(erro)
                        w.raiz.destroy()
                tick()
            try:
                roteiro(w, esperar_ate, registro)
            except Exception as erro:  # noqa: BLE001
                registro["erro"] = repr(erro)
                w.raiz.destroy()

        self.addCleanup(gc.collect)  # o Tk só pode ser recolhido no fio que o criou
        janela.abrir_janela(
            controlador, atraso_ms=10, ao_iniciar=ao_iniciar, atraso_armar_ms=self.ARMAR_MS)
        self.assertIsNone(registro["erro"])
        return registro

    def botao_livre(self, w):
        return str(w.enviar["state"]) == "normal"

    def test_o_comando_send_do_tk_e_desligado(self):
        def roteiro(w, esperar_ate, registro):
            registro["send"] = str(w.raiz.tk.call("info", "commands", "send"))
            w.raiz.destroy()
        registro = self.rodar(roteiro, NucleoAutoriza)
        self.assertEqual(registro["send"], "")

    def test_autorizacao_so_liga_com_o_fim_visivel_depois_do_atraso_e_aprova_digitando(self):
        NucleoAutoriza.linhas = 80  # não cabe na caixa: é preciso rolar até o fim

        def roteiro(w, esperar_ate, registro):
            def iniciar():
                w.campo.insert(0, "x")
                w.enviar.invoke()
                esperar_ate(lambda: w.aprovacao() is not None, aberta)

            def aberta():
                ap = w.aprovacao()
                registro["id1"] = ap["id"]
                registro["aberta_com"] = ap["texto"].get("1.0", "end-1c")
                registro["campo_limpo"] = w.campo.get()
                registro["entrada_logo"] = str(ap["entrada"]["state"])
                w.responder_aprovacao()  # Enter antes da hora: nada acontece
                registro["ainda_aberta"] = w.aprovacao() is ap
                w.raiz.after(self.ARMAR_MS * 3, depois_do_atraso)

            def depois_do_atraso():
                ap = w.aprovacao()
                registro["entrada_sem_rolar"] = str(ap["entrada"]["state"])  # fim não visível
                ap["texto"].yview_moveto(1.0)
                esperar_ate(lambda: str(ap["entrada"]["state"]) == "normal", digitar)

            def digitar():
                ap = w.aprovacao()
                ap["entrada"].insert(0, "sim")
                w.responder_aprovacao()
                esperar_ate(lambda: "recebido: sim" in w.tela.get("1.0", "end-1c"), fim)

            def fim():
                outra = w.aprovacao()
                registro["fechada"] = outra is None or outra["id"] != registro["id1"]
                registro["tela"] = w.tela.get("1.0", "end-1c")
                w.raiz.destroy()

            esperar_ate(lambda: self.botao_livre(w), iniciar)

        try:
            registro = self.rodar(roteiro, NucleoAutoriza)
        finally:
            NucleoAutoriza.linhas = 3
        self.assertIn("linha 79", registro["aberta_com"])
        self.assertEqual(registro["entrada_logo"], "disabled")
        self.assertEqual(registro["entrada_sem_rolar"], "disabled")
        self.assertTrue(registro["ainda_aberta"])
        self.assertEqual(registro["caixa"]["resposta"], "sim")
        self.assertTrue(registro["fechada"])
        self.assertIn("Sua resposta ao pedido de autorização: sim", registro["tela"])
        self.assertIn("🔐 Pedido de autorização", registro["tela"])  # também no histórico

    def test_o_foco_so_vai_para_a_autorizacao_quando_o_flavio_parou_de_digitar(self):
        def roteiro(w, esperar_ate, registro):
            def iniciar():
                w.campo.insert(0, "x")
                w.enviar.invoke()
                esperar_ate(lambda: w.aprovacao() is not None, aberta)

            def aberta():
                # Simula "ainda digitando na conversa": a última tecla é sempre agora.
                registro["digitando"] = True

                def manter():
                    if registro["digitando"]:
                        w.estado["ultima_tecla"] = time.monotonic()
                        w.raiz.after(20, manter)
                manter()
                esperar_ate(lambda: w.aprovacao()["liga"], ligada)

            def ligada():
                ap = w.aprovacao()
                registro["foco_enquanto_digita"] = ap["focada"]
                w.raiz.after(self.ARMAR_MS * 3, parou)

            def parou():
                registro["foco_ainda_sem"] = w.aprovacao()["focada"]
                registro["digitando"] = False
                esperar_ate(lambda: w.aprovacao()["focada"], fim)

            def fim():
                registro["focou_depois"] = True
                w.recusar_aprovacao()
                w.raiz.after(100, w.raiz.destroy)

            esperar_ate(lambda: self.botao_livre(w), iniciar)

        registro = self.rodar(roteiro, NucleoAutoriza)
        self.assertFalse(registro["foco_enquanto_digita"])
        self.assertFalse(registro["foco_ainda_sem"])
        self.assertTrue(registro["focou_depois"])

    def test_recusar_entrega_resposta_vazia_e_enter_vazio_tambem(self):
        def roteiro(w, esperar_ate, registro):
            def iniciar():
                w.campo.insert(0, "x")
                w.enviar.invoke()
                esperar_ate(lambda: w.aprovacao() is not None, aberta)

            def aberta():
                registro["id1"] = w.aprovacao()["id"]
                w.recusar_aprovacao()
                esperar_ate(lambda: "resposta" in registro["caixa"], fim)

            def fim():
                outra = w.aprovacao()
                registro["fechada"] = outra is None or outra["id"] != registro["id1"]
                w.raiz.destroy()

            esperar_ate(lambda: self.botao_livre(w), iniciar)

        registro = self.rodar(roteiro, NucleoAutoriza)
        self.assertEqual(registro["caixa"]["resposta"], "")
        self.assertTrue(registro["fechada"])

    def test_o_campo_de_conversa_e_limpo_quando_chega_uma_autorizacao(self):
        def roteiro(w, esperar_ate, registro):
            registro["caixa"]["antes"] = threading.Event()

            def iniciar():
                w.campo.insert(0, "x")
                w.enviar.invoke()  # o núcleo espera o evento antes de perguntar
                w.raiz.after(100, digitando)

            def digitando():
                w.campo.insert(0, "sim")
                registro["antes"] = w.campo.get()
                registro["caixa"]["antes"].set()
                esperar_ate(lambda: w.aprovacao() is not None, chegou)

            def chegou():
                registro["depois"] = w.campo.get()
                w.recusar_aprovacao()
                w.raiz.after(100, w.raiz.destroy)

            esperar_ate(lambda: self.botao_livre(w), iniciar)

        registro = self.rodar(roteiro, NucleoAutoriza)
        self.assertEqual(registro["antes"], "sim")
        self.assertEqual(registro["depois"], "")

    def test_modo_resposta_descarta_a_tecla_cedo_demais_e_depois_responde(self):
        def roteiro(w, esperar_ate, registro):
            def iniciar():
                w.campo.insert(0, "x")
                w.enviar.invoke()
                esperar_ate(lambda: w.pergunta() is not None, chegou)

            def chegou():
                registro["rotulo"] = w.rotulo["text"]
                registro["botao"] = str(w.enviar["text"])
                w.campo.insert(0, "cedo")
                w.enviar.invoke()  # dentro do atraso: descartado
                registro["campo_depois_do_cedo"] = w.campo.get()
                registro["ainda_perguntando"] = w.pergunta() is not None
                w.raiz.after(self.ARMAR_MS * 3, responder)

            def responder():
                w.campo.insert(0, "Ana")
                w.enviar.invoke()
                esperar_ate(lambda: "recebido: Ana" in w.tela.get("1.0", "end-1c"), fim)

            def fim():
                registro["tela"] = w.tela.get("1.0", "end-1c")
                registro["rotulo_final"] = w.rotulo["text"]
                w.raiz.destroy()

            esperar_ate(lambda: self.botao_livre(w), iniciar)

        registro = self.rodar(roteiro, NucleoPergunta)
        self.assertIn("Nome?", registro["rotulo"])
        self.assertEqual(registro["botao"], "Responder")
        self.assertEqual(registro["campo_depois_do_cedo"], "")
        self.assertTrue(registro["ainda_perguntando"])
        self.assertEqual(registro["caixa"]["resposta"], "Ana")
        self.assertIn("Nome? Ana", registro["tela"])
        self.assertEqual(registro["rotulo_final"], "")

    def test_parar_com_autorizacao_aberta_fecha_recusa_e_recusa_as_seguintes(self):
        def roteiro(w, esperar_ate, registro):
            def iniciar():
                w.campo.insert(0, "x")
                w.enviar.invoke()
                esperar_ate(lambda: w.aprovacao() is not None, aberta)

            def aberta():
                registro["id1"] = w.aprovacao()["id"]
                w.parar.invoke()
                esperar_ate(
                    lambda: registro["caixa"].get("segunda") == "EOF" and w.aprovacao() is None,
                    fim)

            def fim():
                outra = w.aprovacao()
                registro["fechada"] = outra is None or outra["id"] != registro["id1"]
                registro["tela"] = w.tela.get("1.0", "end-1c")
                w.raiz.destroy()

            esperar_ate(lambda: self.botao_livre(w), iniciar)

        registro = self.rodar(roteiro, NucleoAutoriza)
        self.assertEqual(registro["caixa"]["resposta"], "EOF")
        self.assertTrue(registro["fechada"])
        self.assertIn("Parei. Recusei o pedido que esperava", registro["tela"])

    def test_fechar_com_autorizacao_aberta_recusa_a_pergunta(self):
        def roteiro(w, esperar_ate, registro):
            def iniciar():
                w.campo.insert(0, "x")
                w.enviar.invoke()
                esperar_ate(lambda: w.aprovacao() is not None, aberta)

            def aberta():
                w.pedir_fechar()  # 1º pedido: recusa a pergunta e avisa
                esperar_ate(lambda: registro["caixa"].get("resposta") == "EOF", fim)

            def fim():
                registro["tela"] = w.tela.get("1.0", "end-1c")
                w.raiz.destroy()

            esperar_ate(lambda: self.botao_livre(w), iniciar)

        registro = self.rodar(roteiro, NucleoAutoriza)
        self.assertEqual(registro["caixa"]["resposta"], "EOF")


if __name__ == "__main__":
    unittest.main()
