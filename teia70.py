"""Composição proposicional experimental, sem geração autorregressiva."""
import re
from teia60 import Teia as Base
from teia30 import normal, TRANS

# Operadores explícitos, evitando confundir coordenação com nomes de conceitos.
SEP = re.compile(r'(\(|\)|\s+e também(?=\s|$)\s*|\s+ou então(?=\s|$)\s*|\bnegação de(?=\s|$)\s*)')

def combinar(op, a, b=None):
    if op=='não': return -a
    return min(a,b) if op=='e' else max(a,b)

class Teia(Base):
    def atomica(self, frase):
        candidatos=set()
        try:
            a,r,b,s=self.parse(frase,True)
            i,j=self.id(a),self.id(b)
            if i is not None and j is not None: candidatos.add((i,r,j,s))
        except ValueError: pass
        estado,sem,_=self.interpretar(frase)
        if estado=='ambígua': return 0
        if estado=='aprendida': candidatos.add(sem)
        if len(candidatos)!=1: return 0
        i,r,j,s=candidatos.pop()
        row=self.db.execute('SELECT sinal FROM fato WHERE a=? AND r=? AND b=?',(i,r,j)).fetchone()
        if row: return 1 if row[0]==s else -1
        if r in TRANS:
            if i==j: return -s
            if self.caminho(i,r,j): return s
            if self.caminho(j,r,i): return -s
        return 0

    def compor(self, texto):
        texto=normal(texto).rstrip('?').strip()
        if not texto or len(texto)>2048: raise ValueError('Expressão inválida ou longa demais.')
        tokens=[x.strip() for x in SEP.split(texto) if x.strip()]
        if len(tokens)>127: raise ValueError('Expressão complexa demais.')
        pos=0; folhas=[]; cache={}
        # Precedência: negação, conjunção, disjunção. Todos os ramos são avaliados.
        def prim(depth):
            nonlocal pos
            if depth>24 or pos>=len(tokens): raise ValueError('Expressão incompleta ou profunda demais.')
            x=tokens[pos];pos+=1
            if x=='negação de': return combinar('não',prim(depth+1))
            if x=='(':
                v=expr(depth+1)
                if pos>=len(tokens) or tokens[pos]!=')': raise ValueError('Falta fechar parêntese.')
                pos+=1;return v
            if x in (')','e também','ou então'): raise ValueError('Falta uma proposição.')
            if x not in cache: cache[x]=self.atomica(x)
            folhas.append((x,cache[x]));return cache[x]
        def conj(depth):
            nonlocal pos
            v=prim(depth)
            while pos<len(tokens) and tokens[pos]=='e também':
                pos+=1;v=combinar('e',v,prim(depth))
            return v
        def expr(depth):
            nonlocal pos
            v=conj(depth)
            while pos<len(tokens) and tokens[pos]=='ou então':
                pos+=1;v=combinar('ou',v,conj(depth))
            return v
        aberta=self.db.in_transaction
        if not aberta:self.db.execute('BEGIN')
        try:
            v=expr(0)
            if pos!=len(tokens): raise ValueError('Expressão inválida.')
            return v,folhas
        finally:
            if not aberta:self.db.rollback()

    def responder(self,texto):
        q=normal(texto)
        if q.startswith('avaliar '):
            self.ultima_semantica=None;self.ultima=None
            try:
                v,folhas=self.compor(q[8:]); rot={1:'Confirmado',0:'Indeterminado',-1:'Refutado'}
                self.ultima=rot[v]+'. '+' | '.join(f'{x}: {rot[y]}' for x,y in folhas)+'.'
                return self.ultima
            except ValueError as e:return str(e)
        return super().responder(texto)

if __name__=='__main__':
    import sys
    t=Teia(sys.argv[1] if len(sys.argv)>1 else ':memory:')
    try:
        for q in sys.stdin:
            if normal(q)=='sair':break
            print(t.responder(q))
    finally:t.close()
