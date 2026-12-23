"""Frases da v109: o gerador da v106 (`auditoria106/aula.py`) com modelos de frase retidos novos,
RETIDAS3, porque RETIDAS e RETIDAS2 já foram vistos e passam a ser desenvolvimento.

Como na v106, os modelos novos mudam as palavras em volta, a ordem e as frases sem dado, mas
mantêm as palavras-chave que o treino ensina.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'auditoria106'))
from aula import CONDICOES, DESENVOLVIMENTO, RETIDAS, RETIDAS2, Instancia, resolver  # noqa: E402,F401

RETIDAS3 = {
    'dado_i': ['Antes da mudança, {nome} inicial era {q}.', 'Sabemos que no começo {nome} é {q}.'],
    'dado_f': ['Mais tarde, {nome} passa a {q}.', 'Por fim, {nome} final fica em {q}.'],
    'meio_novo': ['Quando a onda entra em outro meio, a velocidade é {q}.'],
    'muda': ['Num certo instante, {nome} {verbo}.', 'De repente {nome} {verbo}.'],
    'constante_v': ['Admita que a velocidade não muda.', 'O meio de propagação é sempre o mesmo.'],
    'constante_f': ['Admita que a frequência não muda.', 'A fonte é sempre a mesma.'],
    'retira_v': ['Atenção: a velocidade pode mudar.', 'Atenção: não sabemos se o meio é o mesmo.'],
    'retira_f': ['Atenção: a frequência pode mudar.', 'Atenção: não sabemos se a fonte é a mesma.'],
    'correcao': ['Atenção: {nome} {estado} era {q}.'],
    'pergunta': ['Determine {nome} final.', 'E o que acontece com {nome}?'],
    'nada': ['Veja a figura do livro.', 'Anote a resposta no caderno.'],
}

# Segundo candidato (adendo ao protocolo): RETIDAS3 virou desenvolvimento depois da 1ª medição.
RETIDAS4 = {
    'dado_i': ['Para começar, {nome} inicial vale {q}.', 'No começo da experiência, {nome} é {q}.'],
    'dado_f': ['Depois de um tempo, {nome} passa a {q}.', 'No último momento, {nome} final é {q}.'],
    'meio_novo': ['Em seguida a onda entra em outro meio, onde a velocidade é {q}.'],
    'muda': ['Durante a medida, {nome} {verbo}.', 'Imagine que {nome} {verbo}.'],
    'constante_v': ['Vamos supor que a velocidade não muda.', 'O meio de propagação segue o mesmo.'],
    'constante_f': ['Vamos supor que a frequência não muda.', 'A fonte segue a mesma.'],
    'retira_v': ['Corrigindo: a velocidade pode mudar.', 'Corrigindo: não sabemos se o meio é o mesmo.'],
    'retira_f': ['Corrigindo: a frequência pode mudar.', 'Corrigindo: não sabemos se a fonte é a mesma.'],
    'correcao': ['Corrigindo: {nome} {estado} era {q}.'],
    'pergunta': ['Encontre {nome} final.', 'Então, o que acontece com {nome}?'],
    'nada': ['Desenhe um esquema simples.', 'Confira as unidades antes de tudo.'],
}
