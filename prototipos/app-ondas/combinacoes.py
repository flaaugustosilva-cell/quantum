"""Uso: python prototipos/app-ondas/combinacoes.py <node>. Todas as escolhas da tela contra a conta direta, feita aqui sem usar o motor."""
import json
import subprocess
import sys
from fractions import Fraction as F
from itertools import product
from pathlib import Path

ESCOLHAS = [None, "1", "2", "3", "4", "1/2", "1/3", "1/4", "passa"]
INICIAL = {"v": F(20), "f": F(5), "l": F(4)}
NOVO = {"v": ("36", "km/h", F(10)), "f": ("2.5", "Hz", F(5, 2)), "l": ("50", "cm", F(1, 2))}
UNIDADE = {"v": "m/s", "f": "Hz", "l": "m"}


def direto(alvo, x):
    v, f, l = x.get("v"), x.get("f"), x.get("l")
    return {"v": lambda: f * l, "f": lambda: v / l, "l": lambda: v / f}[alvo]()


casos, esperados = [], []
for alvo, forma in product("vfl", ("valor", "fator")):
    outras = [g for g in "vfl" if g != alvo]
    evidencias = [{"id": "r", "fonte": "aula", "grandeza": "relacao"}] + [
        {"id": g, "fonte": "aula", "grandeza": g, "momento": "inicial", "valor": str(INICIAL[g]), "unidade": UNIDADE[g]} for g in outras]
    for a, b in product(ESCOLHAS, repeat=2):
        mudancas, fatores = [], {}
        for g, e in zip(outras, (a, b)):
            if e == "passa":
                valor, unidade, si = NOVO[g]
                mudancas.append({"grandeza": g, "momento": "final", "valor": valor, "unidade": unidade})
                fatores[g] = si / INICIAL[g]
            elif e:
                mudancas.append({"grandeza": g, "fator": e})
                fatores[g] = F(e)
        faltam = [g for g in outras if g not in fatores]
        if not mudancas and forma == "valor":
            esperado = ("valor", str(direto(alvo, INICIAL)))
        elif faltam:
            esperado = ("pedir", faltam)
        elif forma == "fator":
            esperado = ("fator", str(direto(alvo, fatores)))
        else:
            esperado = ("valor", str(direto(alvo, {g: INICIAL[g] * fatores[g] for g in outras})))
        casos.append([{"versao": 1, "evidencias": evidencias},
                      {"alvo": alvo, "forma": forma, "momento": "final" if mudancas else "inicial", "mudancas": mudancas}])
        esperados.append(esperado)
js = ("const {calcular,conta}=require(process.argv[1]);let t='';process.stdin.on('data',d=>t+=d).on('end',()=>"
      "process.stdout.write(JSON.stringify(JSON.parse(t).map(([a,p])=>({...calcular(a,p),conta:conta(a,p)})))))")
saida = json.loads(subprocess.run([sys.argv[1], "-e", js, str(Path(__file__).with_name("consulta-aula.js"))], input=json.dumps(casos),
                                  capture_output=True, check=True, encoding="utf-8").stdout)
campo = {"valor": "valor_si", "fator": "fator", "pedir": "faltam"}
erros = [(c[1], e, r) for c, e, r in zip(casos, esperados, saida, strict=True) if (r["tipo"], r.get(campo[e[0]])) != e]
def conta_certa(r):
    c = r["conta"]
    if r["tipo"] == "pedir":
        return c is None
    a, b = F(c["a"]), F(c["b"])
    return (a * b if c["op"] == "×" else a / b) == F(c["r"]) == F(r[campo[r["tipo"]]])


erros += [(c[1], "conta", r) for c, r in zip(casos, saida) if not conta_certa(r)]
print(f"combinacoes: {len(casos)} diferencas: {len(erros)}", erros[:3])
raise SystemExit(bool(erros))
