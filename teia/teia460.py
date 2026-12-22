"""v46: auditably plan how to answer a question; no external actions."""
from teia450 import Teia as Base
class Teia(Base):
    def planejar_consulta(self,pergunta,**opcoes):
        m=self.consultar_mensagem(pergunta);a,r,b,s=m['proposicao']
        etapas=['consultar registros e alegações']
        if m['valor'] or m['estado'] in ('ambíguo','alegações conflitantes','somente alegações'):
            return {'mensagem':m,'etapas':etapas,'hipotese':None,'proximo':'apresentar estado e evidências'}
        if r!='possui':return {'mensagem':m,'etapas':etapas,'hipotese':None,'proximo':'solicitar evidência da relação'}
        etapas.append('avaliar hipótese a partir de exemplos distintos')
        h=self.avaliar_alternativas(a,[b],**opcoes)[0]
        return {'mensagem':m,'etapas':etapas,'hipotese':h,
            'proximo':'apresentar hipótese não confirmada' if h['sinal'] else 'solicitar evidência adicional'}
