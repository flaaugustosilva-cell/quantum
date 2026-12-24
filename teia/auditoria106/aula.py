"""Problemas da aula de ondas em português para a v106, com respostas calculadas pelo gerador.

Cada problema é uma lista de frases. No treino, cada frase vem com o fato que ela diz:
  ('dado', var, estado, valor)   valor em unidade do SI; estado 'i' (início) ou 'f' (final)
  ('muda', var, fator)           o valor final é fator vezes o inicial
  ('constante', var)             o valor não muda
  ('retira', var)                a premissa de que var não muda foi retirada
  ('pergunta', var)              o que se quer saber (no estado final)
  ('nada',)                      frase sem dado
Uma correção é um 'dado' que vem depois e vale mais que o anterior.
O treino traz também os estados completos (as quatro grandezas no início e no fim).

Condições do teste (Plano Mestre, seção 14): dados suficientes, informação insuficiente e revisão
de evidência. Os modelos de frase das retidas (RETIDAS) só são usados no teste final. Eles mudam as
palavras em volta, a ordem e as unidades, mas mantêm as palavras-chave que o treino ensina (seção 14:
variar unidades, valores e ordem das informações).
"""
from fractions import Fraction
import random

NOMES = {'f': 'a frequência', 'v': 'a velocidade', 'λ': 'o comprimento de onda', 'T': 'o período'}
UNIDADES = {'f': (('Hz', 1), ('kHz', 1000)), 'v': (('m/s', 1), ('cm/s', Fraction(1, 100))),
            'λ': (('m', 1), ('cm', Fraction(1, 100))), 'T': (('s', 1), ('ms', Fraction(1, 1000)))}
FATORES = {2: 'dobra', 3: 'triplica', Fraction(1, 2): 'cai à metade'}
ESTADO = {'i': 'inicial', 'f': 'final'}

DESENVOLVIMENTO = {
    'dado_i': ['{Nome} inicial é {q}.', 'No começo, {nome} é {q}.', 'Uma onda tem {nome_sem} de {q}.'],
    'dado_f': ['Depois, {nome} passa a {q}.', '{Nome} final é {q}.'],
    'meio_novo': ['A onda entra em outro meio, onde a velocidade é {q}.'],
    'muda': ['{Nome} {verbo}.', 'Em seguida, {nome} {verbo}.'],
    'constante_v': ['A velocidade não muda.', 'O meio de propagação é o mesmo.'],
    'constante_f': ['A fonte é a mesma.', 'A frequência não muda.'],
    'retira_v': ['Correção: a velocidade pode mudar.', 'Correção: não sabemos se o meio é o mesmo.'],
    'retira_f': ['Correção: a frequência pode mudar.', 'Correção: não sabemos se a fonte é a mesma.'],
    'correcao': ['Correção: {nome} {estado} é {q}.'],
    'pergunta': ['O que acontece com {nome}?', 'Qual é {nome} final?'],
    'nada': ['A aula de hoje é sobre ondas.', 'O professor fez um desenho no quadro.'],
}
RETIDAS = {
    'dado_i': ['Inicialmente, {nome} vale {q}.', 'Medimos {nome_sem} de {q} no começo.'],
    'dado_f': ['No fim, {nome} passa a valer {q}.', 'Depois da mudança, {nome} final é de {q}.'],
    'meio_novo': ['No outro meio, a velocidade vale {q}.'],
    'muda': ['Agora {nome} {verbo}.', 'Logo depois, {nome} {verbo} de valor.'],
    'constante_v': ['Considere que a velocidade não muda.', 'A onda segue no mesmo meio de propagação.'],
    'constante_f': ['Considere que a frequência não muda.', 'A onda vem da mesma fonte.'],
    'retira_v': ['Na verdade, a velocidade pode mudar também.', 'Na verdade, não sabemos se o meio continua o mesmo.'],
    'retira_f': ['Na verdade, a frequência pode mudar também.', 'Na verdade, não sabemos se a fonte continua a mesma.'],
    'correcao': ['Na verdade, {nome} {estado} era {q}.'],
    'pergunta': ['Quanto vale {nome} final?', 'Diga o que acontece com {nome}.'],
    'nada': ['Esse exercício é da aula de ondas.', 'O professor desenhou a onda no quadro.'],
}
# Segundo candidato (adendo ao protocolo): RETIDAS virou desenvolvimento depois da 1ª medição.
RETIDAS2 = {
    'dado_i': ['No começo do experimento, {nome} medida é {q}.', 'O valor inicial de {nome_sem} é {q}.'],
    'dado_f': ['Ao final, {nome} passa a ser {q}.', 'O valor final de {nome_sem} é {q}.'],
    'meio_novo': ['Ela chega a outro meio, onde a velocidade é {q}.'],
    'muda': ['Então {nome} {verbo}.', 'Suponha que {nome} {verbo}.'],
    'constante_v': ['Suponha que a velocidade não muda.', 'O meio de propagação continua o mesmo.'],
    'constante_f': ['Suponha que a frequência não muda.', 'A fonte continua a mesma.'],
    'retira_v': ['Mas a velocidade pode mudar.', 'Errata: não sabemos se o meio é o mesmo.'],
    'retira_f': ['Mas a frequência pode mudar.', 'Errata: não sabemos se a fonte é a mesma.'],
    'correcao': ['Errata: {nome} {estado} era {q}.'],
    'pergunta': ['Qual será {nome} final?', 'Descubra o que acontece com {nome}.'],
    'nada': ['Lembre da aula de ondas.', 'Faça a conta com calma.'],
}
CONDICOES = ('suficiente', 'insuficiente', 'revisao')


def resolver(fatos):
    """Resposta verdadeira a partir dos fatos (o oráculo). As relações são as da física."""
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
    if alvo in estado['f']:
        return ('valor', alvo, estado['f'][alvo], tuple(sorted(const)))
    return ('falta', faltando(alvo, estado['f']))


def completar(s):
    for _ in range(3):
        if 'v' not in s and 'λ' in s and 'f' in s: s['v'] = s['λ'] * s['f']
        if 'λ' not in s and 'v' in s and 'f' in s: s['λ'] = s['v'] / s['f']
        if 'f' not in s and 'v' in s and 'λ' in s: s['f'] = s['v'] / s['λ']
        if 'f' not in s and 'T' in s: s['f'] = 1 / s['T']
        if 'T' not in s and 'f' in s: s['T'] = 1 / s['f']


def faltando(alvo, s):
    precisa = {'λ': ('v', 'f'), 'v': ('λ', 'f'), 'f': ('v', 'λ'), 'T': ('f',)}[alvo]
    falta = [x for x in precisa if x not in s and not (x == 'f' and 'T' in s)]
    return falta[0] if len(falta) == 1 else None


class Instancia:
    def __init__(self, semente, n_treino=96, modelos=DESENVOLVIMENTO):
        self.r = random.Random(f'aula:{semente}')
        self.modelos = modelos
        self.treino = [self.problema(self.r.choice(CONDICOES), DESENVOLVIMENTO) for _ in range(n_treino)]

    def quantidade(self, var, valor_si):
        u, k = self.r.choice(UNIDADES[var])
        n = valor_si / k
        if n.denominator != 1:
            u, k = UNIDADES[var][0]
            n = valor_si / k
        return f'{n.numerator if n.denominator == 1 else str(float(n)).replace(".", ",")} {u}', valor_si

    def frase(self, modelos, tipo, var=None, estado=None, valor=None, verbo=None):
        m = self.r.choice(modelos[tipo])
        nome = NOMES.get(var, '')
        q = self.quantidade(var, valor)[0] if valor is not None else ''
        return m.format(nome=nome, Nome=nome[:1].upper() + nome[1:], nome_sem=nome.split(' ', 1)[-1],
                        q=q, verbo=verbo, estado=ESTADO.get(estado, ''))

    def problema(self, condicao, modelos):
        """(frases, fatos, estados, resposta)."""
        r = self.r
        cenario = r.choice(('S1', 'S2', 'S3', 'S4'))
        f0 = Fraction(r.choice([2, 4, 5, 8, 10, 20, 25, 40, 50]))
        v0 = f0 * r.choice([1, 2, 4, 5, 10]) * (1 if f0 > 4 else 2)
        fator = r.choice(sorted(FATORES))
        itens = []  # (tipo de frase, fato)
        if cenario in ('S1', 'S2'):
            alvo, falta_por = 'λ', 'v'
            if cenario == 'S1':
                itens += [('dado_i', ('dado', 'f', 'i', f0)), ('dado_i', ('dado', 'v', 'i', v0))]
            else:
                itens += [('dado_i', ('dado', 'f', 'i', f0)), ('dado_i', ('dado', 'λ', 'i', v0 / f0))]
            if r.random() < .5:
                itens.append(('muda', ('muda', 'f', fator)))
            else:
                itens.append(('dado_f', ('dado', 'f', 'f', f0 * fator)))
            premissa = ('constante_v', ('constante', 'v'))
        elif cenario == 'S3':
            alvo, falta_por = 'T', 'f'
            itens += [('dado_i', ('dado', 'f', 'i', f0)), ('muda', ('muda', 'f', fator))]
            premissa = None
        else:
            alvo, falta_por = 'λ', 'f'
            itens += [('dado_i', ('dado', 'f', 'i', f0)), ('dado_i', ('dado', 'v', 'i', v0)),
                      ('meio_novo', ('dado', 'v', 'f', v0 * fator))]
            premissa = ('constante_f', ('constante', 'f'))
        r.shuffle(itens)
        if premissa:
            itens.insert(r.randint(0, len(itens)), premissa)
        if condicao == 'insuficiente':
            if premissa:
                itens.remove(premissa)
            else:
                itens = [x for x in itens if x[1][:3] != ('dado', 'f', 'i')]
        if r.random() < .5:
            itens.insert(r.randint(0, len(itens)), ('nada', ('nada',)))
        pergunta = ('pergunta', ('pergunta', alvo))
        if modelos is not DESENVOLVIMENTO and r.random() < .5:
            itens.insert(0, pergunta)
        else:
            itens.append(pergunta)
        if condicao == 'revisao':
            dados = [x for x in itens if x[1][0] == 'dado']
            if premissa and r.random() < .4:
                tipo = 'retira_v' if premissa[1][1] == 'v' else 'retira_f'
                itens.append((tipo, ('retira', premissa[1][1])))
            else:
                velho = r.choice(dados)[1]
                novo = velho[3] * r.choice([Fraction(1, 2), 2, 3, Fraction(3, 2)])
                itens.append(('correcao', ('dado', velho[1], velho[2], novo)))
        frases, fatos = [], []
        for tipo, fato in itens:
            if fato[0] == 'dado':
                frases.append(self.frase(modelos, tipo if tipo != 'correcao' else 'correcao', fato[1], fato[2], fato[3]))
            elif fato[0] == 'muda':
                frases.append(self.frase(modelos, 'muda', fato[1], verbo=FATORES[fato[2]]))
            elif fato[0] == 'pergunta':
                frases.append(self.frase(modelos, 'pergunta', fato[1]))
            else:
                frases.append(self.frase(modelos, tipo))
            fatos.append(fato)
        resposta = resolver(fatos)
        estados = None
        if condicao != 'insuficiente':
            e = {'i': {}, 'f': {}}
            for f in fatos:
                if f[0] == 'dado':
                    e[f[2]][f[1]] = f[3]
            estados = cheios(fatos)
        anterior = resolver(fatos[:-1]) if condicao == 'revisao' else None
        return dict(condicao=condicao, frases=frases, fatos=fatos, estados=estados, resposta=resposta,
                    anterior=anterior, falta_por=falta_por)

    def teste(self, n=12):
        """n problemas por condição, com os modelos de frase da instância."""
        return [self.problema(c, self.modelos) for c in CONDICOES for _ in range(n)]


def cheios(fatos):
    """Estados completos (para o treino aprender as relações), quando a resposta existe."""
    estado, fator, const = {'i': {}, 'f': {}}, {}, set()
    for f in fatos:
        if f[0] == 'dado':
            estado[f[2]][f[1]] = f[3]
        elif f[0] == 'muda':
            fator[f[1]] = f[2]
        elif f[0] == 'constante':
            const.add(f[1])
        elif f[0] == 'retira':
            const.discard(f[1])
    for _ in range(4):
        for s in 'if':
            completar(estado[s])
        for v, k in fator.items():
            if v in estado['i']:
                estado['f'].setdefault(v, k * estado['i'][v])
        for v in const:
            if v in estado['i']:
                estado['f'].setdefault(v, estado['i'][v])
    return estado
