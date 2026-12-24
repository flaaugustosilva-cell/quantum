"""Botões do guardião (24/12/2026; pedido do Flavio): toda ordem dada no guardião vira um botão.

Etapa do ciclo: agir. Nível de autonomia: não muda. Cada botão vale só para o pedido que está na tela.

Mesmo contrato do `terminal.Terminal` (`perguntar`, `escrever`, `frear`, `laco`), com uma janela no lugar do texto digitado.
Este módulo decide; quem desenha e lê o mouse é `janela_windows.py`. O teclado não responde nada.

Botão que AUTORIZA (ou delega) só vale se tudo isto for verdade:
- o aperto e a soltura vieram de um aparelho de verdade, segundo o Windows (`origem == "mao"`). Clique simulado por
  programa (o `agir`, o Claude com controle da tela, um script) é recusado e registrado;
- o pedido foi mostrado até o fim, e a tela está parada e descoberta há pelo menos `ATRASO_BOTAO_S`;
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
REDESENHO_S = 1.0          # com pedido aberto, a tela é refeita: apaga o que outro programa desenhou por cima
MAX_HISTORICO = 400        # linhas
MAX_RECUSAS_REGISTRADAS = 20
ORIGEM_MAO = "mao"
AVISO_CLIQUE = "Clique ignorado: veio de um programa, não do seu mouse (origem: %s). Nada foi autorizado."
DELEGACOES_PRONTAS = ((1, 10), (7, 30))    # (dias, teto) oferecidos por botão

Botao = namedtuple("Botao", "acao rotulo tipo so_mao")
Pedido = namedtuple("Pedido", "corpo resposta rotulo passos")
Tela = namedtuple("Tela", "chave texto fileiras")
Desenho = namedtuple("Desenho", "linhas botoes total visiveis")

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


def quebrar(texto, colunas):
    """Linhas de no máximo `colunas`, sem perder nenhum caractere visível: palavra comprida é partida, nunca cortada."""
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
            if corte >= len(linha):
                saida.append(linha)
                break
            if espaco and linha[:espaco].strip():
                corte = espaco
            saida.append(linha[:corte])
            linha = linha[corte:]
    return saida


def compor(tela, medidas, rolagem):
    """Desenho da tela: linhas à vista e retângulo de cada botão. `medidas` = (largura, altura, largura e altura da letra)."""
    largura, altura, lw, lh = medidas
    margem, vao, alto = lw * 2, lh // 2, lh * 2
    linhas = quebrar(tela.texto, (largura - 2 * margem) // lw - 2)
    fileiras = list(tela.fileiras)

    def cabem(n):
        return max(1, (altura - margem - n * (alto + vao) - margem) // lh)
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
    return rolagem, Desenho(linhas[rolagem:rolagem + visiveis], botoes, len(linhas), visiveis)


class TerminalBotoes(T.Terminal):
    AVISO_RESPONDA = "(responda nos botões)"

    def __init__(self, janela, frase, ao_frear=None, ao_comando=None, relogio=None, atraso=ATRASO_BOTAO_S):
        super().__init__(ler=None, escrever=self._guardar, ao_frear=ao_frear, atraso_minimo=0, relogio=relogio,
                         ao_comando=ao_comando)
        self._janela = janela
        self._frase = frase
        self._atraso_botao = atraso
        self._historico = []
        self._trava_historico = threading.Lock()
        self._versao = 0
        self._recusas = 0
        self._delegando = False
        self._passo = (None, 1)          # (pergunta, passo da confirmação)
        self._chave = None
        self._rolagem = 0
        self._desenho = None
        self._lida = False               # a última linha já apareceu
        self._desde = None               # desde quando a tela está parada, descoberta e desenhada
        self._lugar = None
        self._apertado = None            # (chave, ação) do botão autorizador apertado de verdade
        self._refeita_em = None
        self._versao_na_tela = None

    # ------------------------------------------------------------------ histórico (qualquer fio)
    def _guardar(self, texto):
        with self._trava_historico:
            self._historico.extend(str(texto).split("\n"))
            del self._historico[:-MAX_HISTORICO]
            self._versao += 1

    # ------------------------------------------------------------------ o que mostrar
    def _tela(self):
        with self._trava:
            pergunta = self._pergunta
        if pergunta is not None and not pergunta.pronta.is_set():
            pedido = interpretar_pergunta(pergunta.texto, self._frase)
            if pedido is None:
                texto = "Pedido que este guardião não reconhece. Só dá para recusar.\n\n" + pergunta.texto
                return pergunta, None, Tela((pergunta, 0), texto, ((RECUSAR,), (FREIO,)))
            passo = self._passo[1] if self._passo[0] is pergunta else 1
            if passo == 1:
                rotulo = pedido.rotulo + (" (1 de 2)" if pedido.passos == 2 else "")
                fileira = (RECUSAR, Botao("autorizar", rotulo, "autoriza", True))
                texto = "PEDIDO DE AUTORIZAÇÃO\n" + pedido.corpo
            else:
                # Lugares trocados: um clique duplo no primeiro botão cai em "Recusar".
                fileira = (Botao("autorizar", "Autorizar mesmo assim (2 de 2)", "autoriza", True), RECUSAR)
                texto = "ATENÇÃO: esta ação não pode ser desfeita ou usa a internet.\nConfira de novo e confirme.\n" + pedido.corpo
            return pergunta, pedido, Tela((pergunta, passo), texto, (fileira, (FREIO,)))
        if self._delegando:
            categoria = sorted(D.CATEGORIAS)[0]
            texto = ("DELEGAR\nEscolha por quanto tempo o QUANTUM pode agir sem perguntar em \"%s\".\n"
                     "Vale só para isso, e você pode retirar quando quiser." % categoria)
            opcoes = tuple(Botao("delegar %s %d %d" % (categoria, dias, teto),
                                 "%d dia%s, até %d ações" % (dias, "" if dias == 1 else "s", teto), "autoriza", True)
                           for dias, teto in DELEGACOES_PRONTAS)
            return None, None, Tela("delegar", texto, (opcoes, (Botao("voltar", "Voltar", "comum", False),)))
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
            if aberta and (not isinstance(self._chave, tuple) or self._chave[0] is not pergunta):
                self._janela.chamar()
            elif not aberta and isinstance(self._chave, tuple):
                self._janela.soltar()
            self._chave, self._rolagem = tela.chave, 0
            self._lida, self._desde, self._apertado = False, None, None
        medidas = self._janela.medidas()
        if tela.chave == "parado" and (nova or versao != self._versao_na_tela):
            self._rolagem = MAX_HISTORICO * 100                       # mostra o fim; `compor` limita
        lugar = self._janela.lugar()
        self._rolagem, desenho = compor(tela, medidas, self._rolagem)
        parada = lugar is not None and lugar == self._lugar and all(
            self._janela.descoberto(*self._meio(r)) for b, r in desenho.botoes if b.so_mao)
        self._lugar = lugar
        if not parada:
            self._desde = self._apertado = None
        antes = self._pronto(agora)
        vencida = self._refeita_em is None or (pergunta is not None and agora - self._refeita_em >= REDESENHO_S)
        if nova or vencida or desenho != self._desenho or not self._pintado == antes or self._janela.pede_desenho():
            self._pintado = antes
            if not self._janela.desenhar(desenho, antes):
                self._desde = None
                self._refeita_em = None
                return pergunta, pedido, tela
            self._refeita_em = agora
        self._desenho, self._versao_na_tela = desenho, versao
        if self._rolagem + desenho.visiveis >= desenho.total:
            self._lida = True
        if parada and self._desde is None:
            self._desde = agora
        return pergunta, pedido, tela

    _pintado = None

    @staticmethod
    def _meio(r):
        return (r[0] + r[2]) // 2, (r[1] + r[3]) // 2

    def _pronto(self, agora):
        return self._lida and self._desde is not None and agora - self._desde >= self._atraso_botao

    # ------------------------------------------------------------------ mouse
    def _botao_em(self, x, y):
        for botao, (x0, y0, x1, y1) in (self._desenho.botoes if self._desenho else ()):
            if x0 <= x < x1 and y0 <= y < y1:
                return botao
        return None

    def _clique(self, tipo, x, y, origem, atual):
        """Trata aperto ("desce") e soltura ("sobe"). Devolve False para encerrar o guardião."""
        pergunta, pedido, tela = atual
        botao = self._botao_em(x, y)
        apertado, self._apertado = self._apertado, None
        if botao is None:
            return True
        if botao.so_mao and origem != ORIGEM_MAO:
            if tipo == "sobe":
                self._recusar_clique(origem)
            return True
        marca = (tela.chave, botao.acao)
        if tipo == "desce":
            if not botao.so_mao or self._pronto(self._relogio()):
                self._apertado = marca
            return True
        if apertado != marca or (botao.so_mao and not self._pronto(self._relogio())):
            return True
        return self._fazer(botao.acao, pergunta, pedido)

    def _recusar_clique(self, origem):
        self._recusas += 1
        if self._recusas <= MAX_RECUSAS_REGISTRADAS:
            self.escrever(AVISO_CLIQUE % origem)
            self.ao_recusar_clique(origem)

    def _fazer(self, acao, pergunta, pedido):
        if acao == "subir":
            self._rolagem = max(0, self._rolagem - max(1, self._desenho.visiveis - 2))
        elif acao == "descer":
            self._rolagem += max(1, self._desenho.visiveis - 2)
        elif acao == "parar":
            self._delegando = False
            self.frear()
        elif acao == "sair":
            return False
        elif acao == "recusar":
            self._entregar(pergunta, "nao")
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
        with self._trava:
            if self._pergunta is not pergunta or pergunta.pronta.is_set():
                return
            pergunta.resposta = resposta
            pergunta.pronta.set()
        self.escrever("Recusado." if resposta == "nao" else "Autorizado por botão.")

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

    def avisar_e_sair(self, texto):
        print(texto)

    def laco(self):
        """Atende a janela até `Fechar o guardião` ou a janela ser fechada. Qualquer falha encerra: nada é aprovado."""
        try:
            while True:
                atual = self._atualizar()
                tipo, x, y, origem = self._janela.esperar()
                if tipo == "fechou":
                    return
                if tipo == "roda":
                    self._rolagem = max(0, self._rolagem - y)
                elif tipo in ("desce", "sobe"):
                    # O clique vale para o que está DESENHADO: se o pedido mudou enquanto isso, ele não conta.
                    if self._tela()[2].chave == atual[2].chave and not self._clique(tipo, x, y, origem, atual):
                        return
        except KeyboardInterrupt:
            return
        finally:
            self._encerrado.set()
            self.cancelar_pergunta()
