"""Problemas completos da v110: a pergunta em português (gerador da v106) e a resposta em
português (forma da v107/v108), com a resposta certa montada pelo gerador.

A resposta certa usa as relações da física: λ = v/f e T = 1/f, com os valores finais.
  valor:    "O período final é 1 ÷ 10 Hz = 0,1 s."
  com:      "Com a velocidade constante, o comprimento de onda final é 20 m/s ÷ 10 Hz = 2 m."
  falta:    "Falta saber a velocidade final. Supondo que não mude, o comprimento de onda final será 4 m."
  faltaso:  "Falta saber a frequência inicial."   (quando nem a suposição dá resposta)
No treino, cada problema traz as frases com os fatos (como na v106), a resposta como árvore
formal e o português de cada parte da resposta (como na v107). O teste final usa os modelos de
frase RETIDAS5, novos.
"""
from fractions import Fraction
from pathlib import Path
import sys

AQUI = Path(__file__).resolve().parent
sys.path[0:0] = [str(AQUI.parent / 'auditoria109'), str(AQUI.parent / 'auditoria107')]
from frases import CONDICOES, DESENVOLVIMENTO, RETIDAS, RETIDAS2, RETIDAS3, RETIDAS4  # noqa: E402,F401
from aula import completar, resolver  # noqa: E402,F401
from frases import Instancia as InstanciaAula  # noqa: E402
import respostas  # noqa: E402

UNIDADE = {'f': 'Hz', 'v': 'm/s', 'λ': 'm', 'T': 's'}

RETIDAS5 = {
    'dado_i': ['Logo no começo, {nome} inicial marca {q}.', 'No começo do teste, {nome} é {q}.'],
    'dado_f': ['Passado um tempo, {nome} passa a {q}.', 'Ao terminar, {nome} final marca {q}.'],
    'meio_novo': ['Então a onda entra em outro meio, onde a velocidade é {q}.'],
    'muda': ['Nesse momento, {nome} {verbo}.', 'Ocorre que {nome} {verbo}.'],
    'constante_v': ['Pense que a velocidade não muda.', 'O meio de propagação fica o mesmo.'],
    'constante_f': ['Pense que a frequência não muda.', 'A fonte fica a mesma.'],
    'retira_v': ['Mudança de plano: a velocidade pode mudar.', 'Mudança de plano: não sabemos se o meio é o mesmo.'],
    'retira_f': ['Mudança de plano: a frequência pode mudar.', 'Mudança de plano: não sabemos se a fonte é a mesma.'],
    'correcao': ['Mudança de plano: {nome} {estado} era {q}.'],
    'pergunta': ['Informe {nome} final.', 'Afinal, o que acontece com {nome}?'],
    'nada': ['Leia com cuidado.', 'Isto vale um ponto.'],
}


def q(var, valor):
    return ('q', ('num', valor), ('uni', UNIDADE[var]))


def estado_final(fatos):
    estado, fator, const = {'i': {}, 'f': {}}, {}, set()
    alvo = None
    for f in fatos:
        if f[0] == 'dado':
            estado[f[2]][f[1]] = f[3]
        elif f[0] == 'muda':
            fator[f[1]] = f[2]
        elif f[0] == 'constante':
            const.add(f[1])
        elif f[0] == 'retira':
            const.discard(f[1])
        elif f[0] == 'pergunta':
            alvo = f[1]
    for _ in range(4):
        for s in 'if':
            completar(estado[s])
        for v, k in fator.items():
            if v in estado['i']:
                estado['f'].setdefault(v, k * estado['i'][v])
        for v in const:
            if v in estado['i']:
                estado['f'].setdefault(v, estado['i'][v])
    return estado, const, alvo


def conta(alvo, s):
    if alvo == 'λ':
        return ('igual', ('div', q('v', s['v']), q('f', s['f'])), q('λ', s['λ']))
    return ('igual', ('inv', q('f', s['f'])), q('T', s['T']))


def arvore(fatos, resposta):
    """A resposta certa como árvore (oráculo)."""
    estado, const, alvo = estado_final(fatos)
    if resposta[0] == 'valor':
        no = ('valor', ('var', alvo), conta(alvo, estado['f']))
        return ('com', ('var', sorted(const)[0]), no) if const else no
    x = resposta[1]
    suposto = {k: dict(v) for k, v in estado.items()}
    if x in suposto['i']:
        suposto['f'].setdefault(x, suposto['i'][x])
        completar(suposto['f'])
    if alvo in suposto['f']:
        return ('falta', ('var', x), ('cond', ('var', alvo), q(alvo, suposto['f'][alvo])))
    return ('faltaso', ('var', x))


def render(no):
    if no[0] == 'faltaso':
        return f'falta saber {respostas.render(no[1])} inicial.'
    return respostas.render(no)


def formal(no):
    return respostas.formal(no)


def texto(no):
    return respostas.maiuscula(render(no))


class Instancia(InstanciaAula):
    """Como a da v106, mais a resposta em árvore e em português, e os pares para a escrita."""

    def __init__(self, semente, n_treino=96, modelos=DESENVOLVIMENTO):
        super().__init__(semente, n_treino, modelos)
        pares = {}
        for p in self.treino:
            self._completar(p)
            for parte in respostas.partes(p['arvore']):
                pares.setdefault(formal(parte), render(parte))
        for v in UNIDADE:
            pares.setdefault(v, respostas.NOMES[v])
            pares.setdefault(UNIDADE[v], UNIDADE[v])
        self.pares = sorted(pares.items())

    @staticmethod
    def _completar(p):
        a = arvore(p['fatos'], p['resposta'])
        p['arvore'], p['formal'], p['texto'] = a, formal(a), texto(a)
        if p.get('anterior') is not None:
            p['texto_anterior'] = texto(arvore(p['fatos'][:-1], p['anterior']))

    def teste(self, n=12):
        t = super().teste(n)
        for p in t:
            self._completar(p)
        return t

# Segundo candidato (adendo ao protocolo): RETIDAS5 virou desenvolvimento depois da 1ª medição.
RETIDAS6 = {
    'dado_i': ['Bem no começo, {nome} inicial chega a {q}.', 'No começo da aula prática, {nome} é {q}.'],
    'dado_f': ['Um pouco depois, {nome} passa a {q}.', 'No fim da prática, {nome} final chega a {q}.'],
    'meio_novo': ['A seguir, a onda entra em outro meio, onde a velocidade é {q}.'],
    'muda': ['Nessa hora, {nome} {verbo}.', 'Acontece que {nome} {verbo}.'],
    'constante_v': ['Considere sempre que a velocidade não muda.', 'O meio de propagação continua sendo o mesmo.'],
    'constante_f': ['Considere sempre que a frequência não muda.', 'A fonte continua sendo a mesma.'],
    'retira_v': ['Novidade: a velocidade pode mudar.', 'Novidade: não sabemos se o meio é o mesmo.'],
    'retira_f': ['Novidade: a frequência pode mudar.', 'Novidade: não sabemos se a fonte é a mesma.'],
    'correcao': ['Novidade: {nome} {estado} era {q}.'],
    'pergunta': ['Calcule então {nome} final.', 'No fim, o que acontece com {nome}?'],
    'nada': ['Pense antes de responder.', 'Boa sorte na tarefa.'],
}
