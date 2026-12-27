"""Laboratório de leitura do Quantum. Não compartilha a memória do assistente."""
from io import BytesIO
import json
from .catalogo import recurso, VERSAO_MLT
from .memoria_mlt import validar
from time import perf_counter


from .leitor1310 import Leitor, frases
from .leitor1330 import Biblioteca
from .leitor1340 import Abertas

UNIDADE = 'M01.U01'
VERSAO = 'MLT v134'
ANTERIOR = 'MLT v133'


def montar():
    p, q = (json.loads(recurso(nome)) for nome in ('auditoria133/pesos.json', 'auditoria134/pesos.json'))
    b = Biblioteca(Leitor.abrir(BytesIO(recurso('auditoria131/modelo.json.gz'))),
                   p['pesos'], p['certeza'], p['moldura'])
    for titulo, texto, linha in json.loads(recurso('aula.json')):
        b.guardar(linha, texto, titulo)
    return Abertas(b, q['pesos'], q['certeza'])


def consultar(motor, pergunta, comparar=False):
    pergunta = pergunta.strip()
    if not 1 <= len(pergunta) <= 500:
        raise ValueError('Digite uma pergunta de até 500 caracteres.')
    inicio = perf_counter()
    b = motor.b
    if comparar:
        resultado = b.responder(pergunta, minimo=.6)
        indices = [resultado[0]] if resultado else []
    else:
        indices = motor.responder(pergunta) or []
    tempo = round((perf_counter()-inicio)*1000, 2)
    fontes = []
    for i in indices:
        linha, texto = b.textos[i]
        if comparar:
            texto = texto[slice(*frases(texto)[resultado[1]])]
        fontes.append(dict(titulo=b.titulos[i], linha=linha, texto=texto))
    return dict(versao_mlt=VERSAO_MLT, unidade=UNIDADE, modelo=ANTERIOR if comparar else VERSAO,
                pergunta=pergunta, trechos=fontes, ms=tempo, avaliacao='', correcao='')


def registro(itens):
    selecionados = [r for r in itens if r['avaliacao'] or r['correcao']]
    for item in selecionados:
        validar(item['pergunta'])
        if item['correcao']:
            validar(item['correcao'])
    return json.dumps(dict(finalidade='avaliação manual', treino_autorizado=False,
                           base='431d050', registros=selecionados), ensure_ascii=False, indent=2)
