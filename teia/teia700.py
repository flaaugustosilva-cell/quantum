"""Composição explícita de evidência histórica, apoio contextual e ativação."""
from dataclasses import dataclass
from itertools import islice

from teia690 import Apoio, Teia as Base, _chave_relacional


@dataclass(frozen=True)
class LeituraComposta:
    chave: tuple[str, str, str, str]
    historico: tuple[str, tuple[tuple[int, str], ...]]
    apoio: Apoio
    ativacao: bytes


class SessaoComposta:
    """Reutiliza os três componentes fornecidos, cuja vida útil cabe ao chamador."""

    def __init__(self, arquivo, grafo, registro):
        self._arquivo = arquivo
        self._grafo = grafo
        self._registro = registro

    def consultar(self, itens, *, rodadas=2, trabalhadores=1):
        """Cada item associa uma chave contextual ao estado explícito de ativação."""
        itens = tuple(islice(itens, 65))
        if len(itens) > 64:
            raise ValueError('Limite de contextos')
        chaves = tuple(_chave_relacional(chave) for chave, _ in itens)
        historicos = tuple(self._arquivo.consultar(*chave[1:]) for chave in chaves)
        conexao = self._registro._db
        conexao.execute('BEGIN')
        try:
            apoios = tuple(self._registro.consultar(chave) for chave in chaves)
        finally:
            conexao.rollback()
        estados = self._grafo.propagar((estado for _, estado in itens), rodadas,
                                      trabalhadores=trabalhadores)
        return tuple(LeituraComposta(*valores)
                     for valores in zip(chaves, historicos, apoios, estados, strict=True))


class Teia(Base):
    preparar_sessao_composta = staticmethod(SessaoComposta)
