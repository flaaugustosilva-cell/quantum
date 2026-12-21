"""v28: inspectable semantic messages and compositional controlled-language IO.

No autoregression, tokenizer vocabulary, model download, or autonomous action.
Input is still parsed into words/relations. Output is assembled from records.
"""
from teia270 import Teia as Base
from teia240 import extrair_controlado
from teia30 import normal

class Teia(Base):
    def consultar_mensagem(self,pergunta):
        """Read-only snapshot. Distinguishes registered facts from source claims.
        Truth is relative to the local database, not verification of the world.
        """
        if len(pergunta)>512:raise ValueError('Pergunta longa')
        q=normal(pergunta)
        if q.endswith('?'):q=q[:-1]
        a,r,b,s=extrair_controlado(q)
        if self.db.in_transaction:raise ValueError('Transação aberta')
        self.db.execute('BEGIN')
        try:
            # Use exactly the same proposition for fact and claim evaluation.
            try:i,j=self.id(a),self.id(b)
            except ValueError:
                return {'proposicao':(a,r,b,s),'estado':'ambíguo','valor':0,'origem':None,
                        'alegacoes':None,'fontes':[],'total_fontes':0}
            # Query once for both counts; claim keys are literal, not alias-folded.
            cont=dict(self.db.execute("SELECT s,count(*) FROM alegacao WHERE a=? AND r=? AND b=? GROUP BY s",(a,r,b)))
            p,n=cont.get(s,0),cont.get(-s,0)
            info={'favoraveis':p,'contrarias':n}
            valor=0;origem=None;fontes=[];total_fontes=0
            if i is not None and j is not None:
                row=self.db.execute('SELECT sinal FROM fato WHERE a=? AND r=? AND b=?',(i,r,j)).fetchone()
                if row is not None:
                    valor=row[0]*s;origem='registro'
                    total_fontes=self.db.execute('SELECT count(*) FROM fonte WHERE a=? AND r=? AND b=?',(i,r,j)).fetchone()[0]
                    fontes=[f for f, in self.db.execute('SELECT origem FROM fonte WHERE a=? AND r=? AND b=? ORDER BY origem LIMIT 8',(i,r,j))]
                elif i!=j:
                    # Reflexive interpretation varies by relation: abstain on
                    # self-reference unless explicitly recorded.
                    valor=self.consultar_ids(i,r,j,s)
                    if valor:origem='dedução local'
            estado=('confirmado localmente' if valor==1 else 'refutado localmente' if valor==-1 else
                    'alegações conflitantes' if p and n else 'somente alegações' if p or n else 'desconhecido')
            return {'proposicao':(a,r,b,s),'estado':estado,'valor':valor,'origem':origem,
                    'alegacoes':info,'fontes':fontes,'total_fontes':total_fontes}
        finally:self.db.rollback()

    @staticmethod
    def compor_mensagem(m):
        a,r,b,s=m['proposicao']
        proposicao=f'{a} '+('não ' if s<0 else '')+f'{r} {b}'
        texto=f'{m["estado"].capitalize()}: {proposicao}.'
        if m['origem']:texto+=f' Origem: {m["origem"]}.'
        info=m['alegacoes']
        if info and (info['favoraveis'] or info['contrarias']):
            texto+=f' Alegações textuais: {info["favoraveis"]} favoráveis, {info["contrarias"]} contrárias; não equivalem a fatos verificados.'
        if m['total_fontes']:texto+=f' Fontes do registro: {m["total_fontes"]}.'
        return texto

    def conversar(self,texto):
        """Explicit commands. Plain questions are read-only; never learn
        implicitly. Legacy APIs remain available for compatibility.
        """
        q=texto.strip()
        try:
            if q.startswith(':observar '):
                fonte,frase=q[10:].split('|',1)
                n,rejeitadas=self.observar_natural(frase,fonte.strip())
                return f'{n} alegações recebidas; {len(rejeitadas)} trechos recusados. Nenhuma promoção a fatos.'
            if q.startswith(':ensinar '):
                # user explicitly requests a fact, and controlled grammar
                # must parse one atomic assertion before write.
                a,r,b,s=extrair_controlado(q[9:])
                self.aprender(a+' '+('não ' if s<0 else '')+r+' '+b,origem='ensino explícito')
                return 'Registro local adicionado por ensino explícito.'
            if q.startswith(':hipotese '):
                alvo,atributo=q[10:].split()
                return self.explicar_atributo(alvo,atributo)
            if not q.endswith('?'):return 'Faça uma pergunta explícita ou use :ensinar, :observar ou :hipotese.'
            return self.compor_mensagem(self.consultar_mensagem(q))
        except ValueError as exc:return 'Não interpretado: '+str(exc)+'.'

if __name__=='__main__':
    import argparse,sys
    ap=argparse.ArgumentParser(description='QUANTUM Teia 28 — linguagem controlada')
    ap.add_argument('banco',nargs='?',default=':memory:',help='arquivo SQLite (padrão: memória)')
    args=ap.parse_args();t=Teia(args.banco)
    print('QUANTUM Teia 28. Pergunte ou use :ensinar FRASE, :observar FONTE|FRASE, :hipotese ALVO ATRIBUTO. :sair encerra.')
    try:
        for linha in sys.stdin:
            if linha.strip()==':sair':break
            print(t.conversar(linha))
    except (EOFError,KeyboardInterrupt):pass
    finally:t.close()
