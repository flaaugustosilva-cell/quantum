"""Terminal do guardião (Etapa 02.2, pacote 02.2e): aprovação s/n e freio digitados FORA do agente.

Desenho: `docs/etapa02_2_guardiao.md`, seções 3.5, 3.6 e 3.8 (D2: provisório; a janela gráfica vem na 02.3).
- `laco()` roda no fio principal do guardião e lê uma linha por vez.
- `parar` (a qualquer momento, inclusive com uma pergunta aberta) aciona o freio: a pergunta vira recusa.
- Com uma pergunta aberta, a próxima linha é a resposta. Ctrl+C durante a pergunta vale como recusa.
- `sair` (sem pergunta aberta), Ctrl+C sem pergunta ou fim da entrada encerram o guardião.
- `perguntar(texto, cancelado)` é chamado pelo fio que atende o agente: mostra o texto e espera a resposta;
  devolve "" se o pedido for cancelado (agente caiu, freio).

Só biblioteca padrão; não lê nem grava arquivo; não executa nada. O texto da pergunta já foi conferido pelo
protocolo (sem caracteres de controle, ANSI ou bidi).
"""

import threading
from time import monotonic as _monotonic

ATRASO_MINIMO_S = 0.7    # linha que chega antes disso foi digitada para a pergunta ANTERIOR: é descartada
COMANDO_FREIO = "parar"
COMANDO_SAIR = "sair"
INTERVALO_S = 0.1


class _Pergunta:
    def __init__(self, texto=""):
        self.texto = texto
        self.pronta = threading.Event()
        self.resposta = ""
        self.mostrada_em = None
        self.oferecida = False          # já se tentou mandar ao celular
        self.limite = None              # depois deste instante nenhuma resposta vale


class Terminal:
    AVISO_RESPONDA = "(responda aqui; digite parar para o freio)"

    def __init__(self, ler=input, escrever=print, ao_frear=None, atraso_minimo=ATRASO_MINIMO_S, relogio=None,
                 ao_comando=None):
        self._atraso = atraso_minimo
        self._relogio = relogio or _monotonic
        self._ler = ler
        self._escrever = escrever
        self._ao_frear = ao_frear or (lambda: None)
        self.celular = None             # 22i: `celular.Celular`, só no guardião isolado e com o celular cadastrado
        self.ao_comando = ao_comando    # 02.4: delegar/revogar/delegacoes; devolve texto ou None
        self._trava = threading.Lock()
        self._pergunta = None
        self._encerrado = threading.Event()

    ao_recusar_clique = staticmethod(lambda origem: None)    # só a janela de botões usa

    def fechar(self):
        """A janela de botões fecha a janela; o terminal não tem o que fechar."""

    def mostrar(self):
        """22l: traz o pedido aberto para a tela. O terminal já o mostra; só a janela de botões tem o que fazer."""

    def chamar_atencao(self):
        """Há um aviso importante no histórico. No terminal ele já está à vista."""

    def avisar_e_sair(self, texto):
        """Último aviso antes de encerrar sem atender."""
        self.escrever(texto)

    def escrever(self, texto):
        try:
            self._escrever(texto)
            return True
        except Exception:
            return False

    # ------------------------------------------------------------------ chamado pelo fio do agente
    def perguntar(self, texto, cancelado, tempo=None):
        """Mostra `texto` e devolve a linha digitada; "" se cancelado, freio, Ctrl+C, guardião encerrado ou se
        `tempo` (segundos) passar sem resposta: a pergunta nunca fica aberta para sempre."""
        pergunta = _Pergunta(texto)
        with self._trava:
            if self._pergunta is not None or self._encerrado.is_set():
                return ""                     # uma pergunta por vez; nunca empilha aprovações
            self._pergunta = pergunta
        try:
            if not self.escrever(texto):
                # Pergunta que não apareceu na tela não pode ser aprovada (ex.: console sem emoji).
                self.escrever("Nao consegui mostrar o pedido nesta janela: recusado.")
                return ""
            pergunta.mostrada_em = self._relogio()
            self.escrever(self.AVISO_RESPONDA)
            if tempo is not None:
                pergunta.limite = self._relogio() + tempo
            self._no_celular("abrir", texto, lambda valor: self._responder_do_celular(pergunta, valor))
            pergunta.oferecida = True
            while not pergunta.pronta.wait(INTERVALO_S):
                self._no_celular("tique")
                if pergunta.limite is not None and self._relogio() >= pergunta.limite:
                    self.escrever("Pergunta retirada (sem resposta a tempo): nada foi aprovado.")
                    return ""
                if cancelado.is_set() or self._encerrado.is_set():
                    self.escrever("Pergunta retirada: nada foi aprovado.")
                    return ""
            if cancelado.is_set():
                return ""
            return pergunta.resposta
        finally:
            with self._trava:
                if self._pergunta is pergunta:
                    self._pergunta = None
            self._no_celular("fechar")

    def _no_celular(self, metodo, *argumentos):
        """O celular é um caminho a mais: se falhar, a pergunta continua na janela."""
        if self.celular is not None:
            try:
                getattr(self.celular, metodo)(*argumentos)
            except Exception:
                pass

    def _responder_do_celular(self, pergunta, valor):
        if not self._fechar_pergunta(pergunta, valor):
            return False
        self.escrever("Autorizado pelo celular, com a digital." if valor else "Recusado pelo celular.")
        return True

    def _fechar_pergunta(self, pergunta, valor, *, prazo=None, original=None):
        """A primeira resposta dada no prazo vale; as outras não mudam nada. Devolve se valeu."""
        with self._trava:
            if pergunta is None or self._pergunta is not pergunta or pergunta.pronta.is_set():
                return False
            if valor and pergunta.limite is not None and self._relogio() >= pergunta.limite:
                return False
            if prazo is not None and (self._relogio() >= prazo or pergunta.texto != original):
                return False
            pergunta.resposta = valor
            pergunta.pronta.set()
            return True

    def cancelar_pergunta(self):
        """No freio: a pergunta aberta vira recusa."""
        with self._trava:
            pergunta = self._pergunta
        if self._fechar_pergunta(pergunta, ""):
            self.escrever("Pergunta retirada (freio): nada foi aprovado.")

    # ------------------------------------------------------------------ fio principal
    def _responder(self, linha):
        with self._trava:
            pergunta = self._pergunta
        if pergunta is None:
            return False
        if pergunta.mostrada_em is None or self._relogio() - pergunta.mostrada_em < self._atraso:
            self.escrever("Resposta chegou antes de a pergunta aparecer: ignorada. Leia o pedido e responda de novo.")
            return True
        self._fechar_pergunta(pergunta, linha)
        return True

    def frear(self):
        self.cancelar_pergunta()
        try:
            self._ao_frear()
        finally:
            self.escrever("Freio acionado: nada é executado até reiniciar o guardião.")

    def _comando_extra(self, comando):
        try:
            resposta = self.ao_comando(comando)
        except Exception:
            resposta = "O comando falhou; nada mudou."
        if resposta is None:
            return False
        self.escrever(resposta)
        return True

    def laco(self):
        """Lê o terminal até `sair`, Ctrl+C sem pergunta aberta ou fim da entrada."""
        try:
            while True:
                try:
                    linha = self._ler("")
                except KeyboardInterrupt:
                    if self._responder(""):
                        self.escrever("Ctrl+C: recusado.")
                        continue
                    return
                except EOFError:
                    return
                comando = (linha or "").strip()
                if comando.casefold() == COMANDO_FREIO:
                    self.frear()
                elif self._responder(comando):
                    continue
                elif comando.casefold() == COMANDO_SAIR:
                    return
                elif comando and self.ao_comando is not None and self._comando_extra(comando):
                    continue
                elif comando:
                    self.escrever("Nenhuma pergunta aberta. Comandos: parar (freio), sair (encerra o guardião), "
                                  "delegar, revogar, delegacoes, conferir auditoria.")
        finally:
            self._encerrado.set()
            self.cancelar_pergunta()
