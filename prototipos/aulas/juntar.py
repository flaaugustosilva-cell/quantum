"""Gera pergunte-as-aulas.html (tudo num arquivo só) a partir de index.html e dos três scripts."""
import re
from pathlib import Path

d = Path(__file__).parent
t = (d / "index.html").read_text("utf-8").replace("script-src 'self'", "script-src 'unsafe-inline'")
t, n = re.subn(r'<script src="([^"]+)"></script>', lambda m: "<script>\n" + (d / m[1]).read_text("utf-8") + "</script>", t)
assert n == 3
(d / "pergunte-as-aulas.html").write_text(t, "utf-8", newline="\n")
