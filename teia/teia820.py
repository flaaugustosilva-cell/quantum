"""Fotografia destacada de um contexto para lotes de inferência."""
from dataclasses import dataclass
from itertools import islice
from types import MappingProxyType

from teia690 import _chave_relacional, _validar_textos
from teia740 import Derivacao, Prova, Premissa, RegraDeComposicao, LIMITE_INTERMEDIARIOS, LIMITE_REGRAS
from teia810 import RegistroIndexado, Teia as Base


@dataclass(frozen=True)
class FotografiaContextual:
    contexto: str
    _estados: MappingProxyType
    _saidas: MappingProxyType

    def consultar_lote(self, chaves, regras):
        chaves = tuple(islice(chaves, 129))
        regras = tuple(islice(regras, LIMITE_REGRAS + 1))
        if (len(chaves) > 128 or len(regras) > LIMITE_REGRAS
                or any(type(r) is not RegraDeComposicao for r in regras)):
            raise ValueError('Limite de consultas ou regras')
        chaves = tuple(_chave_relacional(k) for k in chaves)
        if any(k[0] != self.contexto for k in chaves):
            raise ValueError('Chave alheia à fotografia')
        return tuple(self._derivar(k, regras) for k in chaves)

    def _derivar(self, chave, regras):
        c, a, r, b = chave
        estado, _ = self._estados.get((a, r, b), (0, None))
        if estado:
            return Derivacao(('', 'sustentada', 'refutada', 'contraditória')[estado])
        limite = False
        for regra in regras:
            if regra.conclusao != r:
                continue
            prefixo = self._saidas.get((a, regra.primeira), ())
            limite |= len(prefixo) > LIMITE_INTERMEDIARIOS
            for x in prefixo[:LIMITE_INTERMEDIARIOS]:
                k2 = (x, regra.segunda, b)
                sinal, premissa = self._estados.get(k2, (0, None))
                if sinal == 1:
                    p1 = self._estados[a, regra.primeira, x][1]
                    prova = Prova(regra, (Premissa((c, a, regra.primeira, x), *p1),
                                          Premissa((c, *k2), *premissa)))
                    return Derivacao('derivada', prova)
        return Derivacao('limite' if limite else 'desconhecida')


class RegistroComFotografia(RegistroIndexado):
    def fotografar_contexto(self, contexto):
        _validar_textos(contexto)
        estados, saidas = {}, {}
        cursor = self._db.execute("""
            SELECT p.a,p.r,p.b,p.pos,p.neg,o.id,o.fonte
            FROM apoio69 p LEFT JOIN observacao69 o ON o.id=(
                SELECT t.id FROM observacao69 t
                WHERE p.pos>0 AND p.neg=0 AND t.c=p.c AND t.a=p.a AND t.r=p.r AND t.b=p.b
                    AND t.ativa=1 AND t.sinal=1 ORDER BY t.id LIMIT 1
            )
            WHERE p.c=? AND (p.pos>0 OR p.neg>0)
            ORDER BY p.a,p.r,p.b LIMIT 65537
        """, (contexto,))
        try:
            for a, r, b, pos, neg, id_, fonte in cursor:
                if len(estados) == 65536:
                    raise ValueError('Limite de chaves da fotografia')
                estado = int(pos > 0) + 2 * int(neg > 0)
                estados[a, r, b] = estado, (id_, fonte) if estado == 1 else None
                if estado == 1:
                    prefixo = saidas.setdefault((a, r), [])
                    if len(prefixo) <= LIMITE_INTERMEDIARIOS:
                        prefixo.append(b)
        finally:
            cursor.close()
        return FotografiaContextual(contexto, MappingProxyType(estados),
                                     MappingProxyType({k: tuple(v) for k, v in saidas.items()}))


class Teia(Base):
    abrir_registro_com_fotografia = staticmethod(RegistroComFotografia)
