"""Índice opt-in para fronteiras de premissas elegíveis."""
from itertools import islice

from teia690 import _chave_relacional
from teia740 import Derivacao, Prova, RegraDeComposicao, LIMITE_INTERMEDIARIOS, LIMITE_REGRAS
from teia800 import RegistroIntegrado, Teia as Base


class RegistroIndexado(RegistroIntegrado):
    def __init__(self, caminho=':memory:'):
        super().__init__(caminho)
        try:
            self._db.execute("""
                CREATE INDEX IF NOT EXISTS premissas_elegiveis81
                ON apoio69 (c,a,r,b) WHERE pos>0 AND neg=0
            """)
        except BaseException:
            self.close()
            raise


    def consultar_derivacao_indexada(self, chave, regras):
        c, a, relacao, b = _chave_relacional(chave)
        regras = tuple(islice(regras, LIMITE_REGRAS + 1))
        if len(regras) > LIMITE_REGRAS or any(type(r) is not RegraDeComposicao for r in regras):
            raise ValueError('Limite ou tipo de regra inválido')
        self._db.execute('BEGIN')
        try:
            return self._derivar_indexada_snapshot((c, a, relacao, b), regras)
        finally:
            self._db.rollback()

    def _derivar_indexada_snapshot(self, chave, regras):
        c, a, relacao, b = chave
        direto = self.consultar((c, a, relacao, b))
        if direto.favoraveis or direto.contrarias:
            return Derivacao(direto.estado)
        truncado = False
        for regra in regras:
            if regra.conclusao != relacao:
                continue
            x, limite = self._db.execute("""
                WITH candidatos AS (
                    SELECT b FROM apoio69 INDEXED BY premissas_elegiveis81
                    WHERE c=? AND a=? AND r=? AND pos>0 AND neg=0 ORDER BY b LIMIT ?
                ), prefixo AS (
                    SELECT b FROM candidatos ORDER BY b LIMIT ?
                )
                SELECT (
                    SELECT p.b FROM prefixo p
                    JOIN apoio69 s ON s.c=? AND s.a=p.b AND s.r=? AND s.b=?
                    AND s.pos>0 AND s.neg=0 ORDER BY p.b LIMIT 1
                ), (SELECT count(*) FROM candidatos)>?
            """, (c, a, regra.primeira, LIMITE_INTERMEDIARIOS + 1, LIMITE_INTERMEDIARIOS,
                  c, regra.segunda, b, LIMITE_INTERMEDIARIOS)).fetchone()
            if x is not None:
                prova = Prova(regra, (self._testemunha((c, a, regra.primeira, x)),
                                      self._testemunha((c, x, regra.segunda, b))))
                return Derivacao('derivada', prova)
            truncado |= bool(limite)
        return Derivacao('limite' if truncado else 'desconhecida')


class Teia(Base):
    abrir_registro_indexado = staticmethod(RegistroIndexado)
