# vetores leves de palavras a partir de textos livres (UD + avaliações + perguntas pt)
import sys,csv,re,collections,gzip,json,math
sys.path.insert(0,'/home/user/quantum/teia')
from teia1200 import palavras
import numpy as np
def textos():
    for a in('bosque','porttinari','petrogold','dantestocks'):
        for l in open(f'/tmp/net/pt_{a}-train.conllu'):
            if l.startswith('# text = '):yield l[9:]
    for f in('oasst',):
        for l in gzip.open('/tmp/hf/oasst.gz','rt'):
            if '"lang": "pt' in l or '"lang":"pt' in l:
                yield json.loads(l).get('text','')
C=collections.Counter();P=collections.Counter();S=[[q[:6] for q in palavras(t)] for t in textos()]
for s in S:C.update(s)
V=[w for w,c in C.most_common(9000) if c>=4];I={w:i for i,w in enumerate(V)}
M=collections.Counter()
for s in S:
    k=[I.get(w,-1) for w in s]
    for i,a in enumerate(k):
        if a<0:continue
        for j in range(max(0,i-4),i):
            b=k[j]
            if b>=0:M[a,b]+=1/(i-j);M[b,a]+=1/(i-j)
print(len(S),len(V),len(M))
n=len(V);X=np.zeros((n,n),dtype=np.float32)
for (a,b),v in M.items():X[a,b]=v
t=X.sum();r=X.sum(1);cc=X.sum(0)**.75;cc=cc/cc.sum()+1e-12
X=np.log(np.maximum(X/(r[:,None]+1e-9)/cc[None],1e-9));X=np.maximum(X-0,0)
Q=np.random.default_rng(0).standard_normal((n,140)).astype(np.float32);Y=X@Q
for _ in range(3):Y,_r=np.linalg.qr(Y);Y=X@(X.T@Y)
Y,_r=np.linalg.qr(Y);U,s,_=np.linalg.svd(Y.T@X,full_matrices=False);W=(Y@U)[:,:100]*np.sqrt(s[:100])
W/=np.linalg.norm(W,axis=1,keepdims=True)+1e-9
np.save('W2.npy',W);json.dump(V,open('V2.json','w'),ensure_ascii=False)
for w in('chuva','brilha','porta','remedi'):
    if w in I:print(w,[V[i] for i in np.argsort(-(W@W[I[w]]))[:9]])
