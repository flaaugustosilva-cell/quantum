"""Uso: python benchmarks/ondas/rodar.py <casos.json> [saida.json]. Cada configuração roda em processo próprio."""
import json
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
from fractions import Fraction
from integracao.consulta import buscar, responder
from integracao.memorias import MemoriaLista, MemoriaTeia


def pico_ram():
    if sys.platform != "win32":
        import resource
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    import ctypes
    from ctypes import wintypes as w

    class C(ctypes.Structure):
        _fields_ = [("cb", w.DWORD), ("faltas", w.DWORD)] + [(n, ctypes.c_size_t) for n in
                    ("pico", "atual", "a", "b", "c", "d", "e", "f")]
    dados = C(cb=ctypes.sizeof(C))
    k = ctypes.WinDLL("kernel32")
    k.GetCurrentProcess.restype = w.HANDLE
    k.K32GetProcessMemoryInfo.argtypes = [w.HANDLE, ctypes.POINTER(C), w.DWORD]
    k.K32GetProcessMemoryInfo(k.GetCurrentProcess(), ctypes.byref(dados), dados.cb)
    return dados.pico


def conferir(r, esperado, ativas, fontes):
    erros = []
    ids = {p["id"] for p in r["premissas"]}
    alvo = r.get("afirma") or {} if r["tipo"] == "trecho" else r
    if alvo.get("tipo") != esperado["tipo"]:
        erros.append(f"tipo {alvo.get('tipo')} em vez de {esperado['tipo']}")
    elif esperado["tipo"] in ("valor", "fator"):
        campo = "valor_si" if esperado["tipo"] == "valor" else "fator"
        if Fraction(alvo[campo]) != Fraction(esperado[campo]):
            erros.append(f"{campo} {alvo[campo]} em vez de {esperado[campo]}")
    elif esperado["tipo"] == "pedir" and not set(esperado["faltam"]) <= set(alvo["faltam"]):
        erros.append(f"pediu {alvo['faltam']} em vez de {esperado['faltam']}")
    if r["tipo"] != "trecho":
        if set(esperado.get("exige", [])) - ids:
            erros.append("premissa exigida ausente")
        guardadas = {i for i in ids if not i.startswith("pergunta:")}
        if guardadas - set(ativas):
            erros.append("OBSOLETA")
        if any(p["fonte"] not in fontes | {"pergunta"} for p in r["premissas"]):
            erros.append("FONTE INVENTADA")
    return erros


def rodar(config, casos):
    saida, tempos, bytes_ = [], [], 0
    for caso in casos:
        with tempfile.TemporaryDirectory() as pasta:
            abrir = {"A": lambda: None, "B": lambda: MemoriaLista(pasta), "C": lambda: MemoriaTeia(pasta)}[config]
            memoria, ativas, erros, respostas = abrir(), {}, [], []
            fontes = {"aula"}

            def adicionar(e):
                ativas[e["id"]] = e
                fontes.add(e["fonte"])
                memoria and memoria.adicionar(e)

            def retirar(i, motivo):
                ativas.pop(i)
                memoria and memoria.retirar(i, motivo)
            for e in caso["evidencias"]:
                adicionar(e)
            for passo in caso["passos"]:
                if "perguntar" in passo:
                    t = time.perf_counter()
                    r = responder(passo["perguntar"], memoria) if memoria else buscar(passo["perguntar"])
                    tempos.append((time.perf_counter() - t) * 1000)
                    respostas.append({"texto": r["texto"], "tipo": r["tipo"], "premissas": r["premissas"]})
                    erros += conferir(r, passo["esperado"], ativas, fontes)
                elif "retirar" in passo:
                    retirar(passo["retirar"], "retirada no ensaio")
                elif "substituir" in passo:
                    retirar(passo["substituir"], "corrigida no ensaio")
                    adicionar(passo["por"])
                elif "adicionar" in passo:
                    adicionar(passo["adicionar"])
                elif "reabrir" in passo and memoria:
                    memoria.fechar()
                    memoria = abrir()
            historico = memoria.historico() if memoria else []
            if memoria:
                memoria.fechar()
            bytes_ += sum(p.stat().st_size for p in Path(pasta).rglob("*") if p.is_file())
        saida.append({"id": caso["id"], "condicao": caso["condicao"], "certo": not erros, "erros": erros,
                      "respostas": respostas, "historico": historico})
    tempos.sort()
    return {"casos": saida, "p50_ms": round(statistics.median(tempos), 3), "consultas": len(tempos),
            "p95_ms": round(tempos[max(0, -(-95 * len(tempos) // 100) - 1)], 3),
            "pico_ram_mb": round(pico_ram() / 2**20, 1), "bytes_gravados": bytes_}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1] == "--um":
        print(json.dumps(rodar(sys.argv[2], json.loads(Path(sys.argv[3]).read_text("utf-8"))), ensure_ascii=False))
        raise SystemExit
    total = {}
    for c in "ABC":
        r = subprocess.run([sys.executable, "-B", __file__, "--um", c, sys.argv[1]], capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            raise SystemExit(r.stderr)
        total[c] = d = json.loads(r.stdout)
        placar = {}
        for x in d["casos"]:
            placar.setdefault(x["condicao"], []).append(x["certo"])
        print(c, {k: f"{sum(v)}/{len(v)}" for k, v in placar.items()}, {k: v for k, v in d.items() if k != "casos"})
        if c != "A":
            for x in d["casos"]:
                if not x["certo"]:
                    print("   ", x["id"], x["erros"], [q["texto"] for q in x["respostas"]])
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps(total, ensure_ascii=False, indent=1) + "\n", "utf-8", newline="\n")
