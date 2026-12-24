"""Seleção entre lote SQL e fotografia por consultas amortizadas."""
from collections import OrderedDict
from itertools import islice

from teia690 import _chave_relacional, _validar_textos
from teia740 import LIMITE_REGRAS, RegraDeComposicao
from teia830 import RegistroComCache, Teia as Base


class RegistroAdaptativo(RegistroComCache):
    def __init__(self, caminho=':memory:'):
        super().__init__(caminho)
        self._geracao_demanda = None
        self._demanda = OrderedDict()

    def _validar_lote(self, contexto, chaves, regras):
        if self._db.in_transaction:
            raise ValueError('Transação aberta')
        _validar_textos(contexto)
        chaves = tuple(islice(chaves, 129))
        regras = tuple(islice(regras, LIMITE_REGRAS + 1))
        if (len(chaves) > 128 or len(regras) > LIMITE_REGRAS
                or any(type(r) is not RegraDeComposicao for r in regras)):
            raise ValueError('Limite de consultas ou regras')
        chaves = tuple(_chave_relacional(k) for k in chaves)
        if any(k[0] != contexto for k in chaves):
            raise ValueError('Chave alheia ao contexto')
        return chaves, regras

    def _lote_sql_snapshot(self, chaves, regras):
        self._db.execute('BEGIN')
        try:
            return tuple(self._derivar_indexada_snapshot(k, regras) for k in chaves)
        finally:
            self._db.rollback()

    def consultar_lote_sql(self, contexto, chaves, regras):
        return self._lote_sql_snapshot(*self._validar_lote(contexto, chaves, regras))

    def consultar_lote_adaptativo(self, contexto, chaves, regras):
        chaves, regras = self._validar_lote(contexto, chaves, regras)
        if not chaves:
            return ()
        geracao = self._geracao_sqlite()
        if geracao != self._geracao_demanda:
            self._demanda.clear()
            self._geracao_demanda = geracao
        acumulado = self._demanda.get(contexto, 0)
        if acumulado is not None and acumulado >= 256:
            try:
                resultado = self.consultar_lote_atual(contexto, chaves, regras)
            except ValueError as erro:
                if erro.args != ('Limite de chaves da fotografia',):
                    raise
                acumulado = None
                resultado = self._lote_sql_snapshot(chaves, regras)
        else:
            resultado = self._lote_sql_snapshot(chaves, regras)
        self._demanda[contexto] = None if acumulado is None else min(256, acumulado + len(chaves))
        self._demanda.move_to_end(contexto)
        if len(self._demanda) > 8:
            self._demanda.popitem(last=False)
        return resultado


class Teia(Base):
    abrir_registro_adaptativo = staticmethod(RegistroAdaptativo)
