"""Auditoria própria do guardião e recibos do `desfazer` (Etapa 02.2, pacote 02.2b).

Desenho: `docs/etapa02_2_guardiao.md`, seção 3.9 (integridade e recuperação) e D9 (recibos), aprovada pelo
Flavio em 17/12/2026.

O que este módulo faz, e só isso:
- grava a auditoria do guardião num JSONL **só de acréscimo**, uma linha por evento, com `seq` sequencial e
  `fsync` a cada linha (uma queda perde no máximo a linha que estava sendo escrita);
- na abertura, confere o arquivo: linha final cortada vai para `quarentena_<data>.jsonl` (cópia conferida por
  SHA-256) e uma linha `recuperacao` é acrescentada; buracos, repetições e linhas inválidas no meio são
  **avisados**, nunca apagados;
- ancora uma vez o histórico antigo (`dados/quantum_auditoria.jsonl`): só **lê** o arquivo e grava o SHA-256 e o
  tamanho na auditoria nova. Não copia, não move, não altera (regra "o código nunca move, copia nem apaga `dados/`";
  a cópia prevista no desenho foi trocada pela âncora, mais restritiva, para não duplicar dado pessoal);
- guarda os recibos do `desfazer` (D9) só com metadados: código, ferramenta, caminho relativo `notas/<nome>.md`,
  tamanho, SHA-256 e estado. Nenhum conteúdo de nota, nenhum dado pessoal desnecessário.

Tudo fica numa pasta própria (padrão `dados_guardiao/` na pasta do programa, nunca na pasta de onde ele foi aberto;
fora de `guardiao/`, ignorada pelo Git e fora da
auditoria de código). Sem rede, sem subprocesso, sem desserializar objetos: só JSON de texto.
Uma instância por pasta: o servidor do guardião (02.2c) é um processo só; dentro dele uma trava protege os fios
(o freio roda num fio próprio). Depois de qualquer falha de gravação a instância fica "quebrada" e recusa tudo até
ser reaberta (aí a recuperação põe o pedaço em quarentena): nunca grava depois de um pedaço nem repete `seq`.
Limites conhecidos da v0: o mesmo usuário do Windows pode editar estes arquivos; dois processos na mesma pasta não
são impedidos aqui (fica para a 02.2c). Desde a 02.3 (P9) cada evento traz `anterior`, o SHA-256 da linha anterior (encadeamento, tarefa 21); a ACL
vem de C:\\QuantumExec, só gravável pela conta `quantum-exec` (ferramentas/preparar-conta-guardiao.ps1).
"""

import datetime
import hashlib
import json
import os
import re
import threading

RAIZ_PROGRAMA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA_PACOTE = os.path.dirname(os.path.abspath(__file__))
# 02.3 (P9): com o guardião isolado, o programa dele roda de uma cópia em C:\QuantumExec\programa (só a conta
# `quantum-exec` grava lá; a do Flavio só lê). O agente acha a pasta do guardião ali quando ela existe.
PASTA_ISOLADA = "C:\\QuantumExec\\programa\\dados_guardiao"
PASTA_PADRAO = (PASTA_ISOLADA if os.name == "nt" and os.path.isdir(PASTA_ISOLADA)
                and os.environ.get("QUANTUM_SUITE_DE_TESTES") != "1"
                else os.path.join(RAIZ_PROGRAMA, "dados_guardiao"))
ARQUIVO = "auditoria.jsonl"
RECIBOS = "recibos.json"

TIPO_SEGURO = re.compile(r"[a-z][a-z0-9_]{0,39}", re.ASCII)
LINHA_MAXIMA = 8192            # bytes por linha da auditoria
RECIBOS_MAXIMOS = 500          # o desfazer só vale para operações recentes

FERRAMENTAS_COM_RECIBO = frozenset({"criar_nota"})
ESTADOS_RECIBO = frozenset({"ativo", "desfeito", "expirado"})
# Mesmo formato do nome que o `criar nota` aceita (notas.py): letras, números, _ e -, até 40, sem espaço nem ponto.
CAMINHO_NOTA = re.compile(r"notas/([A-Za-z0-9][A-Za-z0-9_-]{0,39})\.md", re.ASCII)
NOMES_RESERVADOS = frozenset({"con", "prn", "aux", "nul"} | {"com%d" % i for i in range(1, 10)}
                             | {"lpt%d" % i for i in range(1, 10)})
CODIGO = re.compile(r"[0-9a-f]{12,64}", re.ASCII)
SHA256 = re.compile(r"[0-9a-f]{64}", re.ASCII)
CAMPOS_RECIBO = ("codigo", "ferramenta", "caminho", "tamanho", "sha256", "estado")
_MODO_DONO = 0o600
GENESE = "0" * 64              # `anterior` do primeiro evento encadeado


class ErroAuditoria(Exception):
    """Falha que o guardião deve tratar como "não registrado": a ação não segue."""


def _agora():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def _sha256_arquivo(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


def _fsync_pasta(pasta):
    """Garante que a criação ou o renome de um arquivo sobreviva a uma queda (onde o sistema permite)."""
    if os.name == "nt":
        return
    fd = os.open(pasta, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _criar_novo(caminho):
    """Abre um arquivo NOVO já só para o dono (sem passar pela umask larga). Falha se existir."""
    return os.fdopen(os.open(caminho, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), _MODO_DONO),
                     "wb")


def _normal(caminho):
    return os.path.normcase(os.path.realpath(caminho))


def preparar_pasta(pasta):
    """Cria a pasta do guardião só para o dono (0o700 onde o sistema respeita). Nunca dentro do pacote guardiao/."""
    real = _normal(pasta)
    pacote = _normal(PASTA_PACOTE)
    if real == pacote or real.startswith(pacote + os.sep):
        raise ErroAuditoria("a pasta de dados do guardião não pode ficar dentro de guardiao/")
    try:
        os.makedirs(pasta, mode=0o700, exist_ok=True)
        if os.name != "nt":
            os.chmod(pasta, 0o700)
    except OSError as e:
        raise ErroAuditoria("não consegui preparar a pasta do guardião") from e
    return os.path.abspath(pasta)


def _evento_valido(linha):
    try:
        ev = json.loads(linha.decode("utf-8"))
    except (ValueError, UnicodeDecodeError, RecursionError):
        return None
    if not isinstance(ev, dict):
        return None
    seq = ev.get("seq")
    if not isinstance(seq, int) or isinstance(seq, bool) or seq < 1:
        return None
    return ev


def _ler_linhas(caminho):
    """Devolve (linhas completas, pedaço final sem \n ou b"")."""
    if not os.path.exists(caminho):
        return [], b""
    with open(caminho, "rb") as f:
        bruto = f.read()
    if not bruto:
        return [], b""
    linhas = bruto.split(b"\n")
    return linhas[:-1], linhas[-1]


CHAVE = "chave_guardiao"
TAMANHO_CHAVE = 32


def gravar_chave(pasta, chave):
    """Chave do aperto de mão (3.2): nova a cada início do guardião, só para o dono, troca atômica.
    Quem tiver a chave conversa com o guardião; na v0 o próprio usuário consegue lê-la (ACL na 02.3)."""
    if not isinstance(chave, bytes) or len(chave) != TAMANHO_CHAVE:
        raise ErroAuditoria("chave do guardião inválida")
    pasta = preparar_pasta(pasta)
    destino = os.path.join(pasta, CHAVE)
    temporario = destino + ".nova"
    try:
        if os.path.exists(temporario):
            os.remove(temporario)
        with _criar_novo(temporario) as f:
            f.write(chave)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temporario, destino)
        _fsync_pasta(pasta)
    except OSError as e:
        raise ErroAuditoria("não consegui gravar a chave do guardião") from e
    return destino


def ler_chave(pasta=PASTA_PADRAO):
    """Lado do agente (02.2d): lê a chave atual. Falha fechada se faltar ou tiver tamanho errado."""
    try:
        with open(os.path.join(os.path.abspath(pasta), CHAVE), "rb") as f:
            chave = f.read(TAMANHO_CHAVE + 1)
    except OSError as e:
        raise ErroAuditoria("o guardião não está rodando (sem chave)") from e
    if len(chave) != TAMANHO_CHAVE:
        raise ErroAuditoria("chave do guardião inválida")
    return chave


_ID_PEDIDO = re.compile(r"[0-9a-f]{32}", re.ASCII)
_NOME_FERRAMENTA = re.compile(r"[a-z][a-z0-9_]{0,63}", re.ASCII)


def _pedidos_auditados(pasta):
    """(ids com `inicio_execucao`, abertos: id -> ferramenta). Só lê; formatos conferidos (o arquivo pode ter sido
    editado pelo mesmo usuário: nada fora do formato chega ao terminal)."""
    linhas, _ = _ler_linhas(os.path.join(os.path.abspath(pasta), ARQUIVO))
    vistos, abertas = set(), {}
    for linha in linhas:
        ev = _evento_valido(linha)
        if ev is None or not isinstance(ev.get("id"), str) or not _ID_PEDIDO.fullmatch(ev["id"]):
            continue
        if ev.get("tipo") == "inicio_execucao":
            vistos.add(ev["id"])
            if ev.get("pedido") == "aprovar":
                continue                       # pergunta de aprovação: nada executa no guardião (02.2e)
            f = ev.get("ferramenta")
            abertas[ev["id"]] = f if isinstance(f, str) and _NOME_FERRAMENTA.fullmatch(f) else "?"
        elif ev.get("tipo") in ("resultado", "desfecho_desconhecido"):
            abertas.pop(ev["id"], None)
    return vistos, abertas


def execucoes_sem_desfecho(pasta=PASTA_PADRAO):
    """3.7: `inicio_execucao` sem `resultado` nem `desfecho_desconhecido` com o mesmo id. Só lê."""
    return [{"id": i, "ferramenta": f} for i, f in _pedidos_auditados(pasta)[1].items()]


def pedidos_ja_recebidos(pasta=PASTA_PADRAO):
    """Ids que já tiveram `inicio_execucao`: o servidor nunca os executa de novo, nem depois de reiniciar."""
    return _pedidos_auditados(pasta)[0]


def conferir_somente_leitura(pasta=PASTA_PADRAO):
    """Para o comando `conferir auditoria`: só lê, nunca recupera, nunca grava (seguro com o guardião rodando)."""
    caminho = os.path.join(os.path.abspath(pasta), ARQUIVO)
    try:
        linhas, pedaco = _ler_linhas(caminho)
        quarentenas = sorted(n for n in os.listdir(pasta) if n.startswith("quarentena_")) if os.path.isdir(pasta) else []
    except OSError as e:
        raise ErroAuditoria("não consegui ler a auditoria do guardião") from e
    info = _conferir_linhas(linhas)
    info["linha_final_incompleta"] = pedaco != b""
    info["quarentenas"] = quarentenas
    return info


def texto_da_conferencia(info):
    """Resultado da conferência em português, para o terminal do guardião e o do QUANTUM."""
    if not info["linhas"] and not info["linha_final_incompleta"] and not info.get("fim_alterado"):
        return ("Registro do guardião: vazio ou não encontrado neste PC. "
                "Se o guardião já foi usado aqui, isso não é normal.")
    problemas = []
    if info["cadeia_quebrada"]:
        problemas.append("encadeamento quebrado: houve edição ou corte perto do evento %s"
                         % ", ".join(str(n) for n in info["cadeia_quebrada"][:5]))
    if info["buracos"]:
        problemas.append("faltam eventos na sequência")
    if info["repetidos"]:
        problemas.append("há eventos com número repetido")
    if info["invalidas"]:
        problemas.append("%d linha(s) que não são eventos" % info["invalidas"])
    if info.get("gravacao_falhou"):
        problemas.append("uma gravação falhou; feche e abra o guardião")
    if info.get("fim_alterado"):
        problemas.append("o fim do registro não é o que este guardião gravou")
    linhas = ["Registro do guardião: %d linhas." % info["linhas"]]
    linhas += ["PROBLEMA: %s." % p for p in problemas] or ["Nenhuma alteração encontrada."]
    if info["linha_final_incompleta"]:
        linhas.append("A última linha está incompleta (gravação em curso ou queda); o guardião a separa ao reabrir.")
    if info["quarentenas"]:
        linhas.append("Pedaços guardados depois de quedas: %d." % len(info["quarentenas"]))
    if "fim_alterado" not in info:
        linhas.append("Daqui não dá para ver se as últimas linhas foram apagadas: confira também na janela do guardião.")
    linhas.append("Nada foi mudado no registro.")
    return "\n".join(linhas)


def pid_do_guardiao(pasta=PASTA_PADRAO):
    """02.3 (P9): o `pid` do último `guardiao_inicio` da auditoria (que só o guardião isolado grava), ou None.
    Só lê."""
    try:
        linhas, _pedaco = _ler_linhas(os.path.join(os.path.abspath(pasta), ARQUIVO))
    except OSError:
        return None
    for linha in reversed(linhas):
        ev = _evento_valido(linha)
        if ev is not None and ev.get("tipo") == "guardiao_inicio":
            pid = ev.get("pid")
            return pid if isinstance(pid, int) and not isinstance(pid, bool) and pid > 0 else None
    return None


class Auditoria:
    """JSONL só de acréscimo com `seq`, `fsync` e recuperação de linha cortada. Uma instância por pasta."""

    def __init__(self, pasta=PASTA_PADRAO):
        self.pasta = preparar_pasta(pasta)
        self.caminho = os.path.join(self.pasta, ARQUIVO)
        self.avisos = []
        self._ultimo_seq = 0
        self._ultimo_hash = None   # 02.3 (tarefa 21): SHA-256 da última linha inteira, para o encadeamento
        self._tem_ancora = False
        self._quebrada = False
        self._trava = threading.Lock()
        try:
            self._abrir()
        except OSError as e:
            raise ErroAuditoria("não consegui abrir a auditoria do guardião") from e

    # ------------------------------------------------------------------ abertura e recuperação
    def _abrir(self):
        linhas, pedaco = _ler_linhas(self.caminho)
        info = _conferir_linhas(linhas)
        self._ultimo_seq = info["ultimo_seq"]
        self._ultimo_hash = info["ultimo_hash"]
        self._tem_ancora = info["tem_ancora"]
        if info["cadeia_quebrada"]:
            self.avisos.append("encadeamento da auditoria quebrado nos seq %s: houve edição ou corte (nada foi apagado)"
                               % info["cadeia_quebrada"][:5])
        if info["buracos"] or info["repetidos"] or info["invalidas"]:
            self.avisos.append("auditoria com problemas: buracos %s, repetidos %s, linhas inválidas %d (nada foi apagado)"
                               % (info["buracos"][:5], info["repetidos"][:5], info["invalidas"]))
        quarentenas_orfas = info["quarentenas_citadas"]
        if pedaco:
            nome = self._quarentena(pedaco, sum(len(l) + 1 for l in linhas))
            dados = {"motivo": "linha_cortada", "quarentena": nome}
            ev = _evento_valido(pedaco)
            if ev is not None:
                # A queda foi logo antes do \n: o evento estava inteiro. Não reaproveita o seq dele.
                self._ultimo_seq = max(self._ultimo_seq, ev["seq"])
                dados["evento_inteiro_seq"] = ev["seq"]
                self.avisos.append("a quarentena %s guarda um evento inteiro (seq %d)" % (nome, ev["seq"]))
            self.registrar("recuperacao", dados)
            quarentenas_orfas = quarentenas_orfas | {nome}
        # Queda entre o corte e a linha `recuperacao`: quarentena sem evento correspondente.
        for nome in sorted(n for n in os.listdir(self.pasta) if n.startswith("quarentena_")):
            if nome not in quarentenas_orfas:
                self.registrar("recuperacao", {"motivo": "quarentena_sem_registro", "quarentena": nome})

    def _quarentena(self, pedaco, tamanho_bom):
        """Copia a linha cortada para a quarentena (conferida) e só então tira do arquivo principal."""
        nome = "quarentena_%s.jsonl" % datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        destino = os.path.join(self.pasta, nome)
        with _criar_novo(destino) as f:
            f.write(pedaco)
            f.flush()
            os.fsync(f.fileno())
        if _sha256_arquivo(destino) != hashlib.sha256(pedaco).hexdigest():
            raise ErroAuditoria("a cópia da linha cortada não confere; nada foi alterado")
        _fsync_pasta(self.pasta)
        with open(self.caminho, "r+b") as f:
            f.truncate(tamanho_bom)
            f.flush()
            os.fsync(f.fileno())
        self.avisos.append("linha cortada movida para %s" % nome)
        return nome

    # ------------------------------------------------------------------ gravação
    def registrar(self, tipo, dados=None):
        """Acrescenta um evento. Devolve o `seq`. Qualquer falha vira ErroAuditoria (a ação não deve seguir)."""
        if not isinstance(tipo, str) or not TIPO_SEGURO.fullmatch(tipo):
            raise ErroAuditoria("tipo de evento inválido")
        dados = {} if dados is None else dados
        if not isinstance(dados, dict) or any(k in ("seq", "quando", "tipo", "anterior") for k in dados):
            raise ErroAuditoria("dados do evento inválidos")
        with self._trava:
            if self._quebrada:
                raise ErroAuditoria("a auditoria falhou antes; reabra o guardião para recuperar")
            evento = {"seq": self._ultimo_seq + 1, "quando": _agora(), "tipo": tipo}
            evento.update(dados)
            evento["anterior"] = self._ultimo_hash or GENESE
            try:
                linha = json.dumps(evento, ensure_ascii=False, sort_keys=True, allow_nan=False).encode("utf-8") + b"\n"
            except (TypeError, ValueError) as e:
                raise ErroAuditoria("evento não é JSON simples") from e
            if len(linha) > LINHA_MAXIMA:
                raise ErroAuditoria("evento grande demais para a auditoria")
            novo = not os.path.exists(self.caminho)
            try:
                fd = os.open(self.caminho, os.O_WRONLY | os.O_CREAT | os.O_APPEND | getattr(os, "O_BINARY", 0),
                             _MODO_DONO)
                with os.fdopen(fd, "ab") as f:
                    escrito = f.write(linha)
                    f.flush()
                    os.fsync(f.fileno())
                if escrito != len(linha):
                    raise OSError("gravação incompleta")
                if novo:
                    _fsync_pasta(self.pasta)
            except OSError as e:
                # O pedaço (se houver) fica no fim do arquivo: nada mais é gravado até reabrir e pô-lo em quarentena.
                self._quebrada = True
                raise ErroAuditoria("não consegui gravar a auditoria; o guardião precisa ser reaberto") from e
            self._ultimo_seq = evento["seq"]
            self._ultimo_hash = hashlib.sha256(linha[:-1]).hexdigest()
            return evento["seq"]

    # ------------------------------------------------------------------ leitura (comando `conferir auditoria`)
    def conferir(self):
        """Como `conferir_somente_leitura`, e compara o fim do arquivo com o que este processo gravou: apagar as
        últimas linhas não quebra a cadeia, então só quem gravou percebe (vale enquanto o guardião está aberto)."""
        with self._trava:
            info = conferir_somente_leitura(self.pasta)
            info["gravacao_falhou"] = self._quebrada
            info["fim_alterado"] = not self._quebrada and (info["ultimo_seq"], info["ultimo_hash"]) != (self._ultimo_seq, self._ultimo_hash)
        info["avisos"] = list(self.avisos)
        return info

    # ------------------------------------------------------------------ histórico antigo
    def ancorar_historico(self, origem):
        """Só lê o histórico antigo e grava SHA-256 e tamanho na auditoria nova (uma vez). Não copia nem altera."""
        if self._tem_ancora:
            return None
        nome = os.path.basename(origem)
        try:
            if not os.path.isfile(origem):
                self.registrar("historico_anterior", {"arquivo": nome, "estado": "ausente"})
                self._tem_ancora = True
                return None
            tamanho = os.path.getsize(origem)
            sha = _sha256_arquivo(origem)
            if _sha256_arquivo(origem) != sha or os.path.getsize(origem) != tamanho:
                raise ErroAuditoria("o histórico mudou durante a leitura; nada foi ancorado")
        except OSError as e:
            raise ErroAuditoria("não consegui ler o histórico antigo") from e
        self.registrar("historico_anterior", {"arquivo": nome, "estado": "ancorado", "sha256": sha, "tamanho": tamanho})
        self._tem_ancora = True
        return sha


def _conferir_linhas(linhas):
    """Confere `seq` e, desde a 02.3, o encadeamento: cada evento com `anterior` precisa trazer o SHA-256 da
    linha anterior (ou GENESE se for a primeira). Linhas antigas, sem `anterior`, continuam aceitas (só não são
    protegidas). Editar, apagar ou inserir uma linha no meio quebra a cadeia a partir dali."""
    vistos, repetidos, invalidas, esperado, buracos, ultimo = set(), [], 0, 1, [], 0
    tem_ancora, citadas = False, set()
    hash_anterior, quebrada, encadeada = None, [], False
    for linha in linhas:
        ev = _evento_valido(linha)
        hash_linha = hashlib.sha256(linha).hexdigest()
        if ev is None:
            invalidas += 1
            hash_anterior = hash_linha
            continue
        if "anterior" in ev:
            if ev["anterior"] != (hash_anterior or GENESE):
                quebrada.append(ev["seq"])
            encadeada = True
        elif encadeada:
            quebrada.append(ev["seq"])          # depois do primeiro evento encadeado, todos precisam de `anterior`
        hash_anterior = hash_linha
        seq = ev["seq"]
        if seq in vistos:
            repetidos.append(seq)
        elif seq != esperado and not (ev.get("tipo") == "recuperacao" and seq == esperado + 1
                                      and ev.get("evento_inteiro_seq") == esperado):
            # (o evento inteiro que foi para a quarentena por falta só do \n está explicado: não é buraco)
            buracos.append((esperado, seq))
        vistos.add(seq)
        esperado = max(esperado, seq + 1)
        ultimo = max(ultimo, seq)
        if ev.get("tipo") == "historico_anterior":
            tem_ancora = True
        if ev.get("tipo") == "recuperacao" and isinstance(ev.get("quarentena"), str):
            citadas.add(ev["quarentena"])
    return {"linhas": len(linhas), "ultimo_seq": ultimo, "buracos": buracos, "repetidos": repetidos,
            "invalidas": invalidas, "tem_ancora": tem_ancora, "quarentenas_citadas": citadas,
            "cadeia_quebrada": quebrada, "ultimo_hash": hash_anterior}


# ---------------------------------------------------------------------- recibos do desfazer (D9)
def validar_recibo(recibo):
    """Só os 6 campos de metadados, com formato fechado. Nunca conteúdo da nota."""
    if not isinstance(recibo, dict) or set(recibo) != set(CAMPOS_RECIBO):
        raise ErroAuditoria("recibo precisa ter exatamente: " + ", ".join(CAMPOS_RECIBO))
    if not isinstance(recibo["codigo"], str) or not CODIGO.fullmatch(recibo["codigo"]):
        raise ErroAuditoria("código do recibo inválido")
    if recibo["ferramenta"] not in FERRAMENTAS_COM_RECIBO:
        raise ErroAuditoria("ferramenta sem recibo")
    caminho = recibo["caminho"]
    achado = CAMINHO_NOTA.fullmatch(caminho) if isinstance(caminho, str) else None
    if achado is None or achado.group(1).lower() in NOMES_RESERVADOS:
        raise ErroAuditoria("caminho do recibo precisa ser notas/<nome>.md")
    t = recibo["tamanho"]
    if not isinstance(t, int) or isinstance(t, bool) or not 0 <= t <= 10_000_000:
        raise ErroAuditoria("tamanho do recibo inválido")
    if not isinstance(recibo["sha256"], str) or not SHA256.fullmatch(recibo["sha256"]):
        raise ErroAuditoria("SHA-256 do recibo inválido")
    if recibo["estado"] not in ESTADOS_RECIBO:
        raise ErroAuditoria("estado do recibo inválido")
    return {k: recibo[k] for k in CAMPOS_RECIBO}


class Recibos:
    """Recibos do `desfazer` gravados na pasta do guardião (D9), para sobreviver a uma queda.

    O arquivo é reescrito inteiro de forma atômica (temporário + fsync + renome). Se estiver corrompido ou ilegível,
    nada é sobrescrito: o guardião recusa o desfazer até alguém olhar (falha fechada)."""

    def __init__(self, pasta=PASTA_PADRAO):
        self.pasta = preparar_pasta(pasta)
        self.caminho = os.path.join(self.pasta, RECIBOS)
        self._trava = threading.Lock()

    def _ler(self):
        try:
            if not os.path.exists(self.caminho):
                return []
            with open(self.caminho, "rb") as f:
                dados = json.loads(f.read().decode("utf-8"))
            if not isinstance(dados, dict) or dados.get("versao") != 1 or not isinstance(dados.get("recibos"), list):
                raise ValueError
            return [validar_recibo(r) for r in dados["recibos"]]
        except OSError as e:
            raise ErroAuditoria("não consegui ler os recibos; nada foi alterado") from e
        except (ValueError, UnicodeDecodeError, ErroAuditoria) as e:
            raise ErroAuditoria("arquivo de recibos corrompido; nada foi alterado") from e

    def _gravar(self, recibos):
        temporario = self.caminho + ".novo"
        corpo = json.dumps({"versao": 1, "recibos": recibos}, ensure_ascii=False, sort_keys=True).encode("utf-8")
        try:
            fd = os.open(temporario, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, "O_BINARY", 0), _MODO_DONO)
            with os.fdopen(fd, "wb") as f:
                f.write(corpo)
                f.flush()
                os.fsync(f.fileno())
            os.replace(temporario, self.caminho)
            _fsync_pasta(self.pasta)
        except OSError as e:
            raise ErroAuditoria("não consegui gravar os recibos; o arquivo anterior continua valendo") from e

    def guardar(self, recibo):
        """Guarda um recibo novo. Devolve quantos recibos AINDA ATIVOS saíram pelo limite (o chamador audita)."""
        novo = validar_recibo(recibo)
        with self._trava:
            recibos = self._ler()
            # Nota idêntica recriada: mesma ação, mesmo código. `criar_nota` só cria arquivo que não existe, então a
            # nota do recibo antigo já tinha sido desfeita ou apagada à mão, e ele não serve mais (B6, 22c).
            recibos = [r for r in recibos if r["codigo"] != novo["codigo"]]
            recibos.append(novo)
            ativos_perdidos = 0
            while len(recibos) > RECIBOS_MAXIMOS:
                # Primeiro saem os que já não servem ao desfazer; só depois o ativo mais antigo.
                indice = next((k for k, r in enumerate(recibos) if r["estado"] != "ativo"), 0)
                ativos_perdidos += recibos[indice]["estado"] == "ativo"
                del recibos[indice]
            self._gravar(recibos)
            return ativos_perdidos

    def obter(self, codigo):
        for r in self._ler():
            if r["codigo"] == codigo:
                return dict(r)
        return None

    def marcar(self, codigo, estado):
        if estado not in ESTADOS_RECIBO:
            raise ErroAuditoria("estado do recibo inválido")
        with self._trava:
            recibos = self._ler()
            for r in recibos:
                if r["codigo"] == codigo:
                    if r["estado"] != "ativo":
                        raise ErroAuditoria("recibo já não está ativo")
                    r["estado"] = estado
                    self._gravar(recibos)
                    return
            raise ErroAuditoria("recibo não encontrado")

    def para_o_portao(self):
        """Recibos ativos no formato `recibos_iniciais` do portão (22d). Corrompido ou ilegível: ErroAuditoria."""
        return {r["codigo"]: (r["ferramenta"], {k: r[k] for k in ("caminho", "sha256", "tamanho")})
                for r in self._ler() if r["estado"] == "ativo"}

    def pendentes(self):
        """Para a mensagem `lista_recibos`: só código e ferramenta dos recibos ativos (como `recibos_pendentes`)."""
        return [{"codigo": r["codigo"], "ferramenta": r["ferramenta"]} for r in self._ler() if r["estado"] == "ativo"]
