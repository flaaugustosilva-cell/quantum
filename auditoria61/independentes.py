"""Conjuntos sintéticos novos, com referência latente separada da inferência."""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from teia610 import Teia
from teia500 import Teia as V50


def metricas(gold, obtidos):
    tp, fp, fn = len(gold & obtidos), len(obtidos - gold), len(gold - obtidos)
    return {'tp': tp, 'fp': fp, 'fn': fn, 'precisao': tp / (tp + fp) if tp + fp else None,
            'revocacao': tp / (tp + fn) if tp + fn else None,
            'f1': 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else None}


def transferencias(rng):
    t = Teia()
    try:
        origem = ['coletor', 'conduto', 'emissor', 'aferidor']
        arcos = [(0, 1), (1, 2), (2, 3), (0, 2)]
        t.aprender('; '.join([f'{origem[a]} influencia {origem[b]}' for a, b in arcos]
                             + ['coletor inibe aferidor']))
        # The same structural role may be implemented by a different mechanism.
        estratos = [(estrutura, mecanismo)
                    for estrutura in ('igual', 'simetrica')
                    for mecanismo in ('compatível', 'alternativo')
                    for _ in range(12)]
        rng.shuffle(estratos)
        resultados, gold, obtidos = [], set(), set()
        for i, (estrutura, mecanismo) in enumerate(estratos):
            nomes = [f'elemento{i}v{j}' for j in range(4)]
            pares = arcos if estrutura == 'igual' else [(0, 1), (1, 2), (2, 3), (3, 0)]
            t.aprender('; '.join(f'{nomes[a]} influencia {nomes[b]}' for a, b in pares))
            esperado = (nomes[0], 'inibe', nomes[3], 1)
            if mecanismo == 'compatível':
                gold.add(esperado)
            r = t.transferir_conhecimento(origem, nomes, ancoras=['influencia'],
                                          transferiveis=['inibe'])
            propostas = [p['proposicao'] for p in r['propostas']]
            obtidos.update(propostas)
            resultados.append({'dominio': nomes, 'estrutura': estrutura, 'mecanismo': mecanismo,
                               'arestas': pares, 'referencia': [esperado] if esperado in gold else [],
                               'propostas': propostas, 'mapa': r['mapa']})
        return {'metricas': metricas(gold, obtidos), 'casos': resultados}
    finally:
        t.close()


def conceitos(rng):
    t = Teia()
    try:
        gold = {tuple(sorted((f'forma{i}', f'textura{i}'))) for i in range(8)}
        perfis = []
        for i in range(96):
            familia = i % 8
            lote = rng.randrange(4)
            atributos = [f'forma{familia}', f'textura{familia}', f'código{lote}', f'selo{lote}']
            if rng.random() < .25:
                atributos.pop(rng.randrange(2))
            perfis.append({'entidade': f'amostra{i}', 'familia': familia, 'lote': lote,
                           'atributos_observados': atributos})
        # Labels and observed properties are generated before calling the engine.
        with t.db:
            t.db.executemany('INSERT INTO alegacao VALUES (?,?,?,?,?)',
                             ((p['entidade'], 'possui', a, 1, 'catálogo61')
                              for p in perfis for a in p['atributos_observados']))
        r = t.formar_conceitos()
        obtidos = {c['atributos'] for c in r['conceitos']}
        return {'metricas': metricas(gold, obtidos), 'referencia': sorted(gold),
                'propostas': r, 'perfis': perfis,
                'fp': sorted(obtidos - gold), 'fn': sorted(gold - obtidos)}
    finally:
        t.close()


def profundidade():
    caminho = [(i, i + 1) for i in range(19)]
    t = Teia()
    d = V50()
    try:
        texto = '; '.join(f'no{a} influencia no{b}' for a, b in caminho)
        for teia in (t, d):
            teia.aprender(texto + '; alvo possui marca')
        casos = []
        for rodadas in (1, 2, 4, 8):
            ativacao = [3] + [0] * 19
            for _ in range(rodadas):
                ativacao = [max(0, min(3, a - 1 + (ativacao[i-1] if i else 0)))
                            for i, a in enumerate(ativacao)]
            oracle = sorted(((a, i) for i, a in enumerate(ativacao) if a and i),
                            reverse=True)[:8]
            esperado = [(f'no{i}', a) for a, i in oracle]
            q = 'no0 possui alvo?'
            d.limpar_contexto()
            legado = d.ciclo(q, rodadas=rodadas)
            esparso = t.pesquisar_contexto(q, rodadas=rodadas, persistir=False)
            proj = lambda r: [(x['conceito'], x['ativacao']) for x in r['contexto']]
            casos.append({'rodadas': rodadas, 'oraculo': esperado,
                          'v50': proj(legado), 'v61': proj(esparso)})
        return casos
    finally:
        d.close()
        t.close()


def contexto():
    t = Teia()
    try:
        t.aprender('ponte influencia rota; rota influencia abrigo; '
                   'recife influencia lago; lago influencia areia; '
                   'túnel influencia praça; praça influencia jardim; chave possui anel')
        trilha = ['ponte possui chave?', 'recife possui chave?',
                  'túnel possui chave?', 'ponte possui chave?']
        saida = {}
        for modo in ('v50-sessao', 'v50-frio', 'v60', 'v61-sessao', 'v61-frio'):
            t.limpar_contexto()
            resultados = []
            for q in trilha:
                if modo.startswith('v50'):
                    if modo.endswith('frio'):
                        t._estado = None
                    r = t.ciclo(q)
                elif modo == 'v60':
                    r = t.pesquisar(q)
                else:
                    r = t.pesquisar_contexto(q, persistir=modo.endswith('sessao'))
                resultados.append(r.get('contexto', r.get('selecao')))
            saida[modo] = resultados
        return {'perguntas': trilha, 'modos': saida}
    finally:
        t.close()


if __name__ == '__main__':
    rng = random.Random(61027)
    print(json.dumps({'semente': 61027, 'transferencia': transferencias(rng),
                      'conceitos': conceitos(rng), 'profundidade': profundidade(),
                      'contexto': contexto()}, indent=2, ensure_ascii=False))
