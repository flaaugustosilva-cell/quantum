"""Adaptador de perguntas previstas: transforma texto em alvo e mudanças. Sem modelo de linguagem."""
import re
import unicodedata

GRANDEZAS = {"v": r"velocidade", "f": r"frequencia", "l": r"comprimentos?(?: de onda)?|lambda|λ"}
NUMERO = r"(\d+(?:[.,]\d+)?)\s*(km/h|km/s|m/s|khz|mhz|hz|cm|mm|m)\b"
MUDANCAS = [
    (r"\b(?:dobr|duplic)\w*", "2"), (r"\btriplic\w*", "3"), (r"\bquadruplic\w*", "4"),
    (r"\bmetade\b", "1/2"), (r"\bum terco\b", "1/3"), (r"\bum quarto\b", "1/4"),
    (r"\b(?:constante|fix[ao]|nao mud\w+|nao vari\w+|permanec\w+|mant\w+|a mesma|o mesmo)\b", "1"),
]
PERGUNTA = r"\b(?:qual|quanto|quantas|o que|como|calcule|determine|encontre|em que)\b"
UNIDADES = {"hz": "Hz", "khz": "kHz", "mhz": "MHz"}


def normalizar(texto):
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def _mencoes(trecho):
    achadas = [(m.start(), m.end(), g) for g, p in GRANDEZAS.items() for m in re.finditer(p, trecho)]
    return sorted(achadas)


def interpretar(texto):
    """Devolve {'alvo','forma','momento','mudancas'} ou None quando a pergunta não é prevista."""
    t = normalizar(texto)
    alvo, forma, mudancas = None, None, []
    for frase in re.split(r"[.;?!](?!\d)|,(?!\d)", t):
        q = re.search(PERGUNTA, frase)
        declaracao, consulta = (frase[:q.start()], frase[q.start():]) if q else (frase, "")
        if consulta:
            # "qual o comprimento se a frequência dobra": a parte depois do "se/quando" é declaração.
            partes = re.split(r"\b(?:se|quando|caso)\b", consulta, maxsplit=1)
            consulta = partes[0]
            declaracao += " " + (partes[1] if len(partes) > 1 else "")
            mencoes = _mencoes(consulta)
            if mencoes and alvo is None:
                alvo = mencoes[0][2]
                forma = "fator" if re.search(r"o que|como|quantas|em que", consulta) else "valor"
        mudancas += _mudancas(declaracao)
    if alvo is None:
        return None
    final = bool(mudancas) or bool(re.search(r"\b(?:nov[ao]|final|depois)\b", t))
    return {"alvo": alvo, "forma": forma, "momento": "final" if final else "inicial", "mudancas": mudancas}


def _mudancas(trecho):
    mencoes, saida, pendentes = _mencoes(trecho), [], []
    for i, (_, fim, g) in enumerate(mencoes):
        limite = mencoes[i + 1][0] if i + 1 < len(mencoes) else len(trecho)
        cauda = trecho[fim:limite]
        pendentes.append(g)
        passa = re.search(r"\bpass\w+\s+(?:de\s+" + NUMERO + r"\s+)?(?:para|a)\s+" + NUMERO, cauda)
        if passa:
            a, ua, b, ub = passa.groups()
            if a:
                saida.append({"grandeza": g, "momento": "inicial", "valor": a.replace(",", "."), "unidade": UNIDADES.get(ua, ua)})
            saida.append({"grandeza": g, "momento": "final", "valor": b.replace(",", "."), "unidade": UNIDADES.get(ub, ub)})
            pendentes = []
            continue
        fator = next((f for p, f in MUDANCAS if re.search(p, cauda)), None)
        if fator:
            saida += [{"grandeza": p, "fator": fator} for p in pendentes]
            pendentes = []
        elif not re.fullmatch(r"\s*e\s+(?:a|o)?\s*", cauda):
            pendentes = []
    return saida
