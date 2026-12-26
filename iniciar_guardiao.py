"""Inicia o guardião independente (Etapa 02.2, pacote 02.2e). Uso, num SEGUNDO terminal, na pasta do QUANTUM:

    python iniciar_guardiao.py

Desenho: `docs/etapa02_2_guardiao.md`. Este processo:
- escuta o pipe local (`guardiao/servidor.py`); só o agente com a chave do início atual conversa com ele;
- EXECUTA só o catálogo fechado de alterações (D3): hoje, `criar_nota` e o `desfazer` dela, pelo portão de sempre
  (`autorizacao.py`, via `porta_acao.PortaLocal`), com a pergunta de aprovação neste terminal;
- RESPONDE às perguntas de aprovação do portão do agente (leituras e transmissões, que o agente executa na v0):
  a pergunta aparece aqui e a resposta volta presa ao pedido;
- não tem terminal (`ferramentas/abrir-guardiao.ps1` usa o `pythonw.exe`): avisos e erros aparecem na janela dele;
- no Windows, tudo se responde por BOTÃO (`guardiao/botoes.py`), e só o clique de um mouse de verdade autoriza;
- com o celular cadastrado (22i, `guardiao/celular.py`), a mesma pergunta vai também para ele, e a digital responde;
- `parar` aqui aciona o freio (vale também para o agente); Ctrl+C durante uma pergunta vale como recusa;
- grava os recibos (D9) e a sua auditoria em `dados_guardiao/`; a auditoria do portão continua a de sempre.

Sem rede, sem subprocesso. Início manual (D1); o início automático com o Windows é decisão à parte.
"""

import os
import sys
import threading

import autorizacao
import caminhos_dados
import notas
import porta_acao
from guardiao import dacl
from guardiao import delegacao as D
from guardiao import auditoria as A
from guardiao import botoes as B
from guardiao import celular as C
from guardiao import janela_windows
from guardiao import servidor as S
from guardiao import terminal as T

# A pergunta é retirada antes de o agente desistir (porta_guardiao.TEMPO_ACAO_S = 600 s): o guardião sempre
# responde, a vaga se libera e um "s" atrasado nunca cai numa pergunta velha.
TEMPO_PERGUNTA_S = 540.0
JA_AVISADO = 2                    # código de saída: houve erro, e o Flavio já o leu na janela do guardião
TITULO = "QUANTUM: guardião (v0). Deixe esta janela aberta. Comandos: parar (freio), sair."


def catalogo(avisar=None):
    """Catálogo FECHADO do que o guardião executa (D3). Mudar esta lista é mudança de governança."""
    registro, _estado = notas.registro_criar_nota(avisar=avisar)
    return registro


def isolado(pasta):
    """True só no guardião isolado: a conta `quantum-exec` existe, e programa e pasta estão em C:\\QuantumExec, que a conta do Flavio lê e não
    grava (22d). Fora dele o arquivo de recibos pode ser editado, e por isso não vale para o `desfazer`."""
    def igual(a, b):
        return os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))
    return (os.name == "nt" and igual(pasta, A.PASTA_ISOLADA)
            and igual(os.path.dirname(os.path.abspath(__file__)), os.path.dirname(A.PASTA_ISOLADA))
            and dacl.ler_sid_cliente(pasta) is not None and dacl.sid_da_conta() is not None)


class Executor:
    """Liga o servidor ao portão de sempre, com a pergunta no terminal do guardião."""

    def __init__(self, terminal, registro, pasta=A.PASTA_PADRAO, arquivo_auditoria=None,
                 tempo_pergunta=TEMPO_PERGUNTA_S, usar_recibos_gravados=False):
        self._tempo_pergunta = tempo_pergunta
        self._terminal = terminal
        self._local = threading.local()
        if arquivo_auditoria is None:
            # Mesmo arquivo que o main usa (ancorado na pasta do programa; o antigo da raiz, se for só ele):
            # nunca um `dados/` relativo à pasta onde o guardião foi aberto.
            arquivo_auditoria = caminhos_dados.resolver_caminho(
                caminhos_dados.caminho_dados("quantum_auditoria.jsonl"))
        self.arquivo_auditoria = arquivo_auditoria
        self._arquivo_recibos = A.Recibos(pasta)

        def porta(recibos):
            return porta_acao.PortaLocal(registro, ler_terminal=self._ler, escrever=self._anotar,
                                         arquivo_auditoria=arquivo_auditoria, recibos_iniciais=recibos)
        try:
            self.porta = porta(self._arquivo_recibos.para_o_portao() if usar_recibos_gravados else None)
        except (A.ErroAuditoria, ValueError):
            self.porta = porta(None)                 # falha fechada: nenhum recibo gravado vale
            terminal.escrever("Aviso: não consegui usar os recibos gravados; o desfazer só vale para notas novas.")
        self.delegacoes = None
        self._registrar_guardiao = None
        self._freio_guardiao = None

    # O portão escreve o pedido em várias linhas e depois pergunta: junta tudo numa pergunta só.
    def _anotar(self, texto):
        linhas = getattr(self._local, "linhas", None)
        if linhas is None:
            self._terminal.escrever(texto)
        else:
            linhas.append(str(texto))

    def ligar_delegacoes(self, delegacoes, registrar, freio):
        """02.4 (P9): delegação por categoria. Só vale no caminho `propor`, em que o GUARDIÃO executa a ferramenta
        do catálogo; nunca no `aprovar`, em que quem executa é o agente."""
        self.delegacoes = delegacoes
        self._registrar_guardiao = registrar
        self._freio_guardiao = freio

    def _delegada(self, ferramenta, codigo):
        """Categoria que cobre a ação, ou None. Gasta uma ação do teto: só chamar na hora da pergunta. `codigo` é o
        hash da ação, o mesmo da linha dela na auditoria do portão, para ligar os dois registros (B5)."""
        if self.delegacoes is None or self._freio_guardiao is None or self._freio_guardiao.is_set():
            return None
        try:
            categoria = self.delegacoes.usar(ferramenta)
            if categoria is not None:
                # Levanta se a auditoria falhar: sem registro, a pergunta vai ao Flavio.
                self._registrar_guardiao("delegacao_usada", {"ferramenta": ferramenta, "categoria": categoria,
                                                               "codigo": codigo})
                if not self.delegacoes.no_prazo(categoria):
                    return None                      # venceu ou foi retirada enquanto era gravada
            return categoria
        except Exception:
            return None                              # falha fechada: a pergunta vai ao Flavio

    def _ler(self, pergunta):
        linhas = getattr(self._local, "linhas", None) or []
        self._local.linhas = []
        cancelado = getattr(self._local, "cancelado", None) or threading.Event()
        # B4 (22c): o portão só pergunta depois de validar e simular; pedido inválido não gasta o teto.
        delegavel, self._local.delegavel = getattr(self._local, "delegavel", None), None    # vale para UMA pergunta só
        categoria = self._delegada(*delegavel) if delegavel and not cancelado.is_set() else None
        if categoria is not None:
            if cancelado.is_set() or self._freio_guardiao.is_set():
                return ""                            # freio ou queda enquanto a delegação era gravada: recusa
            for linha in linhas + [pergunta, "Aprovado por delegação (%s)." % categoria]:
                self._terminal.escrever(linha)
            return "sim"
        return self._terminal.perguntar("\n".join(linhas + [pergunta]), cancelado, self._tempo_pergunta)

    def _rodar(self, cancelado, chamada):
        self._local.linhas = []
        self._local.cancelado = cancelado
        try:
            return chamada()
        finally:
            for linha in self._local.linhas:
                self._terminal.escrever(linha)
            self._local.linhas = None
            self._local.cancelado = None
            self._local.delegavel = None

    def executar(self, pedido, cancelado):
        argumentos = dict(pedido["argumentos"])
        self._local.delegavel = (pedido["ferramenta"], autorizacao.hash_acao(pedido["ferramenta"], argumentos))
        dados = self._rodar(cancelado, lambda: self.porta.propor(
            pedido["ferramenta"], argumentos, motivo=pedido["motivo"], risco=pedido["risco"]))
        self._guardar_recibo(pedido["ferramenta"], dados)
        return dados

    def desfazer(self, pedido, cancelado):
        dados = self._rodar(cancelado, lambda: self.porta.desfazer(pedido["codigo"]))
        if dados.get("executada"):
            self._marcar_desfeito(dados.get("hash") or pedido["codigo"])
        return dados

    def recibos(self):
        return self.porta.recibos_pendentes()

    def aprovar(self, pedido, cancelado):
        cabecalho = ("\n=== Pedido do QUANTUM: %s (o agente executa; você só aprova aqui) ==="
                     % pedido["ferramenta"])
        return self._terminal.perguntar(cabecalho + "\n" + pedido["pergunta"], cancelado, self._tempo_pergunta)

    def frear(self):
        self._terminal.cancelar_pergunta()
        self.porta.acionar_freio()

    # D9: o recibo (só caminho, tamanho, SHA-256 e estado) fica na pasta do guardião. O `desfazer` usa o recibo da
    # memória do portão; só o guardião isolado a preenche com os recibos gravados, uma vez, ao abrir (22d).
    def _guardar_recibo(self, ferramenta, dados):
        resultado = dados.get("resultado") if isinstance(dados, dict) else None
        recibo = resultado.get("recibo") if isinstance(resultado, dict) else None
        if not dados.get("executada") or not isinstance(recibo, dict) or not dados.get("hash"):
            return
        try:
            self._arquivo_recibos.guardar({"codigo": dados["hash"], "ferramenta": ferramenta, "caminho": recibo.get("caminho"),
                                   "tamanho": recibo.get("tamanho"), "sha256": recibo.get("sha256"),
                                   "estado": "ativo"})
        except A.ErroAuditoria:
            self._terminal.escrever("Aviso: não consegui gravar o recibo desta nota no guardião.")
            self._terminal.chamar_atencao()

    def _marcar_desfeito(self, codigo):
        try:
            for recibo in self._arquivo_recibos.pendentes():
                if recibo["codigo"].startswith(codigo) or codigo.startswith(recibo["codigo"]):
                    self._arquivo_recibos.marcar(recibo["codigo"], "desfeito")
                    return
        except A.ErroAuditoria:
            self._terminal.escrever("Aviso: a nota foi desfeita, mas não consegui atualizar o recibo; ela pode reaparecer na lista.")
            self._terminal.chamar_atencao()


def montar(terminal, pasta=A.PASTA_PADRAO, endereco=None, familia=None, registro=None, arquivo_auditoria=None,
           tempo_pergunta=TEMPO_PERGUNTA_S):
    """Monta o guardião (sem iniciar). Separado de `principal` para os testes."""
    executor = Executor(terminal, registro if registro is not None else catalogo(terminal.escrever), pasta,
                        arquivo_auditoria, tempo_pergunta, usar_recibos_gravados=isolado(pasta))
    guardiao = S.Guardiao(endereco or S.endereco_padrao(pasta), executor.executar, executor.desfazer,
                          executor.recibos, pasta, familia=familia, ao_frear=executor.frear,
                          avisar=terminal.escrever, aprovar=executor.aprovar,
                          sid_cliente=dacl.ler_sid_cliente(pasta))
    executor.ligar_delegacoes(D.Delegacoes(pasta), guardiao.auditoria.registrar, guardiao.freio)

    def registrar(tipo, dados):
        try:
            guardiao.auditoria.registrar(tipo, dados)
            return True
        except A.ErroAuditoria:
            return False

    def comando(linha):
        if linha.casefold().split() == ["conferir", "auditoria"]:
            return A.texto_da_conferencia(guardiao.auditoria.conferir())
        if guardiao.freio.is_set() and linha.casefold().split()[:1] == ["delegar"]:
            return "Freio acionado: nada pode ser delegado. Feche e abra o guardião."
        return D.interpretar_comando(linha, executor.delegacoes, registrar)
    terminal.ao_comando = comando
    guardiao.ao_mostrar = terminal.mostrar
    guardiao.ao_alertar = terminal.chamar_atencao
    # 22i: só no guardião isolado, onde a conta do Flavio não consegue trocar a chave do celular.
    chaves = C.ler_chaves(pasta) if isolado(pasta) else None
    if chaves is not None:
        ligar_celular(terminal, guardiao, chaves["assina"], registrar)
        terminal.escrever("Celular cadastrado: os pedidos também chegam nele, e a digital autoriza.")
    return guardiao, executor


def ligar_celular(terminal, guardiao, publica, registrar):
    terminal.celular = C.Celular(publica, autorizacao.FRASE_CONFIRMACAO, guardiao.enviar_ao_celular, registrar)
    guardiao.ao_celular = terminal.celular.receber


def criar_terminal(ao_frear, argumentos=(), janela=None):
    """Botões no Windows; texto digitado nos outros sistemas ou com o argumento `digitar` (a saída de emergência).

    Se a janela não abre, levanta `B.ErroJanela`: o guardião NÃO volta sozinho para o texto digitado, que outro
    programa pode digitar."""
    if "digitar" in argumentos or (janela is None and not janela_windows.disponivel()):
        terminal = T.Terminal(ao_frear=ao_frear)
        terminal.escrever(TITULO)
        return terminal
    terminal = B.TerminalBotoes(janela or janela_windows.JanelaWindows(), autorizacao.FRASE_CONFIRMACAO,
                                ao_frear=ao_frear)
    terminal.abrir()
    return terminal


def principal(argumentos=None):
    caixa = {}
    try:
        terminal = criar_terminal(lambda: caixa["guardiao"].acionar_freio("terminal"),
                                  sys.argv[1:] if argumentos is None else argumentos)
    except B.ErroJanela:
        print("Não consegui abrir a janela de botões; o guardião não atende sem ela. Nada foi alterado.\n"
              "Para responder digitando, abra com: ferramentas\\guardiao-isolado.cmd digitar")
        return 1
    try:
        return _atender(terminal, caixa)
    except Exception as erro:
        # Sem terminal, um erro sumiria sem ninguém ver.
        visto = terminal.avisar_e_sair("O guardião parou por um erro (%s). Nada mais pode ser autorizado até ele abrir de novo. Se havia "
                               "uma ação em andamento, confira o resultado." % type(erro).__name__)
        return 1 if visto is False else JA_AVISADO
    finally:
        terminal.fechar()


def _atender(terminal, caixa):
    try:
        guardiao, _executor = montar(terminal)
    except OSError:
        terminal.avisar_e_sair("Não consegui abrir o canal: talvez outro guardião já esteja aberto. Nada foi alterado.")
        return JA_AVISADO
    except A.ErroAuditoria:
        terminal.avisar_e_sair("A auditoria do guardião falhou; ele não atende sem ela. Nada foi alterado.")
        return JA_AVISADO
    caixa["guardiao"] = guardiao
    terminal.ao_recusar_clique = lambda origem: guardiao._registrar("clique_recusado", {"origem": origem})
    guardiao.iniciar()
    terminal.escrever("Pronto. Agora abra o QUANTUM.")
    try:
        if guardiao.atencao:
            terminal.chamar_atencao()
        terminal.laco()
    finally:
        terminou = guardiao.parar()
        if terminou:
            terminal.escrever("Guardião encerrado.")
    if not terminou:
        # Fica na janela do guardião até o Flavio fechar: ele não tem terminal.
        visto = terminal.avisar_e_sair("O guardião fechou antes de terminar tudo. Se havia uma ação em andamento, ela pode ter "
                               "ficado pela metade: confira o resultado e o aviso ao abrir de novo.")
        return 1 if visto is False else JA_AVISADO
    return 0


if __name__ == "__main__":
    raise SystemExit(principal())
