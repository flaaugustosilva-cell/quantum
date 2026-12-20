"""Aprendizagem supervisionada de um marcador de abstenção contextual."""
from collections import defaultdict
from dataclasses import dataclass
from itertools import islice

from teia690 import _chave_relacional, _validar_textos
from teia740 import Premissa, Prova, RegraDeComposicao, RegistroComDerivacao, Teia as Base


@dataclass(frozen=True)
class ModeloDeExcecao:
    regra: RegraDeComposicao
    atributo: str
    valor: str | None
    suporte: tuple[tuple[str, str, str, str], ...]


@dataclass(frozen=True)
class LeituraComExcecao:
    estado: str
    prova: Prova | None = None
    marcador: Premissa | None = None


class RegistroComExcecao(RegistroComDerivacao):
    def ajustar_excecao(self, regra, atributo, exemplos):
        """Recebe pares (chave, rótulo bool) para uma única regra autorizada."""
        elegiveis = self._suportes_excecao(regra, atributo, exemplos)
        if not elegiveis:
            return ModeloDeExcecao(regra, atributo, None, ())
        valor = min(elegiveis, key=lambda v: (-len({x for _, x in elegiveis[v]}), v))
        return ModeloDeExcecao(regra, atributo, valor, tuple(sorted(k for k, _ in elegiveis[valor])))

    def _suportes_excecao(self, regra, atributo, exemplos):
        if type(regra) is not RegraDeComposicao:
            raise ValueError('Regra inválida')
        _validar_textos(atributo)
        exemplos = tuple(islice(exemplos, 129))
        if not 1 <= len(exemplos) <= 128:
            raise ValueError('Limite de exemplos')
        rotulos = {}
        for chave, positiva in exemplos:
            chave = _chave_relacional(chave)
            if chave in rotulos or type(positiva) is not bool or chave[2] != regra.conclusao:
                raise ValueError('Exemplo inválido ou duplicado')
            rotulos[chave] = positiva

        positivos = set()
        valores_positivos = set()
        negativos = defaultdict(list)
        self._db.execute('BEGIN')
        try:
            for chave, positiva in rotulos.items():
                leitura = self._derivar_snapshot(chave, (regra,))
                if leitura.prova is None:
                    raise ValueError('Exemplo sem prova da regra')
                contexto = chave[0]
                intermediario = leitura.prova.premissas[0].chave[3]
                valores = self._db.execute("""
                    SELECT b FROM apoio69 WHERE c=? AND a=? AND r=? AND pos>0 AND neg=0
                    ORDER BY b LIMIT 33
                """, (contexto, intermediario, atributo)).fetchall()
                if len(valores) > 32:
                    raise ValueError('Limite de atributos no exemplo')
                if positiva:
                    positivos.add((contexto, intermediario))
                    valores_positivos.update(v for v, in valores)
                else:
                    for valor, in valores:
                        negativos[valor].append((chave, intermediario))
        finally:
            self._db.rollback()

        elegiveis = {}
        if len({x for _, x in positivos}) >= 3 and len({c for c, _ in positivos}) >= 2:
            for valor, suporte in negativos.items():
                distintos = len({x for _, x in suporte})
                if valor not in valores_positivos and distintos >= 3 and len({k[0] for k, _ in suporte}) >= 2:
                    elegiveis[valor] = suporte
        return elegiveis

    def consultar_com_excecao(self, chave, modelo):
        """Consulta a regra ajustada sobre uma fotografia dos fatos e marcadores."""
        chave = _chave_relacional(chave)
        if type(modelo) is not ModeloDeExcecao or type(modelo.regra) is not RegraDeComposicao:
            raise ValueError('Modelo inválido')
        self._db.execute('BEGIN')
        try:
            resultado = self._derivar_snapshot(chave, (modelo.regra,))
            if resultado.prova is not None and modelo.valor is not None:
                intermediario = resultado.prova.premissas[0].chave[3]
                marcador = (chave[0], intermediario, modelo.atributo, modelo.valor)
                apoio = self.consultar(marcador)
                if apoio.favoraveis:
                    estado = 'marcador_contraditorio' if apoio.contrarias else 'abstencao_excecao'
                    return LeituraComExcecao(estado, resultado.prova, self._testemunha(marcador))
            return LeituraComExcecao(resultado.estado, resultado.prova)
        finally:
            self._db.rollback()


class Teia(Base):
    abrir_registro_com_excecao = staticmethod(RegistroComExcecao)
