"""Botões do guardião (24/12/2026; pedido do Flavio): toda ordem dada no guardião vira um botão.

Etapa do ciclo: agir. Nível de autonomia: não muda. Cada botão vale só para o pedido que está na tela.

Mesmo contrato do `terminal.Terminal` (`perguntar`, `escrever`, `frear`, `laco`), com uma janela no lugar do texto digitado.
Este módulo decide; quem desenha e lê o mouse é `janela_windows.py`. O teclado não responde nada.

Botão que AUTORIZA (ou delega) só vale se tudo isto for verdade:
- o aperto e a soltura vieram de um aparelho de verdade, segundo o Windows (`origem == "mao"`). Clique simulado por
  programa (o `agir`, o Claude com controle da tela, um script) é recusado e registrado;
- todas as linhas do pedido foram mostradas (só o mouse de verdade rola a tela), e a janela está parada e sem outra por cima
  há pelo menos `ATRASO_BOTAO_S`;
- o aperto e a soltura caíram no mesmo botão do mesmo pedido.
Ação irreversível pede dois botões, em lugares trocados, no lugar da frase digitada.
Botão que só PARA, recusa ou fecha aceita qualquer clique: recusar nunca é perigoso.

O que isto não garante: que a tela não foi coberta ou imitada por um programa malicioso, nem que um programa com poder de
administrador não simule um mouse. Ver `docs/item22h_botoes_guardiao.md`.

Só biblioteca padrão; não lê nem grava arquivo; não executa nada.
"""

import threading
import unicodedata
from collections import namedtuple

from guardiao import delegacao as D
from guardiao import terminal as T

ATRASO_BOTAO_S = 1.2       # o pedido precisa estar na tela, parado e descoberto, por este tempo
INTERVALO_MOSTRAR_S = 1.0  # um programa que peça `mostrar` sem parar não prende a janela na tela
ATRASO_FECHAR_AVISO_S = 1.0    # um clique no X que já vinha não fecha o último aviso sem ele ser visto
ATRASO_PAGINA_S = 0.5      # cada parte de um texto longo só conta como vista depois deste tempo parada na tela
REDESENHO_S = 1.0          # com pedido aberto, a tela é refeita: apaga o que outro programa desenhou por cima
MAX_HISTORICO = 400        # linhas
MAX_RECUSAS_REGISTRADAS = 20
ORIGEM_MAO = "mao"
EM_BRANCO = "\u115f\u1160\u2800\u3164\uffa0"    # letras que não são espaço, mas aparecem em branco
AVISO_CLIQUE = "Clique ignorado: não veio do seu mouse (origem: %s)."
AVISO_S = 6.0              # por quanto tempo o aviso de clique ignorado fica na tela do pedido
DELEGACOES_PRONTAS = ((1, 10), (7, 30))    # (dias, teto) oferecidos por botão

Botao = namedtuple("Botao", "acao rotulo tipo so_mao")
Pedido = namedtuple("Pedido", "corpo resposta rotulo passos")
Tela = namedtuple("Tela", "chave texto fileiras")
Desenho = namedtuple("Desenho", "linhas botoes total visiveis aviso")

SUBIR = Botao("subir", "▲ Subir", "comum", False)
DESCER = Botao("descer", "▼ Descer", "comum", False)
FREIO = Botao("parar", "PARAR TUDO", "freio", False)
RECUSAR = Botao("recusar", "Recusar", "recusa", False)


class ErroJanela(Exception):
    """A janela não abriu ou não pôde ser desenhada."""


def interpretar_pergunta(texto, frase):
    """O que o botão responde a esta pergunta do portão, ou None se ela não é uma das conhecidas (só dá para recusar)."""
    finais = (
        ("Executar? (s/n): ", "s", "Autorizar", 1),
        ("Digite sim para autorizar (qualquer outra coisa recusa): ", "sim", "Autorizar", 1),
        ("Digite sim para desfazer (qualquer outra coisa recusa): ", "sim", "Autorizar desfazer", 1),
        ("Para executar, digite exatamente: %s\n> " % frase, frase, "Autorizar", 2),
    )
    for final, resposta, rotulo, passos in finais:
        if texto.endswith("\n" + final):
            return Pedido(texto[:-len(final)].strip("\n"), resposta, rotulo, passos)
    return None


def _largura(c):
    return 2 if unicodedata.east_asian_width(c) in "WF" or ord(c) > 0xFFFF else 1


def visivel(texto):
    """O que mudaria a ordem da linha (árabe, hebraico), se empilha nas vizinhas ou não aparece (espaço especial, controle)
    vira código: <U+05D0>. Assim dois textos diferentes não ficam iguais na tela. Letras parecidas de outro alfabeto
    ("a" latino e "a" cirílico) continuam parecidas."""
    saida = []
    anterior = ""
    for c in str(texto):
        categoria = unicodedata.category(c)
        if c in "\ufe0e\ufe0f" and anterior and unicodedata.category(anterior) == "So":
            continue                            # só escolhe o desenho do emoji que veio antes
        estranha = (unicodedata.bidirectional(c) in ("R", "AL", "AN") or categoria[0] == "M" or categoria in ("Zl", "Zp")
                    or (categoria == "Zs" and c != " ") or (categoria[0] == "C" and c not in "\n\t") or c in EM_BRANCO)
        saida.append("<U+%04X>" % ord(c) if estranha else "→   " if c == "\t" else c)
        anterior = c
    return "".join(saida)


def quebrar(texto, colunas, cabe=lambda linha: True):
    """Linhas de no máximo `colunas`, sem perder nenhum caractere visível: palavra comprida é partida, nunca cortada.
    `cabe(linha)` confere a largura com a letra de verdade (há caractere mais largo que uma coluna)."""
    colunas = max(2, colunas)
    saida = []
    for linha in str(texto).expandtabs(4).split("\n"):
        while True:
            soma = corte = 0
            espaco = None
            for i, c in enumerate(linha):
                soma += _largura(c)
                if soma > colunas:
                    break
                corte = i + 1
                if c == " ":
                    espaco = i + 1
            while corte > 1 and not cabe(linha[:corte]):
                corte, espaco = max(1, corte * 3 // 4), None
            if corte >= len(linha):
                saida.append(linha)
                break
            if espaco and linha[:espaco].strip():
                corte = espaco
            saida.append(linha[:corte])
            linha = linha[corte:]
    return saida


def colunas_de(medidas):
    return (medidas[0] - 4 * medidas[2]) // medidas[2] - 2


def compor(tela, medidas, rolagem, linhas=None, aviso=""):
    """Desenho da tela: linhas à vista, aviso logo acima dos botões e retângulo de cada botão.
    `medidas` = (largura, altura, largura e altura da letra)."""
    largura, altura, lw, lh = medidas
    margem, vao, alto = lw * 2, lh // 2, lh * 2
    linhas = quebrar(tela.texto, colunas_de(medidas)) if linhas is None else linhas
    fileiras = list(tela.fileiras)

    def cabem(n):
        return max(1, (altura - margem - n * (alto + vao) - margem) // lh - 1)
    if len(linhas) > cabem(len(fileiras)):
        fileiras.insert(0, (SUBIR, DESCER))
    visiveis = cabem(len(fileiras))
    rolagem = max(0, min(rolagem, len(linhas) - visiveis))
    botoes = []
    y = altura - margem - len(fileiras) * (alto + vao) + vao
    for fileira in fileiras:
        w = (largura - 2 * margem - vao * (len(fileira) - 1)) // len(fileira)
        for i, botao in enumerate(fileira):
            x = margem + i * (w + vao)
            botoes.append((botao, (x, y, x + w, y + alto)))
        y += alto + vao
    return rolagem, Desenho(linhas[rolagem:rolagem + visiveis], botoes, len(linhas), visiveis, aviso)


class TerminalBotoes(T.Terminal):
    AVISO_RESPONDA = "(responda nos botões)"

    def __init__(self, janela, frase, ao_frear=None, ao_comando=None, relogio=None, atraso=ATRASO_BOTAO_S):
        super().__init__(ler=None, escrever=self._guardar, ao_frear=ao_frear, atraso_minimo=0, relogio=relogio,
                         ao_comando=ao_comando)
        self.hello = None  # desligado, sem cadastro automático
        self._janela = janela
        self._frase = frase
        self._atraso_botao = atraso
        self._historico = []
        self._trava_historico = threading.Lock()
        self._versao = 0
        self._recusas = 0
        self._delegando = False
        self._fim = None                 # último aviso, depois que o guardião já parou de atender
        self._alerta = False             # há um aviso importante no histórico, ainda não mostrado
        self._chamada = None             # pergunta para a qual a janela já apareceu
        self._no_pc = None               # pergunta que o Flavio pediu para responder no PC
        self._mostrada_em = None         # último `mostrar` atendido
        self._passo = (None, 1)          # (pergunta, passo da confirmação)
        self._chave = None
        self._rolagem = 0
        self._desenho = None
        self._vistas = 0                 # quantas linhas, desde a primeira e sem pular nenhuma, já apareceram
        self._total = 1
        self._inteira = False            # o último desenho coube inteiro na janela
        self._desde = None               # desde quando a tela está parada, descoberta e desenhada
        self._volta = 0
        self._desenhada_em = 0.0         # quando os botões que estão na tela apareceram
        self._lugar = None
        self._apertado = None            # (chave, ação) do botão autorizador apertado de verdade
        self._refeita_em = None
        self._versao_na_tela = None
        self._pintado = None             # (pronto, aviso) do último desenho
        self._quebra = (None, None)      # texto já quebrado em linhas: (chave, linhas)
        self._aviso = ("", 0.0)

    # ------------------------------------------------------------------ histórico (qualquer fio)
    def _guardar(self, texto):
        with self._trava_historico:
            self._historico.extend(visivel(texto).split("\n"))
            del self._historico[:-MAX_HISTORICO]
            self._versao += 1

    # ------------------------------------------------------------------ o que mostrar
    def _tela(self):
        if self._fim is not None:
            return None, None, Tela("fim", self._fim, ((Botao("sair", "Fechar", "comum", False),),))
        with self._trava:
            pergunta = self._pergunta
        if pergunta is not None and not pergunta.pronta.is_set():
            pedido = interpretar_pergunta(pergunta.texto, self._frase)
            if pedido is None:
                texto = "Pedido que este guardião não reconhece. Só dá para recusar.\n\n" + visivel(pergunta.texto)
                return pergunta, None, Tela((pergunta, 0), texto, ((RECUSAR,), (FREIO,)))
            passo = self._passo[1] if self._passo[0] is pergunta else 1
            if passo == 1:
                rotulo = pedido.rotulo + (" (1 de 2)" if pedido.passos == 2 else "")
                fileira = (RECUSAR, Botao("autorizar", rotulo, "autoriza", True))
                texto = visivel(pedido.corpo)
            else:
                # Lugares trocados: um clique duplo no primeiro botão cai em "Recusar".
                fileira = (Botao("autorizar", "Autorizar mesmo assim (2 de 2)", "autoriza", True), RECUSAR)
                texto = "ATENÇÃO: esta ação não pode ser desfeita ou usa a internet.\nConfira de novo e confirme.\n" + visivel(pedido.corpo)
            if self.hello is not None and passo == pedido.passos:
                try:
                    codigo = self.hello.preparar(pergunta, texto, pedido, self._relogio())
                except Exception:
                    codigo = None  # a via opcional nunca tira os botões manuais
                if codigo:
                    texto += "\nWindows Hello (digital ou PIN) · confira o código " + codigo
                    opcao = Botao("hello", "Windows Hello (digital ou PIN)", "autoriza", True)
                    return pergunta, pedido, Tela((pergunta, passo, codigo), texto, (fileira, (opcao,), (FREIO,)))
            return pergunta, pedido, Tela((pergunta, passo), texto, (fileira, (FREIO,)))
        if self._delegando:
            categoria = sorted(D.CATEGORIAS)[0]
            texto = ("DELEGAR\nEscolha por quanto tempo o QUANTUM pode agir sem perguntar em \"%s\".\n"
                     "Vale só para isso, e você pode retirar quando quiser." % categoria)
            opcoes = tuple(Botao("delegar %s %d %d" % (categoria, dias, teto),
                                 "%d dia%s, até %d ações" % (dias, "" if dias == 1 else "s", teto), "autoriza", True)
                           for dias, teto in DELEGACOES_PRONTAS)
            return None, None, Tela("delegar", texto, (opcoes, (FREIO, Botao("voltar", "Voltar", "comum", False))))
        with self._trava_historico:
            texto = "\n".join(self._historico)
        return None, None, Tela("parado", "Nenhum pedido aberto. Os pedidos do QUANTUM aparecem aqui.\n\n" + texto, (
            (Botao("conferir auditoria", "Conferir auditoria", "comum", False),
             Botao("delegacoes", "Ver delegações", "comum", False)),
            (Botao("abrir_delegar", "Delegar notas...", "comum", False),
             Botao("revogar tudo", "Retirar delegações", "comum", False)),
            (FREIO, Botao("sair", "Fechar o guardião", "comum", False))))

    def _atualizar(self):
        """Redesenha se preciso e recalcula se os botões que autorizam já podem ser usados."""
        agora = self._relogio()
        pergunta, pedido, tela = self._tela()
        versao = self._versao
        nova = tela.chave != self._chave
        if nova:
            aberta = pergunta is not None
            if isinstance(self._chave, tuple) and (not aberta or self._chave[0] is not pergunta):
                self._janela.soltar()
            self._chave, self._rolagem = tela.chave, 0
            self._vistas, self._desde, self._apertado, self._inteira = 0, None, None, False
        if pergunta is None:
            self._chamada = self._no_pc = None
        elif self._chamada is not pergunta and self._deve_aparecer(pergunta):
            self._chamada = pergunta
            self._janela.chamar()
        if self._alerta and pergunta is None:
            self._alerta = False
            self._janela.chamar()
        medidas = self._janela.medidas()
        if tela.chave == "parado" and (nova or versao != self._versao_na_tela):
            self._rolagem = MAX_HISTORICO * 100                       # mostra o fim; `compor` limita
        if self._quebra[0] != (tela.texto, medidas):
            self._quebra = ((tela.texto, medidas), quebrar(tela.texto, colunas_de(medidas), self._janela.cabe))
        lugar = self._janela.lugar()
        self._rolagem, desenho = compor(tela, medidas, self._rolagem, self._quebra[1])
        self._volta = 1 - self._volta            # metade das letras em cada volta (0,1 s): a conferência não atrasa a janela
        livre = lugar is not None and self._janela.descoberto(self._pontos(desenho, medidas, self._volta))
        if not livre or lugar != self._lugar:
            self._zerar_espera()
        self._lugar = lugar
        aviso = self._aviso_da_tela(agora, desenho, livre)
        desenho = desenho._replace(aviso=aviso)
        pronto = self._pronto(agora)
        vencida = self._refeita_em is None or (pergunta is not None and agora - self._refeita_em >= REDESENHO_S)
        if vencida or desenho != self._desenho or self._pintado != pronto or self._janela.pede_desenho():
            copiado, self._inteira = self._janela.desenhar(desenho, pronto)
            if not copiado:
                # A tela ainda mostra o desenho velho: nenhum botão vale até conseguir desenhar.
                self._desenho = self._refeita_em = None
                self._zerar_espera()
                return pergunta, pedido, tela
            # Desenhar pode demorar: a espera conta a partir de agora, com o pedido já à vista.
            agora = self._relogio()
            self._refeita_em, self._pintado = agora, pronto
            if nova or self._desenho is None or desenho.botoes != self._desenho.botoes:
                self._desenhada_em = agora
        self._desenho, self._versao_na_tela, self._total = desenho, versao, desenho.total
        if not self._inteira:
            self._zerar_espera()
        elif livre:
            if self._desde is None:
                self._desde = agora
            elif self._rolagem <= self._vistas and agora - self._desde >= ATRASO_PAGINA_S:
                self._vistas = max(self._vistas, min(desenho.total, self._rolagem + desenho.visiveis))
        return pergunta, pedido, tela

    def _deve_aparecer(self, pergunta):
        """Com o pedido no celular, a janela só aparece se o Flavio pedir (22l, escolha dele em 26/12/2026). Se o pedido não foi
        ou não pode ir ao celular, aparece logo, como sempre. Aparecer não autoriza: as regras do clique são as mesmas."""
        if self.celular is None or self._no_pc is pergunta:
            return True
        return pergunta.oferecida and not self.celular.levado

    def mostrar(self):
        """Vem do botão "Autorizar neste PC", pelo canal. Vale só para o pedido aberto agora."""
        with self._trava:
            pergunta = self._pergunta
        agora = self._relogio()
        if pergunta is not None and (self._mostrada_em is None or agora - self._mostrada_em >= INTERVALO_MOSTRAR_S):
            self._mostrada_em = agora
            self._no_pc = pergunta
            self._chamada = None                 # se ele minimizou a janela, o segundo clique a traz de volta

    def _zerar_espera(self):
        """Recomeça a espera dos botões que autorizam. Recusar e parar não dependem dela."""
        self._desde = None
        if self._apertado is not None and self._apertado[2]:
            self._apertado = None

    def _aviso_da_tela(self, agora, desenho, livre):
        if self._aviso[0] and agora < self._aviso[1]:
            return self._aviso[0]
        if not any(b.so_mao for b, _r in desenho.botoes):
            return ""
        if not livre:
            return "Para autorizar, deixe esta janela inteira na tela, sem outra por cima."
        if self._vistas < desenho.total and self._rolagem + desenho.visiveis < desenho.total:
            if self._vistas < self._rolagem + desenho.visiveis:
                return "Leia esta parte; em um instante já dá para descer."
            return "Para autorizar, desça até o fim do texto."
        return ""

    @staticmethod
    def _pontos(desenho, medidas, volta=0):
        """Pontos que precisam estar descobertos: com botão que autoriza à vista, as colunas pares ou ímpares (`volta`) de cada
        linha escrita, além das beiradas, e uma fileira por botão. Sem ele, nada depende disto."""
        largura, _altura, lw, lh = medidas
        if not any(b.so_mao for b, _r in desenho.botoes):
            return []
        pontos = []
        for i, linha in enumerate(desenho.linhas):
            y = 2 * lw + i * lh + lh // 2
            pontos += [(x, y) for x in (2 * lw, largura // 2, largura - 2 * lw)]
            if linha.strip():                    # a linha toda: há letra mais larga que uma coluna
                pontos += [(x, y) for x in range(2 * lw + lw // 2 + volta * lw, largura - 2 * lw, 2 * lw)]
        for _b, (x0, y0, x1, y1) in desenho.botoes:
            pontos += [(x, (y0 + y1) // 2) for x in range(x0 + 2, x1 - 2, lw)]
            pontos += [((x0 + x1) // 2, (y0 + y1) // 2), (x0 + 2, y0 + 2), (x1 - 3, y0 + 2), (x0 + 2, y1 - 3), (x1 - 3, y1 - 3)]
        return pontos

    @staticmethod
    def _meio(r):
        return (r[0] + r[2]) // 2, (r[1] + r[3]) // 2

    def _pronto(self, agora):
        return self._vistas >= self._total and self._desde is not None and agora - self._desde >= self._atraso_botao

    # ------------------------------------------------------------------ mouse
    def _botao_em(self, x, y):
        for botao, (x0, y0, x1, y1) in (self._desenho.botoes if self._desenho else ()):
            if x0 <= x < x1 and y0 <= y < y1:
                return botao
        return None

    def _parou(self, tipo, x, y):
        """PARAR TUDO vale já no aperto, de qualquer origem: um pedido que chega antes da soltura não faz perder a parada."""
        botao = self._botao_em(x, y)
        if botao is None or botao.acao != "parar":
            return False
        self._apertado = None
        if tipo == "desce":
            self._fazer("parar", None, None)
        return True

    def _clique(self, tipo, x, y, origem, atual, idade=0.0):
        """Trata aperto ("desce") e soltura ("sobe"). Devolve False para encerrar o guardião. `idade`: há quantos segundos o
        clique aconteceu; ele vale para o que estava na tela naquela hora, não para o que apareceu depois."""
        if self._parou(tipo, x, y):
            return True
        momento = self._relogio() - max(0.0, idade)
        if momento < self._desenhada_em:
            self._apertado = None
            return True
        pergunta, pedido, tela = atual
        botao = self._botao_em(x, y)
        apertado, self._apertado = self._apertado, None
        if botao is None:
            return True
        if (botao.so_mao or botao in (SUBIR, DESCER)) and origem != ORIGEM_MAO:
            if tipo == "sobe":
                self._recusar_clique(origem)
            return True
        marca = (tela.chave, botao.acao, botao.so_mao)
        if tipo == "desce":
            if not botao.so_mao or self._pronto(momento):
                self._apertado = marca
            else:
                self._zerar_espera()         # quem clica sem ler (ou clicava em outra coisa) espera de novo
            return True
        if apertado != marca or (botao.so_mao and not self._pronto(momento)):
            return True
        return self._fazer(botao.acao, pergunta, pedido)

    def _rolar(self, linhas):
        """Nunca mais que uma tela por vez: nenhuma linha passa sem aparecer."""
        limite = max(1, self._desenho.visiveis - 2) if self._desenho else 1
        destino = max(0, self._rolagem + max(-limite, min(limite, linhas)))
        if self._desenho:
            destino = min(destino, max(0, self._total - self._desenho.visiveis))
            if any(b.so_mao for b, _r in self._desenho.botoes):
                destino = min(destino, max(self._vistas, self._rolagem if linhas < 0 else 0))    # não passa da parte não vista
        if destino != self._rolagem:             # o touchpad continua mandando rolagem depois do gesto: parada, não conta
            self._rolagem = destino
            self._zerar_espera()

    def _recusar_clique(self, origem):
        self._aviso = (AVISO_CLIQUE % origem, self._relogio() + AVISO_S)
        self._recusas += 1
        if self._recusas <= MAX_RECUSAS_REGISTRADAS:
            self.escrever(AVISO_CLIQUE % origem)
            self.ao_recusar_clique(origem)

    def _fazer(self, acao, pergunta, pedido):
        if acao == "subir":
            self._rolar(-MAX_HISTORICO * 100)
        elif acao == "descer":
            self._rolar(MAX_HISTORICO * 100)
        elif acao == "parar":
            self._delegando = False
            self.frear()
        elif acao == "sair":
            return False
        elif acao == "recusar":
            self._entregar(pergunta, "nao")
        elif acao == "hello":
            if self.hello is not None and (pedido.passos == 1 or self._passo == (pergunta, 2)):
                self.hello.solicitar(self, pergunta, pedido)
        elif acao == "autorizar":
            passo = self._passo[1] if self._passo[0] is pergunta else 1
            if passo < pedido.passos:
                self._passo = (pergunta, passo + 1)
            else:
                self._entregar(pergunta, pedido.resposta)
        elif acao in ("abrir_delegar", "voltar"):
            self._delegando = acao == "abrir_delegar"
        else:
            self._delegando = False
            if self.ao_comando is not None:
                self._comando_extra(acao)
        return True

    def _entregar(self, pergunta, resposta):
        """Presa à pergunta que estava na tela: nunca responde a outra que tenha chegado depois."""
        if not self._fechar_pergunta(pergunta, resposta):
            return
        self.escrever("Você clicou em %s." % ("Recusar" if resposta == "nao" else "Autorizar"))

    # ------------------------------------------------------------------ ciclo
    def abrir(self):
        try:
            self._janela.abrir(self.TITULO)
            self._atualizar()
        except ErroJanela:
            raise
        except Exception as erro:
            raise ErroJanela(type(erro).__name__) from None

    TITULO = "QUANTUM: guardião"

    def fechar(self):
        try:
            self._janela.fechar()
        except Exception:
            pass

    def chamar_atencao(self):
        """Aviso importante (auditoria, recibo, ação sem desfecho): a janela aparece assim que não houver pedido aberto. Só deixa
        o sinal, porque pode vir de outro fio; quem mexe na janela é o `_atualizar`."""
        self._alerta = True

    def avisar_e_sair(self, texto):
        """Mostra o último aviso na própria janela (o guardião não tem terminal) e espera ela ser fechada. Aqui nada autoriza.
        Devolve False se a janela falhou e o aviso pode não ter sido visto."""
        print(texto)                             # no modo com terminal também fica lá; sem terminal, não faz nada
        self._fim = visivel(texto)
        try:
            self._atualizar()                    # antes de chamar: ela pode guardar a janela do pedido que acabou
            self._janela.chamar()
            inicio = self._relogio()
            while True:
                atual = self._atualizar()        # janela que já não existe levanta aqui, antes de esperar por ela
                tipo, x, y, origem, idade = self._janela.esperar()
                if tipo in ("fechou", "esconder") and self._relogio() - inicio < ATRASO_FECHAR_AVISO_S:
                    continue
                if tipo in ("fechou", "esconder") or (tipo in ("desce", "sobe") and not self._clique(tipo, x, y, origem, atual, idade)):
                    return True
        except (Exception, KeyboardInterrupt):
            return False

    def laco(self):
        """Atende a janela até `Fechar o guardião` ou a janela deixar de existir. O X só a esconde (e recusa o pedido que
        estiver nela): fechar sem querer obrigaria a digitar a senha de novo. Qualquer falha encerra: nada é aprovado."""
        try:
            while True:
                atual = self._atualizar()
                tipo, x, y, origem, idade = self._janela.esperar()
                if tipo == "fechou":
                    return
                if tipo == "esconder":
                    if atual[0] is not None:
                        self._entregar(atual[0], "nao")
                    self._janela.esconder()
                elif tipo == "roda":
                    if origem == ORIGEM_MAO:
                        self._rolar(-y)
                elif tipo in ("desce", "sobe"):
                    # O clique vale para o que está DESENHADO: se o pedido mudou enquanto isso, ele não conta.
                    if self._parou(tipo, x, y):
                        continue
                    if self._tela()[2].chave == atual[2].chave and not self._clique(tipo, x, y, origem, atual, idade):
                        return
        except KeyboardInterrupt:
            return
        finally:
            self._encerrado.set()
            self.cancelar_pergunta()
