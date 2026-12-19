"""Diagnóstico da incerteza e lacunas acionáveis em perguntas compostas."""
from teia570 import Teia as Base


class Teia(Base):
    def autoavaliar(self, avaliacao):
        semantica = avaliacao['semantica']
        grupos = semantica['grupos']
        lacunas = []
        planos = set()
        for indice, grupo in enumerate(grupos):
            candidatas = set()
            refutado = False
            sinais = {}
            for item in grupo:
                msg = item['mensagem']
                pergunta = item['pergunta']
                a, r, b, sinal = msg['proposicao']
                chave = (a, r, b)
                anterior = sinais.setdefault(chave, sinal)
                refutado |= msg['valor'] < 0 or anterior != sinal
                if item['interpretacao']:
                    lacunas.append({'grupo': indice, 'pergunta': pergunta,
                                    'motivo': 'interpretação condicional'})
                    candidatas.add(pergunta)
                if msg['valor'] == 0:
                    lacunas.append({'grupo': indice, 'pergunta': pergunta,
                                    'motivo': msg['estado']})
                    candidatas.add(pergunta)
            if candidatas and not refutado:
                planos.add(frozenset(candidatas))
        minimos = [sorted(p) for p in planos if not any(q < p for q in planos)]
        if semantica['valor'] != 0:
            minimos.clear()
        total = sum(map(len, grupos))
        resolvidos = sum(item['mensagem']['valor'] != 0 and not item['interpretacao']
                         for grupo in grupos for item in grupo)
        return {'valor': semantica['valor'], 'proposicoes': total,
                'resolvidas': resolvidos, 'lacunas': lacunas,
                'rotas_de_confirmacao': sorted(minimos, key=lambda p: (len(p), p))}
