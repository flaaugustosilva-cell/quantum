"""Ajuste em sessão de parâmetros de seleção, com validação e reversão."""
from fractions import Fraction

from teia30 import normal
from teia580 import Teia as Base


class Teia(Base):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._rodadas_experimentais = 2
        self._ajustes_experimentais = []

    def selecionar_evidencias(self, sementes, *, rodadas=None, **opcoes):
        if rodadas is None:
            rodadas = self._rodadas_experimentais
        return super().selecionar_evidencias(sementes, rodadas=rodadas, **opcoes)

    def ajustar_selecao(self, treino, validacao, *, candidatas=(1, 2, 3, 4)):
        def preparar(lote):
            if not 1 <= len(lote) <= 32:
                raise ValueError('Use entre 1 e 32 casos por conjunto')
            casos = {}
            for sementes, esperados in lote:
                sementes = tuple(sementes)
                ids = frozenset(self.id(s) for s in sementes)
                alvos = frozenset(self.nome(j) if (j := self.id(s)) is not None else normal(s)
                                  for s in esperados)
                if not 1 <= len(sementes) <= 32 or None in ids or not alvos or ids in casos:
                    raise ValueError('Caso repetido, sementes ou alvos inválidos')
                casos[ids] = (sementes, alvos)
            return casos

        marca = self._marca_ajuste()
        treino, validacao = preparar(treino), preparar(validacao)
        ids_treino = set().union(*treino)
        if any(ids_treino & ids for ids in validacao):
            raise ValueError('Sementes de treino e validação se sobrepõem')
        candidatas = tuple(dict.fromkeys(candidatas))
        if not 1 <= len(candidatas) <= 8 or any(
                type(r) is not int or not 1 <= r <= 8 for r in candidatas):
            raise ValueError('Rodadas candidatas inválidas')
        anterior = self._rodadas_experimentais

        def medir(casos, rodadas):
            pontos = []
            for sementes, esperados in casos.values():
                r = self.selecionar_evidencias(sementes, rodadas=rodadas)
                obtidos = {e['destino'] for e in r['evidencias']}
                pontos.append(Fraction(0) if r['truncado'] else
                              Fraction(2 * len(obtidos & esperados), len(obtidos) + len(esperados)))
            return pontos

        medidas = {r: medir(treino, r) for r in set(candidatas) | {anterior}}
        melhor = max(medidas, key=lambda r: (sum(medidas[r]), r == anterior, -r))
        base = medir(validacao, anterior)
        teste = medir(validacao, melhor) if melhor != anterior else base
        aceito = sum(teste) > sum(base) and all(n >= a for a, n in zip(base, teste))
        if self._marca_ajuste() != marca:
            raise ValueError('Base modificada durante avaliação do ajuste')
        if aceito:
            if len(self._ajustes_experimentais) >= 32:
                raise ValueError('Histórico de ajustes cheio')
            self._ajustes_experimentais.append(anterior)
            self._rodadas_experimentais = melhor
        return {'aceito': aceito, 'ativa': self._rodadas_experimentais, 'candidata': melhor,
                'f1_treino': {r: float(sum(v) / len(v)) for r, v in sorted(medidas.items())},
                'f1_validacao_anterior': float(sum(base) / len(base)),
                'f1_validacao_candidata': float(sum(teste) / len(teste))}

    def _marca_ajuste(self):
        if self.db.in_transaction:
            raise ValueError('Transação aberta')
        return self.db.total_changes, self.db.execute('PRAGMA data_version').fetchone()[0]

    def reverter_ajuste(self):
        if not self._ajustes_experimentais:
            return False
        self._rodadas_experimentais = self._ajustes_experimentais.pop()
        return True
