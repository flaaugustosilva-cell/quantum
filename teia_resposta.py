"""A TEIA responde perguntas sobre as aulas da Universidade, mostrando o trecho e de onde ele veio.

Cópia, sem mudança de lógica, do que foi aprovado nas v131, v132 e v133 da TEIA (`teia/teia1310.py`, `teia/teia1320.py` e
`teia/teia1330.py`). O QUANTUM não importa a pasta `teia/` (regra da auditoria do código); por isso o código vem copiado, sem a
parte do treino. O teste `tests/test_teia_resposta.py` confere a cópia em respostas fixas.

O que é só daqui: a classe `Aulas`, que lê os trechos de `teia_aulas.py` (copiados do App) e decide quando falar:
- pergunta que pede uma definição de um termo que a aula explica: mostra a explicação;
- pergunta igual à de uma aula: mostra a resposta da aula;
- outra pergunta: só fala se ela citar um termo da aula e o trecho achado tiver quase todas as palavras dela. Mostra o trecho
  inteiro, que é curto. Se não, fica calada e a conversa segue normal.

Só lê módulos do próprio QUANTUM: não abre arquivo, não grava, não usa rede nem outro modelo. Não escreve texto novo: copia
o que a aula diz. As frases do Flavio não entram no treino por aqui.
"""
from collections import Counter, defaultdict
import math
import re
import unicodedata

FIM = re.compile(r'(?<=[.!?;])\s+(?=[A-ZÀ-Ý0-9"“(])|\n+')
PALAVRA = re.compile(r'\w+(?:[.,]\d+)*|[%$€£]')
MESES = {'janeiro', 'fevereiro', 'marco', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro',
         'novembro', 'dezembro'}
NUMEROS = {'um', 'uma', 'dois', 'duas', 'tres', 'quatro', 'cinco', 'seis', 'sete', 'oito', 'nove', 'dez', 'cem', 'mil',
           'doze', 'vinte', 'trinta', 'milhao', 'milhoes', 'bilhao', 'bilhoes', 'metade', 'centenas', 'milhares'}
CAUSA = {'porque', 'devido', 'pois', 'causa', 'causado', 'causada', 'razao', 'motivo', 'portanto', 'permite', 'permitir'}
PERGUNTAS = {'que', 'qual', 'quais', 'quem', 'quando', 'onde', 'quanto', 'quantos', 'quanta', 'quantas', 'como', 'porque'}
RETOMA = {'ele', 'ela', 'eles', 'elas', 'isso', 'isto', 'esse', 'essa', 'este', 'esta', 'esses', 'essas', 'seu', 'sua'}
LISOS = {'de', 'a', 'o', 'e', 'que', 'do', 'da', 'em', 'um', 'uma', 'os', 'as', 'dos', 'das', 'no', 'na', 'nos', 'nas', 'por',
         'para', 'com', 'se', 'ao', 'foi', 'era', 'ser', 'sao', 'eram', 'foram', 'qual', 'quais', 'quem', 'quando', 'onde',
         'como', 'quanto', 'quantos', 'quantas', 'pelo', 'pela', 'ou', 'seu', 'sua', 'mais', 'ele', 'ela', 'esta', 'tem'}
FORTE = {'significa', 'significam', 'significado', 'significados', 'definicao', 'definicoes', 'defina', 'define', 'definir', 'conceito',
         'conceitue', 'explica', 'explique', 'explicar', 'explicacao', 'explicas', 'descreva', 'descreve', 'descrever', 'descricao',
         'entender', 'entendi', 'entendo', 'compreender', 'sentido', 'resumo', 'resume', 'resuma', 'ensina', 'ensine', 'conhece', 'conheces', 'palavra', 'termo'}
FRACO = {'fala', 'fale', 'falar', 'conta', 'conte', 'contar', 'sabe', 'sabes', 'saber', 'diz', 'diga', 'dizer', 'ideia', 'informacoes', 'factos',
         'fatos', 'aprender', 'estudar'}
ANTES_DO_SINAL = FRACO | {'quero', 'queria', 'gostaria', 'preciso', 'precisava', 'tem', 'ajuda', 'ajude', 'pode', 'poderia', 'consegue', 'como',
                         'oi', 'ola', 'ei', 'entao', 'mas', 'sei', 'agora', 'primeiro', 'so', 'duvida', 'tenho', 'procura', 'busca'}
LIGADURA = {'sobre', 'de', 'do', 'da', 'dos', 'das'}
E_ = {'e', 'eh', 'sao', 'seria', 'seriam', 'foi', 'era', 'foram', 'eram'}
MOLDURA = FORTE | E_ | {'o', 'a', 'os', 'as', 'um', 'uma', 'uns', 'umas', 'que', 'q', 'qual', 'quais', 'quem', 'de', 'do', 'da', 'dos', 'das',
           'me', 'mim', 'pra', 'para', 'por', 'favor', 'mesmo', 'afinal', 'exatamente', 'teia', 'quantum', 'sobre', 'voce', 'quer', 'dizer',
           'vem', 'ser', 'termo', 'palavra', 'expressao', 'aula', 'aulas', 'na', 'nas', 'no', 'nos', 'poucas', 'palavras', 'aqui', 'isso',
           'ai', 'ta', 'ne', 'melhor', 'dicionario', 'se', 'chama', 'eu', 'ainda', 'nao'}
PROVAS = {'d_def_titulo', 'd_def_comeco', 'd_def_fim'}
PARENTESE = re.compile(r'\s*[(\[][^()\[\]]*[)\]]?')
LIGA = {'e', 'sao', 'foi', 'era', 'eram', 'foram', 'significa', 'consiste', 'chama', 'designa', 'refere', 'representa'}
ANTES = {'o', 'a', 'os', 'as', 'um', 'uma', 'uns', 'umas'}
CANDIDATOS = 12


def frases(texto):
    """[(início, fim)] de cada frase; pedaço com menos de 15 letras fica junto do seguinte."""
    saida, inicio = [], 0
    for m in FIM.finditer(texto):
        if m.start() - inicio >= 15:
            saida.append((inicio, m.start()))
            inicio = m.end()
    return saida + [(inicio, len(texto))]


def liso(palavra):
    return ''.join(c for c in unicodedata.normalize('NFD', palavra.lower()) if not unicodedata.combining(c))


def raiz(p):
    """Tira o fim da palavra: "fundada", "fundou" e "fundação" ficam parecidas."""
    if len(p) <= 4 or p[0].isdigit():
        return p
    return p[:max(4, len(p) - 3)] if len(p) <= 8 else p[:max(5, len(p) - 4)]


class Trecho:
    """Uma frase (ou a pergunta) já lida."""
    def __init__(self, texto):
        brutas = PALAVRA.findall(texto)
        self.lisas = [liso(p) for p in brutas]
        self.raizes = [raiz(p) for p in self.lisas]
        self.conta = Counter(self.raizes)
        self.nomes = {r for k, (b, r) in enumerate(zip(brutas, self.raizes)) if b[0].isupper() and k}
        self.numeros = {p for p in self.lisas if p[0].isdigit() or p in NUMEROS}


def classe(pergunta):
    """(palavra que pergunta, palavra seguinte): "que ano" -> ('que', 'ano')."""
    ps = pergunta.lisas
    for k, p in enumerate(ps):
        if p in PERGUNTAS:
            if p == 'que' and k and ps[k - 1] == 'por':
                return 'porque', ''
            seguinte = next((x for x in ps[k + 1:] if x not in LISOS), '')
            return p, raiz(seguinte)
    return '', ''


def pistas(pergunta, frase):
    """O que a frase traz e a pergunta não tinha."""
    novos = frase.numeros - pergunta.numeros
    saida = []
    if any(len(n) == 4 and n.isdigit() and n[0] in '12' for n in novos):
        saida.append('ano')
    if MESES & set(frase.lisas) - set(pergunta.lisas):
        saida.append('mes')
    if any(not (len(n) == 4 and n.isdigit() and n[0] in '12') for n in novos):
        saida.append('numero')
    if {'%', '$', '€', '£'} & set(frase.lisas):
        saida.append('sinal')
    n = len(frase.nomes - set(pergunta.raizes))
    saida.append('nomes%d' % min(n, 3))
    if CAUSA & set(frase.lisas):
        saida.append('causa')
    return saida


def degrau(nome, x):
    """O valor e a faixa dele, para o peso não precisar ser uma reta."""
    x = min(max(x, 0.0), 1.0)
    return [(nome, x), ('%s:%d' % (nome, int(x * 5.999)), 1.0)]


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


class Leitor:
    """v131: a nota de cada frase de um texto."""

    def __init__(self, raridade, teto, pares, pesos):
        self.raridade, self.teto, self.pares, self.pesos = raridade, teto, pares, pesos

    def peso(self, r):
        return self.raridade.get(r, self.teto)

    def sinais(self, pergunta, texto):
        q = pergunta if isinstance(pergunta, Trecho) else Trecho(pergunta)
        fs = [Trecho(texto[i:j]) for i, j in frases(texto)]
        qs = [r for r in q.conta if r not in LISOS]
        total = sum(self.peso(r) for r in qs) or 1.0
        media = sum(len(f.raizes) for f in fs) / len(fs) or 1.0
        nota, coberto = [], []
        for f in fs:
            tem = [r for r in qs if r in f.conta]
            coberto.append(sum(self.peso(r) for r in tem) / total)
            k = 1.2 * (.25 + .75 * len(f.raizes) / media)
            nota.append(sum(self.peso(r) * f.conta[r] * 2.2 / (f.conta[r] + k) for r in tem) / total / 2.2)
        maior = max(nota)
        uso = Counter(r for f in fs for r in f.conta if r in q.conta)
        w1, w2 = classe(q)
        pares_q = {(a, b) for a, b in zip(q.raizes, q.raizes[1:])}
        saida = []
        for k, f in enumerate(fs):
            s = [('bm', nota[k]), ('dif', nota[k] - maior), ('melhor', float(nota[k] == maior))]
            s += degrau('cob', coberto[k])
            # palavra que só esta frase tem, entre as da pergunta
            s.append(('so_aqui', sum(self.peso(r) for r in qs if r in f.conta and uso[r] == 1) / total))
            dois = [x for x in zip(f.raizes, f.raizes[1:]) if x in pares_q]
            s.append(('dois', min(sum(self.peso(a) + self.peso(b) for a, b in sorted(set(dois))) / total / 2, 1.0)))
            # o que falta aqui e está na vizinha
            for nome, v in (('antes', k - 1), ('depois', k + 1)):
                if 0 <= v < len(fs):
                    s.append((nome, sum(self.peso(r) for r in qs if r in fs[v].conta and r not in f.conta) / total))
            # palavras que costumam andar juntas
            junto = 0.0
            for r in q.conta:
                if r not in f.conta and (r not in LISOS or r in PERGUNTAS):
                    junto += self.peso(r) * max((self.pares[b].get(r, 0.0) for b in f.conta if b in self.pares), default=0.0)
            s += degrau('junto', junto / total * 3)
            # palavra parecida, mas com outra raiz ("rei" e "reino" não; "vencedor" e "vence" sim)
            quase = sum(self.peso(r) for r in qs if r not in f.conta and len(r) >= 4
                        and any(b[:4] == r[:4] for b in f.conta)) / total
            s.append(('quase', quase))
            # palavras da pergunta bem juntas na frase
            onde = [i for i, r in enumerate(f.raizes) if r in q.conta and r not in LISOS]
            if len(onde) > 1:
                s.append(('perto', coberto[k] * len({f.raizes[i] for i in onde}) / (onde[-1] - onde[0] + 1)))
            # cada palavra tem peso próprio, além da raridade
            for r in qs:
                if r in f.conta and uso[r] < len(fs):
                    s.append(('=' + r, 1.0))
            if k and f.lisas and f.lisas[0] in RETOMA:
                s.append(('retoma', dict(s).get('antes', 0.0)))
            # o que a frase traz de novo está perto das palavras da pergunta?
            pesos_onde = [(i, self.peso(f.raizes[i])) for i in onde]
            novos = defaultdict(float)
            if pesos_onde:
                for i, (p, r) in enumerate(zip(f.lisas, f.raizes)):
                    if r in q.conta:
                        continue
                    t = ('ano' if len(p) == 4 and p.isdigit() and p[0] in '12' else 'numero' if p in f.numeros else
                         'mes' if p in MESES else 'nome' if r in f.nomes else 'causa' if p in CAUSA else None)
                    if t:
                        novos[t] = max(novos[t], sum(v / (1 + abs(i - o)) for o, v in pesos_onde))
            s += [(w1 + '>' + t, min(v / total * 2, 1.5)) for t, v in sorted(novos.items())]
            faltam = {r for r in qs if r not in f.conta}
            for r in sorted(faltam):
                if uso[r]:
                    s.append(('-' + r, 1.0))
            novas = sum(1 for r in f.conta if r not in q.conta and r not in LISOS)
            s.append(('novas', min(novas, 20) / 20))
            s.append(('primeira', float(k == 0)))
            s.append(('tamanho', math.log(1 + len(f.raizes)) / 5))
            nomes = q.nomes - LISOS
            if nomes:
                s.append(('nomes', len(nomes & set(f.conta)) / len(nomes)))
            if q.numeros:
                s.append(('numeros', len(q.numeros & f.numeros) / len(q.numeros)))
            for p in pistas(q, f):
                s.append((w1 + '|' + p, 1.0))
                s.append((w1 + '*' + p, coberto[k]))
                if w2:
                    s.append((w1 + ' ' + w2 + '|' + p, 1.0))
            if w2 and w2 in f.conta:
                s.append((w1 + '|alvo', 1.0))
            saida.append(s)
        return saida

    def notas(self, sinais):
        g = self.pesos.get
        return [sum(g(n, 0.0) * x for n, x in s) for s in sinais]


class Biblioteca:
    """v132 e v133: acha o texto e a frase."""

    def __init__(self, leitor, pesos, certeza, moldura):
        self.leitor, self.pesos, self.certeza, self.moldura = leitor, pesos, certeza, frozenset(moldura)
        self.textos, self.titulos, self.chaves = [], [], set()
        self.onde, self.tamanho = defaultdict(list), []

    def guardar(self, fonte, texto, titulo=''):
        """O título entra na procura junto com o texto."""
        t = Trecho(titulo + '. ' + texto if titulo else texto)
        k = len(self.textos)
        self.textos.append((fonte, texto))
        self.tamanho.append(len(t.raizes))
        for r, n in t.conta.items():
            if r not in LISOS:
                self.onde[r].append((k, n))
        self.titulos.append(titulo)
        self.chaves.add(tuple(raiz(liso(p)) for p in re.findall(r'\w+', titulo)))

    def raro(self, r):
        n, d = len(self.textos), len(self.onde.get(r, ()))
        return math.log(1 + (n - d + .5) / (d + .5))

    def simples(self, pergunta, quantos=CANDIDATOS):
        """[(posição do texto, nota)] pela regra simples, do melhor para o pior."""
        media = sum(self.tamanho) / len(self.tamanho) or 1.0
        notas = defaultdict(float)
        for r in Trecho(pergunta).conta:
            for k, n in self.onde.get(r, ()):
                notas[k] += self.raro(r) * n * 2.2 / (n + 1.2 * (.25 + .75 * self.tamanho[k] / media))
        return sorted(notas.items(), key=lambda x: (-x[1], x[0]))[:quantos]

    def nota(self, s):
        return sum(self.pesos.get(n, 0.0) * x for n, x in s.items())

    def chance(self, s, pesos=None):
        pesos = self.certeza if pesos is None else pesos
        return 1 / (1 + math.exp(-max(min(sum(pesos.get(n, 0.0) * x for n, x in s.items()), 30), -30)))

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


MAX_PERGUNTA = 300
# Pergunta que não é definição: só fala se citar um termo da aula, com estes dois mínimos.
MINIMO = 0.4
COBERTURA = 0.66


def _chave(nome):
    return tuple(raiz(liso(p)) for p in re.findall(r'\w+', nome) if liso(p) not in ('o', 'a', 'os', 'as'))


def _nome(texto):
    """As palavras inteiras, sem acento nem artigo: "paradoxo" começa como "paradigma", mas não é o mesmo termo."""
    return tuple(p for p in map(liso, re.findall(r'\w+', texto)) if p not in ('o', 'a', 'os', 'as'))


# Autores que o sobrenome sozinho identifica. Os outros (Castro, Nunes, Law...) são comuns: só com o nome completo.
SOBRENOMES = frozenset(('mileto', 'galilei', 'hume', 'semmelweis', 'peirce', 'popper', 'hempel', 'kurosawa', 'kuhn', 'gettier'))


# Palavras que só servem para pedir a explicação.
PEDIR = frozenset(_chave('significa significado define definir definição explica explicar explique fala falar fale conta conte '
                         'sobre quer dizer conceito termo palavra pra para mim me favor'))


class Aulas:
    """As aulas do App, prontas para perguntar. Monta tudo na primeira pergunta e guarda na memória."""

    def __init__(self):
        self._biblioteca = None

    def _abrir(self):
        if self._biblioteca is None:
            import teia_aulas
            import teia_pesos
            leitor = Leitor(teia_pesos.raridade(), teia_pesos.TETO, teia_pesos.pares(), teia_pesos.FRASES)
            b = Biblioteca(leitor, teia_pesos.TEXTOS, teia_pesos.CERTEZA, teia_pesos.MOLDURA)
            self._termos, self._perguntas = {}, {}
            for k, (unidade, tipo, titulo, texto) in enumerate(teia_aulas.TRECHOS):
                b.guardar(unidade, texto, titulo)
                if tipo == 'pergunta':
                    self._perguntas[_chave(titulo)] = k
                if tipo in ('glossario', 'autor'):
                    nomes = [re.sub(r'\s*\(.*?\)', '', titulo)]
                    if tipo == 'autor' and liso(titulo.split()[-1]) in SOBRENOMES:
                        nomes.append(titulo.split()[-1])      # "quem foi Popper?"
                    for nome in nomes:
                        self._termos.setdefault(_nome(nome), k)
            self._biblioteca = b
        return self._biblioteca

    def _sobra(self, pergunta, nome, k):
        """A pergunta fala de mais alguma coisa, que o trecho não tem?"""
        b = self._biblioteca
        texto = _nome(nome + ' ' + b.titulos[k] + ' ' + b.textos[k][1])
        return any(p not in texto and raiz(p) not in LISOS and raiz(p) not in b.moldura and raiz(p) not in PEDIR
                   for p in _nome(pergunta))

    def _cobertura(self, pergunta, k):
        """(parte das palavras de assunto da pergunta que está no trecho, quantas são)"""
        b = self._biblioteca
        texto = Trecho(b.titulos[k] + '. ' + b.textos[k][1]).conta
        raizes = {r for r in _chave(pergunta) if r not in LISOS and r not in b.moldura and r not in PEDIR}
        return sum(r in texto for r in raizes) / max(1, len(raizes)), len(raizes)

    def responder(self, pergunta):
        """{'texto', 'titulo', 'unidade'} copiados da aula, ou None (não sei)."""
        if not isinstance(pergunta, str) or not pergunta.strip() or len(pergunta) > MAX_PERGUNTA:
            return None
        b = self._abrir()
        chave = _chave(pergunta)
        if chave in self._perguntas:
            return self._mostrar(self._perguntas[chave])
        assunto = b.assunto(pergunta)
        for nome in (assunto, ' '.join(map(outro_numero, assunto.split()))):      # "hipóteses" também é "hipótese"
            k = self._termos.get(_nome(nome or ''))
            # "Verdade?" sozinho é conversa; "a verdade para Nietzsche" pede mais do que a aula diz.
            if k is not None and _nome(pergunta) != _nome(nome) and not self._sobra(pergunta, assunto + ' ' + nome, k):
                return self._mostrar(k)
        if assunto or not any(set(termo) <= set(_nome(pergunta)) for termo in self._termos):
            return None
        lista = b.candidatos(pergunta)
        if not lista:
            return None
        (k, _), s = b.escolher(lista)
        parte, quantas = self._cobertura(pergunta, k)
        if quantas < 2 or parte < COBERTURA or b.chance(s) < MINIMO:
            return None
        return self._mostrar(k)

    def _mostrar(self, k):
        unidade, texto = self._biblioteca.textos[k]
        return {'texto': texto, 'titulo': self._biblioteca.titulos[k], 'unidade': unidade}
