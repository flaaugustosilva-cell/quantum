"""Associações estratificadas com sinais explícitos e confirmação independente."""
from collections import defaultdict
from itertools import combinations
from math import sqrt

from teia620 import Teia as Base


class Teia(Base):
    def formar_conceitos_estaveis(self, fontes, *, max_alegacoes=4096, limite=16):
        """Mapeie cada fonte para (partição, grupo, contexto).

        As partições são 'descoberta' e 'confirmacao'. Fontes sem metadados
        ficam fora da análise. Entidades devem pertencer a uma única célula.
        """
        if (type(max_alegacoes) is not int or type(limite) is not int
                or not 1 <= max_alegacoes <= 16384 or not 1 <= limite <= 64
                or not 2 <= len(fontes) <= 64):
            raise ValueError('Limites inválidos')
        for fonte, metadados in fontes.items():
            if (not isinstance(fonte, str) or not 1 <= len(fonte) <= 256
                    or not isinstance(metadados, (tuple, list)) or len(metadados) != 3
                    or not all(isinstance(v, str) and 1 <= len(v) <= 128 for v in metadados)
                    or metadados[0] not in ('descoberta', 'confirmacao')):
                raise ValueError('Metadados de fonte inválidos')
        if {v[0] for v in fontes.values()} != {'descoberta', 'confirmacao'}:
            raise ValueError('As duas partições são obrigatórias')
        marcas = ','.join('?' for _ in fontes)
        perfis, origem, atributos, n = {}, {}, set(), 0
        por_fonte = defaultdict(lambda: [0, 0])
        linhas = self.db.execute(f"""
            SELECT a,b,s,fonte FROM alegacao WHERE r='possui' AND fonte IN ({marcas})
            ORDER BY a,r,b,s,fonte LIMIT ?
            """, (*fontes, max_alegacoes + 1))
        try:
            for a, b, s, fonte in linhas:
                n += 1
                atributos.add(b)
                if n > max_alegacoes or len(atributos) > 512:
                    return _interrompido(n, 'limite de alegações ou atributos')
                celula, fontes_a = origem.setdefault(a, (tuple(fontes[fonte]), set()))
                if celula != tuple(fontes[fonte]):
                    raise ValueError('Entidade presente em mais de uma célula ou partição')
                fontes_a.add(fonte)
                perfil = perfis.setdefault(a, {})
                perfil[b] = perfil.get(b, 0) | (1 if s == 1 else 2)
                contagem = por_fonte[b, fonte]
                contagem[0] += s == 1
                contagem[1] += 1
        finally:
            linhas.close()
        estratos = _estratificar(perfis, origem)
        if len(estratos) > 32:
            return _interrompido(n, 'limite de estratos')
        descoberta = [e for e in estratos if e[0][0] == 'descoberta']
        confirmacao = [e for e in estratos if e[0][0] == 'confirmacao']
        positivos = defaultdict(int)
        for i, (entidade, perfil) in enumerate(perfis.items()):
            if origem[entidade][0][0] == 'descoberta':
                for b, sinal in perfil.items():
                    if sinal == 1:
                        positivos[b] |= 1 << i
        pares = []
        for a, b in combinations(sorted(positivos), 2):
            suporte = (positivos[a] & positivos[b]).bit_count()
            if suporte >= 2:
                pares.append((a, b, suporte))
                if len(pares) > 1024:
                    return _interrompido(n, 'limite de candidatos')
        del perfis, origem, positivos

        conceitos, abstencoes = [], []
        for a, b, suporte in pares:
            d = _avaliar(a, b, descoberta)
            c = _avaliar(a, b, confirmacao)
            motivos = {nome: r['motivo'] for nome, r in (('descoberta', d), ('confirmacao', c))
                       if r['motivo'] is not None}
            item = {'atributos': (a, b), 'suporte': suporte}
            if motivos:
                abstencoes.append({**item, 'motivos': motivos,
                                   'evidencias': {'descoberta': d['totais'],
                                                  'confirmacao': c['totais']}})
            else:
                conceitos.append({**item, 'confianca': min(d['phi_min'], c['phi_min']),
                                  'proveniencia': {'descoberta': d, 'confirmacao': c}})
        conceitos.sort(key=lambda c: (-c['confianca'], -c['suporte'], c['atributos']))
        return {'conceitos': conceitos[:limite], 'abstencoes': abstencoes,
                'fora_do_limite': [c['atributos'] for c in conceitos[limite:]],
                'atributos_sensiveis': _sensibilidade(estratos, por_fonte),
                'candidatos': len(pares), 'alegacoes': n, 'truncado': False}


def _interrompido(n, motivo):
    return {'conceitos': [], 'abstencoes': [], 'fora_do_limite': [], 'atributos_sensiveis': [],
            'candidatos': None, 'alegacoes': n, 'truncado': True, 'motivo': motivo}


def _estratificar(perfis, origem):
    celulas = defaultdict(list)
    for entidade in perfis:
        dimensoes, fontes = origem[entidade]
        celulas[(*dimensoes, tuple(sorted(fontes)))].append(entidade)
    estratos = []
    for chave, entidades in sorted(celulas.items()):
        mascaras = defaultdict(lambda: [0, 0, 0])
        for i, entidade in enumerate(entidades):
            bit = 1 << i
            for a, sinal in perfis[entidade].items():
                mascaras[a][sinal - 1] |= bit
        estratos.append((chave, len(entidades), mascaras))
    return estratos


def _avaliar(a, b, estratos):
    evidencia = []
    total = defaultdict(int)
    informativos = []
    for (_, grupo, contexto, fontes), n, mascaras in estratos:
        ap, an, ac = mascaras.get(a, (0, 0, 0))
        bp, bn, bc = mascaras.get(b, (0, 0, 0))
        pp, pn, np, nn = ((x & y).bit_count() for x, y in
                          ((ap, bp), (ap, bn), (an, bp), (an, bn)))
        conflito = ((ac & (bp | bn | bc)) | (bc & (ap | an))).bit_count()
        conhecidos = pp + pn + np + nn
        faltantes = n - conhecidos - conflito
        contagens = dict(pp=pp, pn=pn, np=np, nn=nn, conflito=conflito, faltantes=faltantes)
        for chave, valor in contagens.items():
            total[chave] += valor
        denominador = (pp + pn) * (np + nn) * (pp + np) * (pn + nn)
        phi = (pp * nn - pn * np) / sqrt(denominador) if conhecidos >= 8 and denominador else None
        e = {'grupo': grupo, 'contexto': contexto, 'fontes': fontes,
             **contagens, 'phi': phi}
        evidencia.append(e)
        if phi is not None:
            informativos.append(e)
    grupos = {e['grupo'] for e in informativos}
    contextos = {e['contexto'] for e in informativos}
    fontes = {f for e in informativos for f in e['fontes']}
    conjuntos_fonte = {e['fontes'] for e in informativos}
    observados = sum(valor for k, valor in total.items() if k != 'faltantes')
    minimo = min((e['phi'] for e in informativos), default=None)
    motivo = None
    if total['conflito'] * 5 > observados:
        motivo = 'conflito'
    elif any(e['pp'] < 2 or e['phi'] < .30 for e in informativos):
        motivo = 'associação instável'
    elif min(len(informativos), len(grupos), len(contextos), len(fontes), len(conjuntos_fonte)) < 2:
        motivo = 'evidência estratificada insuficiente'
    return {'motivo': motivo, 'phi_min': minimo, 'totais': dict(total), 'estratos': evidencia}


def _sensibilidade(estratos, por_fonte):
    frequencias = defaultdict(lambda: [0, 0])
    for (_, grupo, contexto, _), _, mascaras in estratos:
        for atributo, (positivos, negativos, _) in mascaras.items():
            p, n = positivos.bit_count(), negativos.bit_count()
            for dimensao, nivel in (('grupo', grupo), ('contexto', contexto)):
                contagem = frequencias[atributo, dimensao, nivel]
                contagem[0] += p
                contagem[1] += p + n
    for (atributo, fonte), contagem in por_fonte.items():
        frequencias[atributo, 'fonte', fonte] = contagem
    niveis = defaultdict(list)
    for (atributo, dimensao, nivel), (positivos, conhecidos) in sorted(frequencias.items()):
        if conhecidos >= 4:
            niveis[atributo, dimensao].append((positivos / conhecidos, nivel, positivos, conhecidos))
    resultado = []
    for (atributo, dimensao), valores in niveis.items():
        menor, maior = min(valores), max(valores)
        amplitude = maior[0] - menor[0]
        if amplitude >= .50:
            resultado.append({'atributo': atributo, 'dimensao': dimensao, 'amplitude': amplitude,
                              'menor': menor, 'maior': maior})
    return resultado
