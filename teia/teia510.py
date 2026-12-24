"""Seleção esparsa de evidências registradas por ativação relacional."""
from collections import defaultdict

from teia500 import Teia as Base


class Teia(Base):
    def selecionar_evidencias(self, sementes, *, rodadas=2, orcamento=1024,
                              limite=8):
        if not (1 <= rodadas <= 8 and 1 <= orcamento <= 8192 and 1 <= limite <= 32):
            raise ValueError('Limites de ativação inválidos')
        sementes = tuple(sementes)
        if not 1 <= len(sementes) <= 32:
            raise ValueError('Use entre 1 e 32 sementes')
        if self.db.in_transaction:
            raise ValueError('Transação aberta')
        self.db.execute('BEGIN')
        try:
            return self._selecionar_snapshot(sementes, rodadas, orcamento, limite)
        finally:
            self.db.rollback()

    def _selecionar_snapshot(self, sementes, rodadas, orcamento, limite):
        atuais = {i: 3 for nome in sementes if (i := self.id(nome)) is not None}
        restantes = orcamento
        evidencias = []
        for rodada in range(1, rodadas + 1):
            if not atuais:
                break
            parametros = tuple(sorted(atuais))
            marcas = ','.join('?' for _ in parametros)
            linhas = list(self.db.execute(f"""
                SELECT a,r,b,peso FROM fato WHERE a IN ({marcas})
                AND sinal=1 AND r IN ('influencia','inibe')
                ORDER BY a,r,b LIMIT ?
                """, (*parametros, restantes + 1)))
            if len(linhas) > restantes:
                return {'evidencias': evidencias, 'truncado': True,
                        'arestas': orcamento - restantes}
            restantes -= len(linhas)
            soma = defaultdict(int, {i: v - 1 for i, v in atuais.items()})
            for a, r, b, _ in linhas:
                soma[b] += atuais[a] if r == 'influencia' else -atuais[a]
            seguintes = {i: min(3, v) for i, v in soma.items() if v > 0}
            # Keep a fixed-width frontier for the next indexed query.
            ids = sorted(seguintes, key=lambda i: (-seguintes[i], i))
            atuais = {i: seguintes[i] for i in ids[:128]}
            destinos = set(ids[:limite])
            candidatas = sorted(
                (linha for linha in linhas if linha[2] in destinos),
                key=lambda x: (-seguintes[x[2]], -x[3], x[2], x[0], x[1]))
            evidencias = [
                {'origem': self.nome(a), 'relacao': r, 'destino': self.nome(b),
                 'ativacao': seguintes[b], 'peso': peso, 'rodada': rodada}
                for a, r, b, peso in candidatas[:limite]]
            if len(ids) > 128:
                return {'evidencias': evidencias, 'truncado': True,
                        'arestas': orcamento - restantes}
        return {'evidencias': evidencias, 'truncado': False,
                'arestas': orcamento - restantes}
