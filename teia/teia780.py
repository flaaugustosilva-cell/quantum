"""Ajuste de múltiplos marcadores de exceção com cobertura marginal."""
from dataclasses import dataclass

from teia690 import _chave_relacional, _validar_textos
from teia740 import LIMITE_INTERMEDIARIOS, Prova, RegraDeComposicao
from teia750 import LeituraComExcecao
from teia770 import RegistroConservador, Teia as Base


@dataclass(frozen=True)
class ModeloMultimarcador:
    regra: RegraDeComposicao
    atributo: str
    valores: tuple[str, ...]
    suportes: tuple[tuple[tuple[str, str, str, str], ...], ...]


class RegistroMultimarcador(RegistroConservador):
    def ajustar_marcadores(self, regra, atributo, exemplos):
        suportes = self._suportes_excecao(regra, atributo, exemplos)
        entidades = {v: {x for _, x in suporte} for v, suporte in suportes.items()}
        descobertos = set().union(*entidades.values())
        selecionados = []
        for _ in range(4):
            if not entidades:
                break
            valor = min(entidades, key=lambda v: (-len(entidades[v] & descobertos), v))
            novos = entidades.pop(valor) & descobertos
            if len(novos) < 2:
                break
            descobertos.difference_update(novos)
            selecionados.append(valor)
        return ModeloMultimarcador(regra, atributo, tuple(selecionados),
                                  tuple(tuple(sorted(k for k, _ in suportes[v]))
                                        for v in selecionados))

    def consultar_marcadores(self, chave, modelo):
        chave = _chave_relacional(chave)
        if (type(modelo) is not ModeloMultimarcador or type(modelo.regra) is not RegraDeComposicao
                or type(modelo.valores) is not tuple or len(modelo.valores) > 4):
            raise ValueError('Modelo inválido')
        _validar_textos(modelo.atributo, *modelo.valores)
        self._db.execute('BEGIN')
        try:
            return self._marcadores_snapshot(chave, modelo)
        finally:
            self._db.rollback()

    def _marcadores_snapshot(self, chave, modelo):
        regra = modelo.regra
        resultado = self._derivar_snapshot(chave, (regra,))
        if resultado.prova is None or not modelo.valores:
            return LeituraComExcecao(resultado.estado, resultado.prova)
        c, a, _, b = chave
        primeiro = resultado.prova.premissas[0].chave[3]
        for valor in modelo.valores:
            k = (c, primeiro, modelo.atributo, valor)
            apoio = self.consultar(k)
            if apoio.favoraveis:
                break
        else:
            return LeituraComExcecao(resultado.estado, resultado.prova)

        valores = ','.join('?' for _ in modelo.valores)
        escolhido, truncado = self._db.execute(f"""
            WITH candidatos AS (
                SELECT b FROM apoio69 WHERE c=? AND a=? AND r=? AND pos>0 AND neg=0
                ORDER BY b LIMIT ?
            ), prefixo AS (
                SELECT b FROM candidatos ORDER BY b LIMIT ?
            )
            SELECT (
                SELECT p.b FROM prefixo p
                JOIN apoio69 s ON s.c=? AND s.a=p.b AND s.r=? AND s.b=? AND s.pos>0 AND s.neg=0
                WHERE NOT EXISTS (
                    SELECT 1 FROM apoio69 m WHERE m.c=s.c AND m.a=p.b AND m.r=?
                    AND m.b IN ({valores}) AND m.pos>0
                ) ORDER BY p.b LIMIT 1
            ), (SELECT count(*) FROM candidatos)>?
        """, (c, a, regra.primeira, LIMITE_INTERMEDIARIOS + 1, LIMITE_INTERMEDIARIOS,
              c, regra.segunda, b, modelo.atributo, *modelo.valores,
              LIMITE_INTERMEDIARIOS)).fetchone()
        if escolhido is not None:
            prova = Prova(regra, (self._testemunha((c, a, regra.primeira, escolhido)),
                                  self._testemunha((c, escolhido, regra.segunda, b))))
            return LeituraComExcecao('derivada', prova)
        if truncado:
            return LeituraComExcecao('limite')
        estado = 'marcador_contraditorio' if apoio.contrarias else 'abstencao_excecao'
        return LeituraComExcecao(estado, resultado.prova, self._testemunha(k))


class Teia(Base):
    abrir_registro_multimarcador = staticmethod(RegistroMultimarcador)
