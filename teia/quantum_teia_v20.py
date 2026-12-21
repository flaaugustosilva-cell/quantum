"""QUANTUM 2.0 | Python 3.10+ | RAM apenas, até 256 nomes.
python quantum_teia_v20.py teste
python quantum_teia_v20.py
Contexto: O pinguim tem asas? / E ele voa? / Por quê? / limpar contexto
Separe fatos simultâneos por ; e termine consultas individuais com ?
Exemplo: gato é um tipo de mamífero; mamífero é um tipo de animal
As relações são fatos declarados, sem validação externa. Tipo = subtipo estrito.
Cada rodada lê o estado anterior inteiro. Use "simular a,b" para estímulo inicial ou "paralelo a,b" para dois processos.
"influencia" envia +1 e "inibe" envia -1. Sem estímulo persistente.
Ativação inteira 0..3, perda de uma unidade por rodada. Sem treino de pesos.
Negativa explícita: pinguim não possui capacidade de voar
Use "avaliar ave possui capacidade de voar" para contar registros semelhantes.
Apoio observado não é probabilidade. Hipóteses recalculadas sob consulta.
Use "hipóteses nome" para sugestões por consenso dos pares semelhantes.
Use "grupos" após ensinar fatos como "gato possui pelos; cão possui pelos".
São exigidas duas propriedades comuns e dois membros. Use medir para comparar.
Aprender a,b,c | lembrar a,b | enfraquecer (reduz todos os pesos).
Associações são sugestões temporárias, separadas dos fatos.
Apenas a simulação de sinais admite execução multiprocesso.
"""
import sys

REL = ('antes de', 'é um tipo de', 'faz parte de', 'influencia', 'possui', 'inibe')
ORDEM = REL[:2]
LIMITE = 256
ZERO = b''
MOTOR = None
LARGURAS = {8*w*w:w for w in (1,2,4,8,16,32)}

def largura(n):
    return 1 << (max(1,(n+7)//8)-1).bit_length()


def ampliar(fatos,n):
    w = largura(n)
    if not fatos or len(next(iter(fatos.values()))) == 8*w*w:
        return fatos
    novo = {}
    for r,m in fatos.items():
        antiga = LARGURAS[len(m)]
        v = bytearray(8*w*w)
        for i in range(8*antiga):
            v[i*w:i*w+antiga] = m[i*antiga:(i+1)*antiga]
        novo[r] = bytes(v)
    return novo


def ler(s):
    s = ' '.join(s.casefold().split()).removesuffix('.')
    if ' não possui ' in s:
        s = s.replace(' não possui ', ' nega_posse ')
    op = [r for r in REL + ('nega_posse',) if ' '+r+' ' in s]
    if len(op) != 1 or '?' in s:
        raise ValueError
    a, b = s.split(' '+op[0]+' ')
    if not (0 < len(a) <= 48 and 0 < len(b) <= 48):
        raise ValueError
    return a, ('não possui' if op[0]=='nega_posse' else op[0]), b


def linha(m, i):
    if not m:
        return 0
    if len(m)==8:
        return m[i]
    w = LARGURAS.get(len(m),8)
    return int.from_bytes(m[w*i:w*i+w], 'little')


def onda(estado, n):
    # Nenhum resultado deste passo alimenta outro cálculo do mesmo passo.
    futuro = estado.copy()
    for r in ORDEM:
        if r not in estado:
            continue
        m = estado[r]
        nova = bytearray(m)
        for i in range(n):
            viz = total = linha(m, i)
            while viz:
                j = viz.bit_length()-1
                total |= linha(m, j)
                viz ^= 1 << j
            if total & (1 << i):
                raise ValueError('ciclo')
            w = LARGURAS[len(m)]
            nova[w*i:w*i+w] = total.to_bytes(w, 'little')
        futuro[r] = bytes(nova)
    return futuro



def bloco(args):
    inicio, linhas, estado = args
    saida = bytearray(len(linhas))
    for k, (pos, neg) in enumerate(linhas):
        valor = estado[inicio+k] - 1
        for mascara, sinal in ((pos, 1), (neg, -1)):
            while mascara:
                j = mascara.bit_length()-1
                valor += sinal * estado[j]
                mascara ^= 1 << j
        saida[k] = max(0, min(3, valor))
    return bytes(saida)


def entradas(base):
    nomes, fatos = base
    linhas = [[0, 0] for _ in nomes]
    for col, r in enumerate(('influencia', 'inibe')):
        for i in range(len(nomes)):
            m = linha(fatos.get(r, ZERO), i)
            while m:
                j = m.bit_length()-1
                linhas[j][col] |= 1 << i
                m ^= 1 << j
    return linhas


def passo(linhas, estado, pool=None):
    if pool is None:
        if MOTOR and len(estado)>=32:
            return MOTOR.preparar(linhas)(estado)
        return bloco((0, linhas, estado))
    meio = (len(estado)+1)//2
    tarefas = [(0, linhas[:meio], estado), (meio, linhas[meio:], estado)]
    return b''.join(pool.map(bloco, tarefas))


def simular(teia, ativos, limite=64, pool=None):
    base = teia.base
    nomes = base[0]
    if not ativos or not set(ativos).issubset(nomes) or not 1 <= limite <= 256:
        raise ValueError('Confira os nomes e o limite de rodadas.')
    linhas = entradas(base)
    estado = bytes(2 if x in ativos else 0 for x in nomes)
    rapido = MOTOR.preparar(linhas) if MOTOR and pool is None and len(nomes)>=32 else None
    vistos = {estado: 0}
    for t in range(1, limite+1):
        novo = rapido(estado) if rapido else passo(linhas, estado, pool)
        if novo in vistos:
            periodo = t-vistos[novo]
            return ('estável' if periodo == 1 else 'oscilação', periodo, [*vistos, novo])
        vistos[novo] = t
        estado = novo
    return 'limite', None, list(vistos)


def mostrar(t, frase):
    comando, _, lista = frase.strip().casefold().partition(' ')
    ativos = [x.strip() for x in lista.split(',')]
    if comando == 'paralelo':
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(2) as pool:
            resultado = simular(t, ativos, pool=pool)
    else:
        resultado = simular(t, ativos)
    tipo, periodo, trilha = resultado
    print('Ordem dos conceitos:', *t.base[0])
    for i, estado in enumerate(trilha):
        print(i, *estado)
    print(tipo, 'período', periodo or 'indeterminado')



class Associacoes:
    """Dois planos de bits. Cada par tem força de 0 a 3."""
    __slots__ = ('baixo','alto')

    def __init__(self):
        self.baixo = [0]*64
        self.alto = [0]*64

    def ler(self, i):
        return self.baixo[i], self.alto[i]

    def gravar(self, i, a, b):
        self.baixo[i], self.alto[i] = a,b

    def aprender(self, ids):
        ids = set(ids)
        mascara = sum(1 << i for i in ids)
        # Linhas independentes. Incremento saturado em paralelo por bits.
        for i in ids:
            a,b = self.ler(i)
            mudar = (mascara ^ (1 << i)) & ~(a & b)
            self.gravar(i, a ^ mudar, b | (a & mudar))

    def enfraquecer(self):
        for i in range(64):
            a,b = self.ler(i)
            self.gravar(i,b & ~a, b & a)

    def lembrar(self, ids):
        if len(set(ids)) < 2:
            return None
        comuns = -1
        fortes = comuns
        for i in ids:
            a,b = self.ler(i)
            comuns &= a | b
            fortes &= b
        candidatos = fortes or comuns
        if candidatos and not candidatos & (candidatos-1):
            return candidatos.bit_length()-1
        return None

    def tamanho(self):
        itens = [self,self.baixo,self.alto,*self.baixo,*self.alto]
        return sum({id(x):sys.getsizeof(x) for x in itens}.values())


class Compacta(Associacoes):
    __slots__ = ()

    def __init__(self):
        self.baixo = bytearray(512)
        self.alto = bytearray(512)

    def ler(self,i):
        return linha(self.baixo,i), linha(self.alto,i)

    def gravar(self,i,a,b):
        self.baixo[8*i:8*i+8] = a.to_bytes(8,'little')
        self.alto[8*i:8*i+8] = b.to_bytes(8,'little')

    def tamanho(self):
        return sum(map(sys.getsizeof,(self,self.baixo,self.alto)))


class Direta(Associacoes):
    __slots__ = ()

    def __init__(self):
        from array import array
        self.baixo = array("Q",[0])*64
        self.alto = array("Q",[0])*64

    def tamanho(self):
        return sum(map(sys.getsizeof,(self,self.baixo,self.alto)))


def comparar():
    from timeit import repeat
    from statistics import median
    grupos = [(i,i+1,i+2) for i in range(0,60,3)] + [(60,61,62),(60,61,63)]
    for classe in (Associacoes,Compacta,Direta,Adaptativa):
        def treino():
            m = classe()
            for g in grupos*2:
                m.aprender(g)
            return m
        m = treino()
        pistas = [(g[j-1],g[j-2]) for g in grupos for j in range(3)]
        def consultas():
            return [m.lembrar(p) for p in pistas]
        esperado = [None if set(p)=={60,61} else x for p,x in
                    zip(pistas,[x for g in grupos for x in g])]
        if consultas()!=esperado:
            raise AssertionError(classe)
        print(classe.__name__,m.tamanho(),'bytes, 66 verificações corretas')
        for f,n in ((treino,44),(consultas,66)):
            print(f.__name__,round(median(repeat(f,number=300,repeat=7))*1e6/(300*n),3),'us/op')



def grupos(base, referencia=False):
    """Agrupa por pares de propriedades e une descrições de grupos idênticos.
    Grupos podem se sobrepor. Nenhum fato novo é gravado."""
    nomes, fatos = base
    m = fatos.get('possui')
    if not m:
        return {}
    n = len(nomes)
    colunas = {}
    for i in range(n):
        bits = linha(m, i)
        while bits:
            j = bits.bit_length()-1
            bits ^= 1 << j
            if referencia:
                colunas.setdefault(j,set()).add(i)
            else:
                colunas[j] = colunas.get(j,0) | (1 << i)
    saida = {}
    chaves = [j for j,v in colunas.items()
              if (len(v) if referencia else v.bit_count()) >= 2]
    for k,j in enumerate(chaves):
        for h in chaves[:k]:
            comum = colunas[j] & colunas[h]
            if referencia:
                if len(comum)<2:
                    continue
                comum = sum(1 << i for i in comum)
            elif comum.bit_count()<2:
                continue
            saida[comum] = saida.get(comum,0) | (1 << h) | (1 << j)
    return saida


def descrever(base):
    def lista(bits):
        return ', '.join(sorted(x for i,x in enumerate(base[0]) if bits & (1<<i)))
    return '\n'.join(sorted(f'{lista(g)} — em comum: {lista(p)}'
                            for g,p in grupos(base).items())) or 'Nenhum grupo com duas propriedades comuns.'


def medir():
    from timeit import repeat
    from statistics import median
    import tracemalloc
    import random
    rng = random.Random(42)
    for caso in range(100):
        m = b''.join(rng.getrandbits(12).to_bytes(8,'little') for _ in range(12))
        base = tuple(range(12)), {'possui':m}
        if grupos(base) != grupos(base,True):
            raise AssertionError(caso)
    print('100 comparações corretas')
    t = Teia()
    t.responder(';'.join(f'o{i} possui p{(i+j)%16}' for i in range(48) for j in range(4)))
    for ref in (True,False):
        def consulta():
            return grupos(t.base,ref)
        tempo = median(repeat(consulta,number=500,repeat=7))*2000
        tracemalloc.start()
        resultado = consulta()
        pico = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        print('conjuntos' if ref else 'bits', len(resultado),'grupos',round(tempo,2),'us',pico,'bytes de pico')



def sugerir(base, alvo):
    """Todos os outros membros com duas ou mais propriedades em comum.
    Exige ao menos dois pares e unanimidade nos registros disponíveis."""
    nomes, fatos = base
    m = fatos.get('possui', ZERO)
    pistas = linha(m, alvo)
    if pistas.bit_count() < 2:
        return 0, 0
    pares = 0
    possibilidades = ((1 << len(nomes))-1) & ~pistas & ~(1 << alvo)
    for i in range(len(nomes)):
        if i == alvo:
            continue
        props = linha(m, i)
        if (props & pistas).bit_count() >= 2:
            pares |= 1 << i
            possibilidades &= props
    possibilidades &= ~linha(fatos.get('não possui', ZERO), alvo)
    return (possibilidades if pares.bit_count() >= 2 else 0), pares


def hipoteses(base, nome):
    nomes, fatos = base
    if nome not in nomes:
        return 'Nome desconhecido.'
    alvo = nomes.index(nome)
    itens, pares = sugerir(base, alvo)
    if not itens:
        return 'Sem hipótese por consenso.'
    def listar(bits):
        return ', '.join(sorted(x for j,x in enumerate(nomes) if bits & (1 << j)))
    return (f'Hipótese: {nome} talvez possua {listar(itens)}. '
            f'Exemplos com pelo menos duas características em comum: {listar(pares)}.')


def avaliar(base, consulta):
    nomes, fatos = base
    a,r,b = ler(consulta.removesuffix('?'))
    if r != 'possui' or a not in nomes or b not in nomes:
        return 'Dados insuficientes. Use avaliar A possui B com nomes conhecidos.'
    alvo, bit = nomes.index(a), 1 << nomes.index(b)
    pos = fatos.get('possui', ZERO)
    neg = fatos.get('não possui', ZERO)
    if linha(pos,alvo) & bit:
        return 'Registro positivo.'
    if linha(neg,alvo) & bit:
        return 'Registro negativo. Hipótese descartada.'
    candidatos, pares = sugerir(base, alvo)
    total = pares.bit_count()
    sim = nao = 0
    while pares:
        i = pares.bit_length()-1
        pares ^= 1 << i
        if linha(pos,i) & bit:
            sim += 1
        elif linha(neg,i) & bit:
            nao += 1
    if candidatos & bit:
        status = 'Hipótese por consenso.'
    elif nao:
        status = 'Hipótese suspensa por contraexemplo.'
    else:
        status = 'Evidência insuficiente.'
    return (f'{status} Favoráveis: {sim}. Contrários: {nao}. '
            f'Sem registro: {total-sim-nao}.')


def revisao():
    from statistics import median
    from timeit import repeat
    import tracemalloc
    t = Teia()
    t.responder('pardal possui asas;pardal possui penas;pardal possui voo;águia possui asas;águia possui penas;águia possui voo;pinguim possui asas;pinguim possui penas')
    for cmd in ('hipóteses pinguim','pinguim não possui voo',
                'hipóteses pinguim','pinguim possui voo?',
                'ave possui asas;ave possui penas','avaliar ave possui voo'):
        print(cmd, t.responder(cmd))
    def consulta():
        return t.responder('avaliar ave possui voo')
    us = median(repeat(consulta,number=3000,repeat=7))*1e6/3000
    tracemalloc.start()
    consulta()
    pico = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    print('Consulta com texto:',round(us,2),'us, pico temporário',pico,'bytes')


def validar():
    import tracemalloc
    from timeit import repeat
    from statistics import median
    # 8 famílias artificiais, 4 objetos e 4 atributos por família.
    t = Teia()
    t.responder(';'.join(f'o{i} possui p{4*(i//4)+j}' for i in range(32) for j in range(4)))
    nomes, fatos = t.base
    acertos = 0
    for i in range(32):
        alvo = nomes.index(f'o{i}')
        for j in range(4):
            bit = 1 << nomes.index(f'p{4*(i//4)+j}')
            m = bytearray(fatos['possui'])
            m[8*alvo:8*alvo+8] = (linha(m,alvo) & ~bit).to_bytes(8,'little')
            base = nomes, {'possui':bytes(m)}
            acertos += sugerir(base,alvo)[0] == bit
    print('Ocultações recuperadas:', acertos, '/128')
    if acertos != 128:
        raise AssertionError
    def consulta():
        return sugerir(base,alvo)
    tempo = median(repeat(consulta,number=2000,repeat=7))*500
    tracemalloc.start()
    consulta()
    pico = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    print('Último caso, sem texto:',round(tempo,2),'us',pico,'bytes temporários')


class Adaptativa(Associacoes):
    __slots__=()

    def __init__(self):
        from array import array
        self.baixo=array('Q')
        self.alto=array('Q')

    def aprender(self,ids):
        falta=max(ids)+1-len(self.baixo)
        if max(ids)>=64 and not isinstance(self.baixo,list):
            self.baixo=list(self.baixo)
            self.alto=list(self.alto)
        if falta>0:
            self.baixo.extend([0]*falta)
            self.alto.extend([0]*falta)
        super().aprender(ids)

    def tamanho(self):
        if isinstance(self.baixo,list):
            return super().tamanho()
        return sum(map(sys.getsizeof,(self,self.baixo,self.alto)))

    def ler(self,i):
        return super().ler(i) if i<len(self.baixo) else (0,0)

    def enfraquecer(self):
        for i in range(len(self.baixo)):
            a,b=self.ler(i)
            self.gravar(i,b & ~a,b & a)


class Teia:
    def __init__(self):
        self.base = ((), {})
        self.mem = None

    def associar(self, comando, lista):
        nomes, fatos = self.base
        if comando == 'enfraquecer':
            if self.mem:
                self.mem.enfraquecer()
            return 'Pesos reduzidos.'
        itens = {x.strip() for x in lista.split(',')}
        novos = itens.difference(nomes)
        if len(itens)<2 or any(not x or len(x)>48 for x in itens):
            return 'Use dois ou mais nomes diferentes separados por vírgula.'
        if comando == 'aprender':
            if len(nomes)+len(novos)>LIMITE:
                return 'Limite de 256 nomes. Nada mudou.'
            nomes += tuple(sorted(novos))
            if self.mem is None:
                self.mem = Adaptativa()
            self.mem.aprender([nomes.index(x) for x in itens])
            self.base = nomes,ampliar(fatos,len(nomes))
            return 'Associação registrada.'
        if self.mem and not novos:
            j = self.mem.lembrar([nomes.index(x) for x in itens])
            if j is not None:
                return 'Sugestão: '+nomes[j]
        return 'Sem sugestão única.' 

    def responder(self, texto):
        texto = texto.strip()
        if texto.casefold() == 'grupos':
            return descrever(self.base)
        cmd, _, lista = texto.casefold().partition(' ')
        if cmd == 'avaliar':
            try:
                return avaliar(self.base, lista)
            except ValueError:
                return 'Use avaliar A possui B.'
        if cmd in ('hipóteses','hipoteses'):
            return hipoteses(self.base, ' '.join(lista.split()))
        if cmd in ('aprender','lembrar') or texto.casefold() == 'enfraquecer':
            return self.associar(cmd, lista)
        nomes, atual = self.base
        try:
            if texto.endswith('?') and ';' not in texto:
                a, r, b = ler(texto[:-1])
                if a == b and r in ORDEM:
                    return 'Não.'
                if a not in nomes or b not in nomes:
                    return 'Ainda não sei.'
                i, j = nomes.index(a), nomes.index(b)
                m = atual.get(r, ZERO)
                if linha(m, i) & (1 << j):
                    origem = 'Registro informado'
                    if r in ORDEM and linha(atual.get('ded:'+r,ZERO),i) & (1<<j):
                        origem = 'Dedução por transitividade'
                    return f'Sim. {a} {r} {b}. {origem}.'
                if r in ('possui','não possui'):
                    inversa = 'possui' if r == 'não possui' else 'não possui'
                    if linha(atual.get(inversa,ZERO),i) & (1<<j):
                        return f'Não. Registro informado: {a} {inversa} {b}.'
                if r in ORDEM and linha(m, j) & (1 << i):
                    return 'Não.'
                return 'Ainda não sei.'
            fatos = [ler(f) for f in texto.split(';')]
            novos = {x for a,r,b in fatos for x in (a,b)} - set(nomes)
            if len(nomes)+len(novos) > LIMITE:
                return 'Limite de 256 nomes. Nada mudou.'
            nomes += tuple(sorted(novos))
            w = largura(len(nomes))
            atual = ampliar(atual,len(nomes))
            mudancas = {}
            for a,r,b in fatos:
                if r not in mudancas:
                    mudancas[r] = bytearray(atual[r]) if r in atual else bytearray(8*w*w)
                i,j = nomes.index(a), nomes.index(b)
                mudancas[r][w*i+j//8] |= 1 << (j%8)
            estado = atual | {r:bytes(m) for r,m in mudancas.items()}
            if 'não possui' in estado and 'possui' in estado:
                if int.from_bytes(estado['possui'],'little') & int.from_bytes(estado['não possui'],'little'):
                    return 'Propriedade contraditória. Lote inteiro recusado.'
            # Marca só as conclusões indiretas. Uma declaração posterior
            # substitui essa marca. As matrizes permanecem no lote atômico.
            diretas = {}
            for r in ORDEM:
                if r in mudancas:
                    bits = int.from_bytes(estado[r],'little')
                    indiretas = int.from_bytes(atual.get('ded:'+r,ZERO),'little')
                    diretas[r] = bits & ~indiretas
            for a,r,b in fatos:
                if r in diretas:
                    diretas[r] |= 1 << (8*w*nomes.index(a)+nomes.index(b))
            passos = 0
            while diretas:
                proximo = onda(estado, len(nomes))
                if proximo == estado:
                    break
                passos += 1
                estado = proximo
            for r, bits in diretas.items():
                pendentes = int.from_bytes(estado[r],'little') & ~bits
                if pendentes:
                    estado['ded:'+r] = pendentes.to_bytes(8*w*w,'little')
                else:
                    estado.pop('ded:'+r,None)
            self.base = nomes, estado
            return f'Lote aceito. Rodadas com novas deduções: {passos}.'
        except ValueError as erro:
            if str(erro) == 'ciclo':
                return 'Ordem contraditória. Lote inteiro recusado.'
            return 'Formato inválido. Nada mudou.'


class Conversa:
    """Contexto de uma pergunta. Nomes existentes são compartilhados com a teia."""
    __slots__ = ('teia','ultima')

    def __init__(self):
        self.teia = Teia()
        self.ultima = None

    def explicar(self):
        if not self.ultima:
            return 'A qual pergunta você se refere?'
        a,r,b = self.ultima
        if r=='resumo':
            return 'O resumo combina os registros e as pistas de '+a+'.'
        nomes, fatos = self.teia.base
        if a == b and r in ORDEM:
            return 'A relação é estrita e exclui o próprio elemento.'
        if a not in nomes or b not in nomes:
            return 'Falta um dos conceitos na teia.'
        i,j = nomes.index(a),nomes.index(b)
        m = fatos.get(r,ZERO)
        if r in ORDEM and linha(m,j) & (1<<i):
            i,j = j,i
        if linha(m,i) & (1<<j):
            if r in ORDEM and linha(fatos.get('ded:'+r,ZERO),i) & (1<<j):
                caminho = [nomes[i]]
                indiretas = fatos['ded:'+r]
                while i != j:
                    viz = linha(m,i) & ~linha(indiretas,i)
                    i = next(k for k in range(len(nomes)) if viz & (1<<k)
                             and (k==j or linha(m,k) & (1<<j)))
                    caminho.append(nomes[i])
                return 'Dedução por transitividade: '+(' '+r+' ').join(caminho)+'.'
            return f'Você informou que {nomes[i]} {r} {nomes[j]}.'
        if r in ('possui','não possui'):
            outro = 'possui' if r=='não possui' else 'não possui'
            if linha(fatos.get(outro,ZERO),i) & (1<<j):
                return f'Você informou que {a} {outro} {b}.'
            return 'Falta um registro direto. '+avaliar(self.teia.base,a+' possui '+b)
        return 'Não encontrei registro nem dedução para essa relação.'

    def analisar(self, nome):
        nomes, fatos = self.teia.base
        if nome not in nomes:
            return 'Nome desconhecido.'
        i = nomes.index(nome)
        props = linha(fatos.get('possui', ZERO), i)
        vetos = linha(fatos.get('não possui', ZERO), i)
        def lista(bits):
            return ', '.join(sorted(x for j,x in enumerate(nomes) if bits >> j & 1)) or 'nenhum'
        texto = ['Atributos informados: '+lista(props),
                 'Registros negativos: '+lista(vetos)]
        pares = 0
        for membros in grupos(self.teia.base):
            if membros >> i & 1:
                pares |= membros
        texto.append('Pares de grupo: '+lista(pares & ~(1<<i)))
        texto.append(hipoteses(self.teia.base,nome))
        pistas = [j for j in range(len(nomes)) if props >> j & 1]
        if self.teia.mem and len(pistas)>=2:
            j = self.teia.mem.lembrar(pistas)
            if j is not None and j != i:
                if vetos >> j & 1:
                    texto.append('Associação bloqueada por negativa: '+nomes[j])
                else:
                    texto.append('Associação aprendida (pista): '+nomes[j])
        if 'influencia' in fatos or 'inibe' in fatos:
            inicio = props | (1<<i)
            estado = bytes(2 if inicio >> j & 1 else 0 for j in range(len(nomes)))
            sinais = passo(entradas(self.teia.base),estado)
            novos = sum(1<<j for j,x in enumerate(sinais) if x and not estado[j])
            texto.append('Ativações após filtrar negativas (simulação): '+lista(novos & ~vetos))
        return '\n'.join(texto)

    def observar(self, dados):
        # Uma observação declarada ensina coocorrência em memória.
        # Nenhum resultado inferido alimenta o treinamento.
        nome, sep, itens = dados.partition(':')
        nome = nome.strip()
        attrs = sorted({x.strip() for x in itens.split(',')})
        if (not sep or not nome or not all(attrs) or nome in attrs
                or any(z in dados for z in (';','?')) or ',' in nome):
            return 'Use observar nome: atributo, atributo'
        lote = ';'.join(nome+' possui '+x for x in attrs)
        try:
            if any(ler(frase)!=(nome,'possui',x) for frase,x in zip(lote.split(';'),attrs)):
                raise ValueError
        except ValueError:
            return 'Observação inválida.'
        resposta = self.teia.responder(lote)
        if resposta.startswith('Lote aceito'):
            ids = [self.teia.base[0].index(x) for x in [nome]+attrs]
            if self.teia.mem is None:
                self.teia.mem = Adaptativa()
            self.teia.mem.aprender(ids)
            return 'Observação registrada. Associações atualizadas.'
        return resposta

    def responder(self, texto):
        q = ' '.join(texto.casefold().split())
        if q.startswith('observar '):
            self.ultima = None
            return self.observar(q[9:])
        if q.startswith('analisar '):
            self.ultima = None
            return self.analisar(q[9:])
        if q == 'analisar':
            return self.analisar(self.ultima[0]) if self.ultima else 'Qual conceito?'
        if q == 'limpar contexto':
            self.ultima = None
            return 'Contexto limpo.'
        if q.rstrip('?.') in ('por quê','por que','porque','explique','como sabe'):
            return self.explicar()
        if '?' not in q:
            self.ultima = None
            return self.teia.responder(texto)
        anterior, self.ultima = self.ultima, None
        if ';' in q or not q.endswith('?') or q.count('?') != 1:
            return 'Faça uma pergunta por vez.'
        frase = q[:-1].strip().removeprefix('e ')
        if frase.startswith(('quais são as características de ', 'o que sabemos sobre ', 'o que você sabe sobre ')):
            alvo = frase.split(' sobre ',1)[-1].removeprefix('quais são as características de ')
            if alvo not in self.teia.base[0]:
                alvo = alvo.removeprefix('o ').removeprefix('a ')
            if alvo in ('ele','ela') and anterior:
                alvo = anterior[0]
            if alvo in self.teia.base[0]:
                self.ultima = (alvo,'resumo','')
            return self.analisar(alvo)
        frase = frase.replace(' vem antes de ', ' antes de ').replace(' acontece antes de ', ' antes de ')
        frase = frase.replace(' não apresenta ', ' não possui ').replace(' apresenta ', ' possui ')
        for prefixo in ('será que ', 'é verdade que ', 'o ', 'a '):
            if frase.startswith(prefixo) and not frase[len(prefixo):].startswith(
                    REL+('tem ', 'não tem ', 'não possui ', 'voa','não voa')):
                frase = frase[len(prefixo):]
        frase = frase.replace(' não tem ', ' não possui ').replace(' tem ', ' possui ')
        for fim,rel in [(' não voa','não possui'),(' voa','possui')]:
            if frase.endswith(fim):
                frase = frase[:-len(fim)]+' '+rel+' voo'
                break
        try:
            a,r,b = ler(frase)
        except ValueError:
            return 'Reformule com sujeito e relação, por exemplo: pinguim tem asas?'
        if a in ('ele','ela','isso'):
            if not anterior:
                return 'De quem você está falando?'
            a = anterior[0]
        nomes = self.teia.base[0]
        if b == 'voo' and 'voo' not in nomes and 'capacidade de voar' in nomes:
            b = 'capacidade de voar'
        self.ultima = tuple(nomes[nomes.index(x)] if x in nomes else x for x in (a,r,b))
        resposta = self.teia.responder(f'{a} {r} {b}?')
        if b in ('voo','capacidade de voar') and r=='possui':
            if resposta.startswith('Não.'):
                return f'Não. Segundo o registro, {a} não voa.'
            if resposta.startswith('Sim.'):
                return f'Sim. Segundo o registro, {a} voa.'
        return resposta


def contexto():
    from timeit import repeat
    from statistics import median
    import tracemalloc
    c = Conversa()
    c.responder('pinguim possui asas;pinguim não possui voo')
    def turno():
        return c.responder('E ele voa?')
    for q in ('O pinguim tem asas?', 'E ele voa?', 'Por quê?'):
        print(q,c.responder(q))
    tempo = median(repeat(turno,number=2000,repeat=7))*500
    tracemalloc.start()
    turno()
    pico = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    print('us/turno',round(tempo,2),'pico temporário',pico,'tupla',sys.getsizeof(c.ultima))


def testar():
    import unittest
    from itertools import permutations

    class Casos(unittest.TestCase):
        def test_ordens(self):
            fatos = ['a antes de b','b antes de c','a antes de d','d antes de c',
                     'x é um tipo de y','y é um tipo de z']
            modelo = Teia()
            modelo.responder(';'.join(fatos))
            for p in permutations(fatos):
                t = Teia()
                self.assertEqual(t.responder(';'.join(p))[-2:], '1.')
                self.assertEqual(t.base, modelo.base)
                self.assertTrue(t.responder('a antes de c?').startswith('Sim'))
                self.assertTrue(t.responder('x é um tipo de z?').startswith('Sim'))

        def test_barreira(self):
            m = bytearray(512)
            m[0],m[8],m[16] = 2,4,8
            s = onda({REL[0]:bytes(m)},4)
            self.assertEqual(s[REL[0]][0],6)
            self.assertEqual(onda(s,4)[REL[0]][0],14)

        def test_recusa(self):
            t = Teia()
            t.responder('a antes de b')
            antes = t.base
            self.assertIn('recusado',t.responder('b antes de c;c antes de a;x possui y'))
            self.assertIs(antes,t.base)

        def test_conservador(self):
            for r in REL[2:]:
                t = Teia()
                t.responder(f'a {r} b;b {r} c')
                self.assertTrue(t.responder(f'a {r} b?').startswith('Sim'))
                self.assertEqual(t.responder(f'a {r} c?'),'Ainda não sei.')

        def test_reciproca(self):
            t = Teia()
            t.responder('a influencia b;b influencia a')
            for q in ('a influencia b?', 'b influencia a?'):
                self.assertTrue(t.responder(q).startswith('Sim'))

        def test_separacao(self):
            t = Teia()
            t.responder('a antes de b;b influencia c')
            self.assertEqual(t.responder('a influencia c?'),'Ainda não sei.')
            self.assertEqual(t.responder('b antes de a?'),'Não.')

        def test_limite(self):
            t = Teia()
            t.responder(';'.join(f'n{i} antes de n{i+1}' for i in range(63)))
            self.assertTrue(t.responder('n0 antes de n63?').startswith('Sim'))
            self.assertIn('Limite',t.responder('aprender '+','.join('z'+str(i) for i in range(193))))
            self.assertEqual(len(t.base[1][REL[0]]),512)

        def test_oscilacao(self):
            t = Teia()
            t.responder('a influencia b;a influencia d;c influencia b;c influencia d;b influencia a;b influencia c;d influencia a;d influencia c;a inibe a;b inibe b;c inibe c;d inibe d')
            tipo,p,trilha = simular(t,['a','c'])
            self.assertEqual((tipo,p),('oscilação',2))
            self.assertEqual(trilha[1],bytes([0,3,0,3]))

        def test_reforco(self):
            t = Teia()
            t.responder('a influencia b;b influencia a')
            self.assertEqual(simular(t,['a','b'])[2][-1],bytes([3,3]))

        def test_limite_rodadas(self):
            t = Teia()
            t.responder('a influencia b')
            self.assertEqual(simular(t,['a'],1)[0],'limite')

        def test_freio(self):
            t = Teia()
            t.responder('a influencia c;b inibe c')
            self.assertEqual(simular(t,['a','b'])[2][1],bytes([1,1,0]))

        def test_paralelo(self):
            from concurrent.futures import ProcessPoolExecutor
            t = Teia()
            t.responder('a influencia b;b influencia a;c inibe b;b influencia c')
            with ProcessPoolExecutor(2) as pool:
                for i in range(1,8):
                    x = [v for j,v in enumerate('abc') if i & (1<<j)]
                    self.assertEqual(simular(t,x),simular(t,x,pool=pool))

        def test_associar(self):
            t = Teia()
            t.responder('aprender sol, luz, calor')
            self.assertEqual(t.responder('lembrar luz, sol'),'Sugestão: calor')
            self.assertEqual(t.responder('sol influencia calor?'),'Ainda não sei.')

        def test_empate(self):
            t = Teia()
            for x in 'cd':
                t.responder('aprender a,b,'+x)
            self.assertEqual(t.responder('lembrar a,b'),'Sem sugestão única.')
            t.responder('aprender c,b,a')
            self.assertEqual(t.responder('lembrar b,a'),'Sugestão: c')

        def test_decaimento(self):
            for classe in (Associacoes,Compacta,Direta,Adaptativa):
                m = classe()
                for _ in range(6):
                    m.aprender([0,1,63])
                for _ in range(3):
                    self.assertEqual(m.lembrar([0,1]),63)
                    m.enfraquecer()
                self.assertIsNone(m.lembrar([0,1]))

        def test_nomes(self):
            t = Teia()
            t.responder('aprender a,b,c')
            t.responder('a antes de d')
            self.assertEqual(t.responder('lembrar d,b'),'Sem sugestão única.')
            self.assertEqual(t.responder('lembrar a,b'),'Sugestão: c')

        def test_grupos(self):
            t = Teia()
            t.responder('gato possui pelos;cão possui pelos;cão possui patas;gato possui patas')
            antes = t.base
            self.assertEqual(t.responder('grupos'),'cão, gato — em comum: patas, pelos')
            self.assertIs(t.base,antes)

        def test_sobreposicao(self):
            t = Teia()
            fatos = 'a possui x;a possui y;b possui x;b possui y;b possui z;c possui y;c possui z'
            t.responder(fatos)
            self.assertEqual(t.responder('grupos'),'a, b — em comum: x, y\nb, c — em comum: y, z')
            u = Teia()
            for f in reversed(fatos.split(';')):
                u.responder(f)
            self.assertEqual(t.responder('grupos'),u.responder('grupos'))

        def test_sem_grupo(self):
            t = Teia()
            t.responder('a possui x;b possui x;a influencia y;b influencia y')
            self.assertEqual(grupos(t.base),{})

        def test_reunir(self):
            t = Teia()
            t.responder(';'.join(f'{i} possui {j}' for i in 'ab' for j in 'xyz'))
            self.assertEqual(t.responder('grupos'),'a, b — em comum: x, y, z')

        def test_origem(self):
            t = Teia()
            t.responder('a antes de b;b antes de c')
            self.assertIn('Dedução',t.responder('a antes de c?'))
            t.responder('c antes de d')
            self.assertIn('Dedução',t.responder('a antes de c?'))
            t.responder('a antes de c')
            self.assertIn('Registro',t.responder('a antes de c?'))
            self.assertIn('Dedução',t.responder('a antes de d?'))

        def test_hipotese(self):
            t = Teia()
            t.responder('a possui x;a possui y;b possui x;b possui y;b possui z')
            self.assertIn('Sem hipótese',t.responder('hipóteses a'))
            t.responder('c possui x;c possui y;c possui z')
            antes = t.base
            self.assertIn('talvez possua z',t.responder('hipóteses a'))
            self.assertIs(antes,t.base)
            self.assertEqual(t.responder('a possui z?'),'Ainda não sei.')
            t.responder('d possui x;d possui y')
            self.assertIn('Sem hipótese',t.responder('hipóteses a'))

        def test_desconhecido(self):
            self.assertEqual(Teia().responder('hipoteses ave'),'Nome desconhecido.')

        def test_lote_invalido(self):
            t = Teia()
            t.responder('a antes de b;b antes de c')
            t.responder('a antes de c;c antes de a')
            self.assertIn('Dedução',t.responder('a antes de c?'))

        def test_revisar(self):
            t = Teia()
            t.responder('a possui x;a possui y;b possui x;b possui y;b possui z;c possui x;c possui y;c possui z')
            self.assertIn('Hipótese por consenso',t.responder('avaliar a possui z'))
            t.responder('a não possui z')
            self.assertIn('Sem hipótese',t.responder('hipóteses a'))
            self.assertTrue(t.responder('a possui z?').startswith('Não.'))
            self.assertTrue(t.responder('a não possui z?').startswith('Sim.'))
            t.responder('d possui x;d possui y')
            self.assertIn('contraexemplo',t.responder('avaliar d possui z'))
            self.assertEqual(t.responder('d possui z?'),'Ainda não sei.')

        def test_conflito_posse(self):
            for lote in ('a possui b;a não possui b','a não possui b;a possui b'):
                t = Teia()
                antes = t.base
                self.assertIn('recusado',t.responder(lote))
                self.assertIs(t.base,antes)

        def test_ausencia(self):
            t = Teia()
            t.responder('a possui x;a possui y;b possui x;b possui y;c possui z')
            self.assertIn('Contrários: 0. Sem registro: 1',t.responder('avaliar a possui z'))
            self.assertNotIn('não possui', t.base[1])

        def test_negativo_anterior(self):
            t = Teia()
            t.responder('a não possui x')
            antes = t.base
            self.assertIn('recusado',t.responder('c possui y;a possui x'))
            self.assertIs(antes,t.base)

        def test_dialogo(self):
            c = Conversa()
            c.responder('pinguim possui asas;pinguim não possui voo')
            for q in ('O pinguim tem asas?', 'Será que o pinguim possui asas?', 'Pinguim tem asas?'):
                self.assertTrue(c.responder(q).startswith('Sim.'))
            self.assertTrue(c.responder('E ele voa?').startswith('Não.'))
            self.assertIn('não possui voo',c.responder('Por quê?'))

        def test_sem_foco(self):
            c = Conversa()
            self.assertIn('quem',c.responder('Ele voa?'))
            c.responder('O gato tem pelos?')
            c.responder('limpar contexto')
            self.assertIn('quem',c.responder('Ele voa?'))

        def test_explicacao(self):
            c = Conversa()
            c.responder('a antes de b;b antes de c;c antes de d')
            self.assertIn('Dedução',c.responder('a antes de d?'))
            self.assertIn('a antes de b antes de c antes de d',c.responder('Por quê?'))

        def test_mudar_foco(self):
            c = Conversa()
            c.responder('pinguim não possui voo;águia possui voo')
            c.responder('O pinguim voa?')
            c.responder('A águia voa?')
            self.assertIn('águia voa',c.responder('E ela voa?'))

        def test_consulta_segura(self):
            c = Conversa()
            antes = c.teia.base
            c.responder('ele voa?;a possui b')
            self.assertIs(antes,c.teia.base)
            self.assertIn('não sei',c.responder('O pato voa?'))
            self.assertIn('Falta',c.responder('Por quê?'))

        def test_integrar(self):
            c = exemplo()
            antes = c.teia.base
            c.responder('O pinguim tem asas?')
            resumo = c.responder('analisar')
            for termo in ('Pares de grupo: pardal, águia','talvez possua voo','(pista): voo','(simulação): voo'):
                self.assertIn(termo,resumo)
            self.assertIs(antes,c.teia.base)
            self.assertEqual(c.responder('E ele voa?'),'Ainda não sei.')

        def test_veto(self):
            c = exemplo()
            c.responder('pinguim não possui voo')
            resumo = c.responder('analisar pinguim')
            self.assertIn('bloqueada',resumo)
            self.assertNotIn('talvez possua voo',resumo)
            self.assertNotIn('(simulação): voo',resumo)

        def test_novo(self):
            self.assertEqual(Conversa().responder('analisar estrela'),'Nome desconhecido.')

    resultado = unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(Casos))
    if not resultado.wasSuccessful():
        raise SystemExit(1)


def exemplo():
    c = Conversa()
    c.responder('pinguim possui asas;pinguim possui penas;pardal possui asas;pardal possui penas;pardal possui voo;águia possui asas;águia possui penas;águia possui voo;asas influencia voo')
    c.responder('aprender asas, penas, voo')
    return c


if __name__ == '__main__':
    if len(sys.argv)>1 and sys.argv[1] in ('--c','--simd'):
        from nativo import Motor
        MOTOR=Motor(sys.argv.pop(1)=='--simd')
    if sys.argv[1:] == ['teste']:
        testar()
    elif sys.argv[1:] == ['demo']:
        c = exemplo()
        print(c.responder('analisar pinguim'))
        c.responder('pinguim não possui voo')
        print(c.responder('analisar pinguim'))
    elif sys.argv[1:] == ['contexto']:
        contexto()
    elif sys.argv[1:] == ['revisao']:
        revisao()
    elif sys.argv[1:] == ['validar']:
        validar()
    elif sys.argv[1:] == ['medir']:
        medir()
    elif sys.argv[1:] == ['comparar']:
        comparar()
    else:
        t = Conversa()
        print('Use observar gato: pelos, patas e depois pergunte O que sabemos sobre gato?')
        print('Use analisar nome para combinar as pistas.')
        print('Use A não possui B ou avaliar A possui B')
        print('Digite hipóteses seguido do nome para obter sugestões.')
        print('Digite grupos para descobrir propriedades compartilhadas.')
        print('Use aprender a,b,c | lembrar a,b | enfraquecer')
        print('Relações disponíveis:', ', '.join(REL))
        print('Contexto: O pinguim tem asas? / E ele voa? / Por quê? / limpar contexto')
        print('Separe fatos por ; ou faça uma pergunta com ?. Digite sair para encerrar.')
        for frase in sys.stdin:
            if frase.strip().casefold() == 'sair':
                break
            if frase.strip().casefold().startswith(('simular ', 'paralelo ')):
                try:
                    mostrar(t.teia, frase)
                except ValueError as erro:
                    print(erro)
            else:
                print(t.responder(frase))
