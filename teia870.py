"""Agregação experimental por unidades de proveniência declaradas."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import islice

from teia690 import _chave_relacional, _validar_textos
from teia860 import RegistroComSubstituicao, Teia as Base


@dataclass(frozen=True)
class ApoioPorUnidades:
    estado: str
    favoraveis: tuple[str, ...] = ()
    contrarias: tuple[str, ...] = ()
    conflitos: tuple[str, ...] = ()
    fontes_sem_unidade: tuple[tuple[str, int], ...] = ()


class RegistroPorUnidades(RegistroComSubstituicao):
    def consultar_unidades(self, chave, atribuicoes):
        chave = _chave_relacional(chave)
        pares = tuple(islice(atribuicoes, 129))
        if len(pares) > 128:
            raise ValueError('Limite de fontes cadastradas')
        unidades = {}
        for fonte, unidade in pares:
            _validar_textos(fonte, unidade)
            if fonte in unidades:
                raise ValueError('Fonte com cadastro repetido')
            unidades[fonte] = unidade

        linhas = self._db.execute("""
            SELECT fonte,sinal FROM observacao69
            WHERE c=? AND a=? AND r=? AND b=? AND ativa=1 LIMIT 4097
        """, chave).fetchall()
        if len(linhas) > 4096:
            return ApoioPorUnidades('limite')
        votos = defaultdict(set)
        sem_unidade = Counter()
        for fonte, sinal in linhas:
            if fonte in unidades:
                votos[unidades[fonte]].add(sinal)
            else:
                sem_unidade[fonte] += 1
        positivas, negativas, conflitos = [], [], []
        for unidade, sinais in sorted(votos.items()):
            destino = conflitos if len(sinais)>1 else positivas if 1 in sinais else negativas
            destino.append(unidade)
        estado = 'abstencao'
        if len(positivas) >= 2 and len(positivas) > len(negativas):
            estado = 'sustentada'
        elif len(negativas) >= 2 and len(negativas) > len(positivas):
            estado = 'refutada'
        return ApoioPorUnidades(estado, tuple(positivas), tuple(negativas), tuple(conflitos),
                               tuple(sorted(sem_unidade.items())))


class Teia(Base):
    abrir_registro_por_unidades = staticmethod(RegistroPorUnidades)
