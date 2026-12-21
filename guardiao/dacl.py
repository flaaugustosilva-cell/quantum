"""Isolamento do guardião em outra conta do Windows (Etapa 02.3, pacote P9; desenho aprovado em 20/12/2026).

Etapa do ciclo: agir e verificar. Nível de autonomia: não muda nenhum nível; fecha o risco R1 (guardião falso).

ÚNICO módulo do QUANTUM autorizado a importar `ctypes` (decisão do Flavio, 20/12/2026). Usa só estas funções do
Windows, todas de leitura ou de permissão, nenhuma que rode programas:
  advapi32: LookupAccountNameW, ConvertSidToStringSidW, GetSecurityInfo, GetSecurityDescriptorDacl,
            ConvertStringSecurityDescriptorToSecurityDescriptorW, OpenProcessToken, SetTokenInformation
  kernel32: LocalFree, GetCurrentProcess, CloseHandle, GetNamedPipeServerProcessId
Um teste por AST confere essa lista fechada.

O que faz:
- `sid_da_conta(nome)`: SID (texto) da conta local, ou None se ela não existe;
- `dono(handle)`: SID do dono de um objeto do núcleo (o pipe). O agente confere que o pipe aberto pertence à conta
  `quantum-exec` antes de mandar qualquer coisa: um guardião falso aberto na conta do Flavio é dono de si mesmo e é
  recusado, mesmo que tenha lido a chave;
- `definir_dacl_padrao(sid_cliente)`: antes de criar o pipe, o guardião troca a DACL padrão do próprio token: o
  pipe nasce com dono total, a conta do Flavio lendo e escrevendo e usuários de rede negados (recusa remotos);
- `pid_do_servidor(handle)`: o agente confere que o processo do outro lado do pipe é o guardião registrado na
  auditoria protegida (evento `guardiao_inicio`, campo `pid`).

Fora do Windows, tudo devolve None/False: o guardião continua como na 02.2 (mesmo usuário), e o aviso diz isso.
"""

import os

CONTA_GUARDIAO = "quantum-exec"
_SE_KERNEL_OBJECT = 6
_OWNER_SECURITY_INFORMATION = 0x1
_DACL_SECURITY_INFORMATION = 0x4
_SDDL_REVISION_1 = 1
_TOKEN_ADJUST_DEFAULT = 0x0080
_TOKEN_DEFAULT_DACL = 6

FUNCOES_USADAS = frozenset({
    "LookupAccountNameW", "ConvertSidToStringSidW", "GetSecurityInfo",
    "ConvertStringSecurityDescriptorToSecurityDescriptorW", "LocalFree",
    "GetSecurityDescriptorDacl", "OpenProcessToken", "GetCurrentProcess", "SetTokenInformation", "CloseHandle",
    "GetNamedPipeServerProcessId",
})


def disponivel():
    return os.name == "nt"


def _bibliotecas():
    import ctypes
    from ctypes import wintypes
    advapi32 = ctypes.WinDLL("advapi32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    return ctypes, wintypes, advapi32, kernel32


def _sid_texto(psid):
    ctypes, wintypes, advapi32, kernel32 = _bibliotecas()
    texto = wintypes.LPWSTR()
    if not advapi32.ConvertSidToStringSidW(psid, ctypes.byref(texto)):
        return None
    try:
        return texto.value
    finally:
        kernel32.LocalFree(texto)


def sid_da_conta(nome=CONTA_GUARDIAO):
    if not disponivel():
        return None
    ctypes, wintypes, advapi32, kernel32 = _bibliotecas()
    tamanho_sid = wintypes.DWORD(0)
    tamanho_dominio = wintypes.DWORD(0)
    uso = wintypes.DWORD(0)
    advapi32.LookupAccountNameW(None, nome, None, ctypes.byref(tamanho_sid), None,
                                ctypes.byref(tamanho_dominio), ctypes.byref(uso))
    if not tamanho_sid.value or tamanho_sid.value > 256 or tamanho_dominio.value > 512:
        return None
    sid = ctypes.create_string_buffer(tamanho_sid.value)
    dominio = ctypes.create_unicode_buffer(tamanho_dominio.value)
    if not advapi32.LookupAccountNameW(None, nome, sid, ctypes.byref(tamanho_sid), dominio,
                                       ctypes.byref(tamanho_dominio), ctypes.byref(uso)):
        return None
    return _sid_texto(sid)


def dono(handle):
    """SID (texto) do dono do objeto, ou None se não deu para ler (quem chama trata None como recusa)."""
    if not disponivel():
        return None
    ctypes, wintypes, advapi32, kernel32 = _bibliotecas()
    psid = ctypes.c_void_p()
    psd = ctypes.c_void_p()
    erro = advapi32.GetSecurityInfo(wintypes.HANDLE(handle), _SE_KERNEL_OBJECT, _OWNER_SECURITY_INFORMATION,
                                    ctypes.byref(psid), None, None, None, ctypes.byref(psd))
    if erro != 0:
        return None
    try:
        return _sid_texto(psid)
    finally:
        kernel32.LocalFree(psd)


def sddl_pipe(sid_cliente):
    """DACL protegida: dono com tudo, o cliente lê e escreve, rede negada. `sid_cliente` vem do Windows."""
    if not isinstance(sid_cliente, str) or not sid_cliente.startswith("S-1-") or \
            not all(c.isdigit() or c == "-" for c in sid_cliente[4:]) or len(sid_cliente) > 184:
        raise ValueError("SID inválido")
    return "D:P(D;;GA;;;NU)(A;;GA;;;OW)(A;;GRGW;;;%s)" % sid_cliente


def definir_dacl_padrao(sid_cliente):
    """Troca a DACL padrão do token DESTE processo (o guardião): todo objeto sem herança que ele criar depois,
    como o pipe, nasce com `sddl_pipe(sid_cliente)`. Devolve True se aplicou."""
    if not disponivel():
        return False
    ctypes, wintypes, advapi32, kernel32 = _bibliotecas()
    psd = ctypes.c_void_p()
    if not advapi32.ConvertStringSecurityDescriptorToSecurityDescriptorW(
            sddl_pipe(sid_cliente), _SDDL_REVISION_1, ctypes.byref(psd), None):
        return False
    token = wintypes.HANDLE()
    try:
        presente, padrao = wintypes.BOOL(), wintypes.BOOL()
        pacl = ctypes.c_void_p()
        if not advapi32.GetSecurityDescriptorDacl(psd, ctypes.byref(presente), ctypes.byref(pacl),
                                                  ctypes.byref(padrao)) or not presente.value:
            return False
        kernel32.GetCurrentProcess.restype = wintypes.HANDLE      # pseudo-handle -1 em 64 bits, sem cortar
        if not advapi32.OpenProcessToken(wintypes.HANDLE(kernel32.GetCurrentProcess()), _TOKEN_ADJUST_DEFAULT,
                                         ctypes.byref(token)):
            return False
        return bool(advapi32.SetTokenInformation(token, _TOKEN_DEFAULT_DACL, ctypes.byref(pacl),
                                                 ctypes.sizeof(pacl)))
    finally:
        if token.value:
            kernel32.CloseHandle(token)
        kernel32.LocalFree(psd)


def pid_do_servidor(handle):
    """Número do processo que atende o pipe do outro lado, ou None."""
    if not disponivel():
        return None
    ctypes, wintypes, advapi32, kernel32 = _bibliotecas()
    pid = wintypes.ULONG()
    if not kernel32.GetNamedPipeServerProcessId(wintypes.HANDLE(handle), ctypes.byref(pid)):
        return None
    return pid.value


ARQUIVO_CLIENTE = "cliente_sid.txt"


def ler_sid_cliente(pasta):
    """SID da conta do Flavio, gravado pelo `ferramentas/preparar-conta-guardiao.ps1` na pasta do guardião.
    Só lê. Arquivo ausente ou fora do formato: None (o guardião segue sem DACL e avisa)."""
    try:
        with open(os.path.join(pasta, ARQUIVO_CLIENTE), "r", encoding="utf-8-sig") as f:
            texto = f.read(256).strip()
        sddl_pipe(texto)
    except (OSError, ValueError):
        return None
    return texto
