"""Busca contextual de outra prova quando a primeira está bloqueada."""
from teia690 import _chave_relacional
from teia740 import LIMITE_INTERMEDIARIOS, Prova, RegraDeComposicao
from teia750 import LeituraComExcecao, ModeloDeExcecao, RegistroComExcecao, Teia as Base


class RegistroComAlternativas(RegistroComExcecao):
    def consultar_alternativas(self, chave, modelo):
        chave = _chave_relacional(chave)
        if type(modelo) is not ModeloDeExcecao or type(modelo.regra) is not RegraDeComposicao:
            raise ValueError('Modelo inválido')
        self._db.execute('BEGIN')
        try:
            return self._buscar_alternativas_snapshot(chave, modelo)
        finally:
            self._db.rollback()

    def _buscar_alternativas_snapshot(self, chave, modelo, *, exigir_negativa=False):
        regra = modelo.regra
        resultado = self._derivar_snapshot(chave, (regra,))
        prova = resultado.prova
        if prova is None:
            return LeituraComExcecao(resultado.estado, prova)
        if modelo.valor is None:
            return LeituraComExcecao('abstencao_sem_modelo' if exigir_negativa else resultado.estado, prova)
        c, a, _, b = chave
        x = prova.premissas[0].chave[3]
        marcador = (c, x, modelo.atributo, modelo.valor)
        apoio = self.consultar(marcador)
        if not apoio.favoraveis and (not exigir_negativa or apoio.contrarias):
            return LeituraComExcecao(resultado.estado, prova)
        escolhido, fora_do_prefixo = self._db.execute("""
            WITH candidatos AS (
                SELECT b FROM apoio69 WHERE c=? AND a=? AND r=? AND pos>0 AND neg=0
                ORDER BY b LIMIT ?
            ), prefixo AS (
                SELECT b FROM candidatos ORDER BY b LIMIT ?
            )
            SELECT (
                SELECT p.b FROM prefixo p
                JOIN apoio69 s ON s.c=? AND s.a=p.b AND s.r=? AND s.b=?
                    AND s.pos>0 AND s.neg=0
                LEFT JOIN apoio69 m ON m.c=s.c AND m.a=p.b AND m.r=? AND m.b=?
                WHERE coalesce(m.pos,0)=0 AND (?=0 OR m.neg>0) ORDER BY p.b LIMIT 1
            ), (SELECT count(*) FROM candidatos)>?
        """, (c, a, regra.primeira, LIMITE_INTERMEDIARIOS + 1, LIMITE_INTERMEDIARIOS,
              c, regra.segunda, b, modelo.atributo, modelo.valor, int(exigir_negativa), LIMITE_INTERMEDIARIOS)).fetchone()
        if escolhido is not None:
            alternativa = Prova(regra, (
                self._testemunha((c, a, regra.primeira, escolhido)),
                self._testemunha((c, escolhido, regra.segunda, b)),
            ))
            return LeituraComExcecao('derivada', alternativa)
        if fora_do_prefixo:
            return LeituraComExcecao('limite')
        if not apoio.favoraveis:
            return LeituraComExcecao('abstencao_marcador_ausente', prova)
        estado = 'marcador_contraditorio' if apoio.contrarias else 'abstencao_excecao'
        return LeituraComExcecao(estado, prova, self._testemunha(marcador))


class Teia(Base):
    abrir_registro_com_alternativas = staticmethod(RegistroComAlternativas)
