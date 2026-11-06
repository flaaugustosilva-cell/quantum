"""Percepção de áudio do computador, somente leitura (AUD1).

`estado_audio()` inspeciona os serviços de áudio do sistema operacional e os
dispositivos de saída de áudio (Render endpoints), aplicando regras lógicas
determinísticas para diagnosticar falhas de som comuns no Windows.

Regras de segurança e privacidade:
- Somente leitura: não altera serviços, dispositivos, registros nem volume.
- Risco fixo 'leitura' no portão de autorização.
- Não envia nada à rede nem a modelos em nuvem.
- Nomes de hardware ou dispositivos nunca são enviados para modelos externos.
- Usa apenas `psutil` e `winreg` (biblioteca padrão). Sem `subprocess`.
- Permite leitor simulado para testes 100% determinísticos em qualquer sistema operacional.
"""

import json
import sys

import psutil

from autorizacao import RISCO_LEITURA, Ferramenta
from limpeza_texto import limpar_linha

try:
    import winreg
except ImportError:  # pragma: no cover (em plataformas não-Windows)
    winreg = None

NOME_FERRAMENTA = "estado_audio"
ORIGEM = "audio"

MAX_DISPOSITIVOS = 20
MAX_VARREDURA = 200
MAX_TAMANHO_JSON = 4000
MAX_TAMANHO_NOME = 60

# Constantes de estado de MMDevices no Windows (Core Audio APIs)
DEVICE_STATE_ACTIVE = 0x00000001
DEVICE_STATE_DISABLED = 0x00000002
DEVICE_STATE_NOTPRESENT = 0x00000004
DEVICE_STATE_UNPLUGGED = 0x00000008
DEVICE_STATEMASK_ALL = 0x0000000F

CHAVE_MMDEVICES_RENDER = r"SOFTWARE\Microsoft\Windows\CurrentVersion\MMDevices\Audio\Render"
PROP_FRIENDLY_NAME = "{a45c254e-df1c-4efd-8020-67d146a850e0},2"
PROP_CONTROLLER_NAME = "{b3f8fa53-0004-438e-9003-51a46e139bfc},6"


class ErroPercepcaoAudio(Exception):
    """Falha ao inspecionar o subsistema de áudio."""


def _nome_limpo(texto, limite=MAX_TAMANHO_NOME):
    return limpar_linha(str(texto or ""), limite) or "?"


def _interpretar_estado_dispositivo(estado_codigo):
    if estado_codigo is None:
        return "desconhecido"
    try:
        mascarado = int(estado_codigo) & DEVICE_STATEMASK_ALL
    except (ValueError, TypeError):
        return "desconhecido"
    if mascarado == DEVICE_STATE_ACTIVE:
        return "ativo"
    if mascarado == DEVICE_STATE_DISABLED:
        return "desativado"
    if mascarado == DEVICE_STATE_UNPLUGGED:
        return "desconectado"
    if mascarado == DEVICE_STATE_NOTPRESENT:
        return "nao_presente"
    return "desconhecido"


class LeitorAudio:
    """Interface abstrata de leitura do subsistema de áudio."""

    def eh_suportado(self):
        return False

    def ler_servicos(self):
        return {}

    def ler_dispositivos(self):
        return []


class LeitorAudioWindows(LeitorAudio):
    """Leitor real para ambiente Windows usando psutil e winreg."""

    def eh_suportado(self):
        return sys.platform == "win32" and winreg is not None

    def ler_servicos(self):
        servicos = {
            "Audiosrv": {"status": "desconhecido", "descricao": "Áudio do Windows"},
            "AudioEndpointBuilder": {
                "status": "desconhecido",
                "descricao": "Construtor de Pontos de Extremidade de Áudio",
            },
        }
        if not hasattr(psutil, "win_service_get"):
            return servicos

        for nome in servicos:
            try:
                servico = psutil.win_service_get(nome)
                servicos[nome]["status"] = str(servico.status()).lower()
            except (psutil.NoSuchProcess, psutil.Error, OSError, ValueError):
                servicos[nome]["status"] = "nao_encontrado"
            except Exception as erro:
                servicos[nome]["status"] = f"erro_{type(erro).__name__}"
        return servicos

    def ler_dispositivos(self):
        if not self.eh_suportado():
            return []

        dispositivos = []
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, CHAVE_MMDEVICES_RENDER) as chave_render:
                total_subchaves, _, _ = winreg.QueryInfoKey(chave_render)
                for i in range(min(total_subchaves, MAX_VARREDURA)):
                    nome_sub = winreg.EnumKey(chave_render, i)
                    sub_caminho = f"{CHAVE_MMDEVICES_RENDER}\\{nome_sub}"
                    estado_codigo = None
                    nome_amigavel = None
                    controlador = None

                    try:
                        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, sub_caminho) as chave_disp:
                            try:
                                estado_codigo, _ = winreg.QueryValueEx(chave_disp, "DeviceState")
                            except OSError:
                                pass

                            try:
                                with winreg.OpenKey(
                                    winreg.HKEY_LOCAL_MACHINE, f"{sub_caminho}\\Properties"
                                ) as chave_props:
                                    num_valores = winreg.QueryInfoKey(chave_props)[1]
                                    for v in range(num_valores):
                                        v_nome, v_val, _ = winreg.EnumValue(chave_props, v)
                                        if v_nome == PROP_FRIENDLY_NAME and isinstance(v_val, str):
                                            nome_amigavel = v_val
                                        elif v_nome == PROP_CONTROLLER_NAME and isinstance(v_val, str):
                                            controlador = v_val
                            except OSError:
                                pass
                    except OSError:
                        continue

                    dispositivos.append({
                        "id": _nome_limpo(nome_sub),
                        "nome": _nome_limpo(nome_amigavel or "Dispositivo de Áudio"),
                        "controlador": _nome_limpo(controlador or ""),
                        "estado_codigo": estado_codigo,
                        "estado": _interpretar_estado_dispositivo(estado_codigo),
                    })
        except (OSError, PermissionError):
            return []
        except Exception as erro:
            raise ErroPercepcaoAudio(
                f"Não consegui ler os dispositivos de áudio ({type(erro).__name__})."
            ) from None

        # Prioriza dispositivos ativos no início da lista para exibição
        dispositivos.sort(key=lambda d: 0 if d.get("estado") == "ativo" else 1)
        return dispositivos


# Leitor ativo configurável (permite substituição por leitor simulado em testes)
_leitor_ativo = LeitorAudioWindows()


def definir_leitor_audio(leitor):
    """Substitui o leitor de áudio ativo (usado principalmente em testes)."""
    global _leitor_ativo
    _leitor_ativo = leitor


def obter_leitor_audio():
    """Retorna o leitor de áudio ativo."""
    return _leitor_ativo


_ROTULOS_SERVICO = {
    "running": "em execução",
    "stopped": "parado",
    "start_pending": "iniciando",
    "stop_pending": "parando",
    "paused": "pausado",
    "pause_pending": "pausando",
    "continue_pending": "retomando",
    "nao_encontrado": "não encontrado",
    "desconhecido": "desconhecido",
}


def rotulo_servico(status):
    """Estado do serviço do Windows em português (o psutil devolve inglês)."""
    return _ROTULOS_SERVICO.get(status, status or "inativo")


def diagnosticar_audio(estado):
    """Aplica regras lógicas fixas para diagnosticar o estado do áudio."""
    if not estado.get("suportado", False):
        return {
            "codigo": "plataforma_nao_suportada",
            "veredito": "Diagnóstico de áudio não suportado nesta plataforma (requer Windows).",
            "recomendacao": "A ferramenta de diagnóstico de áudio foi projetada para ambiente Windows.",
        }

    servicos = estado.get("servicos", {})
    srv_audio = servicos.get("Audiosrv", {}).get("status", "")
    if srv_audio != "running":
        return {
            "codigo": "servico_audiosrv_parado",
            "veredito": f"O serviço 'Áudio do Windows' (Audiosrv) está {rotulo_servico(srv_audio)}.",
            "recomendacao": (
                "Abra o menu Iniciar, digite 'services.msc', localize o serviço "
                "'Áudio do Windows' e clique em 'Iniciar'. Ou execute 'net start Audiosrv' "
                "no terminal como Administrador."
            ),
        }

    srv_builder = servicos.get("AudioEndpointBuilder", {}).get("status", "")
    if srv_builder != "running":
        return {
            "codigo": "servico_endpoint_builder_parado",
            "veredito": (
                f"O serviço 'Construtor de Pontos de Extremidade de Áudio' (AudioEndpointBuilder) "
                f"está {rotulo_servico(srv_builder)}."
            ),
            "recomendacao": (
                "Abra 'services.msc', localize 'Construtor de Pontos de Extremidade de Áudio do Windows' "
                "e inicie o serviço."
            ),
        }

    resumo = estado.get("resumo_dispositivos", {})
    total_ativos = resumo.get("ativos", 0)
    total_desativados = resumo.get("desativados", 0)
    total_desconectados = resumo.get("desconectados", 0)
    total_disp = resumo.get("total", 0)

    if total_ativos == 0:
        if total_desativados > 0 and total_desconectados > 0:
            return {
                "codigo": "dispositivos_desativados_ou_desconectados",
                "veredito": "Nenhuma saída de som ativa encontrada. Os dispositivos estão desativados ou desconectados.",
                "recomendacao": (
                    "Verifique se as caixas/fones estão plugados e certifique-se de que a saída está ativada "
                    "nas Configurações de Som do Windows (Win + I > Sistema > Som)."
                ),
            }
        if total_desativados > 0:
            return {
                "codigo": "dispositivos_desativados",
                "veredito": "Há dispositivos de saída de áudio no computador, mas todos estão desativados.",
                "recomendacao": (
                    "Abra as Configurações do Windows (Win + I) > Sistema > Som, ou o Painel de Controle de Som, "
                    "e ative a saída de áudio (Alto-falantes ou Fones)."
                ),
            }
        if total_desconectados > 0:
            return {
                "codigo": "dispositivos_desconectados",
                "veredito": "Dispositivos de saída de áudio desconectados (fones ou caixas desplugados).",
                "recomendacao": (
                    "Conecte os fones de ouvido ou as caixas de som à saída de áudio e verifique o cabo."
                ),
            }
        if total_disp == 0:
            return {
                "codigo": "nenhum_dispositivo",
                "veredito": "Nenhum dispositivo de saída de áudio foi detectado no sistema.",
                "recomendacao": (
                    "Verifique no Gerenciador de Dispositivos se a placa de som ou driver de áudio está instalado."
                ),
            }
        return {
            "codigo": "sem_saida_ativa",
            "veredito": "Nenhuma saída de som ativa foi encontrada no computador.",
            "recomendacao": "Verifique os dispositivos de reprodução nas Configurações de Som do Windows.",
        }

    return {
        "codigo": "ok",
        "veredito": "OK: Serviços de áudio em execução e dispositivo de saída ativo detectado.",
        "recomendacao": "A configuração básica de áudio do sistema operacional está saudável.",
    }


def estado_audio():
    """Gera o dicionário estruturado com o estado e o diagnóstico de áudio."""
    leitor = obter_leitor_audio()
    suportado = bool(leitor.eh_suportado())

    servicos = leitor.ler_servicos() if suportado else {}
    dispositivos = leitor.ler_dispositivos() if suportado else []

    resumo = {
        "total": len(dispositivos),
        "ativos": sum(1 for d in dispositivos if d.get("estado") == "ativo"),
        "desativados": sum(1 for d in dispositivos if d.get("estado") == "desativado"),
        "desconectados": sum(1 for d in dispositivos if d.get("estado") == "desconectado"),
        "nao_presentes": sum(1 for d in dispositivos if d.get("estado") == "nao_presente"),
    }

    estado = {
        "origem": ORIGEM,
        "suportado": suportado,
        "servicos": servicos,
        "dispositivos": dispositivos[:MAX_DISPOSITIVOS],
        "resumo_dispositivos": resumo,
    }

    estado["diagnostico"] = diagnosticar_audio(estado)
    return estado


def estado_audio_json():
    """Retorna o estado de áudio em JSON respeitando MAX_TAMANHO_JSON."""
    estado = estado_audio()
    while True:
        texto = json.dumps(estado, ensure_ascii=False, separators=(",", ":"))
        if len(texto) <= MAX_TAMANHO_JSON or not estado["dispositivos"]:
            break
        estado["dispositivos"] = estado["dispositivos"][:-1]
        estado["cortado"] = True
    return texto


# Ferramenta para o portão de autorização
FERRAMENTA_ESTADO_AUDIO = Ferramenta(
    nome=NOME_FERRAMENTA,
    risco=RISCO_LEITURA,
    executar=estado_audio_json,
)

REGISTRO_PERCEPCAO_AUDIO = {NOME_FERRAMENTA: FERRAMENTA_ESTADO_AUDIO}
