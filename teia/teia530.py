"""Formação de conceitos candidatos por atributos recorrentes."""
from collections import defaultdict
from itertools import combinations

from teia520 import Teia as Base


class Teia(Base):
    def formar_conceitos(self, *, suporte=2, max_alegacoes=4096, limite=16):
        if not (2 <= suporte <= 128 and 1 <= max_alegacoes <= 16384 and 1 <= limite <= 64):
            raise ValueError('Limites de formação inválidos')
        linhas = self.db.execute("""
            SELECT a,b,s FROM alegacao WHERE r='possui'
            ORDER BY a,r,b,s,fonte LIMIT ?
            """, (max_alegacoes + 1,)).fetchall()
        if len(linhas) > max_alegacoes:
            return {'conceitos': [], 'truncado': True}
        perfis = defaultdict(dict)
        for entidade, atributo, sinal in linhas:
            perfil = perfis[entidade]
            perfil[atributo] = perfil.get(atributo, 0) | (1 if sinal == 1 else 2)
        pares = defaultdict(list)
        truncado = False
        for entidade, perfil in perfis.items():
            atributos = [b for b, mascara in perfil.items() if mascara == 1]
            if len(atributos) > 16:
                truncado = True
                continue
            for chave in combinations(atributos, 2):
                pares[chave].append(entidade)
        conceitos = [{'atributos': par, 'suporte': len(membros), 'exemplos': membros[:8]}
                     for par, membros in pares.items() if len(membros) >= suporte]
        conceitos.sort(key=lambda c: (-c['suporte'], c['atributos']))
        return {'conceitos': conceitos[:limite], 'truncado': truncado}
