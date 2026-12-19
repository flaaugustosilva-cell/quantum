"""Alinhamento fraco de conectores com alegações de outras fontes."""
import re
from collections import defaultdict

from teia410 import frase_nova
from teia510 import Teia as Base


class Teia(Base):
    def induzir_conectores(self, texto, fonte, *, minimo=2):
        if not fonte.strip() or len(fonte) > 256 or len(texto) > 16000 or not 2 <= minimo <= 32:
            raise ValueError('Entrada inválida')
        if self.db.in_transaction:
            raise ValueError('Transação aberta')
        votos = defaultdict(lambda: defaultdict(set))
        recusadas = 0
        self.db.execute('BEGIN')
        try:
            for trecho in re.split(r'[;\n]+|(?<=\.)\s+', texto):
                if not trecho.strip():
                    continue
                try:
                    a, v, b = frase_nova(trecho)
                except ValueError:
                    recusadas += 1
                    continue
                linhas = self.db.execute("""
                    SELECT DISTINCT r,s FROM alegacao
                    WHERE a=? AND b=? AND fonte<>? ORDER BY r,s LIMIT 2
                    """, (a, b, fonte)).fetchall()
                if len(linhas) != 1 or linhas[0][1] != 1:
                    recusadas += 1
                    # A contested pair is evidence against committing to a mapping.
                    if linhas:
                        votos[v][None].add((a, b))
                    continue
                votos[v][linhas[0][0]].add((a, b))
        finally:
            self.db.rollback()
        propostas = {}
        for verbo, relacoes in sorted(votos.items()):
            if len(relacoes) != 1 or None in relacoes:
                continue
            relacao, pares = next(iter(relacoes.items()))
            if min(len({a for a, _ in pares}), len({b for _, b in pares})) >= minimo:
                propostas[verbo] = {'relacao': relacao, 'pares': sorted(pares)}
        return {'propostas': propostas, 'recusadas': recusadas}
