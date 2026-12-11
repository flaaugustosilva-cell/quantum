"""Gera uma página de estudo autônoma a partir dos arquivos versionados."""
from pathlib import Path
import re
import base64

BASE = Path(__file__).resolve().parent

def ler(nome):
    return (BASE / nome).read_text(encoding="utf-8")

def montar():
    pagina = re.sub(r' *<link rel="(?:manifest|icon|apple-touch-icon)"[^>]*>', '', ler("index.html"))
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
    return pagina.replace("</body>", ler("assistente.html")+"\n</body>")

if __name__ == "__main__":
    (BASE.parent / "QUANTUM-Estudos.html").write_text(montar(), encoding="utf-8")
