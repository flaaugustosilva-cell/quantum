import json,re,sys
sys.path.insert(0,'/home/user/quantum/teia'); import teia1220 as T
tod=json.load(open('/tmp/ant/todos.json'))
u=json.load(open('/tmp/u/percurso.json')); d=json.loads(re.search(r'INICIO \*/(.*?)/\* D',open('/tmp/u/diagnosticos.js').read(),re.S)[1])
vis=set()
def w(o):
    if isinstance(o,dict):
        if 'certo' in o: vis.add(re.sub(r'^\d+\.\s*','',o['texto']))
        for v in o.values(): w(v)
    elif isinstance(o,list):
        for v in o: w(v)
w(u);w(d)
J=lambda a,b: len(set(a)&set(b))/max(1,len(set(a)|set(b)))
novos=[]
for i in tod:
    if i['q'] in vis and any(1 for _ in [0]): 
        continue
    r=T.raizes(i['q']); s=max([J(r,T.raizes(v)) for v in vis]+[J(r,T.raizes(n['q'])) for n in novos])
    if s<.6: novos.append(i)
json.dump(novos,open('/tmp/ant/novos.json','w'),ensure_ascii=False)
import collections
print(len(novos),collections.Counter((n['arq'],len(n['ops'])) for n in novos), 'repetidos em enunciado',sum(i['q'] in vis for i in tod))
print(collections.Counter(tuple(n['ops']) for n in novos if len(n['ops'])==2), collections.Counter(n['c'] for n in novos if len(n['ops'])==2))
