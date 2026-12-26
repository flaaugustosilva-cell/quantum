import json,hashlib
# reserva: escolhida por hash do nome do grupo, antes de olhar o conteúdo
tr,res=[],[]
import collections
G=collections.defaultdict(list)
for n in range(1,9):
    for l in open(f'/tmp/ex/u{n}.jsonl'):
        if l.strip():
            d=json.loads(l); d['u']=n
            if d['tipo'] in('quatro_partes','atencao_ou_experiencia'): continue
            G[(n,d['tipo'],d['grupo'])].append(d)
B=collections.defaultdict(list)
for k in G:B[k[:2]].append(k)
for b,ks in B.items():
    ks.sort(key=lambda k:hashlib.sha256(('v129'+str(k)).encode()).hexdigest())
    c={'outra_causa':30,'registra_ou_conclui':7}.get(b[1],5)
    for i,k in enumerate(ks):(res if i<c else tr).append(G[k])
    print(b,len(ks),'reserva',c, {len(G[k]) for k in ks})
json.dump(tr,open('tr.json','w'),ensure_ascii=False);json.dump(res,open('RESERVA.json','w'),ensure_ascii=False)
