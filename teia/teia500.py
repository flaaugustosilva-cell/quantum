"""v50: bounded integrated interface; all knowledge writes explicitly requested."""
from teia490 import Teia as Base
from teia240 import extrair_controlado
from teia30 import normal
import json,re
class Teia(Base):
    def aprender_documento(self,texto,fonte):
        # Negated coordinated lists are ambiguous: "não possui A e B"
        # need not mean both absent. Only explicit independent negations.
        if not isinstance(fonte,str) or not fonte.strip() or len(fonte)>256 or len(texto)>16000:
            raise ValueError('Entrada inválida')
        if any(c in texto for c in '"“”«»'):return 0,[texto]
        if self.db.in_transaction:raise ValueError('Transação aberta')
        aceitas=[];recusadas=[]
        for trecho in re.split(r'[;\n]+|(?<=\.)\s+',texto):
            q=normal(trecho).removesuffix('.')
            if not q:continue
            try:aceitas.append(extrair_controlado(q));continue
            except ValueError:pass
            m=re.fullmatch(r'(.+? (?:possui|tem|apresenta) )([^,]+(?:, [^,]+)* e [^,]+)',q)
            try:
                if not m:raise ValueError()
                props=[extrair_controlado(m[1]+x) for x in re.split(r', | e ',m[2])]
                if len(props)>16 or any(s<0 or r!='possui' for _,r,_,s in props):raise ValueError()
                aceitas.extend(props)
            except ValueError:recusadas.append(trecho)
        with self.db:self.db.executemany('INSERT OR IGNORE INTO alegacao VALUES (?,?,?,?,?)',((*p,fonte) for p in aceitas))
        return len(aceitas),recusadas

    def ciclo(self,texto,*,biblioteca_hipoteses=None,threads_hipoteses=1,**opcoes):
        q=texto.strip()
        try:
            if q.startswith(':documento '):
                fonte,doc=q[11:].split('|',1);n,r=self.aprender_documento(doc,fonte)
                return {'resposta':f'{n} alegações aceitas; {len(r)} recusadas.','contexto':[]}
            if q.startswith(':conector '):
                return {'resposta':self.aprender_conector(q[10:]),'contexto':[]}
            hip={'biblioteca':biblioteca_hipoteses,'trabalhadores':threads_hipoteses}
            if q.startswith((':hipotese ',':hipoteses ',':prever ')):
                _,alvo,*atributos=q.split()
                hs=(self.registrar_previsoes if q.startswith(':prever ') else self.avaliar_alternativas)(alvo,atributos,**hip)
                return {'resposta':'Hipóteses, não fatos: '+json.dumps(hs,ensure_ascii=False),'contexto':[],'hipoteses':hs}
            if q==':auditar':
                r=self.auditar_previsoes()
                return {'resposta':'Comparação com alegações locais: '+json.dumps(r,ensure_ascii=False),'contexto':[],'revisao':r}
            if q.startswith(':planejar '):
                r=self.planejar_consulta(q[10:],**hip)
                return {'resposta':json.dumps(r,ensure_ascii=False),'contexto':[],'plano':r}
            if q==':limpar':
                self.limpar_contexto();return {'resposta':'Contexto limpo.','contexto':[]}
            if q.startswith(':'):
                return {'resposta':self.conversar(q),'contexto':[]}
            if q.endswith('?'):return self.avaliar_integrado(q,**opcoes)
            return {'resposta':self.conversar(q),'contexto':[]}
        except ValueError as e:return {'resposta':'Não interpretado: '+str(e),'contexto':[]}
if __name__=='__main__':
    import argparse,sys
    ap=argparse.ArgumentParser()
    ap.add_argument('banco',nargs='?',default=':memory:')
    ap.add_argument('--biblioteca',help='biblioteca local confiável do motor paralelo270')
    ap.add_argument('--threads',type=int,default=1)
    ap.add_argument('--biblioteca-hipoteses',help='biblioteca local confiável do motor paralelo450')
    ap.add_argument('--threads-hipoteses',type=int,default=1)
    args=ap.parse_args();t=Teia(args.banco)
    try:
        for linha in sys.stdin:
            if linha.strip()==':sair':break
            if linha.strip():print(t.ciclo(linha,biblioteca=args.biblioteca,trabalhadores=args.threads,biblioteca_hipoteses=args.biblioteca_hipoteses,threads_hipoteses=args.threads_hipoteses)['resposta'])
    finally:t.close()
