"""Fixture controlada com rótulos independentes das saídas avaliadas."""
import json
import re
import statistics
import sys
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from teia500 import Teia as V50
from teia600 import Teia


def letras(i):
    return chr(97 + i // 26) + chr(97 + i % 26)


def ativacao(t):
    t.aprender('alfa influencia ponte; beta inibe ponte; ponte influencia fim')
    local = t.selecionar_evidencias(['alfa'])
    inibido = t.selecionar_evidencias(['alfa', 'beta'])
    t.aprender('; '.join(f'central influencia viz{letras(i)}' for i in range(129)))
    hub = t.selecionar_evidencias(['central'])
    return {'cadeia_recuperada': any(e['destino'] == 'fim' for e in local['evidencias']),
            'inibicao_respeitada': not inibido['evidencias'],
            'hub_truncado': hub['truncado'], 'arestas_no_hub': hub['arestas']}


def conectores(t):
    esperados = {}
    partes = []
    exemplos_v50 = 0
    controle = V50()
    try:
        for i in range(18):
            codigo = letras(i)
            verbo = 'carrega' + codigo
            a, b, c, d = ('ga' + codigo, 'pe' + codigo, 'ca' + codigo, 'pa' + codigo)
            t.aprender_documento(f'{a} tem {b}. {c} tem {d}.', 'catálogo')
            controle.aprender_documento(f'{a} tem {b}. {c} tem {d}.', 'catálogo')
            if i < 8:
                esperados[verbo] = 'possui'
            elif i < 13:
                t.aprender_documento(f'{c} influencia {d}.', 'revisão')
            else:
                c, d = a, b
            frases = (f'{a} {verbo} {b}', f'{c} {verbo} {d}')
            partes.extend(f'{frase}.' for frase in frases)
            exemplos_v50 += sum(controle.aprender_conector(frase) ==
                                'exemplo contextual registrado' for frase in frases)
        propostas = t.induzir_conectores(' '.join(partes), 'sensor')['propostas']
        # Apply the learned mapping to unseen subject/object pairs.
        avaliados = {v: x['relacao'] for v, x in propostas.items()}
        retidos = [(f'novos{letras(i)} {verbo} alvo{letras(i)}', rel)
                   for i, (verbo, rel) in enumerate(esperados.items())]
        acertos = sum(avaliados.get(frase.split()[1]) == rel for frase, rel in retidos)
        return {'verbos': 18, 'positivos': len(esperados), 'propostas': len(propostas),
                'acertos_em_pares_retidos': acertos,
                'propostas_em_controles_negativos': len(propostas.keys() - esperados.keys()),
                'exemplos_v50_aprendidos_dos_mesmos_pares': exemplos_v50}
    finally:
        controle.close()


def conceitos(t):
    for i in range(12):
        b = letras(i)
        f = f'teste{b} tem pelo e patas.' if i < 6 else f'teste{b} tem asa e pena.'
        # Lote define dois pares de classe e uma associação espúria repetida.
        if i % 3 == 0:
            f += f' teste{b} tem selo e lacre.'
        t.aprender_documento(f, 'perfil')
    anotados = {('patas', 'pelo'), ('asa', 'pena')}
    obtidos = {c['atributos'] for c in t.formar_conceitos(suporte=4)['conceitos']}
    return {'pares_anotados': len(anotados), 'pares_propostos': sorted(obtidos),
            'verdadeiros_positivos': len(anotados & obtidos),
            'falsos_positivos': len(obtidos - anotados)}


def causal(t):
    regras = {'alarme': [{'calor': True}, {'fumaca': True}],
              'aviso': [{'alarme': True, 'bloqueio': False}]}
    acertos = 0
    for calor, fumaca, bloqueio, do in product((False, True), repeat=4):
        r = t.contrafactual(regras, {'calor': calor, 'fumaca': fumaca, 'bloqueio': bloqueio},
                            {'alarme': do})
        acertos += (r['factual']['aviso'] == ((calor or fumaca) and not bloqueio)
                    and r['alternativo']['aviso'] == (do and not bloqueio))
    return {'casos': 16, 'pares_de_resultados_corretos': acertos}


def transferencia(t):
    t.aprender('origem influencia meio; meio influencia ponta; origem inibe ponta')
    obtidas, verdadeiras = 0, 0
    for i in range(8):
        tag = letras(i)
        a, b, c = 'inicio' + tag, 'trajeto' + tag, 'final' + tag
        t.aprender(f'{a} influencia {b}; {b} influencia {c}')
        r = t.transferir_conhecimento(['origem', 'meio', 'ponta'], [a, b, c],
                                        ancoras=['influencia'], transferiveis=['inibe'])
        tem = any(x['proposicao'] == (a, 'inibe', c, 1) for x in r['propostas'])
        obtidas += tem
        verdadeiras += tem and i < 4
    return {'dominios': 8, 'propostas': obtidas, 'verdadeiros_positivos': verdadeiras,
            'falsos_positivos': obtidas - verdadeiras}


def contexto(t):
    casos = [
        ('A bomba influencia o tanque. Ela possui válvula.', 'bomba'),
        ('A bomba influencia o tanque. Porém, ele possui alarme.', 'tanque'),
        ('Os motores influenciam as rodas. Eles têm rotores.', None),
        ('O cão possui a coleira. Além disso, ele tem pelo.', 'cão'),
        ('O cão possui o osso. Ele tem pelo.', None),
        ('O cão possui osso. Ele tem pelo.', None),
        ('A turbina possui o rotor. Ela não apresenta ruído.', 'turbina'),
        ('A turbina possui o rotor. Talvez falhe. Ela apresenta ruído.', None),
        ('A ave possui a asa. Ela tem penas.', None),
        ('A ave possui o ninho. Contudo, ela tem penas.', 'ave'),
        ('A bomba possui a válvula. O tanque tem a tampa. Ele tem sensor.', 'tanque'),
        ('A bomba influencia o tanque. Ela gira rapidamente.', None),
    ]
    acertos = falsos = cobertura = base = 0
    controle = V50()
    try:
        for i, (texto, esperado) in enumerate(casos):
            r = t.interpretar_texto(texto)
            alvo = next((x['referente'] for x in r['proposicoes'] if x['referente']), None)
            acertos += alvo == esperado
            falsos += alvo is not None and alvo != esperado
            cobertura += alvo is not None
            ultima = re.split(r'(?<=\.)\s+', texto)[-1]
            aceitas, _ = controle.aprender_documento(ultima, f'caso{i}')
            base += aceitas
    finally:
        controle.close()
    return {'casos': len(casos), 'decisoes_corretas': acertos, 'resolvidas': cobertura,
            'resolucoes_erradas': falsos, 'clausulas_pronominais_aceitas_v50': base}


def comunicacao(t):
    t.aprender('gato tem pelo; gato não tem asas')
    casos = [
        ('gato tem pelo?', 1, []),
        ('gato tem asas?', -1, []),
        ('gato tem cauda?', 0, [['gato possui cauda?']]),
        ('gato tem asas e gato tem cauda ou gato tem listras?', 0, [['gato possui listras?']]),
        ('gato tem cauda e gato tem pelo ou gato tem cauda?', 0, [['gato possui cauda?']]),
        ('gato tem cauda ou gato tem pelo?', 1, []),
        ('gato tem cauda e gato não tem cauda?', 0, []),
    ]
    palavras = {1: 'Confirmado localmente', 0: 'Indeterminado', -1: 'Refutado localmente'}
    formatos = diagnosticos = 0
    for texto, valor, rotas in casos:
        r = t.pesquisar(texto)
        formatos += (t.comunicar(r, formato='estruturado')['valor'] == valor
                     and t.comunicar(r).startswith(palavras[valor])
                     and r['resposta'].startswith(palavras[valor]))
        diagnosticos += r['diagnostico']['rotas_de_confirmacao'] == rotas
    return ({'casos': len(casos), 'estados_preservados_nos_tres_formatos': formatos},
            {'casos': len(casos), 'rotas_corretas': diagnosticos})


def ajuste(t):
    casos = {}
    for i in range(9):
        tag = letras(i)
        seq = [f'{tag}{j}' for j in range(4)]
        t.aprender('; '.join(f'{a} influencia {b}' for a, b in zip(seq, seq[1:])))
        casos[i] = ([seq[0]], seq[1:])
    treino = [casos[i] for i in range(3)]
    validacao = [casos[i] for i in range(3, 6)]
    retido = [casos[i] for i in range(6, 9)]

    def f1_retido():
        valores = []
        for sementes, alvos in retido:
            obtidos = {x['destino'] for x in t.selecionar_evidencias(sementes)['evidencias']}
            valores.append(2 * len(obtidos.intersection(alvos)) / (len(obtidos) + len(alvos)))
        return statistics.mean(valores)

    antes = f1_retido()
    rejeitado = t.ajustar_selecao(treino, [(s, a[:2]) for s, a in validacao])
    adotado = t.ajustar_selecao(treino, validacao)
    depois = f1_retido()
    restaurado = t.reverter_ajuste()
    return {'controle_rejeitado': not rejeitado['aceito'], 'ajuste': adotado,
            'casos_retidos': len(retido), 'f1_retido_antes': antes,
            'f1_retido_depois': depois, 'restaurado': restaurado,
            'f1_retido_revertido': f1_retido()}


def medir(funcao):
    t = Teia()
    try:
        return funcao(t)
    finally:
        t.close()


if __name__ == '__main__':
    resultados = {f'v{v}': medir(f) for v, f in enumerate(
        (ativacao, conectores, conceitos, causal, transferencia, contexto), 51)}
    resultados['v57'], resultados['v58'] = medir(comunicacao)
    resultados['v59'] = medir(ajuste)
    print(json.dumps(resultados, ensure_ascii=False, indent=2))
