"""Composição de respostas por agrupamento relacional, sem LLM."""
from teia80 import Teia as Base
from teia30 import normal, REL
from itertools import groupby

class Teia(Base):
    def descrever(self, conceito, limite=32):
        if type(limite) is not int or not 1<=limite<=128: raise ValueError('Limite inválido.')
        aberta=self.db.in_transaction
        if not aberta:self.db.execute('BEGIN')
        try:
            i=self.id(conceito)
            if i is None:return 'Conceito desconhecido.'
            nome=self.nome(i)
            linhas=self.db.execute('SELECT f.r,f.sinal,c.nome FROM fato f JOIN conceito c ON c.id=f.b WHERE f.a=? ORDER BY f.r,f.sinal,c.nome LIMIT ?', (i,limite+1)).fetchall()
            if not linhas:return 'Não há relações diretas registradas para '+nome+'.'
            partes=[]
            for (r,s),grupo in groupby(linhas[:limite],lambda x:x[:2]):
                objetos=[x[2] for x in grupo]
                lista=' e '.join(objetos) if len(objetos)<=2 else ', '.join(objetos[:-1])+' e '+objetos[-1]
                partes.append(('não ' if s<0 else '')+REL.get(r,r)+' '+lista)
            return 'Segundo os registros, '+nome+' '+'; '.join(partes)+'.'+(' Há mais relações.' if len(linhas)>limite else '')
        finally:
            if not aberta:self.db.rollback()
    def responder(self,texto):
        q=normal(texto).rstrip('?')
        if q.startswith('descreva '):
            self.ultima_semantica=None;self.ultima=None
            try:return self.descrever(q[9:])
            except ValueError as e:return str(e)
        return super().responder(texto)
