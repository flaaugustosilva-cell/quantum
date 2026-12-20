"""Contexto adaptativo com escalonamento de propagação esparsa para CSR."""
from heapq import nlargest
from pathlib import Path

from teia610 import Teia as Base


class Teia(Base):
    def limpar_contexto(self):
        super().limpar_contexto()
        self._marca62 = None
        self._estado62 = None
        self._grafo62 = None
        self._biblioteca62 = None
        self._aproximada62 = False
        self._pendente62 = None

    def pesquisar_contexto(self, pergunta, *, persistir=True, rodadas=2, limite=8,
                           max_arestas=16384, compactar=True, biblioteca=None,
                           trabalhadores=1, aproximar=False):
        """A semântica é avaliada sempre. O estado associado tem qualidade explícita."""
        if (any(type(v) is not bool for v in (persistir, compactar, aproximar))
                or any(type(v) is not int for v in (rodadas, limite, max_arestas, trabalhadores))
                or not (1 <= rodadas <= 8 and 1 <= limite <= 32
                        and 1 <= max_arestas <= 65536 and 1 <= trabalhadores <= 8)
                or (biblioteca is None and trabalhadores != 1)):
            raise ValueError('Limites inválidos')
        if self.db.in_transaction:
            raise ValueError('Transação aberta')
        biblioteca = str(Path(biblioteca).resolve()) if biblioteca is not None else None
        marca = self._marca_contexto61()
        if self._marca62 != marca:
            self._estado62 = self._grafo62 = self._pendente62 = None
            self._biblioteca62 = None
            self._aproximada62 = False
            self._marca62 = marca
        grafo = self._grafo62
        antes = self._estado62 if persistir else None
        pendente = self._pendente62 if persistir else None
        aproximada = persistir and self._aproximada62

        self.db.execute('BEGIN')
        try:
            semantica, sementes = self._avaliar_sementes61(pergunta)
            chave = (frozenset(sementes), rodadas)
            contexto, estado = [], antes
            feitas = examinadas = 0
            motor, motivo = None, None
            qualidade = 'aproximado' if aproximada else 'exato'
            if sementes and pendente is not None and pendente != chave:
                qualidade, motivo = 'interrompido', 'trajetória pendente'
            elif sementes and aproximada and not aproximar:
                qualidade, motivo = 'interrompido', 'histórico aproximado'
            elif sementes:
                if grafo is None or not compactar:
                    inicial = dict(self._itens62(antes, grafo))
                    inicial.update(dict.fromkeys(sementes, 3))
                    estado, feitas, examinadas = self._propagar_esparso(
                        inicial, rodadas, max_arestas)
                    motor = 'esparso'
                    if feitas < rodadas and compactar:
                        grafo = self._compactar62()
                if grafo is not None and compactar:
                    if biblioteca is not None and (grafo is not self._grafo62
                                                    or self._biblioteca62 != biblioteca):
                        grafo.habilitar_nativo(biblioteca)
                    inicial_preenchido = bytearray(grafo.tamanho)
                    if isinstance(antes, bytes):
                        inicial_preenchido[:] = antes
                    elif antes:
                        for no, v in antes.items():
                            i = grafo.indice(no)
                            inicial_preenchido[i // 4] |= v << (2 * (i % 4))
                    for no in sementes:
                        i = grafo.indice(no)
                        inicial_preenchido[i // 4] |= 3 << (2 * (i % 4))
                    estado = grafo.propagar(bytes(inicial_preenchido), rodadas, trabalhadores,
                                            nativo=biblioteca is not None)
                    feitas, motor = rodadas, 'csr'
                if feitas != rodadas:
                    qualidade = 'aproximado' if aproximar and feitas else 'interrompido'
                    motivo = 'orçamento de propagação'
                if qualidade != 'interrompido':
                    melhores = self._ranquear62(estado, grafo, sementes, limite)
                    contexto = [{'conceito': self.nome(no), 'ativacao': v} for v, no in melhores]
        finally:
            self.db.rollback()
        if self._marca_contexto61() != marca:
            self.limpar_contexto()
            raise ValueError('Base modificada durante consulta; tente novamente')

        if grafo is not self._grafo62:
            self._grafo62 = grafo
            self._biblioteca62 = biblioteca
        elif grafo is not None and motor == 'csr' and biblioteca is not None:
            self._biblioteca62 = biblioteca
        if persistir and sementes:
            if qualidade != 'interrompido':
                self._estado62 = estado
                self._aproximada62 = qualidade == 'aproximado'
                self._pendente62 = None
            elif self._pendente62 is None:
                self._pendente62 = chave
        return {'semantica': semantica, 'contexto': contexto, 'qualidade_contexto': qualidade,
                'truncado': qualidade == 'interrompido', 'motivo': motivo, 'motor': motor,
                'rodadas_concluidas': feitas, 'arestas_esparsas': examinadas}

    def _compactar62(self):
        # Bound the snapshot before allocating CSR or invoking a sort.
        n, m = 131072, 1000000
        nos = self.db.execute('SELECT count(*) FROM (SELECT 1 FROM conceito LIMIT ?)',
                               (n + 1,)).fetchone()[0]
        if nos > n:
            return None
        arestas = self.db.execute("""
            SELECT count(*) FROM (SELECT 1 FROM fato
            WHERE r IN ('influencia','inibe') AND sinal=1 LIMIT ?)
            """, (m + 1,)).fetchone()[0]
        if arestas > m:
            return None
        return self._compacta_snapshot(n, m)

    @staticmethod
    def _itens62(estado, grafo):
        if not isinstance(estado, bytes):
            yield from (estado or {}).items()
        else:
            for j, byte in enumerate(estado):
                if byte:
                    for i in range(j * 4, min(j * 4 + 4, grafo.n)):
                        valor = (byte >> (2 * (i % 4))) & 3
                        if valor:
                            yield grafo._ids[i], valor

    def _ranquear62(self, estado, grafo, sementes, limite):
        if not isinstance(estado, bytes):
            return nlargest(limite, ((v, i) for i, v in estado.items() if i not in sementes))
        # Packed states follow the ascending ID order. Traverse high scores and IDs first.
        melhores = []
        for nivel in (3, 2, 1):
            for j in range(len(estado) - 1, -1, -1):
                byte = estado[j]
                if not byte:
                    continue
                for i in range(min(j * 4 + 3, grafo.n - 1), j * 4 - 1, -1):
                    if ((byte >> (2 * (i % 4))) & 3) == nivel:
                        no = grafo._ids[i]
                        if no not in sementes:
                            melhores.append((nivel, no))
                            if len(melhores) == limite:
                                return melhores
        return melhores
