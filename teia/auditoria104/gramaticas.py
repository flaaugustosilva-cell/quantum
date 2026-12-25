"""Gramáticas livres de contexto da v104, com gerador e oráculo (reconhecedor de Earley).

Cada esquema é uma gramática com terminais abstratos. Cada instância sorteia o texto de cada
terminal (um caractere ou uma palavra de um léxico) e o alfabeto. O treino traz textos válidos
de profundidade baixa e contraexemplos; o teste traz textos mais fundos ou mais longos.
Não importa nenhum candidato.
"""
import random
from pathlib import Path
import sys

sys.path.insert(1, str(Path(__file__).resolve().parent.parent / 'auditoria101'))
from gerador import ALFABETOS, SEPARADORES, INEDITOS  # noqa: E402

# Símbolo em maiúscula: não terminal. 'w': palavra de um léxico. Outro símbolo minúsculo: terminal fixo.
ESQUEMAS = {
    # desenvolvimento
    'Parenteses': {'S': [['w'], ['w', 'a', 'S', 'f']]},
    'AnBn': {'S': [['w', 'y'], ['w', 'S', 'y']]},
    'Listas': {'L': [['a', 'E', 'R', 'f']], 'R': [[], ['v', 'E', 'R']], 'E': [['w'], ['L']]},
    'Expressoes': {'E': [['T'], ['E', 'm', 'T']], 'T': [['F'], ['T', 'p', 'F']], 'F': [['w'], ['a', 'E', 'f']]},
    'Envolve': {'S': [['x', 'S', 'y'], ['w'], ['w', 'w']]},
    'Sequencia': {'S': [['w', 's', 'w'], ['w', 's', 'w', 's', 'w']]},
    # retidas
    'Espelhada': {'S': [['x', 'S', 'x'], ['y', 'S', 'y'], ['w']]},
    'Dyck': {'S': [['w'], ['a', 'S', 'f', 'S']]},
    'Bloco': {'S': [['A', 'T']], 'A': [['w'], ['w', 'A']], 'T': [['y', 'z'], ['y', 'T', 'z']]},
    'Logica': {'F': [['w'], ['n', 'F'], ['a', 'F', 'o', 'F', 'f']]},
    'SeEntao': {'S': [['w'], ['i', 'S', 'e', 'S']]},
    'Registro': {'S': [['w', 's', 'w', 't', 'w']]},
}
DESENVOLVIMENTO = ('Parenteses', 'AnBn', 'Listas', 'Expressoes', 'Envolve', 'Sequencia')
RETIDAS = ('Espelhada', 'Dyck', 'Bloco', 'Logica', 'SeEntao', 'Registro')
VIGIAS = ('Registro',)


def terminais(esquema):
    return sorted({s for regras in esquema.values() for r in regras for s in r if not s.isupper()})


class Instancia:
    def __init__(self, nome, semente, n_treino=120, n_contra=60):
        self.nome, self.esquema = nome, ESQUEMAS[nome]
        self.inicio = next(iter(self.esquema))
        self.r = r = random.Random(f'{nome}:{semente}')
        letras = list(r.choice(sorted(ALFABETOS.values())))
        seps = r.sample(SEPARADORES, len(SEPARADORES))
        self.texto = {}
        for t in terminais(self.esquema):
            self.texto[t] = seps.pop() if t != 'w' else None
        usadas = set(self.texto.values())
        self.lexico = []
        while len(self.lexico) < 6:
            p = ''.join(r.choice(letras) for _ in range(r.randint(2, 4)))
            # Léxico sem prefixos: a leitura em terminais é única.
            if p not in usadas and not any(p.startswith(q) or q.startswith(p) for q in self.lexico):
                self.lexico.append(p)
        self.letras = letras
        # Profundidade 2; se não der n textos diferentes, completa com 3 e depois 4.
        self.treino = self._unicos(lambda: self.gerar(2), n_treino)
        for limite in (3, 4):
            if len(self.treino) < n_treino:
                extra = self._unicos(lambda: self.gerar(limite), 4 * n_treino)
                self.treino += [x for x in extra if x not in set(self.treino)][:n_treino - len(self.treino)]
        vistos = set(self.treino)
        self.contra = []
        for _ in range(20000):
            if len(self.contra) == n_contra:
                break
            z = self.perturbar(self.r.choice(self.treino))
            if z not in vistos and not self.membro(z):
                vistos.add(z)
                self.contra.append(z)
        self._vistos = vistos

    def _unicos(self, criar, n):
        saida, vistos = [], set()
        for _ in range(50000):
            if len(saida) == n:
                break
            x = criar()
            if x and x not in vistos:
                vistos.add(x)
                saida.append(x)
        return saida

    def derivar(self, simbolo, limite):
        if simbolo == 'w':
            return [self.r.choice(self.lexico)]
        if not simbolo.isupper():
            return [self.texto[simbolo]]
        regras = self.esquema[simbolo]
        recursivas = [r for r in regras if any(s.isupper() for s in r)]
        base = [r for r in regras if r not in recursivas] or regras
        regra = self.r.choice(regras if limite > 0 else base)
        return [p for s in regra for p in self.derivar(s, limite - (regra in recursivas))]

    def gerar(self, limite):
        return ''.join(self.derivar(self.inicio, limite))

    def tokens(self, x):
        """Lê o texto em terminais. Palavras do léxico e separadores não se confundem."""
        saida, i = [], 0
        fixos = {v: k for k, v in self.texto.items()}
        while i < len(x):
            if x[i] in fixos:
                saida.append(fixos[x[i]])
                i += 1
                continue
            p = next((p for p in sorted(self.lexico, key=len, reverse=True) if x.startswith(p, i)), None)
            if p is None:
                return None
            saida.append('w')
            i += len(p)
        return saida

    def membro(self, x):
        """Reconhecedor de Earley sobre os terminais; não depende do gerador."""
        t = self.tokens(x)
        if t is None:
            return False
        regras = [(a, tuple(r)) for a, rs in self.esquema.items() for r in rs]
        conjuntos = [set() for _ in range(len(t) + 1)]
        conjuntos[0] = {('γ', (self.inicio,), 0, 0)}
        for i in range(len(t) + 1):
            fila = list(conjuntos[i])
            while fila:
                a, r, p, o = fila.pop()
                if p < len(r) and r[p].isupper():
                    for b, s in regras:
                        if b == r[p]:
                            novo = (b, s, 0, i)
                            if novo not in conjuntos[i]:
                                conjuntos[i].add(novo)
                                fila.append(novo)
                    # produção vazia já concluída nesta posição
                    for c, s, q, o2 in list(conjuntos[i]):
                        if c == r[p] and q == len(s) and o2 == i:
                            novo = (a, r, p + 1, o)
                            if novo not in conjuntos[i]:
                                conjuntos[i].add(novo)
                                fila.append(novo)
                elif p < len(r):
                    if i < len(t) and t[i] == r[p]:
                        conjuntos[i + 1].add((a, r, p + 1, o))
                else:
                    for c, s, q, o2 in list(conjuntos[o]):
                        if q < len(s) and s[q] == a:
                            novo = (c, s, q + 1, o2)
                            if novo not in conjuntos[i]:
                                conjuntos[i].add(novo)
                                fila.append(novo)
        return ('γ', (self.inicio,), 1, 0) in conjuntos[len(t)]

    def perturbar(self, x):
        r = self.r
        t = self.tokens(x) or []
        if not t:
            return x + x
        pedacos = [self.texto[s] if s != 'w' else None for s in t]
        palavras = self._palavras(x, t)
        pedacos = [p if p is not None else palavras.pop(0) for p in pedacos]
        i = r.randrange(len(pedacos))
        modo = r.randrange(4)
        if modo == 0:
            del pedacos[i]
        elif modo == 1:
            pedacos.insert(i, r.choice(pedacos))
        elif modo == 2 and len(pedacos) > 1:
            j = r.randrange(len(pedacos))
            pedacos[i], pedacos[j] = pedacos[j], pedacos[i]
        else:
            pedacos[i] = r.choice(sorted(set(self.texto.values()) - {None}) + self.lexico)
        return ''.join(pedacos)

    def _palavras(self, x, t):
        saida, i = [], 0
        for s in t:
            if s == 'w':
                p = next(p for p in sorted(self.lexico, key=len, reverse=True) if x.startswith(p, i))
                saida.append(p)
                i += len(p)
            else:
                i += 1
        return saida

    def teste(self, n=40):
        """n válidos com mais terminais que qualquer texto do treino (se houver recursão) e n inválidos perto deles, nunca vistos."""
        vistos, pos, neg = set(self._vistos), [], []
        # Gramática sem recursão é finita: o teste traz combinações inéditas, sem exigir tamanho maior.
        recursiva = any(s.isupper() for rs in self.esquema.values() for r in rs for s in r)
        maior = max(len(self.tokens(x)) for x in self.treino) if recursiva else -1
        for _ in range(40000):
            if len(pos) == n:
                break
            x = self.gerar(self.r.randint(3, 6))
            if x not in vistos and len(x) <= 120 and len(self.tokens(x)) > maior:
                vistos.add(x)
                pos.append(x)
        for _ in range(40000):
            if len(neg) == n:
                break
            z = self.perturbar(self.r.choice(pos))
            if z not in vistos and len(z) <= 120 and not self.membro(z):
                vistos.add(z)
                neg.append(z)
        assert len(pos) == n and len(neg) == n, self.nome
        return pos, neg
