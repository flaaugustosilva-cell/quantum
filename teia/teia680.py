"""Propagação de contextos independentes sobre um snapshot compartilhado."""
from array import array
from concurrent.futures import ThreadPoolExecutor
from itertools import islice, repeat

from teia260 import TeiaCompacta
from teia670 import Teia as Base


class LoteRelacional:
    """IDs densos e arestas (origem, destino, sinal). Estados packed da v26."""

    def __init__(self, nos, arestas, *, biblioteca=None):
        if type(nos) is not int or not 1 <= nos <= 131072:
            raise ValueError('Limite de nós')
        saidas = [{} for _ in range(nos)]
        entradas = [[] for _ in range(nos)]
        for quantidade, (a, b, sinal) in enumerate(arestas, 1):
            if quantidade > 1000000:
                raise ValueError('Limite de arestas')
            if (any(type(v) is not int for v in (a, b, sinal))
                    or not (0 <= a < nos and 0 <= b < nos and sinal in (-1, 1))):
                raise ValueError('Aresta inválida')
            if (b, sinal) in saidas[a]:
                raise ValueError('Aresta duplicada')
            saidas[a][b, sinal] = None
            entradas[b].append((a, sinal))
        self._saidas = tuple(tuple(linha) for linha in saidas)
        offset = array('I', [0])
        origens = array('I')
        pesos = array('b')
        for linha in entradas:
            for a, sinal in linha:
                origens.append(a)
                pesos.append(sinal)
            offset.append(len(origens))
        self._csr = TeiaCompacta(array('q', range(nos)), offset, origens, pesos,
                                _transferir=True)
        self._nativo = biblioteca is not None
        if self._nativo:
            self._csr.habilitar_nativo(biblioteca)

    def estado(self, ativacoes):
        return self._csr.estado(ativacoes)

    def _propagar(self, estado, rodadas, estrategia):
        if estrategia == 'csr':
            return self._csr.propagar(estado, rodadas, nativo=self._nativo)
        ativos = {}
        for indice, byte in enumerate(estado):
            if byte:
                for posicao in range(4):
                    valor = (byte >> (2 * posicao)) & 3
                    if valor:
                        ativos[indice * 4 + posicao] = valor

        limiar = (self._csr.n + self._csr.m) // 4
        for feitas in range(rodadas):
            if estrategia == 'adaptativa':
                custo = sum(1 + len(self._saidas[no]) for no in ativos)
                if custo > limiar:
                    return self._csr.propagar(self.estado(ativos), rodadas - feitas,
                                              nativo=self._nativo)
            soma = {no: valor - 1 for no, valor in ativos.items()}
            for no, valor in ativos.items():
                for destino, sinal in self._saidas[no]:
                    soma[destino] = soma.get(destino, -1) + valor * sinal
            ativos = {no: min(3, valor) for no, valor in soma.items() if valor > 0}
        return self.estado(ativos)

    def propagar(self, estados, rodadas, *, estrategia='adaptativa', trabalhadores=1):
        """Retorna estados na ordem original. Nenhuma trajetória fica na instância."""
        if (type(rodadas) is not int or not 1 <= rodadas <= 8
                or type(trabalhadores) is not int or trabalhadores not in (1, 4)
                or estrategia not in ('esparsa', 'csr', 'adaptativa')
                or (trabalhadores != 1 and not self._nativo)):
            raise ValueError('Configuração de propagação inválida')
        estados = tuple(islice(estados, 65))
        if len(estados) > 64:
            raise ValueError('Limite de contextos')
        for estado in estados:
            self._csr._validar_estado(estado)
        if trabalhadores == 1 or len(estados) < 2:
            return tuple(self._propagar(estado, rodadas, estrategia) for estado in estados)
        with ThreadPoolExecutor(max_workers=trabalhadores) as executor:
            return tuple(executor.map(self._propagar, estados, repeat(rodadas),
                                      repeat(estrategia)))


class Teia(Base):
    """Preserva a API v67 e oferece o kernel de lotes explicitamente."""

    preparar_lote_relacional = staticmethod(LoteRelacional)
