"""Snapshot hierárquico lossless de alegações; nenhuma herança semântica."""
from collections import Counter, defaultdict
import json

from teia660 import Teia as Base

MAX_ALEGACOES = 65536
MAX_SUJEITOS = 8192
MAX_PERFIL = 256
MAX_TEXTO = 256
MAX_BLOB = 32 * 1024 * 1024


def _texto(x):
    return type(x) is str and 0 < len(x) <= MAX_TEXTO


def _id(x, n):
    return type(x) is int and 0 <= x < n


def _json(obj):
    try:
        blob = json.dumps(obj, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    except (UnicodeError, ValueError) as e:
        raise ValueError('Texto inválido') from e
    if len(blob) > MAX_BLOB:
        raise ValueError('Limite de bytes')
    return blob


def compactar(alegacoes, modo='adaptativo'):
    """Codifica conjunto de tuplas (a,r,b,s,fonte); duplicatas são rejeitadas."""
    if modo not in ('plano', 'trie', 'adaptativo'):
        raise ValueError('Modo inválido')
    perfis = defaultdict(set)
    freq = Counter()
    textos = set()
    for i, linha in enumerate(alegacoes, 1):
        if i > MAX_ALEGACOES or not isinstance(linha, (tuple, list)) or len(linha) != 5:
            raise ValueError('Limite ou formato de alegações')
        a, r, b, s, f = linha
        if not all(_texto(x) for x in (a, r, b, f)) or type(s) is not int or s not in (-1, 1):
            raise ValueError('Alegação inválida')
        token = (r, b, s, f)
        perfil = perfis[a]
        if len(perfis) > MAX_SUJEITOS or len(perfil) >= MAX_PERFIL or token in perfil:
            raise ValueError('Limite de perfil/sujeitos ou duplicata')
        perfil.add(token)
        freq[token] += 1
        textos.update((a, r, b, f))
    d = sorted(textos)
    ids = {s: i for i, s in enumerate(d)}
    tokens = sorted(freq, key=lambda t: (-freq[t], t))
    ti = {t: i for i, t in enumerate(tokens)}
    tabela = [[ids[r], ids[b], s, ids[f]] for r, b, s, f in tokens]
    listas = [[ids[a], sorted(ti[t] for t in p)] for a, p in sorted(perfis.items())]
    comum = {'v': 67, 'd': d, 't': tabela}
    plano = None
    if modo != 'trie':
        try:
            plano = _json({**comum, 'm': 'plano', 'a': listas})
        except ValueError:
            if modo == 'plano':
                raise
    if modo == 'plano':
        return plano
    nos, arestas, folhas = [], {}, []
    for a, perfil in listas:
        pai = -1
        for t in perfil:
            chave = pai, t
            i = arestas.get(chave)
            if i is None:
                i = len(nos)
                nos.append(chave)
                arestas[chave] = i
            pai = i
        folhas.append([a, pai])
    try:
        trie = _json({**comum, 'm': 'trie', 'n': nos, 'a': folhas})
    except ValueError:
        if plano is not None:
            return plano
        raise
    return trie if plano is None or len(trie) < len(plano) else plano


def _sem_chaves_duplicadas(pares):
    obj = {}
    for k, v in pares:
        if k in obj:
            raise ValueError('Chave duplicada')
        obj[k] = v
    return obj


def _ler(blob):
    """Valida estrutura e expansão antes de expor alegações."""
    if type(blob) is not bytes or not 0 < len(blob) <= MAX_BLOB:
        raise ValueError('Blob inválido')
    try:
        obj = json.loads(blob.decode('utf-8'), object_pairs_hook=_sem_chaves_duplicadas)
    except (ValueError, UnicodeError, RecursionError) as e:
        raise ValueError('Arquivo inválido') from e
    if type(obj) is not dict or type(obj.get('v')) is not int or obj['v'] != 67:
        raise ValueError('Versão inválida')
    modo = obj.get('m')
    if modo not in ('plano', 'trie') or set(obj) != (
            {'v', 'd', 't', 'm', 'a', 'n'} if modo == 'trie' else {'v', 'd', 't', 'm', 'a'}):
        raise ValueError('Esquema inválido')
    d, t, a = (obj[k] for k in ('d', 't', 'a'))
    if (type(d) is not list or len(d) > 4 * MAX_ALEGACOES
            or not all(_texto(x) for x in d) or len(set(d)) != len(d)
            or d != sorted(d)):
        raise ValueError('Dicionário inválido')
    try:
        for x in d:
            x.encode('utf-8')
    except UnicodeError as e:
        raise ValueError('Texto inválido') from e
    if type(t) is not list or len(t) > MAX_ALEGACOES:
        raise ValueError('Tabela de tokens inválida')
    tokens = []
    for linha in t:
        if type(linha) is not list or len(linha) != 4:
            raise ValueError('Token inválido')
        r, b, s, f = linha
        if not all(_id(i, len(d)) for i in (r, b, f)) or type(s) is not int or s not in (-1, 1):
            raise ValueError('Token inválido')
        tokens.append((d[r], d[b], s, d[f]))
    if len(set(tokens)) != len(tokens):
        raise ValueError('Token duplicado')
    if type(a) is not list or len(a) > MAX_SUJEITOS:
        raise ValueError('Sujeitos inválidos')
    nos = obj.get('n', [])
    profundidades = []
    if modo == 'trie':
        if type(nos) is not list or len(nos) > MAX_ALEGACOES:
            raise ValueError('Nós inválidos')
        arestas = set()
        for i, no in enumerate(nos):
            if type(no) is not list or len(no) != 2:
                raise ValueError('Nó inválido')
            pai, token = no
            if (type(pai) is not int or not -1 <= pai < i or not _id(token, len(tokens))
                    or (pai >= 0 and nos[pai][1] >= token) or (pai, token) in arestas):
                raise ValueError('Referência, ordem ou ciclo inválido')
            profundidade = 1 if pai < 0 else profundidades[pai] + 1
            if profundidade > MAX_PERFIL:
                raise ValueError('Profundidade excedida')
            profundidades.append(profundidade)
            arestas.add((pai, token))
    perfis = {}
    total, ultimo = 0, -1
    for item in a:
        if type(item) is not list or len(item) != 2:
            raise ValueError('Perfil inválido')
        i, ref = item
        if not _id(i, len(d)) or i <= ultimo:
            raise ValueError('Identidade inválida ou duplicada')
        ultimo = i
        if modo == 'plano':
            if (type(ref) is not list or not 1 <= len(ref) <= MAX_PERFIL
                    or not all(_id(x, len(tokens)) for x in ref)
                    or any(x >= y for x, y in zip(ref, ref[1:]))):
                raise ValueError('Perfil plano inválido')
            perfil = ref
        else:
            if not _id(ref, len(nos)):
                raise ValueError('Folha inválida')
            perfil = []
            while ref >= 0:
                ref, token = nos[ref]
                perfil.append(token)
            perfil.reverse()
        total += len(perfil)
        if total > MAX_ALEGACOES:
            raise ValueError('Limite de expansão')
        perfis[d[i]] = perfil
    return modo, tokens, perfis


class Arquivo:
    """Visão validada e reutilizável do snapshot; não é o livro de fatos."""
    __slots__ = ('_modo', '_tokens', '_perfis')

    def __init__(self, blob):
        self._modo, self._tokens, self._perfis = _ler(blob)

    @property
    def modo(self):
        return self._modo

    def expandir(self):
        return tuple(sorted((a, *self._tokens[t]) for a, p in self._perfis.items() for t in p))

    def consultar(self, a, r, b):
        if not all(_texto(x) for x in (a, r, b)):
            raise ValueError('Consulta inválida')
        evidencias = tuple(sorted((s, f) for t in self._perfis.get(a, ())
                                  for rel, obj, s, f in (self._tokens[t],) if rel == r and obj == b))
        sinais = {s for s, _ in evidencias}
        estado = {frozenset(): 'desconhecido', frozenset({1}): 'positivo',
                  frozenset({-1}): 'negativo', frozenset({-1, 1}): 'conflito'}[frozenset(sinais)]
        return estado, evidencias


def expandir(blob):
    """Retorna tuplas canônicas; não cria fatos nem aplica herança."""
    return Arquivo(blob).expandir()


def consultar(blob, a, r, b):
    """Estado e proveniência exatos; identidade textual, sem completar lacunas."""
    return Arquivo(blob).consultar(a, r, b)


class Teia(Base):
    def snapshot_alegacoes(self, modo='adaptativo'):
        """Exporta snapshot somente de leitura, limitado; não muda fatos/alegações."""
        cursor = self.db.execute(
            'SELECT a,r,b,s,fonte FROM alegacao ORDER BY a,r,b,s,fonte LIMIT ?',
            (MAX_ALEGACOES + 1,))
        try:
            return compactar(cursor, modo)
        finally:
            cursor.close()
