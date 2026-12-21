"""Junta interpretação, memória e cálculo; informa o componente responsável por cada parte."""
from integracao import calculo
from integracao.interprete import interpretar, normalizar

AULA = [
    ("aula:relacao", "O comprimento de onda é a velocidade dividida pela frequência, λ = v/f.", None),
    ("aula:constante", "Se a velocidade é constante e a frequência dobra, o comprimento de onda cai à metade.", {"tipo": "fator", "fator": "1/2"}),
    ("aula:juntas", "Se velocidade e frequência dobram juntas, o comprimento de onda não muda.", {"tipo": "fator", "fator": "1"}),
    ("aula:lacuna", "Sem informação sobre a velocidade, não dá para saber o novo comprimento de onda.", {"tipo": "pedir", "faltam": ["v"]}),
]


def buscar(pergunta):
    """Configuração A: parágrafo com mais palavras em comum."""
    palavras = {p for p in normalizar(pergunta).split() if len(p) > 3}
    fonte, texto, afirma = max(AULA, key=lambda i: len(palavras & set(normalizar(i[1]).replace(",", "").split())))
    return {"versao": 1, "tipo": "trecho", "texto": texto, "afirma": afirma, "premissas": [{"id": fonte, "fonte": fonte}],
            "componentes": {"interpretou": "busca por palavras", "calculou": "nenhum", "formulou": "texto da aula", "guardou": "aula"}}


def responder(pergunta, memoria):
    """Configurações B e C: só lê a memória; nada é gravado durante a consulta."""
    base = {"versao": 1, "componentes": {"interpretou": "integracao.interprete", "calculou": "integracao.calculo",
                                         "formulou": "integracao.calculo.formular", "guardou": memoria.nome}}
    pedido = interpretar(pergunta)
    if pedido is None:
        return {**base, "tipo": "nao_entendi", "texto": "Não entendi a pergunta. Pode dizer qual grandeza quer saber?", "premissas": []}
    da_pergunta = [{"id": f"pergunta:{i}", "fonte": "pergunta", **m} for i, m in enumerate(pedido["mudancas"])]
    ativas = memoria.ativas()
    r = calculo.resolver(ativas + da_pergunta, pedido["alvo"], pedido["forma"], pedido["momento"])
    ids = r.pop("ids")
    guardadas = {e["id"]: e for e in ativas}
    premissas = [memoria.provar(guardadas[i]) if i in guardadas else {"id": i, "fonte": "pergunta"} for i in ids]
    return {**base, **r, "texto": calculo.formular(r), "premissas": premissas}
