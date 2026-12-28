"""P11 (21/12/2026, aprovado pelo Flavio no cartão) — pedidos do celular para o QUANTUM do PC.

O celular deixa na ponte (rota /v1/fila) um pedido curto CIFRADO com a chave da Conta QUANTUM. Aqui, o comando
`fila` (digitado pelo Flavio no PC):
1. lê a fila com a chave do PC (assinatura QP2, a mesma do P6: ferramentas/conta_pc.py);
2. pede o código da conta sem mostrar (nunca gravado) e decifra os pedidos NA MEMÓRIA;
3. mostra cada pedido e pergunta "fazer agora? (sim/nao)". Com "sim", o pedido entra no QUANTUM como se o Flavio
   o tivesse digitado; toda ação que ele gerar passa pela porta única e pelo guardião, com a pergunta de sempre;
4. apaga da fila os pedidos já tratados (aceitos ou recusados). Pedido inválido também sai da fila.

Nunca executa nada sozinho, nunca roda sem o Flavio presente, não grava nada em disco. Comandos que mudam modo,
mandam algo para fora ou mexem na própria fila (os PROIBIDOS do sugestao_frase, mais `fila` e `sair`) são recusados;
a exceção é `criar nota`, que já pede o sim do guardião.
Ciclo: Perceber → Decidir (o Flavio) → Agir (pela porta); autonomia nível 1 (propõe; quem decide é o Flavio).
"""
import datetime
import json

MAX_PEDIDO = 400
VALIDADE = datetime.timedelta(hours=24)      # a mesma da ponte (`FILA.validadeMs` do worker.js)
FOLGA_RELOGIO = datetime.timedelta(minutes=10)   # diferença aceita entre o relógio do celular e o do PC
# Dos PROIBIDOS do sugestao_frase, só estes podem vir do celular: o pedido mais útil e já passa pela porta.
LIBERADOS_DO_CELULAR = frozenset({"criar nota"})
CAMINHO = "/v1/fila"
TEMPO_S = 20


class ErroFila(Exception):
    """Mensagem pronta para a tela, sem segredo dentro."""


def _cliente_padrao():
    import httpx
    return httpx.Client(timeout=TEMPO_S, follow_redirects=False, trust_env=False)


class Ponte:
    """GET e POST assinados em /v1/fila. `cliente` simulado nos testes."""

    def __init__(self, cliente=None, pasta=None):
        from ferramentas import conta_pc
        self._c = conta_pc
        self._cliente = cliente
        self._pasta = pasta or conta_pc.PASTA_PADRAO

    def _preparar(self):
        chave, nova = self._c.carregar_aparelho(self._pasta)
        url = self._c.ler_ponte(self._pasta)
        if nova or not url:
            raise ErroFila("Este PC ainda não está ligado à ponte. Rode antes: python ferramentas\\conta_pc.py")
        return chave, url

    def ler(self):
        import httpx
        chave, url = self._preparar()
        cab = {"authorization": self._c.assinar(chave, "GET", CAMINHO), "origin": self._c.ORIGEM_APP}
        try:
            if self._cliente is None:
                with _cliente_padrao() as c:
                    status, bruto = self._c._ler_com_teto(c, url + CAMINHO, cab)
            else:
                status, bruto = self._c._ler_com_teto(self._cliente, url + CAMINHO, cab)
        except httpx.HTTPError:
            raise ErroFila("Não consegui falar com a ponte (sem internet?).") from None
        except self._c.ErroConta as erro:
            raise ErroFila(str(erro)) from None
        corpo = _json(bruto)
        if status != 200:
            raise ErroFila(self._c.MENSAGENS.get(corpo.get("erro"), f"A ponte respondeu {status}. Se for 404, faça o Deploy do worker novo."))
        itens = corpo.get("fila")
        return [i for i in itens if isinstance(i, dict) and isinstance(i.get("id"), str)][:20] if isinstance(itens, list) else []

    def apagar(self, ids):
        import httpx
        if not ids:
            return
        chave, url = self._preparar()
        corpo = json.dumps({"acao": "apagar", "ids": list(ids)[:20]}, separators=(",", ":"))
        cab = {"authorization": self._c.assinar(chave, "POST", CAMINHO, corpo), "origin": self._c.ORIGEM_APP,
               "content-type": "application/json"}
        try:
            if self._cliente is None:
                with _cliente_padrao() as c:
                    r = c.post(url + CAMINHO, content=corpo.encode(), headers=cab)
            else:
                r = self._cliente.post(url + CAMINHO, content=corpo.encode(), headers=cab)
        except httpx.HTTPError:
            raise ErroFila("Não consegui apagar os pedidos tratados da fila; eles voltam a aparecer no próximo `fila`.") from None
        if r.status_code != 200:
            raise ErroFila("A ponte não apagou os pedidos tratados; eles voltam a aparecer no próximo `fila`.")


def _json(bruto):
    try:
        v = json.loads(bruto)
        return v if isinstance(v, dict) else {}
    except ValueError:
        return {}


def pedido_valido(texto, proibidos=None):
    """Devolve o texto limpo, ou None se não pode virar entrada do QUANTUM.

    Normaliza como o main.py (sem acento, minúsculas, pontuação no fim) e barra por FAMÍLIA: os padrões do
    sugestao_frase (que já cobrem "verificar desligada", "usar  nuvem"...) e mais `fila`, `sair`, `tela`,
    `corrigir rota`, `registrar experiencia`, `desfazer`, `parar`. A única exceção é `criar nota`.
    """
    import re

    import pedido_comum
    from comandos import sem_acentos
    from sugestao_frase import _PADROES_PROIBIDOS
    if not isinstance(texto, str):
        return None
    texto = " ".join(texto.split())
    if not texto or len(texto) > MAX_PEDIDO or not texto.isprintable():
        return None
    norma = re.sub(r"[\s.!?,;:]+$", "", sem_acentos(texto).casefold())
    norma = " ".join(norma.split())
    if re.match(r"criar\s+nota\b", norma):
        return texto
    if re.match(r"(fila|sair|tela|parar|desfazer|corrigir\s+rota|registrar\s+experiencia)\b", norma):
        return None
    if any(p.search(norma) for p in _PADROES_PROIBIDOS):
        return None
    if proibidos and any(norma == n or norma.startswith(n + " ") for n in proibidos):
        return None
    if pedido_comum.acao_de_tela(texto):  # "clique em Arquivo" viraria `agir tarefa`: a tela é só daqui
        return None
    return texto


def quando_foi_enviado(em, agora):
    """(texto, aviso ou None) da data que veio DENTRO do pedido cifrado (`em`, posta pelo celular). A data que a
    ponte informa não é usada: quem controla a ponte poderia mudá-la (B3, 22f)."""
    try:
        data = datetime.datetime.fromisoformat(em)
        if data.tzinfo is None:
            raise ValueError
        local = data.astimezone()
    except (TypeError, ValueError, OverflowError, OSError):
        return "data desconhecida", "o pedido não traz uma data válida"
    texto = local.strftime("%d/%m/%Y %H:%M")
    if data - agora > FOLGA_RELOGIO:
        return texto, "a data está no futuro: confira o relógio do celular e o do PC"
    if agora - data > VALIDADE + FOLGA_RELOGIO:
        return texto, "é antigo; a ponte já deveria ter apagado este pedido"
    return texto, None


def _agora():
    return datetime.datetime.now(datetime.timezone.utc)


def tratar(ponte, pedir_codigo, perguntar, escrever, processar, proibidos, agora=_agora):
    """Roda o comando `fila`. `processar(texto)` = o QUANTUM tratando a entrada (como se fosse digitada)."""
    from ferramentas import conta_pc
    try:
        itens = ponte.ler()
    except ErroFila as erro:
        escrever(f"\n⚠️ {erro}\n")
        return
    if not itens:
        escrever("\nNenhum pedido do celular esperando.\n")
        return
    escrever(f"\n📱 {len(itens)} pedido(s) do celular esperando. Nada é feito sem o seu sim.\n")
    try:
        chave = conta_pc.derivar_chave(pedir_codigo("Código da conta (não aparece ao digitar): "))
    except conta_pc.ErroConta as erro:
        escrever(f"\n⚠️ {erro} Os pedidos continuam na fila.\n")
        return
    except (EOFError, KeyboardInterrupt, OSError):
        escrever("\nCancelado. Os pedidos continuam na fila.\n")
        return
    tratados = []
    try:
        _percorrer(itens, chave, perguntar, escrever, processar, proibidos, tratados, agora())
    finally:
        _apagar(ponte, tratados, escrever)


def _percorrer(itens, chave, perguntar, escrever, processar, proibidos, tratados, agora):
    from ferramentas import conta_pc
    vistos = set()
    for n, item in enumerate(itens, 1):
        try:
            claro = _json(conta_pc.decifrar(item.get("dados"), chave).encode())
        except conta_pc.ErroConta:
            escrever(f"\nPedido {n}: não deu para ler (código diferente?). Fica na fila.\n")
            continue
        texto = pedido_valido(claro.get("pedido"), proibidos)
        if texto is None:
            escrever(f"\nPedido {n}: recusado (comando que não pode vir do celular, ou texto inválido). Saiu da fila.\n")
            tratados.append(item["id"])
            continue
        em = claro.get("em")
        if isinstance(em, str) and (em, texto) in vistos:
            escrever(f"\nPedido {n}: repetição de um pedido já mostrado agora. Saiu da fila.\n")
            tratados.append(item["id"])
            continue
        if isinstance(em, str):
            vistos.add((em, texto))
        quando, aviso = quando_foi_enviado(em, agora)
        escrever(f"\nPedido {n} do celular (enviado em {quando}): «{texto}»\n")
        if aviso:
            escrever(f"⚠️ Atenção: {aviso}. Se você não acabou de mandar isto, responda nao.\n")
        try:
            resposta = perguntar("Fazer agora, como se você tivesse digitado? (sim/nao) ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            escrever("\nParei. Os pedidos não tratados continuam na fila.\n")
            break
        tratados.append(item["id"])
        if resposta in ("sim", "s"):
            try:
                processar(texto)
            except KeyboardInterrupt:
                escrever("\nPedido interrompido. Ele sai da fila (não é refeito sozinho); os seguintes ficam.\n")
                break
        else:
            escrever("Pedido descartado.\n")


def _apagar(ponte, ids, escrever):
    try:
        ponte.apagar(ids)
    except ErroFila as erro:
        escrever(f"\n⚠️ {erro}\n")
