"""A TEIA responde perguntas sobre as aulas da Universidade, mostrando o trecho e de onde ele veio.

Cópia, sem mudança de lógica, do que foi aprovado nas v131 a v134 da TEIA (`teia/teia1310.py`, `teia/teia1320.py`,
`teia/teia1330.py` e `teia/teia1340.py`). O QUANTUM não importa a pasta `teia/` (regra da auditoria do
código); por isso o código vem copiado, sem a parte do treino. O teste `tests/test_teia_resposta.py` confere a cópia em respostas fixas.

O que é só daqui: a classe `Aulas`, que lê os trechos de `teia_aulas.py` (copiados do App) e decide quando falar:
- pergunta que pede uma definição de um termo que a aula explica: mostra a explicação. Vale para muitos jeitos de perguntar e
  para erros de uma letra; se sobrar uma palavra que não é do jeito de perguntar, não responde;
- "quem propôs...?" sobre uma ideia que a aula liga a um autor: mostra o trecho do autor;
- pergunta igual à de uma aula: mostra a resposta da aula;
- "qual a diferença entre...?": mostra a explicação dos dois termos;
- pergunta que o Flavio já corrigiu: mostra o trecho que ele escolheu (`outras` e `pelo_titulo`; quem guarda é o `main.py`);
- outra pergunta: só fala se a chance de o trecho tratar dela bastar e se três palavras do assunto estiverem nele, ou um termo da
  aula. Mostra o trecho inteiro, que é curto. Se não, fica calada e a conversa segue normal.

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


CHANCE, CHANCE_NOME = .35, .15      # a chance mínima para falar; a segunda, quando ela procura só entre os termos explicados
ENTRE = re.compile(r'\b(?:diferenca (?:que ha |que existe )?entre|o que (?:separa|distingue|diferencia)|difere|diferencia[rs]?|distingu\w+)\s+'
                   r'(?:(?:o|a|os|as|um|uma)\s+)?(\w+(?: \w+){0,3}?)\s+(?:e|de|do|da|dum|duma)\s+(?:(?:o|a|os|as|um|uma|de um|de uma)\s+)?(\w+(?: \w+){0,2})\s*$')
COMO_CHAMA = re.compile(r'\b(?:como|qual)(?: e que)?(?: se)? (?:chama\w*|e o nome)\b|\bqual (?:dess[ae]s|deless?|delas) \w+')
JEITO = frozenset(raiz(liso(p)) for p in '''
    explica explicar explique mostra mostre mostrar lembra lembrar quero queria preciso entender saber dizer diz fala falar conta aula aulas
    caderno unidade trecho exemplo exemplos pergunta agora favor teia quantum realmente mesmo coisa chama chamam nome diferenca voce'''.split())
QUE = ('porque', 'como', 'quem', 'qual', 'quando', 'onde', 'quanto')


def _parente(a, b):
    """"observar" e "observação": o mesmo começo, comprido o bastante para não ser coincidência."""
    n = 0
    while n < min(len(a), len(b)) and a[n] == b[n]:
        n += 1
    return a == b or n >= max(5, min(len(a), len(b)) - 2) and n >= .55 * max(len(a), len(b))


def _que(q):
    ps = q.lisas
    if any(a == 'por' and b in ('que', 'q') for a, b in zip(ps, ps[1:])) or 'porque' in ps:
        return 'porque'
    return next((p for p in ps if p in QUE), 'que' if 'que' in ps else 'nada')


class Abertas:
    """v134: perguntas abertas e diferença entre dois termos."""

    def __init__(self, biblioteca, pesos=None, certeza=None):
        """`biblioteca`: a da v133, já com os textos."""
        self.b, self.pesos, self.certeza = biblioteca, pesos or {}, certeza or {}
        self.lidos = {}

    def _lido(self, k):
        if k not in self.lidos:
            t = Trecho(self.b.titulos[k] + '. ' + self.b.textos[k][1])
            self.lidos[k] = t, set(zip(t.raizes, t.raizes[1:]))
        return self.lidos[k]

    def sinais(self, pergunta):
        """[(texto, sinais)] dos candidatos, do melhor para o pior pela regra simples."""
        q, b = Trecho(pergunta), self.b
        achados = b.simples(pergunta)
        if not achados:
            return []
        qs = self._assunto(q)
        if not qs:
            return []
        aqui = {r: b.raro(r) for r in qs}
        geral = {r: b.leitor.peso(r) for r in qs}
        ta, tg = sum(aqui.values()) or 1.0, sum(geral.values()) or 1.0
        proprio = {r: self._proprio(r) for r in qs}
        dois = [x for x in zip(q.raizes, q.raizes[1:]) if x[0] not in LISOS or x[1] not in LISOS]
        que, saida, topo = _que(q), [], achados[0][1]
        for lugar, (k, nota) in enumerate(achados):
            t, pares = self._lido(k)
            tem = [r for r in qs if r in t.conta]
            falta = [r for r in qs if r not in t.conta]
            menor = min(len(t.raizes), 400)
            s = {'nota': nota / ta, 'dif': (nota - topo) / ta, 'primeiro': float(lugar == 0),
                 'cob': sum(aqui[r] for r in tem) / ta, 'cob_geral': sum(geral[r] for r in tem) / tg,
                 'tem': min(len(tem), 6) / 6, 'falta_max': max((geral[r] for r in falta), default=0.0) / b.leitor.teto,
                 'tem_max': max((geral[r] for r in tem), default=0.0) / b.leitor.teto,
                 'proprio': sum(proprio[r] for r in tem) / 10, 'proprio_max': max((proprio[r] for r in tem), default=0.0) / 5,
                 'proprio_falta': sum(proprio[r] for r in falta) / 10,
                 'dois': sum(x in pares for x in dois) / max(1, len(dois)),
                 'curto': 1 / (1 + menor / 40), 'nomes': len(q.nomes & set(t.conta)) / len(q.nomes) if q.nomes else .5}
            ns = b.leitor.notas(b.leitor.sinais(q, b.textos[k][1]))
            s['frase'] = max(ns, default=0.0) / 10
            saida.append((k, s))
        melhor = max(s['frase'] for _, s in saida)
        for _, s in saida:
            s['frase_dif'] = s['frase'] - melhor
        return saida

    def _assunto(self, q):
        """As palavras da pergunta que dizem o assunto: sem "me explica", "eu quero saber", "no caderno"."""
        return [r for r in dict.fromkeys(q.raizes) if r not in LISOS and r not in JEITO and r not in self.b.moldura and r[0].isalnum()]

    def _proprio(self, r):
        """Quanto a palavra é destes textos: 0 se aparece neles tanto quanto em qualquer texto; 5 se é muito mais comum neles."""
        d = len(self.b.onde.get(r, ()))
        if not d:
            return 0.0
        return min(5.0, max(0.0, math.log(d / len(self.b.textos)) + self.b.leitor.peso(r)))

    def _iguais(self, a, b):
        """Parte das palavras do texto mais curto que também está no outro."""
        x, y = ({r for r in self._lido(k)[0].conta if r not in LISOS} for k in (a, b))
        return len(x & y) / max(1, min(len(x), len(y)))

    def nota(self, s):
        return sum(self.pesos.get(n, 0.0) * x for n, x in s.items())

    def escolher(self, lista, pergunta, iguais=None):
        """(texto, sinais da certeza) do melhor candidato."""
        ns = [self.nota(s) for _, s in lista]
        m = max(range(len(ns)), key=lambda i: (ns[i], -i))
        # Duas explicações da mesma coisa não disputam: somam.
        peso = [math.exp(n - ns[m]) for n in ns]
        parte = sum(p * (i == m or (iguais or self._iguais)(lista[i][0], lista[m][0]) >= .5) for i, p in enumerate(peso)) / sum(peso)
        k, s = lista[m]
        q = Trecho(pergunta)
        n = len(self._assunto(q))
        c = {x: s[x] for x in ('nota', 'cob', 'cob_geral', 'tem', 'falta_max', 'tem_max', 'dois', 'curto', 'nomes', 'frase', 'proprio', 'proprio_max', 'proprio_falta')}
        c.update({'parte': parte, 'um': 1.0, 'palavras': min(n, 10) / 10, 'poucas': float(n < 3), 'cob2': s['cob_geral'] ** 2,
                  'que_' + _que(q): 1.0, 'pergunta': float('?' in pergunta)})
        return k, c

    def chance(self, c):
        return 1 / (1 + math.exp(-sum(self.certeza.get(n, 0.0) * x for n, x in c.items())))

    def _termo(self, nome):
        """O texto que explica o termo, mesmo escrito de outra forma ("observar": Observação), ou None."""
        ps = [liso(p) for p in re.findall(r'\w+', nome)]
        achados = []
        for k, titulo in enumerate(self.b.titulos):
            ts = [liso(p) for p in re.findall(r'\w+', re.sub(r'\(.*?\)', '', titulo))]
            if len(ts) == len(ps) and all(map(_parente, ps, ts)):
                achados.append((ts != ps, k))
        return min(achados)[1] if achados else None

    def responder(self, pergunta):
        """[posições dos textos], ou None ("não sei"). São dois textos só na pergunta de diferença."""
        simples = ' '.join(liso(p) for p in re.findall(r'\w+', pergunta))
        m = ENTRE.search(simples)
        if m:
            dois = [self._termo(x) for x in m.groups()]
            return dois if None not in dois and dois[0] != dois[1] else None
        lista = self.sinais(pergunta)
        minimo = CHANCE
        if COMO_CHAMA.search(simples):
            lista, minimo = [x for x in lista if self.b.titulos[x[0]]], CHANCE_NOME
        if not lista:
            return None
        k, c = self.escolher(lista, pergunta)
        return [k] if self.fala(c, minimo) else None

    def fala(self, c, minimo=CHANCE):
        """Fala se a chance basta e pelo menos duas palavras do assunto estão no texto."""
        return c['tem'] > 1.5 / 6 and self.chance(c) >= minimo


MAX_PERGUNTA = 300


def _chave(nome):
    return tuple(raiz(liso(p)) for p in re.findall(r'\w+', nome) if liso(p) not in ('o', 'a', 'os', 'as'))


def _nome(texto):
    """As palavras inteiras, sem acento nem artigo: "paradoxo" começa como "paradigma", mas não é o mesmo termo."""
    return tuple(p for p in map(liso, re.findall(r'\w+', texto)) if p not in ('o', 'a', 'os', 'as'))


# Autores que o sobrenome sozinho identifica. Os outros (Castro, Nunes, Law...) são comuns: só com o nome completo.
SOBRENOMES = frozenset(('mileto', 'galilei', 'galileu', 'tales', 'hume', 'semmelweis', 'peirce', 'popper', 'hempel', 'kurosawa', 'kuhn', 'gettier'))


# Palavras que só servem para pedir a explicação.
PEDIR = frozenset(_chave('significa significado define definir definição explica explicar explique fala falar fale conta conte '
                         'sobre quer dizer conceito termo palavra pra para mim me favor'))

# O jeito de perguntar. A pergunta só vale como "o que é X?" se, tirando o termo, sobrarem apenas estas palavras: qualquer outra
# ("a verdade para Nietzsche", "minha hipótese") mostra que ela quer mais do que a aula diz.
MOLDE = frozenset("""
    que q quem qual quais como e eh era eram foi foram sao ser vem de do da dos das em no na um uma por pra pro para com sobre ao
    me mim eu voce vc tu nos gente aula aulas teia quantum oi ola ei bom boa dia tarde noite favor obrigado obrigada agora entao ai
    mesmo so mais bem melhor rapido resumo resumidamente resumida simples facil dar sobre como curta breve exatamente exato exata formal afinal ne
    sim seria seriam principal
    significa significam significado significados sentido define definem defina definir definicao definicoes definido definida
    explica explicam explique explicar explicacao explicado descreve descreva descrever descricao conceito conceitos termo termos
    palavra expressao ideia nocao quer dizer diz diga dizem fala fale falar conta conte contar lembra lembre lembrar lembro resume
    resuma resumir ensina ensine ensinar mostra mostre mostrar da de dar da-me quero queria gostaria preciso precisava posso pode
    podes podia poderia consegue saber sabe sabes entender entendi entendo compreender aprender estudar revisar rever nao esqueci
    duvida duvidas tenho tinha ficou tudo algo alguma coisa informacao informacoes detalhes trata refere autor filosofo filosofa pensador cientista
    historia filosofia ciencia
""".split())
# "a conclusão", "a previsão": palavras do dia a dia. Com elas, só vale a pergunta direta ("o que é...?", "o que significa...?")
# ou a que cita a aula: "explica a conclusão" pode ser da conversa de antes.
COMUNS_DA_CIENCIA = frozenset(('conclusao', 'opiniao', 'interpretacao', 'observacao', 'previsao', 'revisao', 'qualidade', 'relevancia', 'critica',
                    'realidade', 'verdade', 'validade', 'evidencia', 'independencia', 'transparencia', 'confirmacao', 'ilusao',
                    'percepcao', 'hipotese', 'crenca', 'justificacao', 'conhecimento', 'ciencia', 'rotacao'))
# Mais os termos das oito unidades do Módulo 1 que também são palavras do dia a dia.
COMUNS = COMUNS_DA_CIENCIA | frozenset(('atencao', 'sensacao', 'experiencia', 'estimulo', 'argumento', 'fonte', 'testemunho', 'causa', 'incerteza', 'variavel',
                    'controlar', 'repeticao', 'sorteio', 'etica', 'consentimento', 'reproduzir', 'replicar', 'teoria', 'modelo',
                    'circulacao', 'instituicoes', 'credito', 'calibrar', 'suficiente', 'necessario', 'correspondencia', 'coerencia',
                    'interface', 'solidez', 'pergunta', 'controversia', 'voce', 'fica', 'para', 'premissa', 'ataque', 'grupo'))
# Fora da aula, estas quase sempre querem dizer outra coisa: só valem se ele citar a aula ("na aula, o que é modelo?").
SO_NA_AULA = frozenset((('voce', 'muda'), ('voce', 'mede'), ('fica', 'igual'), ('para', 'que'), ('interface',), ('modelo',), ('fonte',),
                        ('credito',), ('circulacao',), ('sorteio',), ('espantalho',)))
DIRETA = re.compile(r'\b(?:que|q|quem) (?:mesmo )?(?:e|eh|era|foi|sao|eram|foram|seria\w*|significa\w*|quer dizer|vem a ser)(?: mesmo)?(?: um| uma)?'
                    r'(?: (?:conceito|definicao|significado|sentido|ideia|nocao|termo|palavra)(?: de)?)? X\b'
                    r'|\bX (?:e|eh|era|foi|sao|seria|quer dizer) (?:que|q|quem)(?: mesmo)?$|\bque X (?:e|eh|significa\w*|quer dizer)\b'
                    r'|\b(?:signific|defin|conceito|sentido).* X\b|\bX\b.* (?:signific|defin)')
INDIRETA = re.compile(r'\b(?:expli|descr|resum|ensin|lembra\b|lembre\b|lembrar|nao lembro|(?:nao|quero|queria|preciso|pra|para) (?:\w+ )?entend'
                      r'|compreend|aprend|estudar|revis|rever|saber|sabe|duvida|esqueci|informac|detalhes'
                      r'|ideia (?:de|sobre)|nocao de|(?:fal|cont|di[zg]|mostr)\w* .*sobre|(?:fal|cont)\w* (?:d[aeo]s? )?X|que se trata)')
# "Entendi o que é paradigma", "não quero saber de empirismo": fala do termo, mas não pergunta.
NAO_PEDE = re.compile(r'\b(?:tu |voce )?consegues? fazer\b|(?<!nao )\b(?:entendi|entendo)\b|\bnao (?:quero|queria|precisa|preciso|gostaria)\b')
# Expressões feitas: aqui "verdade" e "hipótese" não são o assunto.
FEITAS = re.compile(r'(?<!conceito )(?<!definicao )(?<!significado )(?<!sentido )(?<!ideia )\b(?:na|de|em|d) verdade\b|\b(?:em )?hipotese (?:alguma|nenhuma)\b|\b(?:em|na) (?:conclusao|opiniao|realidade)\b')
# "na aula de ciência", "segundo o caderno": diz onde procurar, não é o termo perguntado.
DA_AULA = re.compile(r'(?:\bque (?:ta|esta|aparece|tem|cai) )?\b(?:n[ao]s?(?: noss[ao])?|dess[ae]|dest[ae]|ness[ae]|nest[ae]|d[ao]s?|segundo|conforme|pel[ao]s?) (?:aulas?|unidade|caderno|modulo|materia)'
                     r'(?: \d+)?(?: (?:de|da|do|sobre) (?!que\b)\w+)?')
DE_AUTOR = frozenset('fez disse dizia pensava defendia defendeu propos estudou estudava escreveu obra obras livro livros contribuicao importancia '
                     'famoso conhecido biografia vida ideias pensamento descobriu'.split())
DATAS = frozenset('quando nasceu morreu viveu ano seculo epoca'.split())
# "Quem propôs a falseabilidade?": o termo e o autor que a aula liga a ele.
AUTOR_DE = {('falseabilidade',): 'Karl Popper', ('paradigma',): 'Thomas Kuhn',
            ('problema', 'de', 'gettier'): 'Edmund Gettier'}
AUTORIA = re.compile(r'\b(?:quem|foi|foram|que|autor|autora) .*\b(?:propos|defendeu|formulou|falou|autor|autora)\b')
# Nomes curtos que costumam sair errados, e palavras de verdade a uma letra de um termo.
APELIDOS = {'poper': 'popper', 'khun': 'kuhn', 'kunh': 'kuhn', 'getier': 'gettier', 'hempell': 'hempel'}
OUTRAS = frozenset('''
    casualidade videncia dualidade provisao notacao cotacao alusao conformacao nacionalismo plantao vaidade reputacao votacao lotacao dotacao precisao previsto revisto revisa revisam blusao castor marcos silvia normas critico
    domingo domino retira retida revisor interior indica pessoal serial cortar cortes escondido format formar filosofal conter control
    models problem sorteia sandes reducao seducao rotina fracao infracao adocao intencao retencao detencao coercao correcao modela
    argumenta teorico teorica calibre testemunha
    controla controlado controles aparentes epistemico necessario religioso movimenta suspensa validada validado concerto concertos
    expresso contra contas historias estufar melhora
'''.split())
QUANTIDADE = re.compile(r'\bquant[oa]s?\b|\bque (?:horas?|idade|dia)\b|\baproximadamente\b|\bqual (?:e |era )?a (?:velocidade|temperatura|distancia|altura)\b')
PESSOAL = re.compile(r'\b(?:eu|me|meus?|minhas?|noss[ao]s?|sua|seu|voces?|amanha|hoje|ontem|semana|segunda|terca|quarta|quinta|sexta|sabado|domingo)\b')
INTERROGA = frozenset('que q quem qual quais como quando onde quanto quantos quantas porque'.split())


def _quase(a, b):
    """Uma letra trocada, a mais, a menos ou fora de ordem."""
    if a == b:
        return True
    if abs(len(a) - len(b)) > 1:
        return False
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]:
        i += 1
    if len(a) == len(b):
        return a[i + 1:] == b[i + 1:] or a[i:i + 2] == b[i:i + 2][::-1] and a[i + 2:] == b[i + 2:]
    return a[i + 1:] == b[i:] if len(a) > len(b) else a[i:] == b[i + 1:]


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
            self._termos, self._perguntas, self._tipos = {}, {}, []
            for k, (unidade, tipo, titulo, texto) in enumerate(teia_aulas.TRECHOS):
                b.guardar(unidade, texto, titulo)
                self._tipos.append(tipo)
                if tipo == 'pergunta':
                    self._perguntas[_chave(titulo)] = k
                if tipo in ('glossario', 'autor'):
                    nomes = [re.sub(r'\s*\(.*?\)', '', titulo)]
                    if tipo == 'autor':
                        nomes += [p for p in titulo.split() if liso(p) in SOBRENOMES]      # "quem foi Popper?"
                    for nome in nomes:
                        self._termos.setdefault(_nome(nome), k)
            self._maior = max(map(len, self._termos))
            self._palavras = {p for t in teia_aulas.TRECHOS for p in _nome(t[2] + ' ' + t[3])} | MOLDE
            self._alvos = sorted({p for t in self._termos for p in t if len(p) > 5})
            self._partes = {p for t in self._termos for p in t}
            self._raizes = {raiz(p) for p in (*self._alvos, *MOLDE)}
            self._abertas = Abertas(b, teia_pesos.ABERTAS, teia_pesos.CERTEZA_ABERTAS)
            self._biblioteca = b
        return self._biblioteca

    def _corrigir(self, p):
        """Erro de digitação: troca pela palavra da aula quando a diferença é de uma letra e a escrita não é outra palavra."""
        if p in APELIDOS:
            return APELIDOS[p]
        if len(p) < 6 or p in OUTRAS or p in self._palavras or raiz(p) in self._biblioteca.leitor.raridade and raiz(p) not in self._raizes:
            return p
        achadas = [t for t in self._alvos if _quase(p, t)] or [t for t in MOLDE if len(t) > 5 and _quase(p, t)]
        return achadas[0] if len(achadas) == 1 else p

    @staticmethod
    def _singular(p):
        return p[:-3] + 'ao' if p.endswith(('oes', 'aes')) else outro_numero(p)

    def _achar(self, palavras, da_aula=False):
        """(trechos dos termos citados, as palavras com X no lugar de cada termo)"""
        achados, resto, i = [], [], 0
        while i < len(palavras):
            for n in range(min(self._maior, len(palavras) - i), 0, -1):
                nome = tuple(palavras[i:i + n])
                nome = nome if nome in self._termos else tuple(p if p in self._partes else self._singular(p) for p in nome)
                if nome in self._termos and (da_aula or nome not in SO_NA_AULA):
                    achados.append(nome)
                    resto.append('X')
                    i += n
                    break
            else:
                resto.append(palavras[i])
                i += 1
        return achados, resto

    def _dono_da_obra(self, pergunta):
        """"Quem escreveu A República?": o autor que tem esse livro na lista de obras."""
        m = re.fullmatch(r'(?:.* )?(?:quem escreveu|(?:de )?quem (?:e|foi) (?:autor d[aeo]|livro|obra))(?: livro| obra)?((?: \w+)+)', ' '.join(_nome(pergunta)))
        if not m:
            return None
        nome = tuple(m.group(1).split())
        donos = [k for k, tipo in enumerate(self._tipos) if tipo == 'autor' and any(      # só o título inteiro do livro
            _nome(re.sub(r'\(.*?\)', '', obra)) == nome for obra in self._biblioteca.textos[k][1].partition('Obras:')[2].rstrip('.').split(';'))]
        return donos[0] if len(donos) == 1 else None

    def _ler_pedido(self, pergunta, seguida):
        """(o trecho pedido ou None, os termos citados)"""
        frase = re.sub(r'\bo ?q(?:ue)?\b', 'que', ' '.join(map(liso, re.findall(r'\w+', pergunta))))
        palavras = [self._corrigir(p) for p in _nome(frase)]
        frase = ' '.join(palavras)
        if NAO_PEDE.search(frase):
            return None, []
        frase = FEITAS.sub(' ', frase)
        sem_aula = DA_AULA.sub(' ', frase)
        # "na aula, o que é...?" diz onde procurar; "a conclusão da aula" é outra coisa.
        da_aula = bool(re.search(r'\b(?:n[ao]|segundo|conforme|pel[ao]|ness[ae]|nest[ae])s?(?: noss[ao])? (?:aula|unidade|caderno|modulo|materia)', frase))
        comum_da_aula = sem_aula != frase and not da_aula
        achados, resto = self._achar(sem_aula.split(), da_aula)
        for conceito, autor in AUTOR_DE.items():      # "o paradigma de Kuhn" é o paradigma da aula
            if set(achados) == {conceito, _nome(autor)} or set(achados) == {conceito, _nome(autor)[-1:]}:
                if re.search(r'X d[eo] X', ' '.join(resto)):
                    achados, resto = [conceito], re.sub(r'X d[eo] X', 'X', ' '.join(resto)).split()
        if not achados:             # "o que é ciência na aula de ciência" já saiu; aqui o termo pode estar só no contexto
            return None, []
        if len(set(achados)) == 1:
            nome, k = achados[0], self._termos[achados[0]]
            autor, molde = self._tipos[k] == 'autor', ' '.join(resto)
            sobra = {p for p in resto if p != 'X' and p not in MOLDE}
            if 'aula' in resto or da_aula:
                sobra -= {'isso', 'isto'}
            if autor:
                sobra -= {'ele', 'ela'}
                texto = self._biblioteca.textos[k][1]
                sobra -= DE_AUTOR | (DATAS if 'como' not in resto and re.search(r'^[^.]*\([^)]*\d{3}', texto) else set())
            if nome == ('tales',) and not (da_aula or re.search(r'quem (?:foi|era)', molde)):
                sobra.add(nome[0])       # nome comum: pode ser um colega
            if comum_da_aula and nome[0] in COMUNS and not DIRETA.search(molde):
                sobra.add(nome[0])
            if not sobra:
                pede = DIRETA.search(molde) or (da_aula or nome[0] not in COMUNS or len(nome) > 1) and INDIRETA.search(molde)
                if (pede or autor and (INTERROGA | DE_AUTOR) & set(resto) or da_aula and len(resto) < 4 and nome[0] not in COMUNS
                        or seguida and re.fullmatch(r'e (?:sobre |quanto a |de |da |do )?X', molde)):
                    return k, achados
        if AUTORIA.search(' '.join(resto)):
            conceitos = {n for n in achados if self._tipos[self._termos[n]] != 'autor'}
            extras = {p for p in resto if p != 'X' and p not in MOLDE and not AUTORIA.search('quem ' + p)}
            if len(conceitos) == 1 and not extras and conceitos <= set(AUTOR_DE):
                return self._termos[_nome(AUTOR_DE[conceitos.pop()])], achados
        return None, achados

    def responder(self, pergunta, seguida=False):
        """{'texto', 'titulo', 'unidade'} copiados da aula, ou None (não sei).

        `seguida`: a TEIA respondeu à frase anterior, então "e o empirismo?" também é pergunta.
        """
        if not isinstance(pergunta, str) or not pergunta.strip() or len(pergunta) > MAX_PERGUNTA:
            return None
        b = self._abrir()
        chave = _chave(pergunta)
        if chave in self._perguntas:
            return self._mostrar(self._perguntas[chave])
        k, termos = self._dono_da_obra(pergunta), []
        if k is None:
            k, termos = self._ler_pedido(pergunta, seguida)
        if k is not None:
            return self._mostrar(k)
        simples = ' '.join(map(liso, re.findall(r'\w+', pergunta)))
        ultima = [p for p in re.split(r'(?<=[?.!])\s+', pergunta) if '?' in p][-1:] or [pergunta]      # pergunta de sim ou não fica com o modelo
        ultima = re.split(r',\s*', ultima[0])
        ultima = next((p for p in ultima if INTERROGA & set(_nome(p)[:3])), ultima[0])
        if NAO_PEDE.search(simples) or not (INTERROGA & set(_nome(ultima)[:3]) or INDIRETA.search(simples)
                                             or re.search(r'\bmostr\w* .*\b(?:caderno|aula|unidade)\b', simples)):
            return None
        achados = self._abertas.responder(pergunta)
        if not achados or len(achados) == 1 and not self._basta(pergunta, simples, termos, achados[0]):
            return None
        return self._mostrar(*achados)

    def outras(self, pergunta, recusadas, quantas=3):
        """Outros trechos com título que tratam da pergunta, do melhor para o pior, quando ele diz que o mostrado não era.

        Título que existe duas vezes nas aulas vale pelo primeiro."""
        b, a = self._abrir(), self._abertas
        lista = sorted(a.sinais(pergunta), key=lambda x: (-a.nota(x[1]), x[0]))
        # "Percepção e Interpretação" pode ser um título ou dois termos mostrados juntos.
        fora = {''} | {t for r in recusadas for t in ([r] if r in b.titulos else r.split(' e '))}
        saida = []
        for k, _ in lista:
            if b.titulos[k] not in fora and len(saida) < quantas:
                fora.add(b.titulos[k])
                saida.append(self.pelo_titulo(b.titulos[k]))
        return saida

    def pelo_titulo(self, titulo):
        """O trecho com esse título, ou None se a aula mudou e ele não existe mais."""
        b = self._abrir()
        return self._mostrar(b.titulos.index(titulo)) if titulo and titulo in b.titulos else None

    def da_aula(self, pergunta):
        """Parece pergunta de aula? Serve para anotar o que a TEIA não soube, só se o Flavio deixou.

        Vale citar um termo ou autor que só as aulas usam. Frase sobre a vida dele ("minha", "que horas") não vale; sem isso,
        bastam dois termos do dia a dia ("hipótese" e "evidência") ou a unidade, o caderno ou a aula.
        """
        if not isinstance(pergunta, str) or len(pergunta) > MAX_PERGUNTA:
            return False
        simples = ' '.join(map(liso, re.findall(r'\w+', pergunta)))
        if NAO_PEDE.search(simples) or not ('?' in pergunta or INDIRETA.search(simples) or not INTERROGA.isdisjoint(simples.split()[:3])):
            return False
        self._abrir()
        palavras = set(simples.split())
        proprios = {t[0] for t in self._termos if len(t) == 1 and t[0] not in COMUNS}
        if not palavras.isdisjoint(proprios):
            return True
        if PESSOAL.search(simples) or QUANTIDADE.search(simples):
            return False
        return (len({raiz(p) for p in palavras} & {raiz(p) for p in COMUNS_DA_CIENCIA}) > 1
                or re.search(r'\b(?:no caderno|do caderno|unidade \d|n?a aula(?! d[aeo]s?\b))\b', simples) is not None)

    def _basta(self, pergunta, simples, termos, k):
        """Mais rigor que na v134, porque aqui quase toda frase é conversa e não pergunta de aula."""
        a = self._abertas
        q = Trecho(pergunta)
        assunto, texto = a._assunto(q), a._lido(k)[0].conta
        iguais = sum(r in texto for r in assunto)
        if QUANTIDADE.search(simples) or 'quem' in simples.split() and self._tipos[k] != 'autor':
            return False
        if self._biblioteca.assunto(pergunta) and iguais < max(3, len(assunto)):       # "o que é ciência de dados?"
            return False
        if any(self._tipos[self._termos[t]] == 'autor' for t in termos):               # "onde nasceu Popper?"
            citadas = {raiz(p) for t in termos for p in t}
            outras = [r for r in assunto if r not in citadas]
            return bool(outras) and sum(r in texto for r in outras) >= .66 * len(outras)
        if self._tipos[k] == 'resumo' and not any(t[0] not in COMUNS for t in termos):       # resumo de artigo: longo e fácil de coincidir
            return False
        return iguais >= 3 or bool(COMO_CHAMA.search(simples)) or any(t[0] not in COMUNS for t in termos)

    def _mostrar(self, *ks):
        """Um trecho, ou os dois termos de uma pergunta de diferença."""
        b = self._biblioteca
        if len(ks) == 1:
            unidade, texto = b.textos[ks[0]]
            return {'texto': texto, 'titulo': b.titulos[ks[0]], 'unidade': unidade}
        unidades = sorted({b.textos[k][0] for k in ks} - {''})
        return {'texto': '\n'.join(f'{b.titulos[k]}: {b.textos[k][1]}' for k in ks),
                'titulo': ' e '.join(b.titulos[k] for k in ks), 'unidade': ' e '.join(unidades)}
