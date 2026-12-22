"""PROTÓTIPO DESCARTÁVEL: o App QUANTUM numa janela própria (WebView2), sem ligação com o sistema.

Mostra a cópia local do App (pasta `app/`) e devolve um eco do texto digitado na caixinha. Não importa nada do QUANTUM,
não executa pedido nenhum e não abre porta. Desenho: janela_unica_app_quantum.md. Os dados ficam em
%LOCALAPPDATA%\\QUANTUM\\prototipo-janela (apagar a pasta desfaz tudo).

    python janela_teste.py            abre a janela
    python janela_teste.py --teste    abre, confere sozinho, grava teste.json ao lado e fecha após 40 s
"""

import json
import os
import sys
from pathlib import Path

PASTA = Path(__file__).resolve().parent
DADOS = Path(os.environ["LOCALAPPDATA"]) / "QUANTUM" / "prototipo-janela"
SITIO = "quantum.example"                  # nome que só existe dentro desta janela
ORIGEM = f"https://{SITIO}/"
LIMITE = 2000
# O motor do Edge fala sozinho com a Microsoft (configuração e SmartScreen) e abre portas UDP temporárias para perguntar
# endereços (DNS). O App daqui é local: nenhum nome de fora é resolvido, e o motor fica sem internet.
SEM_REDE = ('--host-resolver-rules="MAP * ~NOTFOUND" --disable-features=AsyncDns --disable-quic '
            "--disable-background-networking --disable-component-update")

import pythonnet  # noqa: E402

pythonnet.load("netfx")
import clr  # noqa: E402

clr.AddReference("System.Windows.Forms")
clr.AddReference("System.Drawing")
clr.AddReference(str(PASTA / "webview2" / "Microsoft.Web.WebView2.Core.dll"))
clr.AddReference(str(PASTA / "webview2" / "Microsoft.Web.WebView2.WinForms.dll"))
import System.Windows.Forms as WF  # noqa: E402
from Microsoft.Web.WebView2 import Core  # noqa: E402
from Microsoft.Web.WebView2.WinForms import CoreWebView2CreationProperties, WebView2  # noqa: E402
from System.Drawing import Size  # noqa: E402
from System.Threading import ApartmentState, Thread, ThreadStart  # noqa: E402

# A caixinha de teste entra só na página principal; a resposta aparece como texto puro (textContent).
CAIXA = r"""
if (window.top === window && location.origin === 'https://quantum.example') addEventListener('DOMContentLoaded', () => {
  const casa = document.createElement('div'); casa.id = 'teste-janela';
  const s = casa.attachShadow({mode: 'open'});
  s.innerHTML = '<style>form{position:fixed;left:12px;bottom:12px;z-index:99999;background:#fff;color:#0f172a;border:2px solid #4f46e5;'
    + 'border-radius:12px;padding:10px;font:14px sans-serif;width:260px}input{width:170px;padding:6px}output{display:block;margin-top:8px}</style>'
    + '<form><b>Teste da janela</b><br><input aria-label="Texto de teste" maxlength="2000"> <button>Enviar</button><output></output></form>';
  const campo = s.querySelector('input'), saida = s.querySelector('output');
  s.querySelector('form').addEventListener('submit', e => { e.preventDefault(); chrome.webview.postMessage(campo.value); campo.value = ''; });
  chrome.webview.addEventListener('message', e => { saida.textContent = e.data; });
  document.body.append(casa);
});
"""

# Só no --teste: manda textos bons e ruins, tenta sair do endereço e conta quantas vezes a página já abriu.
ROTEIRO = r"""
(async () => {
  const r = {titulo: document.title, seguro: isSecureContext, ecos: []};
  const manda = t => new Promise(ok => {
    const ouvir = e => { chrome.webview.removeEventListener('message', ouvir); ok(e.data); };
    chrome.webview.addEventListener('message', ouvir); chrome.webview.postMessage(t); setTimeout(() => ok(null), 1500);
  });
  r.eco = await manda('olá, QUANTUM');
  r.html = await manda('<img src=x onerror=alert(1)>');
  r.quebra = await manda('a\nb'); r.grande = await manda('x'.repeat(2001)); r.objeto = await manda({texto: 'x'});
  r.vezes = Number(localStorage.getItem('teste_janela_vezes') || 0) + 1; localStorage.setItem('teste_janela_vezes', r.vezes);
  r.botoes = document.querySelectorAll('button').length; r.caixa = !!document.getElementById('teste-janela');
  r.objetosDoPrograma = Object.keys(chrome.webview.hostObjects || {}).length;
  const sai = u => fetch(u, {mode: 'no-cors'}).then(() => 'saiu', () => 'bloqueada');
  r.rede = [await sai('https://example.com/'), await sai('https://1.1.1.1/')];
  location.href = 'https://example.com/'; await new Promise(ok => setTimeout(ok, 1500));
  r.endereco = location.href; window.__teste = JSON.stringify(r);
})(); 0
"""


def texto_aceito(texto):
    return isinstance(texto, str) and 0 < len(texto) <= LIMITE and texto.isprintable()


class Janela:
    def __init__(self, teste):
        self.teste, self.tarefa, self.batidas, self.bloqueados, self.erros = teste, None, 0, [], []
        self.aberta, self.espera = False, 0
        self.form = WF.Form()
        self.form.Text = "QUANTUM (protótipo)"
        self.form.ClientSize = Size(1200, 800)
        self.web = WebView2()
        props = CoreWebView2CreationProperties()
        props.UserDataFolder = str(DADOS)
        props.AdditionalBrowserArguments = os.environ.get('PROTO_ARGS', '') + SEM_REDE
        self.web.CreationProperties = props
        self.web.Dock = WF.DockStyle.Fill
        self.form.Controls.Add(self.web)
        self.web.CoreWebView2InitializationCompleted += self.pronta
        self.form.Load += lambda *_: self.web.EnsureCoreWebView2Async(None)
        if teste:
            self.relogio = WF.Timer()
            self.relogio.Interval = 1000
            self.relogio.Tick += self.bater
            self.relogio.Start()

    def pronta(self, _quem, evento):
        if not evento.IsSuccess:
            self.falha(str(evento.InitializationException.Message))
            return
        nucleo = self.web.CoreWebView2
        ajustes = nucleo.Settings
        ajustes.AreHostObjectsAllowed = False      # a página não alcança objetos do programa
        ajustes.AreDevToolsEnabled = False
        ajustes.IsReputationCheckingRequired = False   # SmartScreen: mandaria à Microsoft os endereços abertos
        ajustes.IsPasswordAutosaveEnabled = False
        ajustes.IsGeneralAutofillEnabled = False
        nucleo.SetVirtualHostNameToFolderMapping(SITIO, str(PASTA / "app"), Core.CoreWebView2HostResourceAccessKind.DenyCors)
        nucleo.NavigationStarting += self.navegar
        nucleo.NavigationCompleted += self.carregou
        nucleo.NewWindowRequested += self.nova_janela
        nucleo.WebMessageReceived += self.recebeu
        nucleo.AddScriptToExecuteOnDocumentCreatedAsync(CAIXA)
        nucleo.Navigate(ORIGEM + "index.html")

    def falha(self, texto):
        self.erros.append(texto)
        if not self.teste:
            WF.MessageBox.Show("Não consegui abrir a janela: " + texto, "QUANTUM (protótipo)")

    def navegar(self, _quem, evento):
        if not str(evento.Uri).startswith(ORIGEM):
            evento.Cancel = True
            self.bloqueados.append(str(evento.Uri))

    def carregou(self, _quem, evento):
        self.aberta = self.aberta or bool(evento.IsSuccess)

    def nova_janela(self, _quem, evento):
        evento.Handled = True                      # link de fora: no protótipo, só não abre
        self.bloqueados.append(str(evento.Uri))

    def recebeu(self, _quem, evento):
        if not str(evento.Source).startswith(ORIGEM):
            return
        try:
            texto = evento.TryGetWebMessageAsString()
        except Exception:  # noqa: BLE001 - objeto em vez de texto: recusado
            texto = None
        resposta = f"Recebi: {texto}" if texto_aceito(texto) else "Recusado: só uma linha de texto comum."
        self.web.CoreWebView2.PostWebMessageAsString(resposta)

    def bater(self, *_):
        if not self.aberta and self.espera < 60:  # a primeira abertura cria a pasta de dados e demora mais
            self.espera += 1
            return
        self.batidas += 1
        if self.batidas == 8 and self.web.CoreWebView2 is not None:
            self.web.CoreWebView2.ExecuteScriptAsync(ROTEIRO)
        if self.batidas == 25 and self.web.CoreWebView2 is not None:
            self.tarefa = self.web.CoreWebView2.ExecuteScriptAsync("window.__teste || ''")
        if self.batidas == 27:
            bruto = str(self.tarefa.Result) if self.tarefa is not None and self.tarefa.IsCompleted else '""'
            pagina = json.loads(json.loads(bruto) or "{}")
            (PASTA / "teste.json").write_text(json.dumps(
                {"pagina": pagina, "segundos_ate_abrir": self.espera, "bloqueados": self.bloqueados, "erros": self.erros,
                 "webview2": str(self.web.CoreWebView2.Environment.BrowserVersionString) if self.web.CoreWebView2 else None},
                ensure_ascii=False, indent=1), encoding="utf-8")
        if self.batidas >= 30:
            self.form.Close()


def principal():
    Core.CoreWebView2Environment.SetLoaderDllFolderPath(str(PASTA / "webview2"))
    DADOS.mkdir(parents=True, exist_ok=True)

    def rodar():
        WF.Application.EnableVisualStyles()
        WF.Application.Run(Janela("--teste" in sys.argv[1:]).form)
    fio = Thread(ThreadStart(rodar))               # o WebView2 exige um fio STA
    fio.SetApartmentState(ApartmentState.STA)
    fio.Start()
    fio.Join()


if __name__ == "__main__":
    principal()
