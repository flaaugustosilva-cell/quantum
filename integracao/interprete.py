"""Adaptador de perguntas previstas: transforma texto em alvo e mudanças. Sem modelo de linguagem."""
import re
import unicodedata

GRANDEZAS = {"v": r"velocidade|rapidez", "f": r"frequencia", "l": r"comprimentos?(?: de onda)?|tamanho da onda|lambda|λ"}
NUMERO = r"(\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:[.,]\d+)?)\s*(km/h|km/s|m/s|khz|mhz|hz|cm|mm|m)\b"
MUDANCAS = [
    (r"\b(?:dobr|duplic)\w*", "2"), (r"\btriplic\w*", "3"), (r"\bquadruplic\w*", "4"),
    (r"\bmetade\b", "1/2"), (r"\bum terco\b", "1/3"), (r"\bum quarto\b", "1/4"),
    (r"\b(?:constante|fix[ao]|igual|inalterad[ao]|nao mud\w+|nao vari\w+|nao se alter\w+|permanec\w+|mant\w+|a mesma|o mesmo)\b", "1"),
]
PERGUNTA = (r"\b(?:qual|quais|quanto|quantas|o que|como|calcule|determine|encontre|em que|ache|descubra|obtenha|preciso|quero)\b"
            r"|^\s*(?:(?:e|a|com|em)\s+)?que\b")
# Verbo logo antes da grandeza: "se eu quadruplicar a frequência", "mantendo a velocidade".
ANTES = [(r"\b(?:dobr|duplic)\w*", "2"), (r"\btriplic\w*", "3"), (r"\bquadruplic\w*", "4"), (r"\bmant\w+", "1")]
VEZES = r"\b(\d{1,4}|duas|tres|quatro|cinco|dez) vezes (maior|menor)\b"
POR_EXTENSO = {"duas": "2", "tres": "3", "quatro": "4", "cinco": "5", "dez": "10"}
DITO = r"^\s*(?:(?:da onda|do som|da luz|e|de|vale|for|igual a|=|:)\s*){0,3}" + NUMERO
E_A = r"\s*e\s+(?:a|o)?\s*"
UNIDADES = {"hz": "Hz", "khz": "kHz", "mhz": "MHz"}


def normalizar(texto):
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in texto if unicodedata.category(c) != "Mn")


def _decimal(numero):
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?", numero):
        numero = numero.replace(".", "")
    return numero.replace(",", ".")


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
            # "qual o comprimento com frequência de 5 Hz": estas outras palavras só contam depois da grandeza pedida.
            alvos = _mencoes(consulta)
            se = re.search(r"\b(?:se|quando|caso)\b", consulta)
            com = re.compile(r"\b(?:com|para|sendo|sabendo|dad[ao]s?|mantendo)\b").search(consulta, alvos[0][1]) if alvos else None
            corte = min((m.start() for m in (se, com) if m), default=len(consulta))
            declaracao += " " + consulta[corte:]
            consulta = consulta[:corte]
            mencoes = _mencoes(consulta)
            if mencoes and alvo is None:
                alvo = mencoes[0][2]
                forma = "fator" if re.search(r"o que|como|quantas|em que|muda|varia", consulta) else "valor"
        mudancas += _mudancas(declaracao)
    if alvo is None:
        return None
    final = any(m.get("momento") != "inicial" for m in mudancas) or bool(re.search(r"\b(?:nov[ao]|final|depois)\b", t))
    return {"alvo": alvo, "forma": forma, "momento": "final" if final else "inicial", "mudancas": mudancas}


def _mudancas(trecho):
    mencoes, saida, pendentes, usado, levado = _mencoes(trecho), [], [], 0, None
    for i, (inicio, fim, g) in enumerate(mencoes):
        limite = mencoes[i + 1][0] if i + 1 < len(mencoes) else len(trecho)
        cauda, antes = trecho[fim:limite], trecho[usado:inicio]
        verbo = next((f for p, f in ANTES if re.search(p + r"\s+(?:a|o)?\s*$", antes)), None)
        levado = verbo or (levado if re.fullmatch(E_A, antes) else None)
        usado = fim
        if levado:
            saida.append({"grandeza": g, "fator": levado})
            continue
        pendentes.append(g)
        passa = re.search(r"\bpass\w+\s+(?:de\s+" + NUMERO + r"\s+)?(?:para|a)\s+" + NUMERO, cauda)
        if passa:
            a, ua, b, ub = passa.groups()
            if a:
                saida.append({"grandeza": g, "momento": "inicial", "valor": _decimal(a), "unidade": UNIDADES.get(ua, ua)})
            saida.append({"grandeza": g, "momento": "final", "valor": _decimal(b), "unidade": UNIDADES.get(ub, ub)})
            pendentes = []
            continue
        dito = re.search(DITO, cauda)
        if dito:
            n, u = dito.groups()
            saida.append({"grandeza": g, "momento": "inicial", "valor": _decimal(n), "unidade": UNIDADES.get(u, u)})
            pendentes = []
            continue
        vezes = re.search(VEZES, cauda)
        fator = next((f for p, f in MUDANCAS if re.search(p, cauda)), None)
        if vezes:
            n = POR_EXTENSO.get(vezes[1], vezes[1])
            fator = (n if vezes[2] == "maior" else "1/" + n) if n.strip("0") else None
        if fator:
            # O verbo já foi usado por esta grandeza; não vale também para a seguinte.
            usado = limite if re.search(r"\b(?:dobr|duplic|triplic|quadruplic|mant)\w*\s+(?:a|o)?\s*$", cauda) else fim
            saida += [{"grandeza": p, "fator": fator} for p in pendentes]
            pendentes = []
        elif not re.fullmatch(E_A, cauda):
            pendentes = []
    return saida
