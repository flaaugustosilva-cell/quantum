"""v133 — a TEIA responde "o que é...?" e lê textos com título, como os das aulas.

Parte da v132 (`teia1320.py`). O que muda:
- cada texto pode ter um título ("falácia"), e a pergunta é comparada com ele;
- ela reconhece a pergunta que pede uma definição ("o que é X", "me explica X", "defina X") e procura a frase que
  define: X no começo, seguido de "é", "são", dois-pontos ou parecido, ou no fim ("isso é a X");
- na definição, texto e frase são escolhidos juntos, com pesos próprios; nas outras perguntas vale o jeito da v132;
- título solto, pergunta e pedaço curto perdem pontos como resposta.
"""
import math
import re
import unicodedata

from teia1310 import LISOS, Trecho, frases, liso, raiz
from teia1320 import Biblioteca as Anterior

PEDE = re.compile(
    r"^\W*(?:(?:e|entao|mas|me|nao|entendi|sei|voce|pode|sabe|poderia|queria|quero|saber|entender|gostaria|de|teia|quantum|ei|oi|por|favor|ai)\W+)*"
    r"(?:(?:o\W+)?q(?:ue)?\W+(?:mesmo\W+)?(?:e|eh|sao|seria|seriam|foi|era|significa|quer\W+dizer|vem\W+a\W+ser)\b(?:\W+mesmo\b)?"
    r"|qual\W+(?:e\W+)?(?:a\W+)?(?:definicao|conceito|significado|o\W+significado|o\W+conceito|a\W+definicao)\W+d[eoa]s?\b"
    r"|quem\W+(?:e|foi|era|sao|foram)\b"
    r"|(?:diz|diga|dizer|fala|fale|explica|explique|explicar|define|defina|conceitue|descreva|descreve)\b(?:\W+(?:para|pra)\W+mim\b)?"
    r"(?:\W+(?:o\W+)?que\W+(?:e|sao|foi|significa|quer\W+dizer)\b)?(?:\W+sobre\b)?)"
    r"\W+(.+?)\W*$")
# "falácia é o quê?" e "e falácia, o que é?"
VIRADA = re.compile(r"^\W*(?:(?:e|mas|teia|quantum)\W+)*(.+?)\W+(?:(?:e|sao|foi|seria)\W+)?o\W+que(?:\W+(?:e|sao|foi|seria))?\W*$")
SOBRA = re.compile(r"\W+(?:mesmo|afinal|exatamente|por\W+favor|pra\W+mim|para\W+mim|na\W+aula|nas\W+aulas|em\W+poucas\W+palavras)$")
ARTIGO = re.compile(r'^(?:(?:um|uma|o|a|os|as|uns|umas|termo|palavra|conceito|de|do|da)\W+)+(?=\w)')
PARENTESE = re.compile(r'\s*[(\[][^()\[\]]*[)\]]?')
LIGA = {'e', 'sao', 'foi', 'era', 'eram', 'foram', 'significa', 'consiste', 'chama', 'designa', 'refere', 'representa'}
ANTES = {'o', 'a', 'os', 'as', 'um', 'uma', 'uns', 'umas'}


def pedido(pergunta):
    """O pedaço da pergunta que a pessoa quer ver definido, como ela escreveu; '' se não pede definição."""
    igual = unicodedata.normalize('NFC', pergunta)
    simples = liso(igual)
    m = (PEDE.match(simples) or VIRADA.match(simples)) if len(simples) == len(igual) else None
    if not m:
        return ''
    i, j = m.span(1)
    while True:
        antes = i, j
        if c := ARTIGO.match(simples[i:j]):
            i += c.end()
        if c := SOBRA.search(simples[i:j]):
            j = i + c.start()
        if antes == (i, j):
            break
    uteis = [p for p in re.findall(r'\w+', simples[i:j]) if p not in LISOS]
    return igual[i:j] if 1 <= len(uteis) <= 6 else ''


def alvo(pergunta):
    return [raiz(liso(p)) for p in re.findall(r'\w+', pedido(pergunta))]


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
    def __init__(self, leitor, pesos=None, certeza=None):
        super().__init__(leitor, pesos, certeza)
        self.titulos = []

    def guardar(self, fonte, texto, titulo=''):
        """O título entra na procura junto com o texto."""
        super().guardar(fonte, titulo + '. ' + texto if titulo else texto)
        self.textos[-1] = (fonte, texto)
        self.titulos.append(titulo)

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
        """[((texto, frase), sinais)] de todas as frases dos textos mais prováveis."""
        x = pedido(pergunta)
        if x:      # "me explica o que é uma falácia" e "defina falácia" viram a mesma pergunta
            pergunta = 'O que é ' + x + '?'
        pergunta = self.ajustar(pergunta)
        a = alvo(pergunta) if x else []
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
