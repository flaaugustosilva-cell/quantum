"""Chamar o QUANTUM pela voz (`chamada_voz.py` e o botão "Chamar pela voz" da `janela.py`). Sem microfone, sem modelo de
som e sem rede: o detector, a escuta e o relógio são de mentira."""

import ast
import inspect
import os
import re
import tempfile
import threading
import unittest
import unittest.mock
from pathlib import Path

import chamada_voz
import escuta_lembrada
import janela
import main
import voz
from tests.test_t30_janela import tela_disponivel
from tests.test_voz import FalanteFalso, MicrofoneFalso, NucleoFalado, OuvinteFalso, ReconhecedorFalso, Relogio

RAIZ = Path(__file__).resolve().parent.parent
SOM = b"\x01\x00" * 1600


class TestTirarChamada(unittest.TestCase):
    def test_o_que_o_reconhecedor_escreve_no_lugar_de_quantum(self):
        for ouvido, pedido in {
            "Quantum.": "", "Quanto.": "", "Quanto um.": "", "Quantung": "", "Quandom": "", "Quando um": "",
            "Quantum, que horas são?": "Que horas são?", "Quanto, abra a calculadora.": "Abra a calculadora.",
            "Quanto um toque uma música?": "Toque uma música?", "Quântum! Áudio": "Áudio",
            "Quantum, a aula começou?": "A aula começou?",
            "Ei, Quantum, que horas são?": "Que horas são?", "E quanto um abra a calculadora.": "Abra a calculadora.",
        }.items():
            self.assertEqual(chamada_voz.tirar_chamada(ouvido), pedido, ouvido)

    def test_frase_que_nao_comeca_pela_chamada_nao_vale(self):
        for frase in ("", None, "Quantos anos você tem?", "Quantas aulas faltam?", "Quanto custa isso?",
                      "Quanto é doze vezes quinze?", "Quanto tempo falta?", "Quanto você ganha?", "Quando você vem?", "Enquanto isso, espere",
                      "A física quântica estuda a energia.", "Física quântica", "Quântica.", "Quântico", "Quantidade de movimento",
                      "O Quantum abriu.", "Eu abri o Quantum agora", "O quantum é a menor quantidade", "Um quantum de luz",
                      "Ei, tudo bem?", "Eu vi que quanto mais cedo melhor", "Cantando no chuveiro"):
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
                              microfone=chamada_voz.MicrofoneEmCurso([], mic()), silencio_s=10)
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


    def test_desligar_solta_o_microfone_sem_esperar_o_reconhecedor_carregar(self):
        carregou = threading.Event()
        self.addCleanup(carregou.set)
        mic = MicrofoneFalso(Relogio())
        aberto = chamada_voz.MicrofoneEmCurso([], mic())
        ouvinte = voz.Ouvinte(lambda *_: None, lambda: carregou.wait(10) and ReconhecedorFalso(), microfone=aberto)
        ouvinte.ligar()
        ouvinte.desligar()
        self.assertEqual(mic.fechados, 1)
        carregou.set()
        ouvinte.aguardar_fim(10)
        self.assertEqual(mic.fechados, 1)

    def test_ruido_continuo_nao_estica_a_escuta_do_pedido(self):
        relogio = Relogio()
        mic = MicrofoneFalso(relogio)
        fim = []
        ouvinte = voz.Ouvinte(lambda o, tipo, texto: tipo == "fim" and fim.append(texto),
                              lambda: ReconhecedorFalso([(True, [])] * 5000), relogio=relogio,
                              microfone=mic(), silencio_s=10, total_s=40)
        ouvinte.permitir(True)
        ouvinte.ligar()
        ouvinte.aguardar_fim(10)
        self.assertEqual((fim, mic.fechados), ([voz.MSG_SILENCIO], 1))
        self.assertLess(relogio.agora, 41)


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

    def test_so_o_clique_ou_a_escolha_lembrada_liga_a_chamada(self):
        """`ligar_chamada` é entregue ao botão e usada uma vez ao abrir, se o Flavio a deixou ligada."""
        arvore = ast.parse(inspect.getsource(janela))
        usos = [no for no in ast.walk(arvore) if isinstance(no, ast.Name) and no.id == "ligar_chamada"]
        self.assertEqual(len(usos), 2)
        self.assertIn("botao_chamar.config(command=ligar_chamada)", inspect.getsource(janela))
        self.assertIn("escuta_lembrada.ficou_ligada():\n        try:\n            ligar_chamada(voltando=True)", inspect.getsource(janela))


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

    def tratada(self):
        self.tratadas = getattr(self, "tratadas", 0) + 1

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
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        arquivo = unittest.mock.patch.object(escuta_lembrada, "ARQUIVO_ESCUTA", os.path.join(pasta.name, "escuta.txt"))
        arquivo.start()
        self.addCleanup(arquivo.stop)

    def rodar(self, roteiro, modo="local", na_janela=True, criar_ouvinte=OuvinteFalso, parado=False):
        """`roteiro(w)` é um gerador: cada `yield condição` espera a condição valer."""
        import gc

        self.addCleanup(gc.collect)
        FalanteFalso.ditos, FalanteFalso.na_hora, FalanteFalso.ultimo = [], True, None
        NucleoFalado.modo, NucleoFalado.recebidos, OuvinteFalso.ultimo, VigiaFalso.ultimo = modo, [], None, None
        controlador = janela.Controlador(main.CanalColetor(), criar_nucleo=NucleoFalado, perguntas_na_janela=na_janela,
                                         prazo=30)
        if parado:
            controlador.parado_ha_muito = lambda: True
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
                            criar_ouvinte=criar_ouvinte, criar_vigia=VigiaFalso, criar_falante=FalanteFalso, travada=lambda: False, sempre=parado)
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
            self.assertIn("Quantum", w.rotulo_placa["text"])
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
            yield lambda: FalanteFalso.ditos and o.pode  # respondeu e volta a ouvir, sem repetir a chamada
            self.assertFalse(v.pode)
            o.disse("Quantum, sistema.")
            yield lambda: NucleoFalado.recebidos == ["Que horas são?", "sistema"] and o.pode
            o.avisar(o, "fim", voz.MSG_SILENCIO)
            yield lambda: v.pode  # ninguém continuou: volta a esperar a chamada
            self.assertFalse(o.ligado)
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
            o.disse("Quantum.")
            yield lambda: "Pode falar" in w.tela.get("1.0", "end")
            self.assertEqual(FalanteFalso.ditos, ["Pode falar."])
            self.assertTrue(o.ligado)
            yield lambda: o.pode
            o.disse("Sistema.")
            yield lambda: NucleoFalado.recebidos == ["sistema"] and o.pode
            o.disse("Obrigado.")
            yield lambda: v.pode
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
            OuvinteFalso.ultimo.disse("Quantum, que horas são?")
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

    def chamar(self, v):
        v.chamou()
        return lambda: OuvinteFalso.ultimo is not None and OuvinteFalso.ultimo.pode

    def test_depois_de_60_min_a_conversa_antiga_some_e_o_pedido_fica(self):
        def roteiro(w):
            w.raiz.deiconify()
            yield lambda: w.raiz.state() != "iconic"
            w.raiz.iconify()
            v = self.ligar(w)
            w.mostrar("assunto particular\n")
            yield lambda: w.raiz.state() == "iconic" and v.pode
            yield self.chamar(v)
            OuvinteFalso.ultimo.disse("Quantum, que horas são?")
            yield lambda: w.raiz.state() != "iconic" and w.campo.get() == "Que horas são?"
            for _ in range(20):
                yield lambda: True
            self.assertEqual(w.campo.get(), "Que horas são?")
            texto = w.tela.get("1.0", "end")
            self.assertNotIn("assunto particular", texto)
            self.assertIn("A frase está no campo", texto)
        self.rodar(roteiro, modo="nuvem", parado=True)

    def test_pedir_por_voz_para_desligar_o_microfone_desliga_a_espera(self):
        def roteiro(w):
            v = self.ligar(w)
            yield lambda: v.pode
            yield self.chamar(v)
            OuvinteFalso.ultimo.disse("Quantum, desligar o microfone.")
            yield lambda: not v.ligado
            self.assertIn("O microfone está desligado", w.tela.get("1.0", "end"))
        self.rodar(roteiro)

    def test_parar_de_ouvir_avisa_que_a_espera_continua(self):
        def roteiro(w):
            v = self.ligar(w)
            w.falar.invoke()
            w.falar.invoke()
            self.assertTrue(v.ligado)
            self.assertIn("continua ligada", w.tela.get("1.0", "end"))
            yield lambda: True
        self.rodar(roteiro)

    def test_frase_falada_nao_vira_o_texto_de_um_item_do_menu(self):
        item = next(i for _, itens in janela.botoes_janela.MENU for i in itens if i.pergunta)

        def roteiro(w):
            v = self.ligar(w)
            w.escolher_item(item)
            self.assertIs(w.estado["montando"], item)
            yield lambda: v.pode
            yield self.chamar(v)
            OuvinteFalso.ultimo.disse("Quantum, que horas são?")
            yield lambda: w.campo.get() == "Que horas são?"
            self.assertIsNone(w.estado["montando"])
        self.rodar(roteiro, modo="nuvem")

    def test_se_a_escuta_nao_comeca_o_microfone_e_solto_e_a_espera_volta(self):
        class NaoLiga(OuvinteFalso):
            def ligar(self):
                raise RuntimeError("sem fio novo")

        def roteiro(w):
            v = self.ligar(w)
            yield lambda: v.pode
            v.chamou()
            yield lambda: v.microfone.fechados == 1
            self.assertIsNone(w.estado["chamado"])
            self.assertIsNone(w.estado["ouvinte"])
            self.assertEqual(v.tratadas, 1)
            yield lambda: v.pode
        self.rodar(roteiro, criar_ouvinte=NaoLiga)

    def test_reconhecedor_que_nao_abre_desliga_a_espera_e_mostra_a_janela(self):
        def roteiro(w):
            v = self.ligar(w)
            w.raiz.iconify()
            yield lambda: w.raiz.state() == "iconic" and v.pode
            yield self.chamar(v)
            o = OuvinteFalso.ultimo
            o.avisar(o, "fim", voz.MSG_ALTERADO)
            yield lambda: not v.ligado and w.raiz.state() != "iconic"
            self.assertIn(voz.MSG_ALTERADO, w.tela.get("1.0", "end"))
            self.assertTrue(escuta_lembrada.ficou_ligada())
        self.rodar(roteiro)

    def test_sim_falado_nao_responde_autorizacao(self):
        def roteiro(w):
            v = self.ligar(w)
            yield lambda: v.pode
            w.campo.insert(0, "autorizar")
            w.enviar.invoke()
            yield lambda: w.aprovacao() is not None and not v.pode
            v.chamou()
            yield lambda: v.microfone.fechados == 1
            self.assertIsNone(OuvinteFalso.ultimo)
            v.avisar(v, "frase", "sim")
            for _ in range(10):
                yield lambda: True
            self.assertEqual(NucleoFalado.recebidos, ["autorizar"])
            self.assertIsNotNone(w.aprovacao())
            w.recusar_aprovacao()
        self.rodar(roteiro)

    def test_volta_ligada_so_se_o_flavio_deixou_ligada(self):
        def primeira(w):
            self.assertIsNone(VigiaFalso.ultimo)
            self.ligar(w)
            yield lambda: True

        def segunda(w):
            v = VigiaFalso.ultimo
            self.assertTrue(v.ligado)
            self.assertEqual(w.chamar["text"], janela.CHAMAR_LIGADO)
            self.assertIn("como você deixou", w.tela.get("1.0", "end"))
            v.avisar(v, "estado", chamada_voz.ESPERANDO)
            yield lambda: w.placa.state() == "normal"
            w.botao_placa.invoke()

        def terceira(w):
            self.assertIsNone(VigiaFalso.ultimo)
            yield lambda: True
        self.rodar(primeira)
        self.rodar(segunda, parado=True)
        self.rodar(terceira)

    def test_parar_tudo_vale_para_a_proxima_vez_e_falha_nao(self):
        def falha(w):
            v = self.ligar(w)
            v.avisar(v, "fim", "quebrou")
            yield lambda: not v.ligado
            self.assertTrue(escuta_lembrada.ficou_ligada())
            self.assertIn("tento outra vez", w.tela.get("1.0", "end"))

        def parar(w):
            self.assertTrue(VigiaFalso.ultimo.ligado)
            w.parar.invoke()
            yield lambda: not VigiaFalso.ultimo.ligado
            self.assertFalse(escuta_lembrada.ficou_ligada())
        self.rodar(falha)
        self.rodar(parar)

    def test_parar_tudo_com_a_escuta_caida_por_falha_tambem_vale(self):
        def roteiro(w):
            v = self.ligar(w)
            v.avisar(v, "fim", "quebrou")
            yield lambda: not v.ligado
            w.parar.invoke()
            self.assertFalse(escuta_lembrada.ficou_ligada())
        self.rodar(roteiro)

    def test_botao_e_parar_falado_valem_para_a_proxima_vez(self):
        def roteiro(w):
            self.ligar(w)
            w.chamar.invoke()
            self.assertFalse(escuta_lembrada.ficou_ligada())
            v = self.ligar(w)
            self.assertTrue(escuta_lembrada.ficou_ligada())
            yield lambda: v.pode
            yield self.chamar(v)
            o = OuvinteFalso.ultimo
            o.avisar(o, "frase", "Quantum, parar")
            yield lambda: not v.ligado
            self.assertFalse(escuta_lembrada.ficou_ligada())
            self.assertEqual(NucleoFalado.recebidos, [])
        self.rodar(roteiro)

    def test_nucleo_que_nao_abre_deixa_o_microfone_fechado(self):
        escuta_lembrada.lembrar(True)

        def roteiro(w):
            for _ in range(10):
                yield lambda: True
            self.assertFalse(VigiaFalso.ultimo.pode)
        with unittest.mock.patch.object(NucleoFalado, "__init__", side_effect=RuntimeError):
            self.rodar(roteiro, parado=True)

    def test_escuta_que_nao_volta_nao_impede_de_abrir(self):
        escuta_lembrada.lembrar(True)

        def roteiro(w):
            self.assertIn("Não consegui voltar", w.tela.get("1.0", "end"))
            self.assertEqual(w.chamar["text"], janela.CHAMAR_DESLIGADO)
            yield lambda: True
        with unittest.mock.patch.object(VigiaFalso, "ligar", side_effect=RuntimeError):
            self.rodar(roteiro)

    def test_parar_aciona_o_freio_antes_de_gravar(self):
        codigo = inspect.getsource(janela)
        trecho = codigo[codigo.index("    def parar():\n        silenciar"):codigo.index("    def ver_tela():")]
        self.assertIn("desligar_chamada(lembrar=False)", trecho)
        self.assertLess(trecho.index("controlador.parar()"), trecho.index("esquecer_escuta()"))

    def test_avisa_quando_nao_consegue_guardar(self):
        def roteiro(w):
            with unittest.mock.patch.object(escuta_lembrada, "lembrar", return_value=False):
                self.ligar(w)
                self.assertIn("ligue outra vez", w.tela.get("1.0", "end"))
            escuta_lembrada.lembrar(True)
            with unittest.mock.patch.object(escuta_lembrada, "lembrar", return_value=False):
                w.chamar.invoke()
                self.assertIn("pode voltar ligada", w.tela.get("1.0", "end"))
            yield lambda: True
        self.rodar(roteiro)

    def test_na_fase_1_nao_ha_botao(self):
        escuta_lembrada.lembrar(True)

        def roteiro(w):
            self.assertIsNone(VigiaFalso.ultimo)
            self.assertFalse(w.chamar.winfo_manager())
            yield lambda: True
        self.rodar(roteiro, na_janela=False)


if __name__ == "__main__":
    unittest.main()
