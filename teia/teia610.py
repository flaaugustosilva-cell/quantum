"""Ativação esparsa exata com contexto opcional e orçamento explícito."""
from collections import defaultdict
from heapq import nlargest

from teia600 import Teia as Base


class Teia(Base):
    def limpar_contexto(self):
        super().limpar_contexto()
        self._estado61 = {}
        self._marca61 = None
        self._sessao61_interrompida = None

    def _marca_contexto61(self):
        return self.db.total_changes, self.db.execute('PRAGMA data_version').fetchone()[0]

    def pesquisar_contexto(self, pergunta, *, persistir=True, rodadas=2, limite=8,
                           max_arestas=16384):
        """Classificação de nós com a mesma dinâmica e desempate da v50."""
        if (type(persistir) is not bool
                or any(type(v) is not int for v in (rodadas, limite, max_arestas))
                or not (1 <= rodadas <= 8 and 1 <= limite <= 32 and 1 <= max_arestas <= 65536)):
            raise ValueError('Limites inválidos')
        if self.db.in_transaction:
            raise ValueError('Transação aberta')
        marca = self._marca_contexto61()
        self.db.execute('BEGIN')
        try:
            semantica, sementes = self._avaliar_sementes61(pergunta)
            estado = (dict(self._estado61) if persistir and marca == self._marca61 else {})
            estado.update(dict.fromkeys(sementes, 3))
            contexto, truncado, examinadas = [], False, 0
            interrompida = persistir and self._sessao61_interrompida == marca
            if sementes and interrompida:
                truncado = True
            elif sementes:
                estado, truncado, examinadas = self._propagar61(estado, rodadas, max_arestas)
                if not truncado:
                    melhores = nlargest(limite, ((v, i) for i, v in estado.items()
                                                  if i not in sementes))
                    contexto = [{'conceito': self.nome(i), 'ativacao': v} for v, i in melhores]
        finally:
            self.db.rollback()
        if self._marca_contexto61() != marca:
            self.limpar_contexto()
            raise ValueError('Base modificada durante consulta; tente novamente')
        if persistir and sementes:
            if truncado:
                self._sessao61_interrompida = marca
            else:
                self._sessao61_interrompida = None
                self._estado61, self._marca61 = estado, marca
        return {'semantica': semantica, 'contexto': contexto, 'truncado': truncado,
                'arestas': examinadas, 'ativos': None if truncado else len(estado),
                'sessao_interrompida': interrompida}

    def _avaliar_sementes61(self, pergunta):
        grupos = self.interpretar_pergunta(pergunta)
        sementes = set()
        for grupo in grupos:
            for item in grupo:
                msg = self._consultar_snapshot(item['pergunta'])
                item['mensagem'] = msg
                if msg['estado'] != 'ambíguo':
                    a, _, b, _ = msg['proposicao']
                    sementes.update(i for nome in (a, b) if (i := self.id(nome)) is not None)
        semantica = {
            'valor': max(min(i['mensagem']['valor'] for i in g) for g in grupos),
            'grupos': grupos,
            'hipotetica': any(i['interpretacao'] for g in grupos for i in g),
        }
        return semantica, sementes

    def _propagar61(self, estado, rodadas, max_arestas):
        estado, feitas, examinadas = self._propagar_esparso(estado, rodadas, max_arestas)
        if feitas != rodadas:
            return {}, True, examinadas
        return estado, False, examinadas

    def _propagar_esparso(self, estado, rodadas, max_arestas):
        examinadas = 0
        for feitas in range(rodadas):
            # All reads are from the previous round. Decay also applies to new nodes.
            soma = defaultdict(lambda: -1, {no: v - 1 for no, v in estado.items()})
            ativos = tuple(estado)
            for inicio in range(0, len(ativos), 128):
                lote = ativos[inicio:inicio + 128]
                marcas = ','.join('?' for _ in lote)
                linhas = self.db.execute(f"""
                    SELECT a,r,b FROM fato WHERE a IN ({marcas})
                    AND sinal=1 AND r IN ('influencia','inibe') LIMIT ?
                    """, (*lote, max_arestas - examinadas + 1))
                for a, r, b in linhas:
                    examinadas += 1
                    if examinadas > max_arestas:
                        linhas.close()
                        return estado, feitas, examinadas
                    soma[b] += estado[a] if r == 'influencia' else -estado[a]
            estado = {no: min(3, v) for no, v in soma.items() if v > 0}
        return estado, rodadas, examinadas
