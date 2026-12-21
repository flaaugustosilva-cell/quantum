"""Developer-authored controlled-language cases and synthetic holdout targets.
Not independent human annotation or a natural-language corpus."""
import json,random,time
from teia230 import Teia as V23
from teia240 import Teia as V24
from teia250 import Teia as V25

# Exact tuples in each accepted expressible claim; omitted expectations mean
# abstention is wanted under this evaluation's controlled-input contract.
CASOS=[
 ('O sabiá é um tipo de ave.',('sabiá','é um tipo de','ave',1)),
 ('O gato é um mamífero.',('gato','é um tipo de','mamífero',1)),
 ('A onça é uma felina.',('onça','é um tipo de','felina',1)),
 ('O gato tem pelos.',('gato','possui','pelos',1)),
 ('A cobra não possui patas.',('cobra','possui','patas',-1)),
 ('A água influencia a erosão.',('água','influencia','erosão',1)),
 ('O gelo inibe a reação.',('gelo','inibe','reação',1)),
 ('A folha faz parte da planta.',None),
 ('A folha faz parte de planta.',('folha','faz parte de','planta',1)),
 ('A lua vem antes de marte.',('lua','antes de','marte',1)),
 ('O sapo apresenta pele.',('sapo','possui','pele',1)),
 ('A rocha possui minerais.',('rocha','possui','minerais',1)),
 ('O vírus não tem núcleo.',('vírus','possui','núcleo',-1)),
 ('Átomos possuem elétrons.',None),
 ('O metal apresenta brilho.',('metal','possui','brilho',1)),
 ('A célula é uma estrutura.',('célula','é um tipo de','estrutura',1)),
 ('O carvalho é um tipo de árvore.',('carvalho','é um tipo de','árvore',1)),
 ('A clorofila influencia a fotossíntese.',('clorofila','influencia','fotossíntese',1)),
 ('O frio não inibe a reprodução.',('frio','inibe','reprodução',-1)),
 ('A estrela possui luz.',('estrela','possui','luz',1)),
 ('O peixe possui escamas e nadadeiras.',None),
 ('O gato possui pelo, patas.',None),
 ('Todo peixe possui escamas.',None),
 ('Nem todo peixe possui escamas.',None),
 ('O gato possui asas?',None),
 ('Ele possui pelos.',None),
 ('A ave pode possuir penas.',None),
 ('O gato tem que comer.',None),
 ('A orquídea não possui apenas flores.',None),
 ('O gato possui nada.',None),
 ('Ninguém possui a resposta.',None),
 ('O gato possui asas ou patas.',None),
 ('Se a ave possui penas então voa.',None),
 ('O gato possui asas segundo Maria.',None),
 ('O tigre tem patas porque corre.',None),
 ('O gato possui “asas”.',None),
 ('O gato possui patas?',None),
 ('A molécula de água possui hidrogênio.',None),
 ('O rio Amazonas possui água.',None),
 ('A planta possui uma folha verde.',None),
 ('O peixe tem nadadeiras grandes.',None),
 ('O pássaro tem asas, mas não voa.',None),
 ('O rato não tem nem asas nem cascos.',None),
 ('A borboleta possui duas asas.',None),
 ('O solo é uma mistura de minerais.',None),
 ('O lobo é um animal feroz.',None),
 ('A menina tem mais.',None),
 ('A pedra não possui calor sempre.',None),
 ('O pinguim é um tipo de ave.',('pinguim','é um tipo de','ave',1)),
 ('O fóton não possui carga.',('fóton','possui','carga',-1)),
]
def linguagem(C):
    resultados=[]
    for texto,esperado in CASOS:
        t=C()
        try:
            t.observar_natural(texto,'avaliacao')
            obtido=[tuple(x) for x in t.db.execute('select a,r,b,s from alegacao order by a,r,b,s')]
        finally:t.close()
        resultados.append({'entrada':texto,'esperado':[] if esperado is None else [esperado],'obtido':obtido})
    aceitos=sum(bool(r['obtido']) for r in resultados)
    exatos=sum(r['esperado']==r['obtido'] and bool(r['esperado']) for r in resultados)
    suportados=sum(bool(r['esperado']) for r in resultados)
    return {'casos':len(resultados),'aceitos':aceitos,'exatos_aceitos':exatos,'suportados':suportados,
            'precisao_aceitos':exatos/aceitos if aceitos else None,
            'cobertura_suportados':exatos/suportados,
            'abstencoes_corretas':sum(not r['esperado'] and not r['obtido'] for r in resultados),
            'detalhes':resultados}

def induzir(C):
    rng=random.Random(25011); resultados=[]
    for grupo in ('conjuncao','negativa','esparso','contraditorio','suficiente'):
        for caso in range(24):
            t=C()
            try:
                x,y,z=rng.sample([f'prop{i}' for i in range(10000)],3)
                n=rng.randrange(4,9)
                def registro(nome,*predicados):
                    t.observar('; '.join(f'{nome} '+('não ' if s<0 else '')+'possui '+b for b,s in predicados),'synt')
                for i in range(n):
                    if grupo in ('conjuncao','negativa'):
                        pos=1 if grupo=='conjuncao' else -1
                        registro('a'+str(i),(x,1),(y,1),(z,pos))
                        registro('b'+str(i),(x,1),(z,-pos))
                        registro('c'+str(i),(y,1),(z,-pos))
                    elif grupo=='esparso':
                        registro('a'+str(i),(x,1),(z,1))
                        for j in range(3):registro(f'b{i}j{j}',(x,1))
                    elif grupo=='contraditorio':
                        registro('a'+str(i),(x,1),(z,1))
                        t.observar(f'a{i} não possui {z}','outra')
                    else:registro('a'+str(i),(x,1),(z,1))
                registro('alvo',(x,1),*((y,1),) if grupo in ('conjuncao','negativa') else ())
                esperado={'conjuncao':1,'negativa':-1,'esparso':0,'contraditorio':0,'suficiente':1}[grupo]
                if C is V23:
                    obtido=next((h['sinal'] for h in t.induzir('alvo',minimo=4) if h['atributo']==z),0)
                else:obtido=t.inferir_atributo('alvo',z)['sinal']
                resultados.append({'grupo':grupo,'caso':caso,'esperado':esperado,'obtido':obtido})
            finally:t.close()
    return {'casos':len(resultados),'corretos':sum(x['esperado']==x['obtido'] for x in resultados),
            'por_grupo':{g:sum(x['esperado']==x['obtido'] for x in resultados if x['grupo']==g)
                         for g in sorted({x['grupo'] for x in resultados})},
            'detalhes':resultados}

if __name__=='__main__':
    inicio=time.perf_counter()
    r={'linguagem':{v:linguagem(c) for v,c in [('v23',V23),('v24',V24)]},
       'inducao':{v:induzir(c) for v,c in [('v23',V23),('v25',V25)]}}
    r['segundos_total']=time.perf_counter()-inicio
    with open('resultados240_250.json','w',encoding='utf-8') as f:json.dump(r,f,ensure_ascii=False,indent=2)
    for categoria in ('linguagem','inducao'):
        for nome,dados in r[categoria].items():print(categoria,nome,{k:v for k,v in dados.items() if k!='detalhes'})
