"""Uso: python prototipos/app-ondas/conferir.py <node> <casos.json>... Mesmo critério de acerto do piloto + paridade com o Python."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(RAIZ), str(RAIZ / "benchmarks" / "ondas")]
from integracao.consulta import responder
from integracao.memorias import MemoriaLista
from rodar import conferir

CAMPOS = ("tipo", "valor_si", "unidade", "fator", "faltam", "condicional")


def resumo(r):
    return {**{c: r.get(c) for c in CAMPOS}, "premissas": sorted((p["id"], p["fonte"]) for p in r["premissas"])}


def principal(node, arquivos):
    ok = True
    for arquivo in arquivos:
        casos = json.loads(Path(arquivo).read_text("utf-8"))
        js = json.loads(subprocess.run([node, str(Path(__file__).with_name("rodar.cjs")), arquivo], capture_output=True,
                                       check=True, encoding="utf-8").stdout)
        placar, diferentes, consultas = {}, [], 0
        for caso, feito in zip(casos, js, strict=True):
            erros, respostas = [], iter(feito["respostas"])
            with tempfile.TemporaryDirectory() as pasta:
                memoria, ativas, fontes = MemoriaLista(pasta), {}, set()

                def adicionar(e):
                    ativas[e["id"]] = e
                    fontes.add(e["fonte"])
                    memoria.adicionar(e)
                for e in caso["evidencias"]:
                    adicionar(e)
                for p in caso["passos"]:
                    if "perguntar" in p:
                        consultas += 1
                        r = next(respostas)
                        erros += conferir(r, p["esperado"], ativas, fontes)
                        if resumo(r) != resumo(responder(p["perguntar"], memoria)):
                            diferentes.append(caso["id"])
                    elif "retirar" in p or "substituir" in p:
                        i = p.get("retirar") or p["substituir"]
                        ativas.pop(i)
                        memoria.retirar(i, "ensaio")
                        if "por" in p:
                            adicionar(p["por"])
                    elif "adicionar" in p:
                        adicionar(p["adicionar"])
            placar.setdefault(caso["condicao"], []).append(not erros)
            if erros:
                print("  errou", caso["id"], erros, [r["texto"] for r in feito["respostas"]])
        print(Path(arquivo).name, {k: f"{sum(v)}/{len(v)}" for k, v in placar.items()}, "consultas:", consultas,
              "diferentes do Python:", diferentes)
        ok &= not diferentes
    return 0 if ok else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(principal(sys.argv[1], sys.argv[2:]))
