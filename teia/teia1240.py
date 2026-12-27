"""v124 — a TEIA escreve com as próprias palavras: o que foi percebido, o que foi concluído e o que mais pode ser.

Recebe um relato ("Só veio um quebradinho, acho que foi na entrega") e escreve uma resposta de três partes:
1. parte o relato em pedaços e julga cada um (percebido, concluído ou opinião), com pesos aprendidos;
2. passa cada pedaço para "você", com formas de verbo aprendidas em textos da internet ("fiz" vira "fez");
3. procura, no que aprendeu de causas, outra explicação para o que foi percebido, diferente da que o
   relato já deu, e diz como descobrir. Se não conhece outra causa, diz isso.
Nada de tokens: são palavras, pesos somados e uma tabela pequena.
"""
from collections import Counter, defaultdict
import gzip
import json
import math
import re

from teia1200 import palavras
from teia1230 import Aluna, Gramatica, Pesos

MARCAS = ('deve ter|devem ter|deve ser|deve estar|devem estar|provavelmente|parece que|parecia que|acho que|acredito que|imagino que|concluí que|'
          'pensei que|com certeza|só pode|aposto que')
CURTAS = {'vc': 'você', 'vcs': 'vocês', 'q': 'que', 'pq': 'porque', 'tbm': 'também', 'tb': 'também', 'n': 'não', 'ta': 'está', 'tá': 'está'}
POSSE = {'meu': 'seu', 'minha': 'sua', 'meus': 'seus', 'minhas': 'suas', 'eu': 'você', 'mim': 'você', 'comigo': 'com você',
         'nosso': 'seu', 'nossa': 'sua'}
LIGA = r'^(?:(?:mas|porém|porem|pois|porque|por que|então|logo|e|além disso|só que|aliás|infelizmente|na verdade|bom dia|boa tarde)\b[\s,]*)+'
MARCA_QUE = 'parece que|parecia que|acho que|acredito que|imagino que|concluí que|pensei que|provavelmente|com certeza|aposto que'
COMECO = r'(?:(?:e|mas|porém|que|só|isso|ele|ela|eu|me|até|as?|os?|um|uma|meu|minha|não|nem)\b\s*)*\w*'  # antes de uma marca
SOLTO = r'(?:^|\s)(?:%s|não|nem|que)(?: é| foi)?$' % MARCAS  # termina pedindo continuação
SOBRA = r'(?:\s+(?:e|que|mais|mas|porém|só|até|o|a|um|uma|de|do|da))+$'
SEM_VERBO = r'(?:não )?(?:\w+(?:ado|ada|ados|adas|ido|ida|idos|idas)|em|no|na|nos|nas|durante|por|pelo|pela|um|uma|decorrentes?|provenientes?|culpa)\b'
QUASE = -0.5  # quanto um pedaço pode parecer opinião e ainda contar como percebido, se for o único
APOIO_CAUSA = 2.5  # semelhança mínima para usar uma causa aprendida


def partir(texto):
    """Pedaços do relato: na pontuação e antes das palavras que anunciam contraste ou conclusão."""
    t = re.sub(r'\w+', lambda m: m[0] if m[0].isupper() and len(m[0]) == 2 else CURTAS.get(m[0].lower(), m[0]), texto)
    t = re.sub(r'([.!?;…]+(?!\d)|,(?!\d)|\s[-–]\s|[()])', '|', t)
    t = re.sub(r'\s(?=(?:mas|porém|porem|pois|porque|por que|então|(?:e )?(?:me |até )?(?:%s))\b)' % MARCAS, '|', t, flags=re.I)
    saida = []
    for p in (p.strip() for p in t.split('|')):
        if not re.search(r'\w', p):
            continue
        # Começo sem sentido sozinho ("O produto | parece que...", "acho que é | porque...") junta com o seguinte.
        if saida and (re.fullmatch(COMECO, saida[-1], re.I) and re.match(MARCAS, p, re.I) or re.search(SOLTO, saida[-1], re.I)):
            saida[-1] += ' ' + p
        else:
            saida.append(p)
    return saida


def partir_rotulado(texto):
    """A divisão mais simples, usada quando os relatos do treino foram rotulados (só para refazer o modelo)."""
    t = re.sub(r'\b(vcs?|q|pq|tbm)\b', lambda m: CURTAS[m[0]], texto)
    t = re.sub(r'([.!?;…]+|,|\s[-–]\s|[()])', '|', t)
    t = re.sub(r'\s(?=(?:mas|porém|porem|pois|porque|por que|então|logo|e (?:%s)|(?:me |até )?(?:%s))\b)' % (MARCAS, MARCAS), '|',
               t, flags=re.I)
    return [p.strip() for p in t.split('|') if re.search(r'\w', p)]


def pessoas(linhas):
    """Da internet: a forma de 'você' para cada forma de 'eu' (mesmo verbo, tempo e modo)."""
    vistos = defaultdict(lambda: defaultdict(Counter))
    for linha in linhas:
        c = linha.split('\t')
        if len(c) > 5 and c[3] in ('VERB', 'AUX') and 'Number=Sing' in c[5] and 'VerbForm=Fin' in c[5]:
            t = dict(p.split('=') for p in c[5].split('|') if '=' in p)
            vistos[c[2], t.get('Mood'), t.get('Tense')][t.get('Person')][c[1].lower()] += 1
    mapa = {}
    for v in vistos.values():
        if v['1'] and v['3']:
            um, tres = (min(v[k], key=lambda f: (-v[k][f], f)) for k in '13')
            if um != tres:
                mapa.setdefault(um, (0, ''))
                mapa[um] = max(mapa[um], (v['3'][tres], tres))
    return {k: f for k, (_, f) in sorted(mapa.items())}


def ler_causas(texto):
    saida = []
    for linha in texto.splitlines():
        if linha.strip() and linha[0] != '#':
            sinais, causa, teste = (p.strip() for p in linha.split('|'))
            saida.append((sinais.split(), causa, teste))
    return saida


class Escritora:
    partir = staticmethod(partir)

    def __init__(self, aluna, verbos, causas):
        self.aluna, self.verbos, self.causas = aluna, verbos, causas
        self.tipo = Pesos()
        donos = Counter(r for s, *_ in causas for r in {self._r(p) for p in s if isinstance(p, str)})
        self.valor = {r: 1 + math.log(len(causas) / n) for r, n in donos.items()}

    @staticmethod
    def _r(p):
        p = palavras(p)
        return p[0][:5] if p else ''

    # julgar ------------------------------------------------------------------
    def _tracos(self, pedacos, i):
        ps = palavras(pedacos[i])
        g = self.aluna.gramatica
        ideia = self.aluna.percebido(pedacos[i])
        x = {'p' + p[:5]: 1.0 for p in ps}
        x.update({'g' + g.de(p): 1.0 for p in ps})
        x.update({'i' + ' '.join(ps[:2]): 1.0, 'n' + str(min(len(ps), 6)): 1.0, 'ideia': math.tanh(ideia) * 2, 'sempre': 1.0})
        if i + 1 < len(pedacos) and re.match(r'(?:me |até |e |mas )*(?:%s)' % MARCAS, pedacos[i + 1], re.I):
            x['antes da conclusão'] = 1.0
        if re.search(r'\b(?:%s)' % MARCAS, pedacos[i], re.I):
            x['tem marca'] = 1.0
        return [{t + k: v for k, v in x.items()} for t in 'pco']

    def estudar(self, relatos):
        """`relatos`: [(pedaços, rótulos)], rótulo p (percebido), c (concluído), o (outro) ou x (não usar)."""
        self.tipo = Pesos.treinar([(self._tracos(ped, i), 'pco'.index(r)) for ped, rs in relatos
                                   for i, r in enumerate(rs) if r in 'pco'])

    def julgar(self, pedacos):
        """[(tipo, nota de p, nota de c, nota de o)]"""
        saida = []
        for i in range(len(pedacos)):
            n = [self.tipo.nota(x) for x in self._tracos(pedacos, i)]
            saida.append(('pco'[max(range(3), key=lambda j: (n[j], -j))], *n))
        return saida

    # escrever ----------------------------------------------------------------
    def para_voce(self, texto):
        """Troca "eu" por "você": posse por lista, verbos pela tabela aprendida (só onde a palavra é verbo em "eu")."""
        def troca(m):
            p = m[0].lower()
            verbo = self.verbo_voce(p) if self.aluna.gramatica.de(palavras(p, igualar=False)[0]).endswith('1') else None
            return POSSE.get(p) or verbo or p
        t = re.sub(r'\bpra\b', 'para', texto.strip())
        t = re.sub(r'[^\W\d_]+', troca, re.sub(r'["“”]', '', t))
        t = re.sub(r'\bme (?=\w)', 'lhe ', t).strip(' :-"“”')
        return re.sub(SOBRA, '', t)

    def verbo_voce(self, p):
        return self.verbos.get(p)

    def _verbo(self, texto):
        g = self.aluna.gramatica
        return any(g.de(p)[:4] in ('VInd', 'VSub', 'VCnd') for p in palavras(texto, igualar=False)) \
            or bool(re.search(r'\b(?:é|está|há)\b', texto))

    def parte_percebida(self, pedacos):
        limpos = [self.para_voce(re.sub(LIGA, '', p, flags=re.I)) for p in pedacos]
        com = [p for p in limpos if p and self._verbo(p)]
        sem = [p for p in limpos if p and not self._verbo(p)]
        if not com:
            return 'Você percebeu: ' + '; '.join(sem) + '.' if sem else 'O relato não diz o que você percebeu.'
        return 'Você percebeu ' + ' e '.join('que ' + p for p in com) + ('; e também: ' + '; '.join(sem) if sem else '') + '.'

    def parte_concluida(self, pedaco):
        p = re.sub(LIGA, '', pedaco, flags=re.I)
        p = re.sub(r'\b(?:(?:me|eu) )?(?:%s)\s+(?:é porque )?' % MARCA_QUE, '', p, flags=re.I)
        p = self.para_voce(re.sub(LIGA, '', p, flags=re.I))
        if re.match(SEM_VERBO, p):
            p = 'foi ' + p
        return f'Daí você concluiu que {p}, mas isso você não viu.'

    def outra(self, percebidos, concluido):
        """(causa, teste) mais ligada ao que foi percebido, sem repetir a conclusão do relato; ou None."""
        vistos = {self._r(p) for t in percebidos for p in palavras(t)}
        ditos = {p[:5] for p in palavras(concluido) if self.aluna.gramatica.de(p) in ('NOUN', 'ADJ', 'VERB') or len(p) > 5}
        melhor = None
        for k, (sinais, causa, teste) in enumerate(self.causas):
            rs = {self._r(p) for p in sinais}
            nota = sum(self.valor[r] for r in sorted(rs & vistos)) + .4 * sum(self.valor[r] for r in sorted(rs & ditos))
            repete = {p[:5] for p in palavras(causa) if len(p) > 4} & ditos
            nota -= 2 * len(repete)
            if rs & vistos and (melhor is None or nota > melhor[0]):
                melhor = (nota, k)
        if melhor is None or melhor[0] < APOIO_CAUSA:
            return None
        return self.causas[melhor[1]][1:]

    def escolher(self, relato):
        """(pedaços percebidos, pedaço concluído ou None)"""
        ped = self.partir(relato)
        j = self.julgar(ped)
        cs = [i for i in range(len(ped)) if j[i][0] == 'c'] or [i for i, p in enumerate(ped) if re.search(r'\b(?:%s)\b' % MARCAS, p, re.I)]
        c = max(cs, key=lambda i: (j[i][2] - max(j[i][1], j[i][3]), -i)) if cs else None
        ps = [i for i in range(len(ped)) if j[i][0] == 'p' and i != c and any(len(p) > 3 for p in palavras(ped[i]))]
        if not ps and c is not None and len(ped) > 1:  # nada claro: o melhor dos que sobraram, se chegar perto
            i = max((i for i in range(len(ped)) if i != c), key=lambda i: (j[i][1] - j[i][3], -i))
            ps = [i] if j[i][1] - j[i][3] > QUASE else []
        perto = c if c is not None else 0
        ps = sorted(sorted(ps, key=lambda i: (abs(i - perto), i))[:2])
        return [ped[i] for i in ps], ped[c] if c is not None else None

    def escrever(self, relato):
        ps, c = self.escolher(relato)
        if not ps and c is None:
            return 'Não achei neste relato o que foi percebido nem o que foi concluído.'
        partes = [self.parte_percebida(ps) if ps else 'O relato não diz o que você percebeu.']
        if c is None:
            return partes[0] + ' O relato não tira uma conclusão.'
        partes.append(self.parte_concluida(c))
        futuro = any(p in ('vai', 'vão') or self.aluna.gramatica.de(p) == 'VIndFut' for p in palavras(c, igualar=False))
        achada = None if futuro else self.outra(ps, c)
        if futuro:
            partes.append('Também pode ser que isso não aconteça. Só o uso, com o tempo, vai mostrar.')
        elif achada:
            partes.append(f'Também pode ser que {achada[0]}. Para saber, {achada[1]}.')
        else:
            partes.append('Outra causa também pode explicar isso, mas ainda não sei dizer qual.')
        return ' '.join(partes)

    # arquivo -----------------------------------------------------------------
    def salvar(self, caminho):
        d = json.dumps([self.tipo.pesos, self.verbos, self.causas], ensure_ascii=False, separators=(',', ':'), sort_keys=True)
        with open(caminho, 'wb') as a, gzip.GzipFile(fileobj=a, mode='wb', mtime=0, filename='') as g:
            g.write(d.encode())

    @classmethod
    def abrir(cls, aluna, caminho):
        with gzip.open(caminho, 'rt', encoding='utf-8') as a:
            tipo, verbos, causas = json.load(a)
        m = cls(aluna, verbos, causas)
        m.tipo = Pesos(tipo)
        return m
