"""v133 — a TEIA responde "o que é...?" e lê textos com título, como os das aulas.

Parte da v132 (`teia1320.py`). O que muda:
- cada texto pode ter um título ("falácia"), e a pergunta é comparada com ele;
- ela reconhece a pergunta que pede uma definição ("o que é X", "me explica X", "defina X") e procura a frase que
  define: X no começo, seguido de "é", "são", dois-pontos ou parecido, ou no fim ("isso é a X");
- na definição, texto e frase são escolhidos juntos, com pesos próprios; nas outras perguntas vale o jeito da v132;
- título solto, pergunta e pedaço curto perdem pontos como resposta.
"""
from collections import Counter
import math
import re
import unicodedata

from .leitor1310 import LISOS, Trecho, frases, liso, raiz
from .leitor1320 import Biblioteca as Anterior

# A pessoa quer uma definição quando usa um destes sinais. O assunto vem depois do último sinal ("encontra a definição de amor").
FORTE = {'significa', 'significam', 'significado', 'significados', 'definicao', 'definicoes', 'defina', 'define', 'definir', 'conceito',
         'conceitue', 'explica', 'explique', 'explicar', 'explicacao', 'explicas', 'descreva', 'descreve', 'descrever', 'descricao',
         'entender', 'entendi', 'entendo', 'compreender', 'sentido', 'resumo', 'resume', 'resuma', 'ensina', 'ensine', 'conhece', 'conheces', 'palavra', 'termo'}
# Estes só valem seguidos de "sobre", "de", "do", "da" ou "o que é": "fala sobre ondas", "o que você sabe de ondas".
FRACO = {'fala', 'fale', 'falar', 'conta', 'conte', 'contar', 'sabe', 'sabes', 'saber', 'diz', 'diga', 'dizer', 'ideia', 'informacoes', 'factos',
         'fatos', 'aprender', 'estudar'}
ANTES_DO_SINAL = FRACO | {'quero', 'queria', 'gostaria', 'preciso', 'precisava', 'tem', 'ajuda', 'ajude', 'pode', 'poderia', 'consegue', 'como',
                         'oi', 'ola', 'ei', 'entao', 'mas', 'sei', 'agora', 'primeiro', 'so', 'duvida', 'tenho', 'procura', 'busca'}
LIGADURA = {'sobre', 'de', 'do', 'da', 'dos', 'das'}
E_ = {'e', 'eh', 'sao', 'seria', 'seriam', 'foi', 'era', 'foram', 'eram'}
# Moldura: não faz parte do assunto quando está na ponta. O resto da lista é aprendido de pedidos escritos por pessoas (MASSIVE).
MOLDURA = FORTE | E_ | {'o', 'a', 'os', 'as', 'um', 'uma', 'uns', 'umas', 'que', 'q', 'qual', 'quais', 'quem', 'de', 'do', 'da', 'dos', 'das',
           'me', 'mim', 'pra', 'para', 'por', 'favor', 'mesmo', 'afinal', 'exatamente', 'teia', 'quantum', 'sobre', 'voce', 'quer', 'dizer',
           'vem', 'ser', 'termo', 'palavra', 'expressao', 'aula', 'aulas', 'na', 'nas', 'no', 'nos', 'poucas', 'palavras', 'aqui', 'isso',
           'ai', 'ta', 'ne', 'melhor', 'dicionario', 'se', 'chama', 'eu', 'ainda', 'nao'}
PROVAS = {'d_def_titulo', 'd_def_comeco', 'd_def_fim'}
PARENTESE = re.compile(r'\s*[(\[][^()\[\]]*[)\]]?')
LIGA = {'e', 'sao', 'foi', 'era', 'eram', 'foram', 'significa', 'consiste', 'chama', 'designa', 'refere', 'representa'}
ANTES = {'o', 'a', 'os', 'as', 'um', 'uma', 'uns', 'umas'}


def pedido(pergunta, moldura=frozenset()):
    """O pedaço da pergunta que a pessoa quer ver definido, como ela escreveu; '' se não pede definição."""
    igual = unicodedata.normalize('NFC', pergunta)
    simples = liso(igual)
    if len(simples) != len(igual):
        return ''
    ps = [(m.group(), m.start(), m.end()) for m in re.finditer(r'\w+', simples)]
    p = [x for x, _, _ in ps]
    n, solta = len(p), MOLDURA | moldura
    virada = n > 2 and (p[-2:] == ['o', 'que'] and p[-3] in E_ or n > 3 and p[-3:-1] == ['o', 'que'] and p[-1] in E_)
    if n > 2 and p[-1] in ('significa', 'significam', 'mesmo') and p[0] in ('o', 'que') and p[-2] not in solta:
        i, j = 0, n - 1      # "o que hipótese significa"
    elif virada:         # "falácia é o quê?", "e falácia, o que é?"
        i, j = 0, n - 3
    else:
        i, j = 0, n
        for k, x in enumerate(p[:12]):
            seguinte = next((y for y in p[k + 1:] if y not in ('me', 'mim', 'pra', 'para', 'voce', 'nos')), '')
            estranhas = sum(y not in solta and y not in ANTES_DO_SINAL for y in p[:k])
            if estranhas > 1 or estranhas and x in E_ | {'que', 'q', 'quem'}:
                break          # "como a maioria dos naturalistas viu o conceito de..." não pede definição
            if (x in FORTE and seguinte != 'que' or x in ('que', 'q', 'quem', 'como') and seguinte in E_ and p[k + 2:k + 3] != ['que']
                    or x == 'quer' and seguinte == 'dizer' or p[k:k + 3] == ['vem', 'a', 'ser']
                    or x in FRACO and seguinte in LIGADURA):
                if any(y not in solta for y in p[k + 1:]):
                    i = k + 1
        if i == 0:
            return ''
    while i < j and p[i] in solta:
        i += 1
    while j > i and p[j - 1] in solta:
        j -= 1
    if any(x == 'que' or x.startswith('chamad') for x in p[i:j]):
        return ''              # "o artista que canta", "X chamado em nepalês": outra pergunta
    return igual[ps[i][1]:ps[j - 1][2]] if 1 <= sum(x not in LISOS for x in p[i:j]) <= 6 else ''


def aprender_moldura(anotadas, minimo=2):
    """`anotadas`: pedidos com o assunto entre colchetes ("qual a definição de [definition_word : amor]")."""
    conta = Counter()
    for t in anotadas:
        conta.update(set(re.findall(r'\w+', liso(re.sub(r'\[[^\]]*\]', ' ', t)))))
    return frozenset(p for p, n in conta.items() if n >= minimo)


def alvo(pergunta, moldura=frozenset()):
    return [raiz(liso(p)) for p in re.findall(r'\w+', pedido(pergunta, moldura))]


def outro_numero(palavra):
    """A palavra no singular ou no plural: "falácias" -> "falácia"; "refrações" -> "refração"."""
    for fim, troca in (('ões', 'ão'), ('ães', 'ão'), ('ais', 'al'), ('eis', 'el'), ('ns', 'm'), ('res', 'r'), ('s', '')):
        if palavra.lower().endswith(fim) and len(palavra) > len(fim) + 2:
            return palavra[:-len(fim)] + troca
    return palavra + 's'


def lugar(alvo_, raizes):
    """Onde o alvo aparece inteiro: (começo, fim), ou None."""
    n = len(alvo_)
    for i in range(len(raizes) - n + 1):
        if raizes[i:i + n] == alvo_:
            return i, i + n
    return None


class Biblioteca(Anterior):
    def __init__(self, leitor, pesos=None, certeza=None, moldura=()):
        super().__init__(leitor, pesos, certeza)
        self.moldura = frozenset(moldura)
        self.titulos, self.chaves = [], set()

    def guardar(self, fonte, texto, titulo=''):
        """O título entra na procura junto com o texto."""
        super().guardar(fonte, titulo + '. ' + texto if titulo else texto)
        self.textos[-1] = (fonte, texto)
        self.titulos.append(titulo)
        self.chaves.add(tuple(raiz(liso(p)) for p in re.findall(r'\w+', titulo)))

    def assunto(self, pergunta):
        """O assunto da definição, conferido com os títulos: "falácia" sozinha vale, e "falácia para a ciência" vira "falácia"."""
        def chave(t):
            return tuple(raiz(liso(p)) for p in re.findall(r'\w+', self.ajustar(t)))
        x = pedido(pergunta, self.moldura)
        if not x:
            inteira = re.sub(r'^\W*|\W*$', '', pergunta)
            return inteira if chave(inteira) in self.chaves else ''
        if chave(x) not in self.chaves:
            for m in list(re.finditer(r'\W+(?:para|na|no|nas|nos|em|segundo|sem|de acordo)\b', x, re.I))[::-1]:
                if chave(x[:m.start()]) in self.chaves:
                    return x[:m.start()]
        return x

    def ajustar(self, pergunta):
        """Troca singular e plural quando só o outro existe nos textos."""
        def troca(m):
            p = m.group()
            r = raiz(liso(p))
            if r in LISOS or r in self.onde:
                return p
            outra = outro_numero(p)
            return outra if raiz(liso(outra)) in self.onde else p
        return re.sub(r'\w+', troca, pergunta)

    def candidatos(self, pergunta):
        """[((texto, frase), sinais)] das respostas possíveis."""
        x = self.assunto(pergunta)
        if x:
            lista = self._ler(pergunta, x)
            if any(not PROVAS.isdisjoint(s) for _, s in lista):
                return lista       # algum texto tem o assunto no título, no começo ou no fim de uma frase
        return self._ler(pergunta, '')

    def _ler(self, pergunta, x):
        if x:      # "me explica o que é uma falácia" e "defina falácia" viram a mesma pergunta
            pergunta = 'O que é ' + x + '?'
        pergunta = self.ajustar(pergunta)
        a = Trecho(self.ajustar(x)).raizes if x else []
        q, achados = Trecho(pergunta), self.simples(pergunta)
        if not achados:
            return []
        qs = [r for r in q.conta if r not in LISOS]
        total = sum(self.raro(r) for r in qs) or 1.0
        topo, saida, brutas = achados[0][1], [], []
        for ordem, (k, nota) in enumerate(achados):
            texto = self.textos[k][1]
            ss = self.leitor.sinais(q, texto)
            brutas.append((ordem, k, nota, texto, ss, self.leitor.notas(ss)))
        melhor = max(max(b[5]) for b in brutas)
        for ordem, k, nota, texto, ss, ns in brutas:
            t, titulo = Trecho(texto), Trecho(self.titulos[k])
            uteis = [r for r in titulo.conta if r not in LISOS]
            nomes = q.nomes - LISOS
            geral = {'texto': nota / total, 'primeiro': float(ordem == 0), 'texto_dif': (nota - topo) / total,
                     'cob_texto': sum(self.raro(r) for r in qs if r in t.conta or r in titulo.conta) / total,
                     'nomes': len(nomes & (set(t.conta) | set(titulo.conta))) / len(nomes) if nomes else .5}
            if uteis:
                comum = [r for r in uteis if r in q.conta]
                geral['titulo_na_pergunta'] = len(comum) / len(uteis)
                geral['pergunta_no_titulo'] = sum(self.raro(r) for r in comum) / total
                if a and [r for r in titulo.raizes if r not in ANTES] == [r for r in a if r not in ANTES]:
                    geral['def_titulo'] = 1.0
            partes = frases(texto)
            unica = None if a else ns.index(max(ns))      # sem definição: só a melhor frase da v131, como na v132
            for f, (i, j) in enumerate(partes):
                if unica is not None and f != unica:
                    continue
                d = dict(ss[f])
                s = dict(geral, frase=ns[f] / 10, frase_dif=(ns[f] - melhor) / 10, cob=d['cob'], dois=d['dois'],
                         junto=d['junto'], so_aqui=d['so_aqui'], nomes_frase=d.get('nomes', .5),
                         frase_1a=float(ns[f] == melhor), perto=d.get('perto', 0.0), vizinha=max(d.get('antes', 0.0), d.get('depois', 0.0)),
                         primeira=float(f == 0))
                fim = texto[i:j].rstrip(' "”)')[-1:]
                p = Trecho(texto[i:j])
                if fim in '?:' or len(p.lisas) < 5:
                    s['pedaco'] = 1.0
                if a:
                    s.update(self._define(a, Trecho(PARENTESE.sub(' ', texto[i:j])), f, 'def_titulo' in geral))
                    s = {'d_' + n: x for n, x in s.items()}      # definição tem pesos só dela
                saida.append(((k, f), s))
        return saida

    @staticmethod
    def _define(a, p, f, titulo_igual):
        s = {'def_primeira': float(f == 0)}
        if titulo_igual:
            s['def_titulo_primeira'] = float(f == 0)
        onde = lugar(a, p.raizes)
        if onde is None:
            s['def_sem_alvo'] = 1.0
            return s
        i, j = onde
        if i == 0 or (i <= 2 and set(p.lisas[:i]) <= ANTES):
            s['def_comeco'] = 1.0
            depois = p.lisas[j:j + 1]
            if depois and depois[0] in LIGA:
                s['def_e'] = 1.0
                if set(p.lisas[j + 1:j + 2]) & ANTES:
                    s['def_e_um'] = 1.0
        elif set(p.lisas[max(0, i - 3):i]) & LIGA:
            s['def_fim'] = 1.0
        for k, x in enumerate(p.lisas[j:j + 30], j):
            if x in LIGA:
                s['def_liga'] = 1.0
                if set(p.lisas[k + 1:k + 2]) & ANTES:
                    s['def_liga_um'] = 1.0
                break
        return s

    def escolher(self, lista):
        """((texto, frase), sinais de certeza) da melhor resposta."""
        ns = [self.nota(s) for _, s in lista]
        m = max(range(len(ns)), key=lambda i: (ns[i], -i))
        parte = 1 / sum(math.exp(n - ns[m]) for n in ns)
        onde, s = lista[m]
        d = 'd_' if 'd_frase' in s else ''
        c = {d + n: s.get(d + n, 0.0) for n in ('cob', 'cob_texto', 'nomes', 'frase', 'junto', 'pedaco', 'def_titulo', 'def_comeco',
                                        'def_e', 'def_fim', 'def_sem_alvo', 'pergunta_no_titulo')}
        c.update({d + 'parte': parte, d + 'parte2': parte * parte, d + 'um': 1.0})
        return onde, c

    def responder(self, pergunta, minimo=0.0):
        """(posição do texto, posição da frase, fonte, chance de estar certa), ou None ("não sei")."""
        lista = self.candidatos(pergunta)
        if not lista:
            return None
        (k, f), s = self.escolher(lista)
        c = self.chance(s)
        return (k, f, self.textos[k][0], round(c, 3)) if c >= minimo else None
