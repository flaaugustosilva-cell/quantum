"""Isolamento do guardião em outra conta do Windows (Etapa 02.3, pacote P9; desenho aprovado em 20/12/2026).

Etapa do ciclo: agir e verificar. Nível de autonomia: não muda nenhum nível; fecha o risco R1 (guardião falso).

Um dos DOIS módulos do QUANTUM autorizados a importar `ctypes` (decisão do Flavio, 20/12/2026); o outro é
`entrada_tela.py` (P12, 21/12/2026). A lista fechada fica em `auditoria_codigo._CTYPES_PERMITIDO`. Usa só estas funções do
Windows, todas de leitura ou de permissão, nenhuma que rode programas:
  advapi32: LookupAccountNameW, ConvertSidToStringSidW, GetSecurityInfo, GetSecurityDescriptorDacl,
            ConvertStringSecurityDescriptorToSecurityDescriptorW, SetSecurityInfo
  kernel32: LocalFree, CreateFileW (só WRITE_DAC no próprio pipe), CloseHandle, GetNamedPipeServerProcessId
Um teste por AST confere essa lista fechada.

O que faz:
- `sid_da_conta(nome)`: SID (texto) da conta local, ou None se ela não existe;
- `dono(handle)`: SID do dono de um objeto do núcleo (o pipe). O agente confere que o pipe aberto pertence à conta
  `quantum-exec` antes de mandar qualquer coisa: um guardião falso aberto na conta do Flavio é dono de si mesmo e é
  recusado, mesmo que tenha lido a chave;
- `liberar_pipe(endereco, sid_cliente)`: logo depois de criar o pipe, o guardião (dono) troca a DACL dele: dono
  total, a conta do Flavio lendo e escrevendo e usuários de rede negados (recusa remotos);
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
_WRITE_DAC = 0x00040000
_READ_CONTROL = 0x00020000
_OPEN_EXISTING = 3
_PROTECTED_DACL = 0x80000000
_INVALID_HANDLE = 2 ** 64 - 1

FUNCOES_USADAS = frozenset({
    "LookupAccountNameW", "ConvertSidToStringSidW", "GetSecurityInfo",
    "ConvertStringSecurityDescriptorToSecurityDescriptorW", "LocalFree",
    "GetSecurityDescriptorDacl", "CreateFileW", "SetSecurityInfo", "CloseHandle", "GetNamedPipeServerProcessId",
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


def liberar_pipe(endereco, sid_cliente):
    """Troca a DACL do pipe `endereco` recém-criado pelo guardião: dono total, a conta do Flavio lendo e
    escrevendo, rede negada. O Python cria o pipe com a segurança padrão (Everyone só lê) e sem `WRITE_DAC` no
    handle do servidor; por isso o guardião, que é o dono, abre o próprio pipe só com `WRITE_DAC` e troca a DACL
    (a DACL é do pipe, vale para todas as instâncias). Essa conexão de serviço é fechada na hora e o guardião a
    descarta no aperto de mão. Devolve True se aplicou."""
    if not disponivel():
        return False
    ctypes, wintypes, advapi32, kernel32 = _bibliotecas()
    psd = ctypes.c_void_p()
    if not advapi32.ConvertStringSecurityDescriptorToSecurityDescriptorW(
            sddl_pipe(sid_cliente), _SDDL_REVISION_1, ctypes.byref(psd), None):
        return False
    try:
        presente, padrao = wintypes.BOOL(), wintypes.BOOL()
        pacl = ctypes.c_void_p()
        if not advapi32.GetSecurityDescriptorDacl(psd, ctypes.byref(presente), ctypes.byref(pacl),
                                                  ctypes.byref(padrao)) or not presente.value:
            return False
        kernel32.CreateFileW.restype = wintypes.HANDLE
        handle = kernel32.CreateFileW(endereco, _WRITE_DAC | _READ_CONTROL, 0, None, _OPEN_EXISTING, 0, None)
        if handle is None or handle == _INVALID_HANDLE:
            return False
        try:
            erro = advapi32.SetSecurityInfo(wintypes.HANDLE(handle), _SE_KERNEL_OBJECT,
                                            _DACL_SECURITY_INFORMATION | _PROTECTED_DACL, None, None, pacl, None)
            return erro == 0
        finally:
            kernel32.CloseHandle(wintypes.HANDLE(handle))
    finally:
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
