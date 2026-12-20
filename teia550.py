"""Analogia por papéis relacionais tipados e refinamento síncrono."""
from collections import defaultdict

from teia30 import REL, normal
from teia540 import Teia as Base


class Teia(Base):
    def transferir_conhecimento(self, origem, destino, *, ancoras, transferiveis,
                                rodadas=2):
        return self._transferencia_estrutural(
            origem, destino, ancoras=ancoras, transferiveis=transferiveis, rodadas=rodadas)

    def _transferencia_estrutural(self, origem, destino, *, ancoras, transferiveis,
                                  rodadas, papeis=None):
        a, b = (tuple(dict.fromkeys(map(normal, grupo))) for grupo in (origem, destino))
        ancoras, transferiveis = set(ancoras), set(transferiveis)
        if (not a or not b or len(a) > 64 or len(b) > 64 or set(a) & set(b)
                or not ancoras or not transferiveis or ancoras & transferiveis
                or (ancoras | transferiveis) - REL.keys() or not 1 <= rodadas <= 4):
            raise ValueError('Domínios ou relações inválidos')
        if self.db.in_transaction:
            raise ValueError('Transação aberta')
        self.db.execute('BEGIN')
        try:
            nomes = {}
            grupos = []
            for grupo in (a, b):
                ids = [self.id(nome) for nome in grupo]
                if None in ids or len(set(ids)) != len(ids) or set(ids) & nomes.keys():
                    raise ValueError('Entidades desconhecidas ou sobrepostas')
                nomes.update(zip(ids, grupo))
                grupos.append(ids)
            tabelas = []
            for ids in grupos:
                marcas = ','.join('?' for _ in ids)
                tabelas.append(self.db.execute(f"""
                    SELECT a,r,b,sinal FROM fato WHERE a IN ({marcas}) AND b IN ({marcas})
                    ORDER BY a,r,b LIMIT 4097
                """, (*ids, *ids)).fetchall())
                if len(tabelas[-1]) > 4096:
                    raise ValueError('Limite de relações por domínio')
        finally:
            self.db.rollback()
        vizinhos = defaultdict(list)
        for linhas in tabelas:
            for i, r, j, s in linhas:
                if r in ancoras:
                    vizinhos[i].append(('saída', r, s, j))
                    vizinhos[j].append(('entrada', r, s, i))
        cores = ({no: papeis.get(nome) for no, nome in nomes.items()}
                 if papeis else dict.fromkeys(nomes, 0))
        for _ in range(rodadas):
            internadas = {}
            novas = {}
            for no in nomes:
                assinatura = (cores[no], tuple(sorted(
                    (direcao, r, s, cores[j]) for direcao, r, s, j in vizinhos[no])))
                novas[no] = internadas.setdefault(assinatura, len(internadas))
            cores = novas

        indices = []
        for grupo in grupos:
            indice = defaultdict(list)
            for no in grupo:
                if vizinhos[no]:
                    indice[cores[no]].append(no)
            indices.append(indice)
        mapa = {ids[0]: indices[1][cor][0] for cor, ids in indices[0].items()
                if len(ids) == len(indices[1].get(cor, ())) == 1}
        existentes = {(i, r, j) for i, r, j, _ in tabelas[1]}
        propostas = [
            {'proposicao': (nomes[mapa[i]], r, nomes[mapa[j]], s),
             'origem': (nomes[i], r, nomes[j], s)}
            for i, r, j, s in tabelas[0]
            if r in transferiveis and i in mapa and j in mapa
            and (mapa[i], r, mapa[j]) not in existentes
        ]
        return {'mapa': {nomes[i]: nomes[j] for i, j in mapa.items()},
                'propostas': propostas}
