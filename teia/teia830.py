"""Cache LRU de fotografias com invalidação por geração SQLite."""
from collections import OrderedDict

from teia690 import _validar_textos
from teia820 import RegistroComFotografia, Teia as Base


class RegistroComCache(RegistroComFotografia):
    def __init__(self, caminho=':memory:'):
        super().__init__(caminho)
        self._cache_fotos = OrderedDict()
        self._geracao_fotos = None

    def close(self):
        # A abertura das classes-base pode falhar antes de criar o cache.
        if hasattr(self, '_cache_fotos'):
            self._cache_fotos.clear()
        super().close()

    def _geracao_sqlite(self):
        externa, = self._db.execute('PRAGMA data_version').fetchone()
        return externa, self._db.total_changes

    def consultar_lote_atual(self, contexto, chaves, regras):
        _validar_textos(contexto)
        if self._db.in_transaction:
            raise ValueError('Transação aberta')
        geracao = self._geracao_sqlite()
        if geracao != self._geracao_fotos:
            self._cache_fotos.clear()
            self._geracao_fotos = geracao
        foto = self._cache_fotos.get(contexto)
        if foto is None:
            foto = self.fotografar_contexto(contexto)
            if self._geracao_sqlite() == geracao:
                self._cache_fotos[contexto] = foto
                if len(self._cache_fotos) > 4:
                    self._cache_fotos.popitem(last=False)
        else:
            self._cache_fotos.move_to_end(contexto)
        return foto.consultar_lote(chaves, regras)


class Teia(Base):
    abrir_registro_com_cache = staticmethod(RegistroComCache)
