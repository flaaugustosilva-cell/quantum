# colhe itens fechados de todas as versões, sem mostrar o texto
import subprocess,re,json,hashlib,collections
g=lambda *a:subprocess.run(['git',*a],capture_output=True,text=True).stdout
itens={}
paths=['universidade/conteudo/percursos/M01.U01.js','universidade/conteudo/diagnosticos/M01.js','universidade/conteudo/percursos']
revs=g('log','--all','--format=%h','--','universidade/conteudo/percursos','universidade/conteudo/diagnosticos').split()
print(len(revs))
def walk(o,ops,arq,rev):
    if isinstance(o,dict):
        ops2=o.get('opcoes',ops)
        if 'certo' in o and 'texto' in o and isinstance(o['texto'],str) and ops2:
            t=re.sub(r'^\d+\.\s*','',o['texto'])
            try: L=[x[1] for x in ops2]; c=[x[0] for x in ops2].index(o['certo'])
            except Exception: return
            itens.setdefault((t,tuple(L)),dict(q=t,ops=L,c=c,arq=arq,revs=[],exp=o.get('exp','')))['revs'].append(rev)
        for v in o.values(): walk(v,ops2 if isinstance(ops2,list) else ops,arq,rev)
    elif isinstance(o,list):
        for v in o: walk(v,ops,arq,rev)
ruim=0
for r in revs:
    for f in g('ls-tree','-r','--name-only',r,'universidade/conteudo/percursos','universidade/conteudo/diagnosticos').split('\n'):
        if not f.endswith('.js'): continue
        s=g('show',f'{r}:{f}')
        m=re.search(r'INICIO \*/(.*?)/\* \w+-FIM',s,re.S)
        if not m: ruim+=1; print('sem bloco',r,f); continue
        try: walk(json.loads(m[1]),None,f.split('/')[-2],r)
        except Exception as e: ruim+=1; print(r,f,'erro',type(e).__name__)
json.dump(list(itens.values()),open('/tmp/ant/todos.json','w'),ensure_ascii=False)
print(len(itens),collections.Counter((i['arq'],len(i['ops'])) for i in itens.values()))
