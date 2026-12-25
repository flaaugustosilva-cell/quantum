"""Associative context alongside symbolic truth; activation is never evidence."""
from teia280 import Teia as Base
from teia240 import extrair_controlado

class Teia(Base):
    def contexto_relacional(self, pergunta, rodadas=2, limite=8, biblioteca=None, trabalhadores=1):
        if type(rodadas) is not int or not 1<=rodadas<=8 or type(limite) is not int or not 1<=limite<=32:
            raise ValueError('Limites inválidos')
        m=self.consultar_mensagem(pergunta)
        a,r,b,s=m['proposicao']
        m['contexto_associativo']=[]
        if m['estado']=='ambíguo':return m
        sementes={i:3 for nome in (a,b) if (i:=self.id(nome)) is not None}
        if not sementes:return m
        g=self.teia_compacta()
        if biblioteca is not None:g.habilitar_nativo(biblioteca)
        x=g.estado(sementes)
        for _ in range(rodadas):x=g.rodada(x,trabalhadores,nativo=biblioteca is not None)
        # Bounded output and no full ranking allocation.
        import heapq
        candidatos=((g._nivel(x,k),i) for k,i in enumerate(g._ids) if i not in sementes and g._nivel(x,k)>0)
        m['contexto_associativo']=[{'conceito':self.nome(i),'ativacao':v} for v,i in heapq.nlargest(limite,candidatos)]
        return m

    def conversar_contexto(self, pergunta, **opcoes):
        m=self.contexto_relacional(pergunta,**opcoes)
        texto=self.compor_mensagem(m)
        if m['contexto_associativo']:
            texto+=' Associações exploratórias (não são evidências): '+', '.join(c['conceito'] for c in m['contexto_associativo'])+'.'
        return texto
