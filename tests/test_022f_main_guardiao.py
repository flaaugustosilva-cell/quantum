"""Testes da 02.2f: o `main` usa a porta do guardião (D8), sem voltar sozinho para a PortaLocal. Sem rede."""

import ast
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import main
import porta_acao
import porta_guardiao as PG

RAIZ = Path(__file__).resolve().parent.parent


class TestMainUsaOGuardiao(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.auditoria = os.path.join(self._tmp.name, "auditoria.jsonl")
        troca = patch.object(PG, "PORTA_DOS_TESTES", None)     # como no programa de verdade
        troca.start()
        self.addCleanup(troca.stop)
        self.saida = []
        escrita = patch.object(main, "escrever", lambda *a, **k: self.saida.append(" ".join(map(str, a))))
        escrita.start()
        self.addCleanup(escrita.stop)

    def montar(self, conectado):
        with patch.object(PG.PortaGuardiao, "conectar", lambda self: conectado):
            return main._montar_porta({}, ler_terminal=lambda p: "s", arquivo_auditoria=self.auditoria,
                                      riscos_esperados=None)

    def test_sem_a_troca_dos_testes_a_porta_e_a_do_guardiao(self):
        porta = self.montar(True)
        self.assertIsInstance(porta, PG.PortaGuardiao)
        self.assertTrue(any("Guardião conectado" in s for s in self.saida))

    def test_sem_guardiao_avisa_e_nao_volta_para_a_porta_local(self):
        porta = self.montar(False)
        self.assertIsInstance(porta, PG.PortaGuardiao)
        self.assertNotIsInstance(porta, porta_acao.PortaLocal)
        self.assertIn(PG.AVISO_SEM_GUARDIAO, self.saida)

    def test_ler_terminal_do_main_nunca_aprova_na_porta_do_guardiao(self):
        # O s/n do terminal do agente não é usado: a resposta tem de vir do guardião.
        from autorizacao import Ferramenta
        lidas = []
        registro = {"consultar_teste": Ferramenta(
            nome="consultar_teste", risco="leitura_externa", executar=lambda termo: lidas.append(termo),
            simular=lambda termo: "enviaria", destino="Teste")}
        with patch.object(PG.PortaGuardiao, "conectar", lambda self: False):
            porta = main._montar_porta(registro, ler_terminal=lambda p: "s", arquivo_auditoria=self.auditoria,
                                      riscos_esperados=None)
        porta._pasta = self._tmp.name                       # nenhum guardião (sem chave) nesta pasta
        self.assertEqual(porta.propor("consultar_teste", {"termo": "x"})["decisao"], "negada")
        self.assertEqual(lidas, [])

    def test_freio_cancela_o_envio_a_nuvem_sem_derrubar_o_main(self):
        porta = self.montar(False)
        porta._pasta = self._tmp.name
        porta.acionar_freio()
        self.assertFalse(main._auditoria_nuvem_disponivel(porta, "plano_b", "groq", "a" * 64, "m"))


class TestTrocaSoNosTestes(unittest.TestCase):
    def _arquivos_de_producao(self):
        return [c for pasta in (RAIZ, RAIZ / "guardiao", RAIZ / "ferramentas", RAIZ / "universidade")
                for c in pasta.rglob("*.py") if pasta != RAIZ or c.parent == RAIZ
                if "tests" not in c.relative_to(RAIZ).parts and "node_modules" not in c.parts]

    def test_nenhum_arquivo_fora_de_tests_troca_a_porta(self):
        achados = []
        for caminho in self._arquivos_de_producao():
            texto = caminho.read_text(encoding="utf-8-sig")
            arvore = ast.parse(texto)
            for no in ast.walk(arvore):
                if isinstance(no, ast.Constant) and no.value == "PORTA_DOS_TESTES":
                    achados.append((caminho.name, "texto"))          # setattr, vars()[...], globals()[...]
                if isinstance(no, ast.Attribute) and no.attr == "PORTA_DOS_TESTES" and isinstance(no.ctx, ast.Store):
                    achados.append((caminho.name, "atribuicao"))
                if isinstance(no, (ast.Import, ast.ImportFrom)):
                    nomes = [a.name for a in no.names] if isinstance(no, ast.Import) else [no.module or ""]
                    if any(n == "tests" or n.startswith("tests.") for n in nomes):
                        achados.append((caminho.name, "importa tests"))
            if caminho.name == "porta_guardiao.py" and caminho.parent == RAIZ:
                atribuicoes = [n for n in ast.walk(arvore) if isinstance(n, ast.Name) and n.id == "PORTA_DOS_TESTES"
                               and isinstance(n.ctx, ast.Store)]
                self.assertEqual(len(atribuicoes), 1)
                self.assertIn("\nPORTA_DOS_TESTES = None\n", texto)
            elif "PORTA_DOS_TESTES" in texto and caminho.name != "main.py":
                achados.append((caminho.name, "cita"))
        self.assertEqual(achados, [])

    def test_main_so_le_a_troca(self):
        arvore = ast.parse((RAIZ / "main.py").read_text(encoding="utf-8-sig"))
        usos = [n for n in ast.walk(arvore) if isinstance(n, ast.Attribute) and n.attr == "PORTA_DOS_TESTES"]
        self.assertEqual(len(usos), 1)
        self.assertIsInstance(usos[0].ctx, ast.Load)

    def test_main_passa_interrupcao_e_saida_da_janela_para_a_porta(self):
        arvore = ast.parse((RAIZ / "main.py").read_text(encoding="utf-8-sig"))
        chamadas = [n for n in ast.walk(arvore) if isinstance(n, ast.Call)
                    and getattr(n.func, "id", None) == "_montar_porta"]
        self.assertEqual(len(chamadas), 1)
        nomes = {k.arg for k in chamadas[0].keywords}
        self.assertLessEqual({"ao_interromper", "escrever_portao", "ler_terminal", "arquivo_auditoria"}, nomes)

    def test_montar_porta_entrega_a_interrupcao_e_a_saida(self):
        avisos, saida = [], []
        with patch.object(PG, "PORTA_DOS_TESTES", None), \
                patch.object(PG.PortaGuardiao, "conectar", lambda self: False), \
                patch.object(main, "escrever", lambda *a, **k: None):
            porta = main._montar_porta({}, ler_terminal=None, arquivo_auditoria="x", riscos_esperados=None,
                                       escrever_portao=saida.append, ao_interromper=lambda: avisos.append(1))
        porta._ao_interromper()
        porta._mostrar("oi")
        self.assertEqual((avisos, saida), ([1], ["oi"]))

    def test_main_nao_monta_porta_local(self):
        arvore = ast.parse((RAIZ / "main.py").read_text(encoding="utf-8"))
        nomes = {n.id for n in ast.walk(arvore) if isinstance(n, ast.Name)}
        nomes |= {n.attr for n in ast.walk(arvore) if isinstance(n, ast.Attribute)}
        self.assertNotIn("PortaLocal", nomes)


class TestJanela(unittest.TestCase):
    def test_parar_da_janela_aciona_o_freio_da_porta_na_hora(self):
        import janela

        class Porta:
            freios = 0

            def acionar_freio(self):
                Porta.freios += 1

        class Nucleo:
            portao = Porta()
        controlador = janela.Controlador.__new__(janela.Controlador)
        controlador.nucleo = Nucleo()
        recusas = []
        controlador.canal = type("C", (), {"recusar_pendente": lambda self, tudo=False: recusas.append(tudo)})()
        import queue
        import threading
        controlador._trava = threading.Lock()
        controlador._pendentes = 0
        controlador._entrada = queue.Queue()
        controlador.parar()
        self.assertEqual(Porta.freios, 1)
        self.assertEqual(recusas, [True])
        self.assertEqual(controlador._entrada.get_nowait(), "parar")


class TestInterrupcao(unittest.TestCase):
    def test_ctrl_c_esperando_o_guardiao_avisa_o_main(self):
        avisos = []
        porta = PG.PortaGuardiao({}, endereco="x", pasta=tempfile.gettempdir(),
                                 ao_interromper=lambda: avisos.append(1))

        class Canal:
            vivo = True

            def _esperar(self, chave):
                return object()

            def enviar(self, *a, **k):
                pass

            def aguardar(self, *a):
                raise KeyboardInterrupt

            def desistir(self, chave):
                pass

            def fechar(self):
                self.vivo = False
        porta._canal = Canal()
        with self.assertRaises(KeyboardInterrupt):
            porta._aprovar_no_guardiao("Executar? (s/n): ")
        self.assertEqual(avisos, [1])


if __name__ == "__main__":
    unittest.main()
