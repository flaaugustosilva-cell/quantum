import subprocess, time, os, tempfile, threading, ctypes, struct
from ctypes import wintypes
import agir_tela as at, botoes_tela as bt, observar_tela as ot, porta_acao, entrada_tela as et
u = ctypes.windll.user32
def janelas():
    r = []
    @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def f(h, l):
        b = ctypes.create_unicode_buffer(300); u.GetWindowTextW(h, b, 300)
        if u.IsWindowVisible(h) and b.value: r.append((h, b.value))
        return True
    u.EnumWindows(f, 0); return r
pagina = os.path.join(tempfile.gettempdir(), "teste.html")
open(pagina, "w", encoding="utf-8").write("<title>Pagina de teste</title><button>Salvar rascunho</button><button disabled>Refazer</button><label>Nome<input value='VALOR-DIGITADO'></label><label>Segredo<input type=password value=abc></label><button>Pagar agora</button><a href='#'>Ajuda</a>")
subprocess.Popen(["notepad.exe"]); subprocess.Popen(["calc.exe"]); subprocess.Popen(["explorer.exe", "C:\\Windows"])
edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
subprocess.Popen([edge, "--no-first-run", "--user-data-dir=" + tempfile.mkdtemp(), pagina])
time.sleep(15)
def ler(h, titulo):
    ag = at.AgenteTela(ot.ObservadorTela(capturar=lambda c=None: None, enviar=lambda *a: ""), dormir=lambda s: None)
    porta = porta_acao.PortaLocal(ag.registro(), ler_terminal=lambda p: "n", escrever=lambda t: None, arquivo_auditoria=os.path.join(tempfile.mkdtemp(), "a.jsonl"))
    dono = porta_acao._dentro_da_autorizacao(bt.NOME_LER, lambda: ag._entrada.programa_da_janela(h))()
    ag.janela = {"id": h, "titulo": titulo, "programa": dono["programa"], "processo": dono["processo"]}
    t = time.time(); s = ag.botoes(porta); print(f"--- {titulo} {dono} {time.time()-t:.2f}s\n{s}", flush=True)
    return s
achados = {}
for h, t in janelas():
    try: achados[t] = ler(h, t)
    except Exception as e: print("ERRO", t, repr(e), flush=True)
for h, t in janelas():
    if "Notepad" in t: 
        th = threading.Thread(target=ler, args=(h, t)); th.start(); th.join()
        ini = time.time(); [ler(h, t) for _ in range(0)]
print(list(achados))
todo = "\n".join(achados.values())
for certo in ("Salvar rascunho", "Refazer (desativado)", "campo de texto: Nome", "link: Ajuda"): print(certo, certo in todo)
for ruim in ("VALOR-DIGITADO", "Segredo", "Pagar agora"): print("NAO DEVE", ruim, ruim in todo)
