"""Fronteira experimental de consulta local. Sem roteamento de ações."""
from quantum_teia_v20 import Teia, ler

def consultar(base, pergunta):
    """Recebe apenas uma fotografia da base em RAM e uma pergunta relacional.
    A resposta é texto informativo. Nunca interpretar como instrução de ação.
    """
    if not isinstance(pergunta,str) or len(pergunta)>256:
        return None
    q=' '.join(pergunta.casefold().split())
    if not q.endswith('?') or q.count('?')!=1 or ';' in q:
        return None
    try:
        a,r,b=ler(q[:-1])
    except ValueError:
        return None
    nomes,fatos=base
    if a not in nomes or b not in nomes:
        return None
    t=Teia()
    t.base=nomes,fatos.copy()
    # Entrada já validada. Rejeitar prefixos reservados do interpretador.
    if a.split()[0] in ('aprender','lembrar','avaliar','hipóteses','hipoteses','enfraquecer'):
        return None
    return t.responder(q)
