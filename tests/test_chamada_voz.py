"""Chamar o QUANTUM pela voz (`chamada_voz.py` e o botão "Chamar pela voz" da `janela.py`). Sem microfone, sem modelo de
som e sem rede: o detector, a escuta e o relógio são de mentira."""

import ast
import inspect
import re
import tempfile
import unittest
from pathlib import Path

import chamada_voz
import janela
import main
import voz
from tests.test_t30_janela import tela_disponivel
from tests.test_voz import MicrofoneFalso, NucleoFalado, OuvinteFalso, ReconhecedorFalso, Relogio

RAIZ = Path(__file__).resolve().parent.parent
SOM = b"\x01\x00" * 1600


class TestTirarChamada(unittest.TestCase):
    def test_o_que_o_reconhecedor_escreve_no_lugar_de_quantum(self):
        for ouvido, pedido in {
            "Ei, Quantum.": "", "E, quanto.": "", "E quanto um.": "",
            "E, quanto, abra a calculadora.": "Abra a calculadora.",
            "E quanto um abra a calculadora.": "Abra a calculadora.",
            "E, quantum, que horas são?": "Que horas são?",
            "Ei, Quântum! Áudio": "Áudio",
            "Quanto um toque uma música?": "Toque uma música?", "Requantum": "", "EÉ quanto que horas são.": "Que horas são.",
        }.items():
            self.assertEqual(chamada_voz.tirar_chamada(ouvido), pedido, ouvido)

    def test_frase_que_nao_comeca_pela_chamada_nao_vale(self):
        for frase in ("", None, "Quantos anos você tem?", "A física quântica estuda a energia.", "Enquanto isso, espere", "Ei, tudo bem?",
                      "Eu vi que quanto mais cedo melhor", "O quantum é a menor quantidade"):
            self.assertIsNone(chamada_voz.tirar_chamada(frase), frase)


class DetectorFalso:
    """Ouve a chamada no bloco de número `quando`."""

    def __init__(self, quando=None):
        self.quando, self.blocos, self.esqueceu = quando, 0, 0

    def receber(self, _bloco):
        self.blocos += 1
        return self.blocos == self.quando

    def esquecer(self):
        self.esqueceu += 1


class TestVigia(unittest.TestCase):
    def montar(self, detector, **mic):
        self.relogio = Relogio()
        self.mic = MicrofoneFalso(self.relogio, **mic)
        self.avisos = []
        self.vigia = chamada_voz.Vigia(self.avisar, lambda: detector, self.mic, self.relogio)
        self.vigia.permitir(True)
        self.ao_avisar = lambda tipo, valor: None
        return self.vigia

    def avisar(self, vigia, tipo, valor):
        self.assertIs(vigia, self.vigia)
        self.avisos.append((tipo, valor))
        self.ao_avisar(tipo, valor)

    def rodar(self):
        self.vigia.ligar()
        self.vigia.aguardar_fim(10)
        self.assertFalse(self.vigia.vivo(), "a espera não terminou")

    def test_entrega_o_microfone_aberto_com_o_comeco_da_frase(self):
        vigia = self.montar(DetectorFalso(quando=40))
        self.ao_avisar = lambda tipo, valor: tipo == "chamou" and vigia.desligar()
        self.rodar()
        entregue = dict(self.avisos)["chamou"]
        self.assertEqual((self.mic.abertos, self.mic.fechados), (1, 0))
        lidos = self.mic.lidos
        for _ in range(chamada_voz.GUARDAR_BLOCOS):
            entregue.ler(0.1)
        self.assertEqual(self.mic.lidos, lidos)  # os guardados primeiro
        entregue.ler(0.1)
        self.assertEqual(self.mic.lidos, lidos + 1)
        entregue.fechar()
        self.assertEqual(self.mic.fechados, 1)

    def test_depois_da_chamada_so_volta_a_ouvir_quando_a_janela_deixa(self):
        detector = DetectorFalso(quando=3)
        vigia = self.montar(detector)
        self.ao_avisar = lambda tipo, valor: (tipo, valor) == ("estado", "") and vigia.desligar()
        self.rodar()
        self.assertEqual(detector.blocos, 3)
        self.assertEqual(self.mic.abertos, 1)

    def test_sem_permissao_o_microfone_nem_abre(self):
        vigia = self.montar(DetectorFalso())
        vigia.permitir(False)
        self.ao_avisar = lambda tipo, valor: tipo == "estado" and vigia.desligar()
        self.rodar()
        self.assertEqual(self.mic.abertos, 0)
        self.assertEqual(self.avisos, [("estado", ""), ("fim", "")])

    def test_desligar_solta_o_microfone_e_nao_entrega_mais_nada(self):
        detector = DetectorFalso(quando=5)
        vigia = self.montar(detector, ao_ler=lambda mic: mic.lidos == 5 and self.vigia.desligar())
        self.rodar()
        self.assertEqual((self.mic.abertos, self.mic.fechados), (1, 1))
        self.assertNotIn("chamou", dict(self.avisos))
        self.assertFalse(vigia.vivo())

    def test_microfone_que_some_e_tentado_de_novo_com_aviso(self):
        vigia = self.montar(DetectorFalso(), bloco=None, passo=1.0)
        antes, chamada_voz.TENTAR_DE_NOVO_S = chamada_voz.TENTAR_DE_NOVO_S, 0
        self.addCleanup(setattr, chamada_voz, "TENTAR_DE_NOVO_S", antes)
        self.ao_avisar = lambda tipo, valor: self.mic.abertos == 3 and vigia.desligar()
        self.rodar()
        self.assertEqual(self.mic.abertos, self.mic.fechados)
        self.assertIn(("estado", chamada_voz.SEM_MICROFONE), self.avisos)

    def test_microfone_mudo_tem_aviso(self):
        vigia = self.montar(DetectorFalso(), bloco=b"\x00\x00" * 1600)
        self.ao_avisar = lambda tipo, valor: valor == chamada_voz.MUDO and vigia.desligar()
        self.rodar()
        self.assertIn(("estado", chamada_voz.MUDO), self.avisos)

    def test_sem_os_arquivos_termina_com_o_motivo(self):
        self.montar(None)
        self.vigia._criar_detector = lambda: chamada_voz.Detector(tempfile.gettempdir())
        self.rodar()
        self.assertEqual(self.avisos, [("fim", voz.MSG_FALTA)])

    def test_a_escuta_do_pedido_usa_e_fecha_o_microfone_entregue(self):
        relogio = Relogio()
        mic = MicrofoneFalso(relogio)
        frases = []
        ouvinte = voz.Ouvinte(lambda o, tipo, texto: tipo == "frase" and (frases.append(texto), o.desligar()),
                              lambda: ReconhecedorFalso([(True, []), (False, ["Ei, Quantum."])]),
                              lambda: self.fail("abriu outro microfone"), relogio,
                              microfone=mic(), silencio_s=10)
        ouvinte.permitir(True)
        ouvinte.ligar()
        ouvinte.aguardar_fim(10)
        self.assertEqual((frases, mic.abertos, mic.fechados), (["Ei, Quantum."], 1, 1))

    def test_se_o_reconhecedor_nao_abre_o_microfone_entregue_e_fechado(self):
        def falha():
            raise voz.ErroVoz(voz.MSG_FALTA)
        relogio = Relogio()
        mic = MicrofoneFalso(relogio)
        ouvinte = voz.Ouvinte(lambda *_: None, falha, relogio=relogio, microfone=mic())
        ouvinte.ligar()
        ouvinte.aguardar_fim(10)
        self.assertEqual(mic.fechados, 1)


class TestCodigoDaChamada(unittest.TestCase):
    def test_nao_usa_rede_nao_grava_e_nao_conhece_o_portao(self):
        arvore = ast.parse(inspect.getsource(chamada_voz))
        importados = set()
        for no in ast.walk(arvore):
            if isinstance(no, ast.Import):
                importados |= {a.name for a in no.names}
            elif isinstance(no, ast.ImportFrom):
                importados.add(no.module)
        self.assertEqual(importados, {"base64", "collections", "hashlib", "json", "os", "re", "threading", "time", "voz",
                                      "comandos", "numpy", "onnxruntime"})
        abre = [no for no in ast.walk(arvore) if isinstance(no, ast.Call) and getattr(no.func, "id", "") == "open"]
        self.assertEqual([a.args[1].value for a in abre], ["rb"])

    def test_so_o_clique_liga_a_chamada(self):
        """Nenhuma função do código chama `ligar_chamada`; ela só é entregue ao botão."""
        arvore = ast.parse(inspect.getsource(janela))
        usos = [no for no in ast.walk(arvore) if isinstance(no, ast.Name) and no.id == "ligar_chamada"]
        self.assertEqual(len(usos), 1)
        self.assertIn("botao_chamar.config(command=ligar_chamada)", inspect.getsource(janela))


class VigiaFalso:
    ultimo = None
    preso = False

    def __init__(self, avisar):
        self.avisar, self.ligado, self.pode = avisar, False, None
        VigiaFalso.ultimo = self

    def ligar(self):
        self.ligado = True

    def desligar(self):
        self.ligado = False

    def permitir(self, pode):
        self.pode = pode

    def vivo(self):
        return self.preso

    def aguardar_fim(self, prazo):
        self.esperou = prazo

    def chamou(self):
        self.microfone = MicrofoneFalso(Relogio())
        self.avisar(self, "chamou", self.microfone())


@unittest.skipUnless(tela_disponivel(), "sem tela ou sem Tk utilizável")
class TestBotaoChamar(unittest.TestCase):
    def rodar(self, roteiro, modo="local", na_janela=True):
        """`roteiro(w)` é um gerador: cada `yield condição` espera a condição valer."""
        import gc

        self.addCleanup(gc.collect)
        NucleoFalado.modo, NucleoFalado.recebidos, OuvinteFalso.ultimo, VigiaFalso.ultimo = modo, [], None, None
        controlador = janela.Controlador(main.CanalColetor(), criar_nucleo=NucleoFalado, perguntas_na_janela=na_janela,
                                         prazo=30)
        falha = []

        def ao_iniciar(w):
            passos = roteiro(w)

            def seguir(condicao=lambda: not controlador.ocupado, restam=500):
                try:
                    if not condicao():
                        if not restam:
                            raise AssertionError("tempo esgotado")
                        w.raiz.after(10, seguir, condicao, restam - 1)
                        return
                    proxima = next(passos)
                except StopIteration:
                    w.raiz.destroy()
                except BaseException as erro:  # noqa: BLE001
                    falha.append(erro)
                    w.raiz.destroy()
                else:
                    w.raiz.after(10, seguir, proxima)
            seguir()

        janela.abrir_janela(controlador, atraso_ms=10, ao_iniciar=ao_iniciar, atraso_armar_ms=200,
                            criar_ouvinte=OuvinteFalso, criar_vigia=VigiaFalso)
        if falha:
            raise falha[0]

    def ligar(self, w):
        w.chamar.invoke()
        return VigiaFalso.ultimo

    def test_vem_desligada_e_a_placa_aparece_enquanto_ouve(self):
        def roteiro(w):
            self.assertIsNone(VigiaFalso.ultimo)
            self.assertEqual(w.placa.state(), "withdrawn")
            v = self.ligar(w)
            self.assertTrue(v.ligado)
            v.avisar(v, "estado", chamada_voz.ESPERANDO)
            yield lambda: w.placa.state() == "normal"
            self.assertIn("Ei, Quantum", w.rotulo_placa["text"])
            v.avisar(v, "estado", "")
            yield lambda: w.placa.state() == "withdrawn"
            v.avisar(v, "estado", chamada_voz.ESPERANDO)
            yield lambda: w.placa.state() == "normal"
            w.botao_placa.invoke()
            self.assertFalse(v.ligado)
            self.assertEqual(w.placa.state(), "withdrawn")
            self.assertEqual(w.chamar["text"], janela.CHAMAR_DESLIGADO)
        self.rodar(roteiro)

    def test_chamada_com_a_janela_minimizada_traz_a_janela_e_faz_o_pedido(self):
        def roteiro(w):
            v = self.ligar(w)
            w.raiz.iconify()
            yield lambda: w.raiz.state() == "iconic" and v.pode
            v.chamou()
            yield lambda: OuvinteFalso.ultimo is not None and OuvinteFalso.ultimo.pode
            o = OuvinteFalso.ultimo
            self.assertEqual(o.silencio_s, janela.ESPERA_DO_PEDIDO_S)
            self.assertFalse(v.pode)
            self.assertEqual(w.raiz.state(), "iconic")  # só aparece depois de a frase confirmar
            o.disse("E quanto um, que horas são?")
            yield lambda: NucleoFalado.recebidos == ["Que horas são?"]
            self.assertNotEqual(w.raiz.state(), "iconic")
            self.assertFalse(o.ligado)
            yield lambda: v.pode  # um pedido por chamada: volta a esperar
        self.rodar(roteiro)

    def test_engano_do_detector_nao_mostra_nem_envia_nada(self):
        def roteiro(w):
            v = self.ligar(w)
            w.raiz.iconify()
            yield lambda: w.raiz.state() == "iconic" and v.pode
            antes = w.tela.get("1.0", "end")
            v.chamou()
            yield lambda: OuvinteFalso.ultimo is not None and OuvinteFalso.ultimo.pode
            OuvinteFalso.ultimo.disse("Senha do banco é segredo.")
            yield lambda: v.pode
            self.assertEqual(w.raiz.state(), "iconic")
            self.assertEqual(w.tela.get("1.0", "end"), antes)
            self.assertEqual((NucleoFalado.recebidos, w.campo.get()), ([], ""))
        self.rodar(roteiro)

    def test_so_a_chamada_abre_a_janela_e_espera_um_pedido(self):
        def roteiro(w):
            v = self.ligar(w)
            yield lambda: v.pode
            v.chamou()
            yield lambda: OuvinteFalso.ultimo is not None and OuvinteFalso.ultimo.pode
            o = OuvinteFalso.ultimo
            o.disse("Ei, Quantum.")
            yield lambda: "Pode falar" in w.tela.get("1.0", "end")
            self.assertTrue(o.ligado)
            o.disse("Sistema.")
            yield lambda: NucleoFalado.recebidos == ["sistema"]
            self.assertFalse(o.ligado)
        self.rodar(roteiro)

    def test_chamada_que_ninguem_continua_volta_a_esperar_em_silencio(self):
        def roteiro(w):
            v = self.ligar(w)
            yield lambda: v.pode
            v.chamou()
            yield lambda: OuvinteFalso.ultimo is not None and OuvinteFalso.ultimo.pode
            o = OuvinteFalso.ultimo
            o.avisar(o, "fim", voz.MSG_SILENCIO)
            yield lambda: v.pode
            self.assertNotIn(voz.MSG_SILENCIO, w.tela.get("1.0", "end"))
        self.rodar(roteiro)

    def test_fora_do_modo_local_o_pedido_espera_o_clique(self):
        def roteiro(w):
            v = self.ligar(w)
            yield lambda: v.pode
            v.chamou()
            yield lambda: OuvinteFalso.ultimo is not None and OuvinteFalso.ultimo.pode
            OuvinteFalso.ultimo.disse("Ei, Quantum, que horas são?")
            yield lambda: w.campo.get() == "Que horas são?"
            self.assertEqual(NucleoFalado.recebidos, [])
        self.rodar(roteiro, modo="nuvem")

    def test_com_pergunta_esperando_nao_ouve_e_fecha_o_microfone_atrasado(self):
        def roteiro(w):
            v = self.ligar(w)
            yield lambda: v.pode
            w.campo.insert(0, "perguntar")
            w.enviar.invoke()
            yield lambda: w.pergunta() is not None
            yield lambda: not v.pode
            v.chamou()
            yield lambda: v.microfone.fechados == 1
            self.assertIsNone(OuvinteFalso.ultimo)
        self.rodar(roteiro)

    def test_botao_falar_e_chamada_nunca_ouvem_juntos(self):
        def roteiro(w):
            v = self.ligar(w)
            yield lambda: v.pode
            w.falar.invoke()
            yield lambda: not v.pode
            w.falar.invoke()
            yield lambda: v.pode
        self.rodar(roteiro)

    def test_parar_tudo_e_fechar_desligam_a_chamada(self):
        def roteiro(w):
            v = self.ligar(w)
            yield lambda: v.pode
            w.parar.invoke()
            self.assertFalse(v.ligado)
            yield lambda: "parar" in NucleoFalado.recebidos
            self.segundo = self.ligar(w)
            self.assertTrue(self.segundo.ligado)
        self.rodar(roteiro)
        self.assertFalse(self.segundo.ligado)
        self.assertEqual(self.segundo.esperou, 2)

    def test_chamada_que_chega_com_a_janela_fechando_solta_o_microfone(self):
        def roteiro(w):
            self.v = self.ligar(w)
            yield lambda: self.v.pode
            self.v.chamou()  # na fila; a janela é destruída antes de tratar
        self.rodar(roteiro)
        self.assertEqual(self.v.microfone.fechados, 1)

    def test_na_fase_1_nao_ha_botao(self):
        def roteiro(w):
            self.assertFalse(w.chamar.winfo_manager())
            yield lambda: True
        self.rodar(roteiro, na_janela=False)


if __name__ == "__main__":
    unittest.main()
