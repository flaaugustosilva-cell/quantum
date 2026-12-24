"""Decisão experimental com diagnóstico, sonda proposta e prova."""
from dataclasses import dataclass
from itertools import islice

from teia690 import _chave_relacional
from teia740 import Prova, RegraDeComposicao
from teia880 import Diagnostico, Hipotese, RegistroComHipoteses
from teia890 import SondaProposta, Teia as Base, selecionar_sonda


@dataclass(frozen=True)
class DecisaoContextual:
    estado: str
    diagnosticos: tuple[Diagnostico, ...] = ()
    sonda: SondaProposta | None = None
    prova: Prova | None = None


class RegistroDeliberativo(RegistroComHipoteses):
    def decidir(self, chave, alternativas, atribuicoes, sondas=()):
        chave = _chave_relacional(chave)
        alternativas = tuple(islice(alternativas, 17))
        atribuicoes = tuple(islice(atribuicoes, 129))
        sondas = tuple(islice(sondas, 129))
        if not 1 <= len(alternativas) <= 16 or len(atribuicoes) > 128 or len(sondas) > 128:
            raise ValueError('Limite de alternativas, fontes ou sondas')
        hipoteses, regras = zip(*alternativas, strict=True)
        if (any(type(h) is not Hipotese or h.previsoes[0][0][0] != chave[0] for h in hipoteses)
                or len({h.nome for h in hipoteses}) != len(hipoteses)
                or any(type(r) is not RegraDeComposicao or r.conclusao != chave[2] for r in regras)):
            raise ValueError('Alternativa inválida')
        if any(_chave_relacional(k)[0] != chave[0] for k, _ in sondas):
            raise ValueError('Sonda de outro contexto')
        self._db.execute('BEGIN')
        try:
            direto = self.consultar(chave)
            if direto.favoraveis or direto.contrarias:
                return DecisaoContextual(direto.estado)
            chaves = dict.fromkeys(k for h in hipoteses for k, _ in h.previsoes)
            diagnosticos = self._diagnosticar_snapshot(hipoteses, atribuicoes, chaves)
            possiveis = [(h, r, d) for h, r, d in zip(hipoteses, regras, diagnosticos, strict=True)
                         if d.estado != 'contradita']
            if not possiveis:
                return DecisaoContextual('sem_hipotese', diagnosticos)
            if len(possiveis) > 1:
                sonda = selecionar_sonda((h for h, _, _ in possiveis), sondas)
                return DecisaoContextual('ambigua', diagnosticos, sonda)
            _, regra, d = possiveis[0]
            if d.estado != 'sustentada':
                return DecisaoContextual('insuficiente', diagnosticos)
            conclusao = self._derivar_indexada_snapshot(chave, (regra,))
            return DecisaoContextual(conclusao.estado, diagnosticos, prova=conclusao.prova)
        finally:
            self._db.rollback()


class Teia(Base):
    abrir_registro_deliberativo = staticmethod(RegistroDeliberativo)
