"""T31 (Leva 2): estado da proteção do Windows, só leitura de configuração.

Desenho: `docs/t31_seguranca_malware.md`, D5 a D7. O comando `seguranca` lê CONFIGURAÇÕES (registro
do Windows com `KEY_READ` e serviços pelo `psutil`); não testa se a proteção funciona, não muda nada,
não usa rede, `ctypes`, `subprocess`, PowerShell nem WMI.

Regra de ouro (D6): "ok" só com evidência positiva. Chave ausente, acesso negado, tipo inesperado ou
serviço inexistente é "não deu para saber", nunca "ok". Não existe resumo "protegido".

O leitor é injetável (como no AUD1) para os testes rodarem sem Windows. Este módulo só importa a
biblioteca padrão, `psutil` e `autorizacao` (um teste confere).
"""

import datetime
import json
import sys

from autorizacao import RISCO_LEITURA, Ferramenta

try:  # só existe no Windows
    import winreg
except ImportError:  # pragma: no cover
    winreg = None

try:
    import psutil
except ImportError:  # pragma: no cover
    psutil = None

NOME_FERRAMENTA = "estado_seguranca"
ORIGEM = "seguranca_pc"

FRASE_FIXA = (
    "Isto é uma leitura das configurações do Windows, não um teste de que a proteção funciona. "
    "Confira no app Segurança do Windows. O QUANTUM não mudou nada."
)
FRASE_PORTAS = "Portas em escuta: comando `sistema`."
TEXTO_OUTRO_ANTIVIRUS = (
    "Se você usa outro antivírus, isto é normal; confira no app Segurança do Windows qual antivírus está ativo."
)
DIAS_DEFINICOES = 7

OK, ATENCAO, DESCONHECIDO, INFO = "ok", "atencao", "desconhecido", "info"
_SIMBOLOS = {OK: "✓", ATENCAO: "⚠", DESCONHECIDO: "?", INFO: "i"}

_DEFENDER = r"SOFTWARE\Microsoft\Windows Defender"
_POLITICA_DEFENDER = r"SOFTWARE\Policies\Microsoft\Windows Defender"
_FIREWALL = r"SYSTEM\CurrentControlSet\Services\SharedAccess\Parameters\FirewallPolicy"
_POLITICA_FIREWALL = r"SOFTWARE\Policies\Microsoft\WindowsFirewall"
_PERFIS_FIREWALL = (
    ("DomainProfile", "Domínio"), ("StandardProfile", "Particular"), ("PublicProfile", "Público"),
)
_ONDE_DEFENDER = "Segurança do Windows > Proteção contra vírus e ameaças > Gerenciar configurações"


# --------------------------------------------------------------------------
# Leitor real (só leitura)
# --------------------------------------------------------------------------
class LeitorWindows:
    """Leitor real: registro com `KEY_READ` e serviços pelo `psutil`. Nunca escreve."""

    def disponivel(self):
        return sys.platform == "win32" and winreg is not None

    def _abrir(self, chave):
        # Única abertura do registro: SEMPRE só leitura (KEY_READ), na visão de 64 bits.
        return winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE, chave, 0, winreg.KEY_READ | getattr(winreg, "KEY_WOW64_64KEY", 0)
        )

    def ler_valor(self, chave, nome):
        """("ok", valor) | ("ausente", None) | ("negado", None)."""
        try:
            with self._abrir(chave) as aberta:
                valor, _ = winreg.QueryValueEx(aberta, nome)
            return ("ok", valor)
        except FileNotFoundError:
            return ("ausente", None)
        except OSError:
            return ("negado", None)

    def chave_existe(self, chave):
        """("ok", True|False) | ("negado", None)."""
        try:
            with self._abrir(chave):
                return ("ok", True)
        except FileNotFoundError:
            return ("ok", False)
        except OSError:
            return ("negado", None)

    def estado_servico(self, nome):
        """("ok", {"status", "start_type"}) | ("ausente", None) | ("negado", None)."""
        if psutil is None or not hasattr(psutil, "win_service_get"):
            return ("negado", None)
        try:
            servico = psutil.win_service_get(nome)
        except psutil.NoSuchProcess:
            return ("ausente", None)
        except Exception:
            return ("negado", None)
        info = {"status": "", "start_type": ""}
        for campo in info:  # um campo negado não derruba o outro (as_dict leria descrição e usuário também)
            try:
                info[campo] = str(getattr(servico, campo)())
            except Exception:
                pass
        if not info["status"] and not info["start_type"]:
            return ("negado", None)
        return ("ok", info)


# --------------------------------------------------------------------------
# Indicadores
# --------------------------------------------------------------------------
def _indicador(codigo, nome, estado, texto, onde=""):
    return {"codigo": codigo, "nome": nome, "estado": estado, "texto": texto, "onde": onde}


def _inteiro(status_valor):
    """Valor de registro inteiro ou None (tipo inesperado = None)."""
    status, valor = status_valor
    if status == "ok" and isinstance(valor, int) and not isinstance(valor, bool):
        return valor
    return None


def _servico_rodando(leitor, nome):
    """("rodando"|"parado"|"desconhecido", start_type)."""
    status, info = leitor.estado_servico(nome)
    if status != "ok" or not isinstance(info, dict):
        return "desconhecido", ""
    estado = info.get("status", "").casefold()
    if estado == "running":
        return "rodando", info.get("start_type", "")
    if estado in ("stopped", "stop_pending", "paused"):
        return "parado", info.get("start_type", "")
    return "desconhecido", info.get("start_type", "")


def _i1(leitor):
    situacao, _ = _servico_rodando(leitor, "WinDefend")
    nome = "Serviço do Microsoft Defender"
    if situacao == "rodando":
        return _indicador("I1", nome, OK, "rodando", _ONDE_DEFENDER), situacao
    if situacao == "parado":
        return _indicador("I1", nome, ATENCAO, f"parado. {TEXTO_OUTRO_ANTIVIRUS}", _ONDE_DEFENDER), situacao
    return _indicador("I1", nome, DESCONHECIDO, "não deu para saber (serviço não encontrado ou sem permissão para ler)",
                      _ONDE_DEFENDER), situacao


def _defender_cedeu_lugar(leitor):
    """'sim' | 'nao' | 'duvida': o Defender está em modo passivo ou desligado por outro caminho?

    Um antivírus de terceiros pode pôr o Defender em modo passivo com o serviço ainda rodando.
    Valor 1 em qualquer um destes é 'sim'; leitura negada ou de tipo estranho é 'duvida'.
    """
    duvida = False
    for chave, nome in (
        (_DEFENDER, "PassiveMode"),
        (_DEFENDER, "DisableAntiSpyware"), (_POLITICA_DEFENDER, "DisableAntiSpyware"),
        (_DEFENDER, "DisableAntiVirus"), (_POLITICA_DEFENDER, "DisableAntiVirus"),
    ):
        status, valor = leitor.ler_valor(chave, nome)
        if status == "ausente":
            continue
        if status == "ok" and isinstance(valor, int) and not isinstance(valor, bool):
            if valor == 1 or (nome == "PassiveMode" and valor == 2):
                return "sim"
            continue
        duvida = True
    return "duvida" if duvida else "nao"


def _i2(leitor, servico):
    nome = "Proteção em tempo real"
    onde = _ONDE_DEFENDER
    cedeu = _defender_cedeu_lugar(leitor)
    if cedeu == "sim":
        return _indicador("I2", nome, ATENCAO,
                          f"o Defender está em modo passivo ou desligado (outro antivírus no lugar?). {TEXTO_OUTRO_ANTIVIRUS}", onde)
    politica = _inteiro(leitor.ler_valor(_POLITICA_DEFENDER + r"\Real-Time Protection", "DisableRealtimeMonitoring"))
    config = _inteiro(leitor.ler_valor(_DEFENDER + r"\Real-Time Protection", "DisableRealtimeMonitoring"))
    desligada = politica if politica is not None else config  # a política vence a configuração
    if desligada == 1:
        return _indicador("I2", nome, ATENCAO, "desligada pela configuração", onde)
    if servico == "parado":
        return _indicador("I2", nome, ATENCAO, "a configuração não a desliga, mas o serviço do Defender está parado", onde)
    if servico != "rodando" or cedeu == "duvida":
        return _indicador("I2", nome, DESCONHECIDO, "não deu para saber (serviço ou configuração do Defender sem leitura)", onde)
    if desligada == 0:
        return _indicador("I2", nome, OK, "ligada pela configuração", onde)
    if politica is None and config is None:
        # nenhum dos dois valores existe ou legível: sem valor, o padrão do Windows é ligada
        # (evidência: o serviço roda). Só vale se a leitura não foi negada.
        leituras = (leitor.ler_valor(_POLITICA_DEFENDER + r"\Real-Time Protection", "DisableRealtimeMonitoring"),
                    leitor.ler_valor(_DEFENDER + r"\Real-Time Protection", "DisableRealtimeMonitoring"))
        if all(status == "ausente" for status, _ in leituras):
            return _indicador("I2", nome, OK, "ligada (a configuração não a desliga e o serviço roda)", onde)
    return _indicador("I2", nome, DESCONHECIDO, "não deu para saber (valor ilegível ou sem permissão para ler)", onde)


def _filetime_para_data(valor):
    if isinstance(valor, (bytes, bytearray)) and len(valor) == 8:
        valor = int.from_bytes(valor, "little")
    if not isinstance(valor, int) or isinstance(valor, bool) or valor <= 0:
        return None
    try:
        return (datetime.datetime(1601, 1, 1, tzinfo=datetime.timezone.utc)
                + datetime.timedelta(microseconds=valor // 10))
    except (OverflowError, ValueError):
        return None


def _i3(leitor, agora):
    nome = "Definições do antivírus"
    onde = "Segurança do Windows > Proteção contra vírus e ameaças > Atualizações de proteção"
    status, valor = leitor.ler_valor(_DEFENDER + r"\Signature Updates", "SignaturesLastUpdated")
    data = _filetime_para_data(valor) if status == "ok" else None
    if data is None or data > agora + datetime.timedelta(days=1):
        return _indicador("I3", nome, DESCONHECIDO, "não deu para saber (data ausente ou ilegível)", onde)
    dias = (agora - data).days
    if dias <= DIAS_DEFINICOES:
        return _indicador("I3", nome, OK, f"atualizadas há {dias} dia(s)", onde)
    return _indicador("I3", nome, ATENCAO, f"atualizadas há {dias} dias", onde)


def _i4(leitor):
    nome = "Proteção contra adulteração"
    valor = _inteiro(leitor.ler_valor(_DEFENDER + r"\Features", "TamperProtection"))
    if valor == 5:
        return _indicador("I4", nome, OK, "ligada", _ONDE_DEFENDER)
    if valor in (0, 4):
        return _indicador("I4", nome, ATENCAO, "desligada", _ONDE_DEFENDER)
    return _indicador("I4", nome, DESCONHECIDO, "não deu para saber (sem permissão para ler ou valor desconhecido)",
                      _ONDE_DEFENDER)


def _i5(leitor):
    nome = "Bloqueio de apps potencialmente indesejados"
    onde = "Segurança do Windows > Controle de aplicativos e navegador > Proteção baseada em reputação"
    politica = _inteiro(leitor.ler_valor(_POLITICA_DEFENDER, "PUAProtection"))
    config = _inteiro(leitor.ler_valor(_DEFENDER + r"\MpEngine", "MpEnablePus"))
    valor = politica if politica is not None else config
    if valor == 1:
        return _indicador("I5", nome, OK, "ligado", onde)
    if valor == 0:
        return _indicador("I5", nome, ATENCAO, "desligado", onde)
    return _indicador("I5", nome, DESCONHECIDO, "não deu para saber (valor ausente, ilegível ou em modo de auditoria)", onde)


def _i6(leitor):
    nome = "Firewall"
    onde = "Segurança do Windows > Firewall e proteção de rede"
    desligados, sem_leitura = [], []
    for chave, rotulo in _PERFIS_FIREWALL:
        politica = _inteiro(leitor.ler_valor(_POLITICA_FIREWALL + "\\" + chave, "EnableFirewall"))
        config = _inteiro(leitor.ler_valor(_FIREWALL + "\\" + chave, "EnableFirewall"))
        valor = politica if politica is not None else config  # a política vence
        if valor == 0:
            desligados.append(rotulo)
        elif valor != 1:
            sem_leitura.append(rotulo)
    situacao, _ = _servico_rodando(leitor, "mpssvc")
    if desligados:
        return _indicador("I6", nome, ATENCAO, "desligado no perfil " + ", ".join(desligados), onde)
    if situacao == "parado":
        return _indicador("I6", nome, ATENCAO, "o serviço do firewall está parado", onde)
    if sem_leitura or situacao != "rodando":
        quais = ", ".join(sem_leitura) if sem_leitura else "serviço"
        return _indicador("I6", nome, DESCONHECIDO, f"não deu para saber ({quais})", onde)
    return _indicador("I6", nome, OK, "ligado nos três perfis e o serviço roda", onde)


def _i7(leitor):
    nome = "Controle de Conta de Usuário (UAC)"
    onde = "Painel de Controle > Contas de Usuário > Alterar configurações de Controle de Conta de Usuário"
    chave = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System"
    lua = _inteiro(leitor.ler_valor(chave, "EnableLUA"))
    consentimento = _inteiro(leitor.ler_valor(chave, "ConsentPromptBehaviorAdmin"))
    if lua == 0:
        return _indicador("I7", nome, ATENCAO, "desligado", onde)
    if lua == 1 and consentimento == 0:
        return _indicador("I7", nome, ATENCAO, "ligado, mas o administrador eleva sem perguntar", onde)
    if lua == 1 and consentimento is not None:
        return _indicador("I7", nome, OK, "ligado", onde)
    return _indicador("I7", nome, DESCONHECIDO, "não deu para saber (valor ausente ou ilegível)", onde)


def _i8(leitor):
    nome = "Atualizações do Windows"
    onde = "Configurações > Windows Update"
    chave = r"SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\Auto Update\RebootRequired"
    status, existe = leitor.chave_existe(chave)
    servico_status, info = leitor.estado_servico("wuauserv")
    tipo = (info or {}).get("start_type", "").casefold() if servico_status == "ok" else ""
    if status == "ok" and existe is True:
        return _indicador("I8", nome, ATENCAO, "reinicie o computador para terminar atualizações", onde)
    if tipo == "disabled":
        return _indicador("I8", nome, ATENCAO, "o serviço de atualização está desabilitado", onde)
    if status == "ok" and existe is False and tipo:
        return _indicador("I8", nome, OK, "nenhuma reinicialização pendente e o serviço não está desabilitado", onde)
    return _indicador("I8", nome, DESCONHECIDO, "não deu para saber (sem permissão para ler)", onde)


def _i9(leitor):
    nome = "Controle Inteligente de Aplicativos"
    onde = "Segurança do Windows > Controle de aplicativos e navegador"
    valor = _inteiro(leitor.ler_valor(r"SYSTEM\CurrentControlSet\Control\CI\Policy", "VerifiedAndReputablePolicyState"))
    if valor == 1:
        return _indicador("I9", nome, OK, "ligado", onde)
    if valor == 0:
        return _indicador("I9", nome, INFO, "desligado (comum em PCs que vieram do Windows 10)", onde)
    if valor == 2:
        return _indicador("I9", nome, INFO, "em modo de avaliação", onde)
    return _indicador("I9", nome, DESCONHECIDO, "não deu para saber (valor ausente ou ilegível)", onde)


def avaliar(leitor, agora=None):
    """Lista fechada I1 a I9. Qualquer erro do leitor vira 'não deu para saber', nunca 'ok'."""
    agora = agora or datetime.datetime.now(datetime.timezone.utc)
    try:
        if not leitor.disponivel():
            return [_indicador(f"I{n}", "Indisponível", DESCONHECIDO, "só funciona no Windows") for n in range(1, 10)]
    except Exception:
        return [_indicador(f"I{n}", "Indicador", DESCONHECIDO, "não deu para saber (erro ao ler)") for n in range(1, 10)]
    resultado = []
    try:
        i1, servico = _i1(leitor)
    except Exception:
        i1, servico = _indicador("I1", "Serviço do Microsoft Defender", DESCONHECIDO, "não deu para saber (erro ao ler)"), "desconhecido"
    passos = (
        lambda: i1, lambda: _i2(leitor, servico), lambda: _i3(leitor, agora), lambda: _i4(leitor),
        lambda: _i5(leitor), lambda: _i6(leitor), lambda: _i7(leitor), lambda: _i8(leitor), lambda: _i9(leitor),
    )
    for n, passo in enumerate(passos, 1):
        try:
            resultado.append(passo())
        except Exception:
            resultado.append(_indicador(f"I{n}", "Indicador", DESCONHECIDO, "não deu para saber (erro ao ler)"))
    return resultado


def estado_seguranca_json(leitor=None, agora=None):
    """O que o portão executa: sem argumentos."""
    return json.dumps(
        {"origem": ORIGEM, "indicadores": avaliar(leitor or LeitorWindows(), agora)},
        ensure_ascii=False, separators=(",", ":"),
    )


def linhas_da_tela(resultado):
    """Linhas de texto do resultado do portão, para a tela (o `main.py` só as mostra)."""
    linhas = ["Proteção do Windows (leitura das configurações; o QUANTUM não muda nada):"]
    for item in resultado.get("indicadores", []):
        linha = f"  {_SIMBOLOS.get(item['estado'], '?')} {item['codigo']} {item['nome']}: {item['texto']}"
        if item["estado"] in (ATENCAO, DESCONHECIDO) and item.get("onde"):
            linha += f". Confira em {item['onde']}"
        linhas.append(linha)
    linhas.append(FRASE_FIXA)
    linhas.append(FRASE_PORTAS)
    return linhas


FERRAMENTA_ESTADO_SEGURANCA = Ferramenta(
    nome=NOME_FERRAMENTA, risco=RISCO_LEITURA, executar=estado_seguranca_json,
)
REGISTRO_SEGURANCA = {NOME_FERRAMENTA: FERRAMENTA_ESTADO_SEGURANCA}


def eh_comando(entrada):
    """True só para o comando exato `seguranca` (com ou sem acento)."""
    if not isinstance(entrada, str):
        return False
    return entrada.strip().casefold() in ("seguranca", "segurança")
