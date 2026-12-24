"""Controles de autoavaliação do candidato congelado."""
from itertools import repeat

from teia870 import RegistroPorUnidades

db = RegistroPorUnidades()
try:
    chave = ('C', 'a', 'R', 'b')
    for inicio in range(0, 4096, 128):
        db.observar_lote((str(i), chave, 1, 'A') for i in range(inicio, inicio + 128))
    mapa = [('A', 'uma')]
    assert db.consultar_unidades(chave, mapa).favoraveis == ('uma',)
    db.observar('extra', chave, -1, fonte='B')
    assert db.consultar_unidades(chave, mapa).estado == 'limite'
    db.revisar('off', 'extra', ativa=False, autor='A', motivo='controle')
    assert db.consultar_unidades(chave, mapa).estado == 'abstencao'
    try:
        db.consultar_unidades(chave, repeat(('A', 'uma')))
    except ValueError:
        pass
    else:
        raise AssertionError('Atribuições ilimitadas foram aceitas')
    assert db.consultar(chave).favoraveis == 4096
finally:
    db.close()
print('Limites, voto único, revisão e preservação do registro aprovados.')
