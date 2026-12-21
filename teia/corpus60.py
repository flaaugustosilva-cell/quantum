"""Corpus sintético: observações sem rótulo; perguntas retidas fora do treino."""
FATOS = """
gato possui pelos;gato possui patas;gato é um tipo de mamífero;gato possui bigodes;
cão possui pelos;cão possui patas;cão possui cauda;
carro possui motor;carro possui rodas;carro é um tipo de veículo;carro possui volante;
sol possui luz;sol possui calor;sol é um tipo de estrela;sol influencia temperatura;
ave possui penas;peixe possui escamas;árvore possui folhas;flor possui pétalas;
pinguim não possui voo;pedra não possui vida;areia não possui pelos;carro não possui penas;
célula possui núcleo;livro possui páginas;rocha possui minerais;
semente antes de broto;broto antes de flor;flor antes de fruto;noite antes de manhã
"""
# Cada lote usa três âncoras distintas ou três pares distintos.
TERMOS = {
    'bichano': ('gato',['bichano possui pelos','bichano possui patas','bichano é um tipo de mamífero']),
    'automóvel': ('carro',['automóvel possui motor','automóvel possui rodas','automóvel é um tipo de veículo']),
    'astro-rei': ('sol',['astro-rei possui luz','astro-rei possui calor','astro-rei é um tipo de estrela']),
}
CONECTORES = {
    'é dotado de': ('possui (direta)',['gato é dotado de pelos','ave é dotado de penas','peixe é dotado de escamas']),
    'está presente em': ('possui (inversa)',['luz está presente em sol','motor está presente em carro','núcleo está presente em célula']),
    'estão presentes em': ('possui (inversa)',['pelos estão presentes em gato','rodas estão presentes em carro','penas estão presentes em ave']),
    'é desprovido de': ('não possui (direta)',['pinguim é desprovido de voo','pedra é desprovido de vida','areia é desprovido de pelos']),
    'precede': ('antes de (direta)',['semente precede broto','broto precede flor','flor precede fruto']),
}
# Nenhum destes pares é uma observação do respectivo conector.
AVALIACAO = [
    ('bichano tem bigodes?', ('gato','possui','bigodes',1),'Sim.'),
    ('automóvel tem volante?', ('carro','possui','volante',1),'Sim.'),
    ('astro-rei influencia temperatura?', ('sol','influencia','temperatura',1),'Sim.'),
    ('bichano é dotado de bigodes?', ('gato','possui','bigodes',1),'Sim.'),
    ('automóvel é dotado de volante?', ('carro','possui','volante',1),'Sim.'),
    ('volante está presente em automóvel?', ('carro','possui','volante',1),'Sim.'),
    ('calor está presente em astro-rei?', ('sol','possui','calor',1),'Sim.'),
    ('páginas estão presentes em livro?', ('livro','possui','páginas',1),'Sim.'),
    ('minerais estão presentes em rocha?', ('rocha','possui','minerais',1),'Sim.'),
    ('automóvel é desprovido de penas?', ('carro','possui','penas',-1),'Sim.'),
    ('bichano é desprovido de bigodes?', ('gato','possui','bigodes',-1),'Não.'),
    ('semente precede fruto?', ('semente','antes de','fruto',1),'Sim.'),
    ('fruto precede semente?', ('fruto','antes de','semente',1),'Não.'),
    ('noite precede manhã?', ('noite','antes de','manhã',1),'Sim.'),
    ('livro é dotado de voo?', ('livro','possui','voo',1),'Ainda não sei.'),
]

def preparar(t, confirmar=True):
    t.aprender(FATOS)
    for termo,(nome,frases) in TERMOS.items():
        for f in frases:t.observar_termo(f)
        if confirmar:t.confirmar_termo(termo,nome)
    for meio,(rotulo,frases) in CONECTORES.items():
        for f in frases:t.observar_conector(f)
        if confirmar:t.confirmar_conector(meio,rotulo)

def semantica(t,q):
    try:
        a,r,b,s=t.parse(q,True)
        i,j=t.id(a),t.id(b)
        if i is None or j is None:return None
    except ValueError:
        estado,sem,_=t.interpretar(q)
        if estado!='aprendida':return None
        i,r,j,s=sem
    return t.nome(i),r,t.nome(j),s
