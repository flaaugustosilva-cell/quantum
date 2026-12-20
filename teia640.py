"""Transferência seletiva por alinhamento e contrastes contextuais declarados."""
from collections import defaultdict
from dataclasses import dataclass

from teia30 import normal
from teia630 import Teia as Base


@dataclass(frozen=True)
class Sonda:
    intervencao: str
    leitura: str
    condicao: str


@dataclass(frozen=True)
class Contraste:
    sonda: Sonda
    contexto: str
    fonte: str
    controle: bool
    tratamento: bool


class Teia(Base):
    def transferir_hipoteses(self, origem, destino, *, ancoras, transferiveis,
                             contexto, planos, fontes, contrastes, papeis=None, rodadas=2):
        """Cruze sondas declaradas com o alinhamento estrutural sem gravar fatos.

        fontes mapeia ID para (unidade de proveniência, método), cujo método é
        'intervencao' ou 'observacional'. planos mapeia (a, relação, b) da origem
        para uma sequência de Sonda. As fontes e o desenho são premissas externas.
        """
        if not _rotulo(contexto) or not 0 <= len(fontes) <= 128 or len(planos) > 256:
            raise ValueError('Limites ou contexto inválidos')
        origem, destino = tuple(map(normal, origem)), tuple(map(normal, destino))
        conjunto_origem, conjunto_destino = set(origem), set(destino)
        dominio = conjunto_origem | conjunto_destino
        transferiveis = set(transferiveis)
        papeis = _papeis(papeis, dominio)
        planos = _planos(planos, conjunto_origem, transferiveis)
        votos, ignorados = _indexar(fontes, contrastes, contexto, conjunto_origem, conjunto_destino)
        estrutural = self._transferencia_estrutural(
            origem, destino, ancoras=ancoras, transferiveis=transferiveis,
            rodadas=rodadas, papeis=papeis)
        mapa = estrutural['mapa']
        propostas, decisoes, vistas = [], [], set()
        for candidato in estrutural['propostas']:
            chave = candidato['origem'][:3]
            vistas.add(chave)
            sondas = [_comparar(sonda, mapa, votos) for sonda in planos.get(chave, ())]
            r = {**candidato, 'contexto': contexto, 'sondas': sondas, **_decidir(sondas)}
            decisoes.append(r)
            if r['estado'] == 'proposta':
                propostas.append(r)
        for chave in sorted(planos.keys() - vistas):
            decisoes.append({'origem': chave, 'contexto': contexto, 'estado': 'abstenção',
                             'motivo': 'hipótese estrutural indisponível', 'sondas': [],
                             'confianca': None})
        return {'mapa': mapa, 'candidatos_estruturais': len(estrutural['propostas']),
                'propostas': propostas, 'decisoes': decisoes, 'ignorados': ignorados,
                'papeis': {no: papeis[no] for no in sorted(mapa.keys() | set(mapa.values()))
                           if no in papeis}}


def _rotulo(s):
    return isinstance(s, str) and 1 <= len(s) <= 128 and bool(s.strip())


def _papeis(papeis, dominio):
    resultado = {}
    for no, papel in (papeis or {}).items():
        if not _rotulo(no) or not _rotulo(papel):
            raise ValueError('Papel inválido')
        nome = normal(no)
        if nome not in dominio or nome in resultado:
            raise ValueError('Papel fora do domínio ou duplicado')
        resultado[nome] = normal(papel)
    return resultado


def _sonda(sonda):
    if (not isinstance(sonda, Sonda)
            or not all(map(_rotulo, (sonda.intervencao, sonda.leitura, sonda.condicao)))):
        raise ValueError('Sonda inválida')
    return Sonda(normal(sonda.intervencao), normal(sonda.leitura), sonda.condicao)


def _planos(planos, origem, transferiveis):
    resultado = {}
    for (a, r, b), sondas in planos.items():
        a, b = normal(a), normal(b)
        chave = a, r, b
        if a not in origem or b not in origem or r not in transferiveis or chave in resultado:
            raise ValueError('Plano fora do domínio ou duplicado')
        normalizadas = []
        pares = set()
        for s in sondas:
            s = _sonda(s)
            par = frozenset((s.intervencao, s.leitura))
            if (len(pares) >= 8 or len(par) != 2 or not par <= origem or not par & {a, b}
                    or par == {a, b} or par in pares):
                raise ValueError('Sonda deve ser local, distinta e indireta')
            pares.add(par)
            normalizadas.append(s)
        resultado[chave] = normalizadas
    return resultado


def _indexar(fontes, contrastes, contexto, origem, destino):
    for fonte, info in fontes.items():
        if (not _rotulo(fonte) or not isinstance(info, (tuple, list)) or len(info) != 2
                or not _rotulo(info[0]) or info[1] not in ('intervencao', 'observacional')):
            raise ValueError('Proveniência inválida')
    votos = defaultdict(lambda: defaultdict(lambda: defaultdict(set)))
    ignorados = {'contexto': 0, 'observacional': 0}
    for i, c in enumerate(contrastes):
        if i >= 4096:
            raise ValueError('Limite de contrastes')
        if (not isinstance(c, Contraste) or not _rotulo(c.contexto) or c.fonte not in fontes
                or type(c.controle) is not bool or type(c.tratamento) is not bool):
            raise ValueError('Contraste inválido')
        sonda = _sonda(c.sonda)
        par = {sonda.intervencao, sonda.leitura}
        if len(par) != 2 or not (par <= origem or par <= destino):
            raise ValueError('Contraste fora de um único domínio')
        unidade, metodo = fontes[c.fonte]
        if c.contexto != contexto:
            ignorados['contexto'] += 1
        elif metodo == 'observacional':
            ignorados['observacional'] += 1
        else:
            votos[sonda][unidade][c.fonte].add((c.controle, c.tratamento))
    return votos, ignorados


def _resumir(votos):
    evidencias = []
    for unidade, fontes in sorted(votos.items()):
        for fonte, contrastes in sorted(fontes.items()):
            for controle, tratamento in sorted(contrastes):
                evidencias.append({'unidade': unidade, 'fonte': fonte,
                                   'controle': controle, 'tratamento': tratamento,
                                   'sinal': int(tratamento) - int(controle)})
    sinais = {x['sinal'] for x in evidencias}
    return {'sinais': sorted(sinais), 'unidades': sorted(votos), 'contrastes': evidencias}


def _comparar(sonda, mapa, votos):
    a, b = mapa.get(sonda.intervencao), mapa.get(sonda.leitura)
    destino = Sonda(a, b, sonda.condicao) if a is not None and b is not None else None
    origem = _resumir(votos.get(sonda, {}))
    alvo = _resumir(votos.get(destino, {}))
    s, t = origem['sinais'], alvo['sinais']
    replicado = (min(len(origem['unidades']), len(alvo['unidades'])) >= 2
                 and not set(origem['unidades']) & set(alvo['unidades']))
    if len(s) > 1 or len(t) > 1:
        estado = 'contraditória'
    elif s and t and s != t:
        estado = 'incompatível' if replicado else 'divergência sem replicação'
    elif s and t and s == t and s != [0] and replicado:
        estado = 'compatível'
    else:
        estado = 'insuficiente'
    chave = lambda x: (x.intervencao, x.leitura, x.condicao) if x else None
    return {'origem': chave(sonda), 'destino': chave(destino), 'estado': estado,
            'evidencia_origem': origem, 'evidencia_destino': alvo}


def _decidir(sondas):
    estados = {x['estado'] for x in sondas}
    compat = sum(x['estado'] == 'compatível' for x in sondas)
    if 'contraditória' in estados:
        estado, motivo = 'abstenção', 'contrastes contraditórios'
    elif 'incompatível' in estados:
        estado, motivo = 'incompatível', 'contraste divergente replicado'
    elif 'divergência sem replicação' in estados:
        estado, motivo = 'abstenção', 'divergência sem replicação'
    elif compat >= 2:
        estado, motivo = 'proposta', 'sondas indiretas compatíveis e replicadas'
    else:
        estado, motivo = 'abstenção', 'evidência de mecanismo insuficiente'
    confianca = ('reforçada' if compat >= 3 else 'moderada') if estado == 'proposta' else None
    return {'estado': estado, 'motivo': motivo, 'confianca': confianca,
            'sondas_compativeis': compat}
