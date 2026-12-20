"""Derivação conservadora com evidência explícita sobre o marcador."""
from dataclasses import replace

from teia690 import _chave_relacional
from teia740 import Premissa, RegraDeComposicao
from teia750 import ModeloDeExcecao
from teia760 import RegistroComAlternativas, Teia as Base


class RegistroConservador(RegistroComAlternativas):
    def consultar_conservador(self, chave, modelo):
        chave = _chave_relacional(chave)
        if type(modelo) is not ModeloDeExcecao or type(modelo.regra) is not RegraDeComposicao:
            raise ValueError('Modelo inválido')
        self._db.execute('BEGIN')
        try:
            resultado = self._buscar_alternativas_snapshot(chave, modelo, exigir_negativa=True)
            if resultado.estado != 'derivada':
                return resultado
            x = resultado.prova.premissas[0].chave[3]
            k = (chave[0], x, modelo.atributo, modelo.valor)
            id_, fonte = self._db.execute("""
                SELECT id,fonte FROM observacao69
                WHERE c=? AND a=? AND r=? AND b=? AND ativa=1 AND sinal=-1
                ORDER BY id LIMIT 1
            """, k).fetchone()
            return replace(resultado, marcador=Premissa(k, id_, fonte))
        finally:
            self._db.rollback()


class Teia(Base):
    abrir_registro_conservador = staticmethod(RegistroConservador)
