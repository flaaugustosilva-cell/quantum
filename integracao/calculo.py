"""Verificador determinístico de λ = v/f com frações exatas e premissas rastreadas."""
from fractions import Fraction

SI = {"m/s": (1, "v"), "km/s": (1000, "v"), "km/h": (Fraction(5, 18), "v"), "Hz": (1, "f"), "kHz": (1000, "f"),
      "MHz": (10**6, "f"), "m": (1, "l"), "cm": (Fraction(1, 100), "l"), "mm": (Fraction(1, 1000), "l")}
NOME = {"v": "velocidade", "f": "frequência", "l": "comprimento de onda", "relacao": "relação λ = v/f"}
UNIDADE = {"v": "m/s", "f": "Hz", "l": "m"}


class Conflito(Exception):
    def __init__(self, ids):
        super().__init__("evidências incompatíveis")
        self.ids = frozenset(ids)


def resolver(evidencias, alvo, forma, momento):
    fatos, relacao = {}, None

    def por(chave, valor, ids):
        if chave in fatos:
            if fatos[chave][0] != valor:
                raise Conflito(fatos[chave][1] | ids)
            return False
        fatos[chave] = (valor, frozenset(ids))
        return True

    try:
        for e in evidencias:
            g, ids = e["grandeza"], frozenset([e["id"]])
            if g == "relacao":
                relacao = ids
            elif "fator" in e:
                por((g, "fator"), Fraction(e["fator"]), ids)
            else:
                escala, dimensao = SI[e["unidade"]]
                if dimensao != g:
                    raise Conflito(ids)
                por((g, e["momento"]), Fraction(e["valor"]) * escala, ids)
        mudou = True
        while mudou:
            mudou = False
            for g in "vfl":
                i, f, k = (g, "inicial"), (g, "final"), (g, "fator")
                mudou |= _ligar(fatos, por, f, i, k, frozenset())
            if relacao:
                for m in ("inicial", "final", "fator"):
                    mudou |= _ligar(fatos, por, ("v", m), ("l", m), ("f", m), relacao)
    except Conflito as c:
        return {"tipo": "conflito", "ids": sorted(c.ids)}

    chave = (alvo, "fator" if forma == "fator" else momento)
    if chave in fatos:
        valor, ids = fatos[chave]
        if forma == "fator":
            return {"tipo": "fator", "fator": str(valor), "ids": sorted(ids)}
        return {"tipo": "valor", "valor_si": str(valor), "unidade": UNIDADE[alvo], "ids": sorted(ids)}
    if relacao is None:
        return {"tipo": "pedir", "faltam": ["relacao"], "ids": [], "condicional": None}
    outras = [g for g in "vfl" if g != alvo]
    faltam = [g for g in outras if (g, chave[1]) not in fatos]
    ids = frozenset().union(*(fatos[(g, chave[1])][1] for g in outras if (g, chave[1]) in fatos), relacao)
    condicional = None
    if alvo == "l" and faltam == ["v"] and ("f", "fator") in fatos:
        condicional = f"Se a velocidade não mudar, o comprimento de onda fica multiplicado por {1 / fatos[('f', 'fator')][0]}."
    return {"tipo": "pedir", "faltam": faltam, "ids": sorted(ids), "condicional": condicional}


def _ligar(fatos, por, produto, a, b, extra):
    """produto = a * b, em qualquer sentido; divisão por zero não deriva nada."""
    novo = False
    p, x, y = fatos.get(produto), fatos.get(a), fatos.get(b)
    if x and y:
        novo |= por(produto, x[0] * y[0], x[1] | y[1] | extra)
    if p and x and x[0]:
        novo |= por(b, p[0] / x[0], p[1] | x[1] | extra)
    if p and y and y[0]:
        novo |= por(a, p[0] / y[0], p[1] | y[1] | extra)
    return novo


def formular(r):
    if r["tipo"] == "valor":
        return f"O valor é {_decimal(r['valor_si'])} {r['unidade']}."
    if r["tipo"] == "fator":
        return "Não muda." if r["fator"] == "1" else f"Fica multiplicado por {r['fator']}."
    if r["tipo"] == "conflito":
        return "As evidências não combinam. Qual delas vale?"
    falta = " e ".join(NOME[g] for g in r["faltam"])
    return " ".join(filter(None, [f"Falta informar: {falta}.", r.get("condicional")]))


def _decimal(texto):
    x = Fraction(texto)
    return f"{float(x):.6g}".replace(".", ",")
