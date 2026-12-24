"""Variação de apresentação sobre a mesma interpretação semântica."""
from teia560 import Teia as Base

_ESTADOS = {-1: 'Refutado localmente', 0: 'Indeterminado', 1: 'Confirmado localmente'}


class Teia(Base):
    def comunicar(self, avaliacao, *, formato='breve'):
        semantica = avaliacao['semantica']
        condicional = semantica['hipotetica']
        estado = _ESTADOS[semantica['valor']]
        if condicional:
            estado = 'Interpretação sugerida. Avaliação condicional: ' + estado
        if formato == 'breve':
            return estado + '.'
        if formato == 'detalhado':
            linhas = []
            for grupo in semantica['grupos']:
                partes = []
                for item in grupo:
                    msg = item['mensagem']
                    texto = self.compor_mensagem(msg)
                    if msg['fontes']:
                        texto += ' (fontes registradas: ' + ', '.join(msg['fontes']) + ')'
                        restantes = msg['total_fontes'] - len(msg['fontes'])
                        if restantes:
                            texto += f' (+{restantes})'
                    partes.append(texto)
                linhas.append(' E '.join(partes))
            return estado + '.\n' + '\nOU\n'.join(linhas)
        if formato == 'estruturado':
            return {'valor': semantica['valor'], 'condicional': condicional,
                    'grupos': [[dict(item['mensagem'], interpretacao=item['interpretacao'])
                                for item in grupo] for grupo in semantica['grupos']]}
        raise ValueError('Formato desconhecido')
