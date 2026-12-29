"""Comando de voz do PC (`voz.py` e o botão Falar da `janela.py`). Sem microfone, sem modelo e sem rede: o som, o
reconhecedor e o relógio são de mentira. O que precisa de microfone de verdade está no roteiro de `docs/voz_pc.md`."""

import ast
import hashlib
import inspect
import re
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

import botoes_janela
import chamada_voz
import fala
import janela
import main
import voz
from tests.test_t30_janela import tela_disponivel

RAIZ = Path(__file__).resolve().parent.parent
SOM = b"\x01\x00" * 1600


class TestPreparar(unittest.TestCase):
    def test_comandos_falados_viram_o_comando_escrito(self):
        for ouvido, esperado in {
            "Áudio.": "audio", "Segurança": "seguranca", "estatus": "status", "Sistema.": "sistema",
            "Agir botões.": "agir botoes", "Verifica ligado.": "verificar ligado",
            "Verifica desligado": "verificar desligado", "Conferir a auditoria": "conferir auditoria",
            "Usar automático": "usar automatico",
        }.items():
            self.assertEqual(voz.preparar(ouvido), esperado, ouvido)

    def test_frase_comum_so_perde_o_ponto_final(self):
        self.assertEqual(voz.preparar("Explique o efeito fotoelétrico."), "Explique o efeito fotoelétrico")
        self.assertEqual(voz.preparar("Que horas são?"), "Que horas são?")
        self.assertEqual(voz.preparar("Sistema?"), "Sistema?")
        self.assertEqual(voz.preparar("Agir tarefa abrir o arquivo de texto."), "Agir tarefa abrir o arquivo de texto")

    def test_ligado_e_desligado_nunca_se_trocam(self):
        for nome in voz._COMANDOS_FIXOS:
            self.assertEqual(voz.preparar(nome.capitalize() + "."), nome)

    def test_sempre_uma_linha_so_e_sem_caractere_invisivel(self):
        texto = voz.preparar(" um\ndois\u200b\ttrês ")
        self.assertEqual(texto, "um dois três")
        self.assertTrue(texto.isprintable())
        self.assertEqual(voz.preparar(None), "")


class TestDestino(unittest.TestCase):
    def test_no_modo_local_a_frase_vai_direto(self):
        for frase in ("Que horas são?", "sistema"):
            self.assertEqual(voz.destino(frase, True), voz.DIRETO, frase)

    def test_voz_nao_captura_nem_age(self):
        for frase in ("tela", "agir janela", "Agir tarefa abrir o arquivo", "desfazer 123",
                      "clique em Arquivo", "pode abrir o Chrome e digitar oi"):
            self.assertEqual(voz.destino(frase, True), voz.CAMPO)
            self.assertFalse(voz.aceita_enviar_falado(frase))

    def test_so_o_modo_local_exato_manda_direto(self):
        for modo in (False, None, "local", 1):
            self.assertEqual(voz.destino("Que horas são?", modo), voz.CAMPO, repr(modo))

    def test_o_que_muda_configuracao_ou_fecha_espera_o_clique(self):
        for frase in ("usar nuvem", "Usar em nuvem", "usar groq", "usar automatico", "usar modelo x", "agir liberar",
                      "verificar ligado", "Sair", "planejar ligado", "pensar desligado", "limpar fontes",
                      "corrigir rota nuvem"):
            self.assertEqual(voz.destino(frase, True), voz.CAMPO, frase)
        for frase in ("Pensar sobre física é útil?", "saída de emergência"):
            self.assertEqual(voz.destino(frase, True), voz.DIRETO, frase)
        self.assertEqual(voz.destino("Meu nome é Ana", True, muda_nome=True), voz.CAMPO)

    def test_verbo_de_tela_so_no_comeco_da_frase(self):
        self.assertEqual(voz.destino("Como se escreve exceção?", True), voz.DIRETO)
        for frase in ("clique em Salvar", "por favor, abra o Chrome", "pode digitar oi no campo Nome"):
            self.assertEqual(voz.destino(frase, True), voz.CAMPO, frase)
        for frase in ("teia, guarda, desliga", "teia guardar ligado", "planejar, ligado", "teia pedidos apagar"):
            self.assertEqual(voz.destino(frase, True), voz.CAMPO, frase)
        for frase in ("teia pedidos", "teia, pedidos"):
            self.assertEqual(voz.destino(frase, True), voz.DIRETO, frase)

    def test_pergunta_da_nuvem_nao_aceita_texto_ditado(self):
        self.assertEqual(botoes_janela.resposta_falada("Pergunta sobre a fonte (até 300): ", "Quem escreveu?", True), "Quem escreveu?")
        for prompt in ("Pergunta à nuvem sobre a fonte (até 300): ", "Pergunta para a síntese (até 300): "):
            self.assertIsNone(botoes_janela.resposta_falada(prompt, "Quem escreveu?", True), prompt)
            nomes = [nome for nome, _ in botoes_janela.respostas(prompt)[1]]
            self.assertEqual(botoes_janela.resposta_falada(prompt, nomes[0], True), "")

    def test_parar_desliga_o_microfone_em_qualquer_modo(self):
        for frase in ("Parar.", "Pará", "Pare de ouvir", "Desligar o microfone"):
            for modo in (True, False):
                self.assertEqual(voz.destino(voz.preparar(frase), modo), voz.PARAR_DE_OUVIR, frase)
        self.assertEqual(voz.destino("Para que serve um diodo?", True), voz.DIRETO)


class Relogio:
    def __init__(self):
        self.agora = 0.0

    def __call__(self):
        return self.agora


class ReconhecedorFalso:
    """Cada bloco de som "diz" a próxima resposta da lista."""

    def __init__(self, respostas=()):
        self.respostas = list(respostas)
        self.esqueceu = 0

    def receber(self, _bloco):
        return self.respostas.pop(0) if self.respostas else (False, [])

    def esquecer(self):
        self.esqueceu += 1


class MicrofoneFalso:
    def __init__(self, relogio, passo=0.1, bloco=SOM, ao_ler=None):
        self.relogio, self.passo, self.bloco, self.ao_ler = relogio, passo, bloco, ao_ler
        self.abertos = self.fechados = self.lidos = 0

    def __call__(self):
        self.abertos += 1
        return self

    def ler(self, _prazo):
        self.lidos += 1
        self.relogio.agora += self.passo
        if self.ao_ler:
            self.ao_ler(self)
        return self.bloco

    def fechar(self):
        self.fechados += 1


class TestOuvinte(unittest.TestCase):
    def montar(self, respostas=(), permitir=True, **mic):
        self.relogio = Relogio()
        self.rec = ReconhecedorFalso(respostas)
        self.mic = MicrofoneFalso(self.relogio, **mic)
        ouvinte = voz.Ouvinte(lambda o, tipo, texto: self.avisar(o, tipo, texto), lambda: self.rec, self.mic, self.relogio)
        ouvinte.permitir(permitir)
        self.frases = []
        self.ao_ouvir = lambda o, texto: None
        self.fim = None
        return ouvinte

    def avisar(self, ouvinte, tipo, texto):
        if tipo == "frase":
            self.frases.append(texto)
            self.ao_ouvir(ouvinte, texto)
        elif tipo == "fim":
            self.fim = texto

    def rodar(self, ouvinte):
        ouvinte.ligar()
        ouvinte.aguardar_fim(10)
        self.assertIsNotNone(self.fim, "a escuta não terminou")
        self.assertEqual(self.mic.abertos, self.mic.fechados, "o microfone ficou aberto")

    def test_entrega_uma_frase_por_vez_e_so_volta_a_ouvir_quando_liberado(self):
        o = self.montar([(True, []), (False, ["um", "dois"]), (False, ["três"])])

        def ao_ouvir(ouvinte, texto):
            if texto == "um":
                self.assertFalse(ouvinte._pode.is_set())
                ouvinte.desligar()
        self.ao_ouvir = ao_ouvir
        self.rodar(o)
        self.assertEqual(self.frases, ["um"])
        self.assertEqual(self.fim, voz.MSG_DESLIGADO)

    def test_em_pausa_solta_o_microfone_e_esquece_o_som(self):
        def ao_ler(mic):
            if mic.lidos == 3:
                o.permitir(False)
        o = self.montar(ao_ler=ao_ler)
        esperar = o._parar.wait

        def wait(prazo):
            self.assertEqual(self.mic.abertos, self.mic.fechados)
            self.relogio.agora += 30
            return esperar(0)
        o._parar.wait = wait
        self.rodar(o)
        self.assertEqual(self.rec.esqueceu, 1)
        self.assertEqual(self.fim, voz.MSG_PAUSA)

    def test_sem_permissao_o_microfone_nem_abre(self):
        o = self.montar(permitir=False)
        o._parar.wait = lambda prazo: setattr(self.relogio, "agora", self.relogio.agora + 30)
        self.rodar(o)
        self.assertEqual(self.mic.abertos, 0)

    def test_frase_dita_enquanto_a_pausa_comecava_e_descartada(self):
        def ao_ler(mic):
            o.permitir(False)
            o._parar.wait = lambda prazo: o.desligar()
        o = self.montar([(False, ["sim"])], ao_ler=ao_ler)
        self.rodar(o)
        self.assertEqual(self.frases, [])

    def test_dois_minutos_em_silencio_desligam(self):
        o = self.montar(passo=1)
        self.rodar(o)
        self.assertEqual(self.fim, voz.MSG_SILENCIO)
        self.assertLess(self.mic.lidos, 125)

    def test_quinze_minutos_sem_toque_desligam_mesmo_com_fala(self):
        o = self.montar([(True, [])] * 2000, passo=1)
        self.rodar(o)
        self.assertEqual(self.fim, voz.MSG_SEM_TOQUE)

    def test_microfone_mudo_e_microfone_sem_sinal_tem_aviso(self):
        self.rodar(self.montar(bloco=b"\x00" * 3200))
        self.assertEqual(self.fim, voz.MSG_MUDO)
        self.rodar(self.montar(bloco=None, passo=0.5))
        self.assertEqual(self.fim, voz.MSG_SEM_MICROFONE)

    def test_falha_ao_abrir_vira_aviso_sem_detalhe_interno(self):
        def falha():
            raise voz.ErroVoz(voz.MSG_FALTA)
        o = voz.Ouvinte(lambda o, t, x: self.avisar(o, t, x), falha)
        self.montar()
        o.ligar()
        o.aguardar_fim(5)
        self.assertEqual(self.fim, voz.MSG_FALTA)

        def quebra():
            raise OSError("C:\\segredo")
        o = voz.Ouvinte(lambda o, t, x: self.avisar(o, t, x), quebra)
        o.ligar()
        o.aguardar_fim(5)
        self.assertNotIn("segredo", self.fim)


class TestArquivosDoModelo(unittest.TestCase):
    def test_arquivo_que_falta_ou_mudou_nao_abre(self):
        with tempfile.TemporaryDirectory() as pasta:
            with self.assertRaisesRegex(voz.ErroVoz, "Falta instalar"):
                voz.Reconhecedor(pasta)
            for nome in voz.ARQUIVOS:
                Path(pasta, nome).write_bytes(b"outro")
            with self.assertRaisesRegex(voz.ErroVoz, "diferente do original"):
                voz.Reconhecedor(pasta)

    def test_arquivo_certo_passa_na_conferencia(self):
        with tempfile.TemporaryDirectory() as pasta:
            Path(pasta, "a").write_bytes(b"x")
            original = voz.ARQUIVOS
            voz.ARQUIVOS = {"a": hashlib.sha256(b"x").hexdigest()}
            try:
                self.assertIsNone(voz.conferir_arquivos(pasta))
            finally:
                voz.ARQUIVOS = original

    def test_o_instalador_usa_os_mesmos_arquivos_e_so_enderecos_https(self):
        bruto = (RAIZ / "ferramentas" / "instalar-voz.ps1").read_bytes()
        self.assertTrue(bruto.startswith(b"\xef\xbb\xbf"))  # sem isso o PowerShell 5.1 troca os acentos
        texto = bruto.decode("utf-8-sig")
        pares = re.findall(r"Nome = '([^']+)'; De = .*\s+Hash = '([0-9a-f]{64})'", texto)
        self.assertEqual(dict(pares), {**voz.ARQUIVOS, **chamada_voz.ARQUIVOS, **fala.ARQUIVOS})
        self.assertNotIn("http://", texto)
        self.assertIn("--require-hashes", texto)

    def test_pacotes_da_voz_tem_versao_hash_e_licenca_anotada(self):
        linhas = [l for l in (RAIZ / "requirements-voz.txt").read_text(encoding="utf-8").splitlines()
                  if l and not l.startswith("#")]
        doc = (RAIZ / "docs" / "dependencias.md").read_text(encoding="utf-8")
        self.assertEqual(len(linhas), 5)
        for linha in linhas:
            nome, versao = re.fullmatch(r"([\w-]+)==([\d.]+) --hash=sha256:[0-9a-f]{64}", linha).groups()
            self.assertIn(f"| {nome} | {versao} |", doc)


class TestCodigo(unittest.TestCase):
    def test_voz_nao_usa_rede_nao_grava_e_nao_conhece_o_portao(self):
        fonte = inspect.getsource(voz)
        arvore = ast.parse(fonte)
        importados = set()
        for no in ast.walk(arvore):
            if isinstance(no, ast.Import):
                importados |= {a.name for a in no.names}
            elif isinstance(no, ast.ImportFrom):
                importados.add(no.module)
        self.assertEqual(importados, {"array", "difflib", "hashlib", "os", "queue", "re", "threading", "time", "comandos",
                                      "sherpa_onnx", "sounddevice"})
        abre = [no for no in ast.walk(arvore) if isinstance(no, ast.Call) and getattr(no.func, "id", "") == "open"]
        self.assertEqual([a.args[1].value for a in abre], ["rb"])

    def test_as_bibliotecas_de_voz_so_carregam_depois_do_clique(self):
        for no in ast.parse(inspect.getsource(voz)).body:
            if isinstance(no, ast.Import):
                self.assertFalse({a.name for a in no.names} & {"sherpa_onnx", "sounddevice"})

    def test_a_voz_nunca_responde_pergunta_nem_autorizacao(self):
        donos = {}

        def visitar(no, atual=None):
            if isinstance(no, ast.FunctionDef):
                atual = no.name
            if isinstance(no, ast.Attribute) and no.attr in ("responder", "recusar_pendente", "parar", "enviar", "enviar_pedido_novo"):
                donos.setdefault(atual, set()).add(no.attr)
            for filho in ast.iter_child_nodes(no):
                visitar(filho, atual)
        visitar(ast.parse(inspect.getsource(janela)))
        for funcao in ("falar", "calar", "ao_ouvir", "cuidar_da_voz", "pode_ouvir", "ligar_chamada", "desligar_chamada", "ao_vigiar",
                       "receber_chamada", "ao_ouvir_chamada", "aparecer", "mostrar_placa", "pode_esperar", "esconder_conversa"):
            self.assertNotIn(funcao, donos)
        for funcao in ("tratar_frase", "pedido_a_janela", "dizer", "ao_falar", "fim_da_fala"):
            self.assertNotIn(funcao, donos)
        self.assertEqual(donos["enviar_falado"], {"enviar_pedido_novo"})
        # Só aqui a fala responde: sempre com o tipo "pergunta", que o canal nunca aceita para o portão.
        self.assertEqual(donos["responder_falando"], {"responder", "recusar_pendente"})
        fonte = inspect.getsource(janela)
        trecho = fonte[fonte.index("    def responder_falando("):fonte.index("    # --- o botão Falar e a escuta")]
        self.assertEqual(re.findall(r"controlador\.responder\(.*", trecho), ['controlador.responder(estado["pergunta"], resposta, "pergunta"):'])


class TestModoLocal(unittest.TestCase):
    def test_na_duvida_nao_e_local(self):
        controlador = janela.Controlador(main.CanalColetor())
        self.assertFalse(controlador.modo_local())  # ainda sem núcleo
        for modo, esperado in (("local", True), ("nuvem", False), ("groq", False), ("automático", False)):
            controlador.nucleo = type("N", (), {"descricao_modo": lambda s, m=modo: m})()
            self.assertIs(controlador.modo_local(), esperado)


class TestRespostaFalada(unittest.TestCase):
    def test_o_sim_que_faz_alguma_coisa_nunca_vale_falado(self):
        for prompt, _, _ in botoes_janela._RESPOSTAS:
            for texto in ("sim", "s", "Sim!", "continuar", "gravar", "pode", "autorizo"):
                self.assertIsNone(botoes_janela.resposta_falada(prompt, texto, True), (prompt, texto))
        for prompt in botoes_janela._SIM_SO_NO_BOTAO:
            self.assertEqual(botoes_janela.resposta_falada(prompt, "Não.", True), "nao")
            self.assertIn(prompt, [exato for exato, _, _ in botoes_janela._RESPOSTAS])

    def test_perguntas_de_conteudo(self):
        fonte = "Pergunta sobre a fonte (até 300 caracteres): "
        self.assertEqual(botoes_janela.resposta_falada(fonte, "Só resumir.", True), "")
        self.assertEqual(botoes_janela.resposta_falada(fonte, "quem escreveu?", True), "quem escreveu?")
        self.assertIsNone(botoes_janela.resposta_falada(fonte, "quem escreveu?", False))  # iria para fora do computador
        eficacia = "Eficácia (resolveu/parcial/nao_resolveu/nao_verificado): "
        self.assertEqual(botoes_janela.resposta_falada(eficacia, "Em parte", False), "parcial")
        self.assertIs(botoes_janela.resposta_falada(eficacia, "cancelar", False), botoes_janela.CANCELAR)

    def test_pergunta_desconhecida_e_nota_ficam_na_tela(self):
        for prompt in ("Digite a frase: ", botoes_janela.PROMPT_NOTA):
            self.assertFalse(botoes_janela.aceita_fala(prompt))
            self.assertIsNone(botoes_janela.resposta_falada(prompt, "não", True))


class FalanteFalso:
    """Guarda o que foi dito. Com `na_hora`, termina logo; sem isso, quando o teste chamar `acabar`."""
    ditos = []
    na_hora = True
    ultimo = None

    def __init__(self, avisar):
        self.avisar, self.numero, self.desligado = avisar, 0, False
        FalanteFalso.ultimo = self

    def dizer(self, texto):
        self.numero += 1
        self.ditos.append(texto)
        if self.na_hora:
            self.acabar()
        return self.numero

    def acabar(self, tipo="acabou", texto=""):
        self.avisar(self, tipo, self.numero, texto)

    def calar(self):
        self.numero += 1

    def desligar(self):
        self.desligado = True

    def aguardar_fim(self, prazo):
        pass


class NucleoFalado:
    modo = "local"
    recebidos = []
    falados = []

    def __init__(self, canal):
        self.canal = canal

    def descricao_modo(self):
        return self.modo

    publicos = frozenset({"Que horas são?", "versao"})  # o núcleo de verdade declara a origem (A12.1)

    def processar(self, texto, falado=False, de_longe=False):
        self.recebidos.append(texto)
        if falado:
            self.falados.append(texto)
        escrever = self.canal.escrever_publico if texto in self.publicos else self.canal.escrever
        escrever(f"QUANTUM: Resposta de {texto}")
        if texto == "fonte":
            self.recebidos.append(("resposta", self.canal.perguntar("Pergunta sobre a fonte (até 300 caracteres): ")))
        elif texto == "eficacia":
            self.canal.perguntar("Eficácia (resolveu/parcial/nao_resolveu/nao_verificado): ")
        elif texto == "perguntar":
            try:
                self.recebidos.append(("resposta", self.canal.perguntar("Continuar? Digite sim: ")))
            except EOFError:
                self.recebidos.append("recusado")
        elif texto == "autorizar":
            try:
                self.recebidos.append(("aprovado", self.canal.perguntar_aprovacao("Executar? (s/n): ")))
            except EOFError:
                self.recebidos.append("recusado")
        return True


class OuvinteFalso:
    ultimo = None
    preso = False

    def __init__(self, avisar, microfone=None, silencio_s=None, total_s=None):
        self.avisar, self.ligado, self.pode, self.toques = avisar, False, None, 0
        self.microfone, self.silencio_s, self.total_s = microfone, silencio_s, total_s
        OuvinteFalso.ultimo = self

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

    def tocou(self):
        self.toques += 1

    def disse(self, texto):
        self.avisar(self, "frase", texto)


@unittest.skipUnless(tela_disponivel(), "sem tela ou sem Tk utilizável")
class TestBotaoFalar(unittest.TestCase):
    def rodar(self, roteiro, modo="local", na_janela=True, fala_na_hora=True, travada=lambda: False):
        """`roteiro(w, falar)` é um gerador: cada `yield condição` espera a condição valer."""
        FalanteFalso.ditos, FalanteFalso.na_hora, FalanteFalso.ultimo = [], fala_na_hora, None
        NucleoFalado.modo, NucleoFalado.recebidos, OuvinteFalso.ultimo = modo, [], None
        NucleoFalado.falados = []
        controlador = janela.Controlador(main.CanalColetor(), criar_nucleo=NucleoFalado, perguntas_na_janela=na_janela,
                                         prazo=30)
        self.controlador = controlador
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
                            criar_ouvinte=OuvinteFalso, criar_falante=FalanteFalso, travada=travada)
        if falha:
            raise falha[0]

    def test_responde_em_voz_alta_com_o_microfone_fechado(self):
        def roteiro(w):
            w.falar.invoke()
            o = OuvinteFalso.ultimo
            yield lambda: o.pode
            o.disse("Explique a luz.")
            yield lambda: FalanteFalso.ditos == ["Resposta de Explique a luz."]
            for _ in range(10):
                yield lambda: True
            self.assertFalse(o.pode)  # senão o QUANTUM ouviria a si mesmo
            self.assertEqual(w.falar["text"], "Parar a fala")
            FalanteFalso.ultimo.acabar()
            yield lambda: o.pode
            self.assertEqual(w.falar["text"], "Parar de ouvir")
            o.disse("Sistema.")  # a conversa segue sem clique
            yield lambda: len(FalanteFalso.ditos) == 2
            w.falar.invoke()  # Parar a fala
            yield lambda: o.pode
            self.assertTrue(o.ligado)
        self.rodar(roteiro, fala_na_hora=False)
        self.assertTrue(FalanteFalso.ultimo.desligado)

    def test_pedido_digitado_nao_e_falado_mas_pode_ser_lido(self):
        def roteiro(w):
            w.campo.insert(0, "digitado")
            w.enviar.invoke()
            yield lambda: "Resposta de digitado" in w.tela.get("1.0", "end")
            yield lambda: not self.controlador.ocupado
            self.assertEqual(FalanteFalso.ditos, [])
            w.falar.invoke()
            o = OuvinteFalso.ultimo
            yield lambda: o.pode
            o.disse("Leia a resposta.")
            yield lambda: FalanteFalso.ditos == ["Resposta de digitado."]
            self.assertEqual(NucleoFalado.recebidos, ["digitado"])
        self.rodar(roteiro)

    def test_enviar_falado_so_depois_de_ouvir_a_frase(self):
        def roteiro(w):
            w.falar.invoke()
            o = OuvinteFalso.ultimo
            yield lambda: o.pode
            o.disse("Explique a luz.")
            yield lambda: FalanteFalso.ditos == ["Entendi: Explique a luz. Diga enviar, ou fale de novo."]
            self.assertEqual(NucleoFalado.recebidos, [])
            yield lambda: o.pode
            o.disse("Pode enviar.")
            yield lambda: NucleoFalado.recebidos == ["Explique a luz"]
            self.assertEqual(w.campo.get(), "")
            yield lambda: o.pode and len(FalanteFalso.ditos) == 2
            o.disse("Outra coisa")
            yield lambda: w.campo.get() == "Outra coisa" and o.pode and len(FalanteFalso.ditos) == 3
            o.disse("apagar")
            yield lambda: w.campo.get() == ""
            self.assertEqual(NucleoFalado.recebidos, ["Explique a luz"])
        self.rodar(roteiro, modo="groq")

    def test_enviar_falado_nao_vale_para_configuracao_nem_texto_digitado(self):
        def roteiro(w):
            w.falar.invoke()
            o = OuvinteFalso.ultimo
            yield lambda: o.pode
            o.disse("usar groq")
            yield lambda: w.campo.get() == "usar groq" and o.pode and len(FalanteFalso.ditos) == 1
            o.disse("enviar")
            yield lambda: len(FalanteFalso.ditos) == 2 and o.pode
            self.assertIn("clique em Enviar", FalanteFalso.ditos[1])
            w.campo.delete(0, "end")
            w.campo.insert(0, "escrito à mão")
            yield lambda: time.monotonic() - w.estado["ultima_tecla"] > 1
            o.disse("enviar")
            for _ in range(10):
                yield lambda: True
            self.assertEqual(NucleoFalado.recebidos, [])
        self.rodar(roteiro)

    def test_frase_falada_nao_vira_frase_digitada(self):
        # Rodada 010: a coleta da TEIA só guarda o que ele digitou; fala (direta ou no campo) vai marcada.
        def roteiro(w):
            NucleoFalado.falados.clear()
            w.falar.invoke()
            o = OuvinteFalso.ultimo
            yield lambda: o.pode
            o.disse("Explique a luz.")
            yield lambda: NucleoFalado.falados == ["Explique a luz"]
            yield lambda: not self.controlador.ocupado
            w.falar.invoke()  # parar de ouvir: daqui em diante ele digita
            w.campo.insert(0, "digitado à mão")
            w.enviar.invoke()
            yield lambda: "digitado à mão" in NucleoFalado.recebidos and not self.controlador.ocupado
            self.assertNotIn("digitado à mão", NucleoFalado.falados)
            w.falar.invoke()
            o = OuvinteFalso.ultimo
            yield lambda: o.pode
            o.disse("usar groq")  # espera o clique
            yield lambda: w.campo.get() == "usar groq" and time.monotonic() > w.estado["liberar_em"]
            w.campo.insert("end", " agora")  # corrigida à mão, continua sendo ditada
            w.enviar.invoke()
            yield lambda: NucleoFalado.falados[-1:] == ["usar groq agora"] and not self.controlador.ocupado
            w.andar_nos_pedidos(1)  # trazida de volta pela seta também
            self.assertEqual(w.campo.get(), "usar groq agora")
            w.enviar.invoke()
            yield lambda: NucleoFalado.falados.count("usar groq agora") == 2 and not self.controlador.ocupado
            w.campo.insert(0, "nova, digitada")
            w.enviar.invoke()
            yield lambda: "nova, digitada" in NucleoFalado.recebidos
            self.assertNotIn("nova, digitada", NucleoFalado.falados)
        self.rodar(roteiro)

    def test_ditada_trazida_pela_seta_e_corrigida_continua_falada(self):
        def roteiro(w):
            w.falar.invoke()
            o = OuvinteFalso.ultimo
            yield lambda: o.pode
            o.disse("usar groq")  # espera o clique
            yield lambda: w.campo.get() == "usar groq" and time.monotonic() > w.estado["liberar_em"]
            w.enviar.invoke()
            yield lambda: NucleoFalado.falados == ["usar groq"] and not self.controlador.ocupado
            w.falar.invoke()  # parar de ouvir
            w.andar_nos_pedidos(1)
            w.campo.insert("end", " agora")
            w.enviar.invoke()
            yield lambda: "usar groq agora" in NucleoFalado.recebidos
            self.assertIn("usar groq agora", NucleoFalado.falados)
        self.rodar(roteiro)

    def test_travar_a_tela_esquece_a_frase_que_esperava_o_enviar(self):
        travado = [False]

        def roteiro(w):
            w.falar.invoke()
            o = OuvinteFalso.ultimo
            yield lambda: o.pode
            o.disse("Explique a luz.")
            yield lambda: w.estado["envio_falado"] and w.estado["fala"] is None  # leitura terminada
            travado[0] = True
            yield lambda: not w.estado["envio_falado"]
            travado[0] = False
            yield lambda: o.pode
            o.disse("enviar")
            yield lambda: any("clique em Enviar" in dito for dito in FalanteFalso.ditos[1:])
            self.assertEqual(NucleoFalado.recebidos, [])
        self.rodar(roteiro, modo="groq", travada=lambda: travado[0])

    def test_enviar_falado_vence_e_parar_de_ouvir_o_esquece(self):
        def roteiro(w):
            w.falar.invoke()
            o = OuvinteFalso.ultimo
            yield lambda: o.pode
            o.disse("Explique a luz.")
            yield lambda: w.estado["envio_falado"] and o.pode and len(FalanteFalso.ditos) == 1
            w.estado["envio_ate"] = time.monotonic() - 1  # ficou parada além do prazo
            o.disse("enviar")
            yield lambda: len(FalanteFalso.ditos) == 2
            self.assertIn("ficou parada", FalanteFalso.ditos[1])
            self.assertEqual((NucleoFalado.recebidos, w.campo.get()), ([], "Explique a luz"))
            yield lambda: o.pode
            o.disse("Explique o som.")
            yield lambda: w.estado["envio_falado"] and len(FalanteFalso.ditos) == 3 and w.estado["fala"] is None
            w.falar.invoke()  # parou de ouvir de propósito
            self.assertFalse(w.estado["envio_falado"])
            w.falar.invoke()
            o = OuvinteFalso.ultimo
            yield lambda: o.pode
            o.disse("enviar")
            yield lambda: len(FalanteFalso.ditos) == 4
            self.assertIn("clique em Enviar", FalanteFalso.ditos[3])
            self.assertEqual(NucleoFalado.recebidos, [])
        self.rodar(roteiro, modo="groq")

    def test_parar_tudo_freia_antes_de_mexer_no_som_e_esquece_o_envio(self):
        ordem = []

        def roteiro(w):
            freio = self.controlador.parar
            self.controlador.parar = lambda: (ordem.append("freio"), freio())[1]
            w.falar.invoke()
            o = OuvinteFalso.ultimo
            o.desligar = lambda: ordem.append("microfone")
            yield lambda: o.pode
            o.disse("Explique a luz.")
            yield lambda: w.estado["envio_falado"]
            w.parar.invoke()
            self.assertEqual(ordem[:2], ["freio", "microfone"])
            self.assertFalse(w.estado["envio_falado"])
        self.rodar(roteiro, modo="groq")

    def test_travar_a_tela_no_meio_da_resposta_cala(self):
        bloqueada = [False]

        def roteiro(w):
            w.falar.invoke()
            o = OuvinteFalso.ultimo
            yield lambda: o.pode
            o.disse("Explique a luz.")
            yield lambda: w.estado["fala"] is not None and FalanteFalso.ditos
            numero = FalanteFalso.ultimo.numero
            bloqueada[0] = True
            yield lambda: w.estado["fala"] is None
            self.assertGreater(FalanteFalso.ultimo.numero, numero)  # o aparelho de som foi calado
        self.rodar(roteiro, fala_na_hora=False, travada=lambda: bloqueada[0])

    def test_pergunta_de_conteudo_se_responde_falando(self):
        def roteiro(w):
            w.falar.invoke()
            o = OuvinteFalso.ultimo
            yield lambda: o.pode
            o.disse("fonte")
            yield lambda: self.controlador.pergunta_pendente is not None and o.pode
            self.assertIn("O que você quer saber sobre o texto? Pode dizer: Só resumir.", FalanteFalso.ditos[0])
            o.disse("Quem escreveu?")
            yield lambda: ("resposta", "Quem escreveu?") in NucleoFalado.recebidos
        self.rodar(roteiro)

    def test_pedido_comum_de_tela_dito_espera_o_clique(self):
        def roteiro(w):
            w.falar.invoke()
            o = OuvinteFalso.ultimo
            yield lambda: o.pode
            o.disse("Por favor, clique em Arquivo.")
            yield lambda: w.campo.get() == "Por favor, clique em Arquivo" and FalanteFalso.ditos
            self.assertIn("clique em Enviar", FalanteFalso.ditos[0])
            self.assertEqual(NucleoFalado.recebidos, [])
        self.rodar(roteiro)

    def test_autorizacao_e_anunciada_e_nao_ouvida(self):
        def roteiro(w):
            w.falar.invoke()
            o = OuvinteFalso.ultimo
            yield lambda: o.pode
            o.disse("autorizar")
            yield lambda: any("Preciso da sua autorização" in d for d in FalanteFalso.ditos)
            for _ in range(40):
                yield lambda: True
            self.assertFalse(o.pode)
            o.disse("sim")
            for _ in range(10):
                yield lambda: True
            self.assertIsNotNone(self.controlador.pergunta_pendente)
        self.rodar(roteiro)

    def test_com_a_tela_travada_nao_ouve_nem_fala(self):
        travado = [False]

        def roteiro(w):
            w.falar.invoke()
            o = OuvinteFalso.ultimo
            yield lambda: o.pode
            o.disse("Sistema.")
            yield lambda: len(FalanteFalso.ditos) == 1 and o.pode
            travado[0] = True
            o.disse("Leia a resposta.")
            yield lambda: o.pode is False
            for _ in range(10):
                yield lambda: True
            self.assertEqual(len(FalanteFalso.ditos), 1)
            travado[0] = False
            yield lambda: o.pode
        self.rodar(roteiro, travada=lambda: travado[0])

    def test_trava_durante_o_trabalho_deixa_a_resposta_so_na_tela(self):
        travado = [False]

        def roteiro(w):
            w.falar.invoke()
            o = OuvinteFalso.ultimo
            yield lambda: o.pode
            o.disse("Sistema.")
            travado[0] = True
            yield lambda: "Resposta de" in w.tela.get("1.0", "end") and not self.controlador.ocupado
            for _ in range(10):
                yield lambda: True
            self.assertEqual(FalanteFalso.ditos, [])
        # a frase precisa entrar antes da trava: a primeira conferência depois dela ainda responde "destravada"
        vistas = [0]

        def travada():
            if travado[0]:
                vistas[0] += 1
            return vistas[0] > 1
        self.rodar(roteiro, travada=travada)

    def test_som_travado_devolve_o_microfone(self):
        def roteiro(w):
            w.falar.invoke()
            o = OuvinteFalso.ultimo
            yield lambda: o.pode
            o.disse("Sistema.")
            yield lambda: "não respondeu" in w.tela.get("1.0", "end") and o.pode
            self.assertFalse(w.estado["fala_ligada"])
        with mock.patch.multiple(janela, FALA_BASE_MS=100, FALA_POR_LETRA_MS=0):
            self.rodar(roteiro, fala_na_hora=False)

    def test_parar_de_ouvir_e_repeticao_durante_uma_pergunta(self):
        def roteiro(w):
            w.falar.invoke()
            o = OuvinteFalso.ultimo
            yield lambda: o.pode
            o.disse("eficacia")
            yield lambda: self.controlador.pergunta_pendente is not None and o.pode and len(FalanteFalso.ditos) == 1
            o.disse("o jogo começou")
            yield lambda: len(FalanteFalso.ditos) == 2 and o.pode
            o.disse("e o jogo acabou")
            for _ in range(20):
                yield lambda: True
            self.assertEqual(len(FalanteFalso.ditos), 2)
            o.disse("Pare de ouvir.")
            yield lambda: not o.ligado
            self.assertIsNotNone(self.controlador.pergunta_pendente)
        self.rodar(roteiro)

    def test_so_na_tela_continuar_e_falha_da_voz(self):
        def roteiro(w):
            w.falar.invoke()
            o = OuvinteFalso.ultimo
            yield lambda: o.pode
            o.disse("palavra " * 100)
            yield lambda: FalanteFalso.ditos and FalanteFalso.ditos[0].endswith(fala.MAIS)
            yield lambda: o.pode
            o.disse("Continue.")
            yield lambda: len(FalanteFalso.ditos) == 2 and o.pode
            self.assertEqual(len(NucleoFalado.recebidos), 1)
            o.disse("Responda só na tela.")
            yield lambda: "só na tela" in w.tela.get("1.0", "end")
            o.disse("sistema")
            yield lambda: len(NucleoFalado.recebidos) == 2 and o.pode
            self.assertEqual(len(FalanteFalso.ditos), 2)
            o.disse("Responda em voz alta.")
            yield lambda: len(FalanteFalso.ditos) == 3 and o.pode
            FalanteFalso.na_hora = False
            o.disse("sistema")
            yield lambda: len(FalanteFalso.ditos) == 4
            FalanteFalso.ultimo.acabar("erro", "Falta a voz.")
            yield lambda: o.pode
            self.assertIn("🔈 Falta a voz.", w.tela.get("1.0", "end"))
            self.assertFalse(w.estado["fala_ligada"])
        self.rodar(roteiro)

    def test_frase_no_modo_local_vai_direto_e_o_microfone_solta_ao_fechar(self):
        def roteiro(w):
            w.falar.invoke()
            self.assertEqual(w.falar["text"], "Parar de ouvir")
            o = OuvinteFalso.ultimo
            self.assertTrue(o.ligado)
            yield lambda: o.pode
            o.disse("Sistema.")
            yield lambda: NucleoFalado.recebidos == ["sistema"]
            self.assertIn("Você (voz): sistema", w.tela.get("1.0", "end"))
        self.rodar(roteiro)
        self.assertFalse(OuvinteFalso.ultimo.ligado)

    def test_fora_do_local_a_frase_espera_no_campo(self):
        def roteiro(w):
            w.falar.invoke()
            o = OuvinteFalso.ultimo
            yield lambda: o.pode
            o.disse("Que horas são?")
            yield lambda: w.campo.get() == "Que horas são?" and w.estado["fala"] is None
            o.disse("Explique a luz.")  # a frase nova troca a falada antes
            yield lambda: w.campo.get() == "Explique a luz" and w.estado["fala"] is None
            w.campo.insert("end", " azul")  # digitado à mão nunca é apagado
            o.disse("no céu")
            yield lambda: w.campo.get() == "Explique a luz azul no céu"
            w.enviar.invoke()  # um Enter que já vinha a caminho não leva a frase recém-ouvida
            self.assertEqual(NucleoFalado.recebidos, [])
            self.assertEqual(w.campo.get(), "Explique a luz azul no céu")
            yield lambda: time.monotonic() > w.estado["liberar_em"]
            w.enviar.invoke()
            yield lambda: NucleoFalado.recebidos == ["Explique a luz azul no céu"]
        self.rodar(roteiro, modo="groq")

    def test_texto_digitado_no_campo_impede_o_envio_direto(self):
        def roteiro(w):
            w.falar.invoke()
            w.campo.insert(0, "rascunho")
            OuvinteFalso.ultimo.disse("sistema")
            yield lambda: w.campo.get() == "rascunho sistema" and OuvinteFalso.ultimo.pode
            OuvinteFalso.ultimo.disse("amanhã")
            yield lambda: w.campo.get() == "rascunho sistema amanhã"
            self.assertFalse(w.estado["envio_falado"])
            self.assertEqual(NucleoFalado.recebidos, [])
        self.rodar(roteiro)

    def test_frase_ouvida_enquanto_ele_digita_nao_entra_no_campo(self):
        def roteiro(w):
            w.falar.invoke()
            w.campo.insert(0, "meu texto")
            w.estado["ultima_tecla"] = time.monotonic()
            OuvinteFalso.ultimo.disse("conversa de outra pessoa")
            yield lambda: "não juntei" in w.tela.get("1.0", "end")
            self.assertEqual(w.campo.get(), "meu texto")
        self.rodar(roteiro, modo="groq")

    def test_botao_parar_tambem_solta_o_microfone(self):
        def roteiro(w):
            w.falar.invoke()
            w.parar.invoke()
            self.assertFalse(OuvinteFalso.ultimo.ligado)
            yield lambda: NucleoFalado.recebidos == ["parar"]
        self.rodar(roteiro)

    def test_nao_abre_duas_escutas_ao_mesmo_tempo(self):
        def roteiro(w):
            w.falar.invoke()
            primeiro = OuvinteFalso.ultimo
            primeiro.preso = True
            w.falar.invoke()
            w.falar.invoke()
            self.assertIs(OuvinteFalso.ultimo, primeiro)
            self.assertEqual(w.falar["text"], "Falar")
            primeiro.preso = False
            w.falar.invoke()
            self.assertIsNot(OuvinteFalso.ultimo, primeiro)
            yield lambda: True
        self.rodar(roteiro)
        self.assertEqual(OuvinteFalso.ultimo.esperou, 2)

    def test_pedido_novo_nunca_responde_pergunta_pendente(self):
        controlador = janela.Controlador(main.CanalColetor(), perguntas_na_janela=True)
        controlador._pendentes = 0
        controlador.canal._pendente = janela._Pendente("pergunta")
        self.assertFalse(controlador.enviar_pedido_novo("sim"))
        self.assertIsNotNone(controlador.pergunta_pendente)

    def test_sim_falado_nao_responde_pergunta_nem_autorizacao(self):
        for pedido in ("perguntar", "autorizar"):
            def roteiro(w):
                w.falar.invoke()
                o = OuvinteFalso.ultimo
                yield lambda: o.pode
                o.disse(pedido)
                yield lambda: self.controlador.pergunta_pendente is not None
                yield lambda: o.pode is False
                o.disse("sim")
                o.disse("s")
                for _ in range(10):
                    yield lambda: True
                self.assertIsNotNone(self.controlador.pergunta_pendente)
                self.assertEqual(w.campo.get(), "")
                self.assertEqual(NucleoFalado.recebidos, [pedido])
            self.rodar(roteiro)

    def test_minimizada_nao_ouve(self):
        def roteiro(w):
            w.falar.invoke()
            o = OuvinteFalso.ultimo
            yield lambda: o.pode
            w.raiz.state = lambda *a: "iconic"  # sem gerenciador de janelas o iconify não muda o estado
            yield lambda: o.pode is False
            o.disse("sistema")
            for _ in range(5):
                yield lambda: True
            self.assertEqual(NucleoFalado.recebidos, [])
            del w.raiz.state
        self.rodar(roteiro)

    def test_parar_falado_ou_clicado_desliga_e_aviso_atrasado_nao_vale(self):
        def roteiro(w):
            w.falar.invoke()
            primeiro = OuvinteFalso.ultimo
            yield lambda: primeiro.pode
            primeiro.disse("Parar.")
            yield lambda: not primeiro.ligado
            self.assertEqual(w.falar["text"], "Falar")
            self.assertEqual(NucleoFalado.recebidos, [])
            w.falar.invoke()
            segundo = OuvinteFalso.ultimo
            self.assertIsNot(primeiro, segundo)
            primeiro.disse("sistema")
            primeiro.avisar(primeiro, "fim", "velho")
            for _ in range(5):
                yield lambda: True
            self.assertTrue(segundo.ligado)
            self.assertEqual(NucleoFalado.recebidos, [])
            w.falar.invoke()
            self.assertFalse(segundo.ligado)
        self.rodar(roteiro)

    def test_fim_da_escuta_mostra_o_motivo(self):
        def roteiro(w):
            w.falar.invoke()
            o = OuvinteFalso.ultimo
            o.avisar(o, "estado", "Ouvindo. Pode falar.")
            yield lambda: "Pode falar" in w.rotulo_voz["text"]
            o.avisar(o, "fim", voz.MSG_FALTA)
            yield lambda: w.falar["text"] == "Falar"
            self.assertIn("instalar-voz.ps1", w.tela.get("1.0", "end"))
        self.rodar(roteiro)

    def test_na_fase_1_nao_ha_botao(self):
        def roteiro(w):
            self.assertEqual(w.falar.winfo_manager(), "")
            yield lambda: True
        self.rodar(roteiro, na_janela=False)


if __name__ == "__main__":
    unittest.main()
