"""Gera uma página de estudo autônoma a partir dos arquivos versionados."""
from pathlib import Path
import re
import base64

BASE = Path(__file__).resolve().parent

# A cópia portátil guarda o progresso num lugar separado do app publicado (outro endereço,
# outro armazenamento). O aviso evita estudar nos dois sem perceber. No celular ele cobre as abas
# Trilha e Revisar, por isso sai ao tocar em "Entendi" (volta na próxima abertura).
AVISO_PORTATIL = (
    '<div id="aviso-portatil" role="note" style="position:fixed;top:0;left:0;right:0;z-index:50;'
    'background:#fff4d6;color:#5a3b00;font:13px/1.4 system-ui;padding:6px 10px;text-align:center">'
    'Cópia portátil: o progresso feito aqui fica só neste arquivo, separado do app publicado. '
    'Para não perder estudos, use o app publicado e o botão "Salvar cópia". '
    '<button type="button" onclick="this.parentNode.remove()" style="min-height:44px;padding:0 16px;margin:4px;'
    'border:1px solid #5a3b00;border-radius:8px;background:#fff;color:#5a3b00;font:600 14px system-ui">Entendi</button></div>'
)

def ler(nome):
    return (BASE / nome).read_text(encoding="utf-8")

def montar():
    pagina = re.sub(r' *<link rel="(?:manifest|icon|apple-touch-icon)"[^>]*>', '', ler("index.html"))
    icone = "data:image/png;base64," + base64.b64encode((BASE / "icon-192.png").read_bytes()).decode()
    pagina = pagina.replace('src="icon-192.png"', 'src="' + icone + '"')
    caderno = ler("caderno/index.html")
    for mapa in (BASE / "caderno").glob("mapa-*.svg"):
        caderno = caderno.replace(mapa.name, "data:image/svg+xml;base64," + base64.b64encode(mapa.read_bytes()).decode())
    url = "URL.createObjectURL(new Blob([Uint8Array.from(atob('" + base64.b64encode(caderno.encode()).decode() + "'),c=>c.charCodeAt(0))],{type:'text/html;charset=utf-8'}))"
    def incorporar(m):
        js = ler(m[1])
        if m[1] == "app/escrita.js":
            js = js.replace("fetch('vendor/tracos.json').then(r => r.json())", "Promise.resolve(" + ler("vendor/tracos.json") + ")")
        if m[1] == "app/universidade.js":
            js = js.replace("CMP.cadernoUrl || 'caderno/'", url)
        return "<script>\n" + js.replace("</script", r"<\/script") + "\n</script>"
    pagina = re.sub(r'<script src="([\w./-]+)(?:\?[^"]*)?"></script>', incorporar, pagina)
    pagina = pagina.replace("if ('serviceWorker' in navigator && location.protocol === 'https:')", "if (false)")
    # Um só botão Q: o app/consulta.js do próprio app já entra pelas tags <script> acima.
    inicio, fim = pagina.rsplit("</body>", 1)
    return inicio + AVISO_PORTATIL + "\n</body>" + fim

if __name__ == "__main__":
    (BASE.parent / "QUANTUM-Estudos.html").write_text(montar(), encoding="utf-8")
