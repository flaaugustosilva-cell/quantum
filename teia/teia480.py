"""v48: explicit AND/OR grammar, full clauses, three-valued semantics."""
import re
from teia470 import Teia as Base
from teia240 import extrair_controlado
from teia30 import normal
class Teia(Base):
    def interpretar_pergunta(self,texto):
        if len(texto)>2048:raise ValueError('Pergunta longa')
        q=normal(texto)
        if not q.endswith('?'):raise ValueError('Use pergunta explícita')
        grupos=[re.split(r' e(?: também)? ',parte) for parte in re.split(r' ou(?: então)? ',q[:-1])]
        if not 1<=sum(map(len,grupos))<=8:raise ValueError('Limite de proposições')
        saida=[]
        for grupo in grupos:
            itens=[]
            for atom in grupo:
                try:p=extrair_controlado(atom);m=None
                except ValueError:
                    m=self.traducao_detalhada(atom)
                    if not m:raise ValueError('Proposição não interpretada')
                    p=extrair_controlado(m['pergunta'].removesuffix('?'))
                a,r,b,s=p
                itens.append({'pergunta':f'{a} '+('não ' if s<0 else '')+f'{r} {b}?','interpretacao':m})
            saida.append(itens)
        return saida
    def avaliar_pergunta(self,texto):
        grupos=self.interpretar_pergunta(texto)
        for grupo in grupos:
            for item in grupo:item['mensagem']=self.consultar_mensagem(item['pergunta'])
        return {'valor':max(min(i['mensagem']['valor'] for i in grupo) for grupo in grupos),
                'grupos':grupos,'hipotetica':any(i['interpretacao'] for g in grupos for i in g)}
    def compor_flexivel(self,m):
        # A learned interpretation is tentative even if a local fact matches.
        estado={-1:'Refutado localmente',0:'Indeterminado',1:'Confirmado localmente'}[m['valor']]
        if m['hipotetica']:estado='Interpretação sugerida; avaliação condicional: '+estado
        partes=[' E '.join(self.compor_mensagem(i['mensagem']) for i in g) for g in m['grupos']]
        return estado+': '+' OU '.join('('+p+')' for p in partes)
