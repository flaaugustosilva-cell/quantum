"""Modelo causal booleano acíclico com intervenção explícita."""
from graphlib import CycleError, TopologicalSorter

from teia530 import Teia as Base


class Teia(Base):
    def contrafactual(self, regras, observacoes, intervencoes):
        """Regras em DNF: cada variável recebe uma lista de cláusulas conjuntivas."""
        ordem = _ordenar_modelo(regras, observacoes, intervencoes)

        def executar(alteracoes):
            valores = {}
            for no in ordem:
                if no in alteracoes:
                    valores[no] = alteracoes[no]
                elif no in regras:
                    valores[no] = any(
                        all(valores[pai] == valor for pai, valor in clausula.items())
                        for clausula in regras[no]
                    )
                else:
                    valores[no] = observacoes[no]
            return valores

        factual = executar({})
        if any(factual[no] != valor for no, valor in observacoes.items()):
            raise ValueError('Observações contradizem o modelo')
        alternativo = executar(intervencoes)
        return {'factual': factual, 'alternativo': alternativo,
                'mudancas': {no: v for no, v in alternativo.items() if v != factual[no]}}


def _ordenar_modelo(regras, observacoes, intervencoes):
    if len(regras) + len(observacoes) > 128 or len(intervencoes) > 128:
        raise ValueError('Modelo grande')
    dependencias = {}
    for variavel, clausulas in regras.items():
        if not 1 <= len(clausulas) <= 16 or any(
            not 1 <= len(c) <= 16 or any(type(v) is not bool for v in c.values())
            for c in clausulas
        ):
            raise ValueError('Equação inválida')
        dependencias[variavel] = {no for c in clausulas for no in c}
    nos = set(regras) | set(observacoes)
    if (any(not isinstance(no, str) or not no.strip() or len(no) > 128 for no in nos)
            or not intervencoes.keys() <= nos
            or any(pais - nos for pais in dependencias.values())
            or any(type(v) is not bool for d in (observacoes, intervencoes) for v in d.values())):
        raise ValueError('Variáveis ou observações inválidas')
    try:
        ordem = tuple(TopologicalSorter(
            {no: sorted(dependencias.get(no, ())) for no in sorted(nos)}
        ).static_order())
    except CycleError as exc:
        raise ValueError('O modelo causal contém um ciclo') from exc
    return ordem
