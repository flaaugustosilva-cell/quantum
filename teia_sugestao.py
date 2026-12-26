"""Sugestão de comando pela TEIA (v113 e v121): o QUANTUM mostra o comando que a TEIA entende num pedido.

Cópia, sem mudança de lógica, do leitor aprovado na v114 da TEIA (`teia/teia1140.py`, que usa
`teia1110.py` e `teia1060.py`). O QUANTUM não importa a pasta `teia/` (regra da auditoria do código);
por isso o código vem copiado aqui e passa por todas as regras do QUANTUM. O teste
`tests/test_teia_sugestao.py` confere a cópia em frases fixas.

Desde a v121 (`teia/teia1210.py`, também copiado), cada sugestão recebe uma nota contra o português comum
(`teia_palavras.py`); nota baixa vira silêncio. Em 1.716 frases de conversa, as sugestões sem motivo caíram
de 163 para 9. A nota só recusa: nunca troca o comando lido.

Só sugere: nunca executa nada, não grava nada e não usa rede nem modelo. Fica desligado até o
comando `teia ligado`, que vale só na sessão, ou até um treino com as frases do Flavio (`teia_treino.py`). O treino são as 200 frases sintéticas abaixo (as mesmas
da medição da v114, semente "quantum"); nada vem dos dados do Flavio.
"""
from collections import Counter, defaultdict
from fractions import Fraction
import math
import unicodedata

import teia_palavras


DIGITOS = '0123456789'

TAMANHO = 4

def _numeros(frase):
    """[(inicio, fim, valor, unidade)] para cada número seguido de um trecho sem espaço."""
    achados, i = [], 0
    while i < len(frase):
        if frase[i] in DIGITOS:
            j = i
            while j < len(frase) and (frase[j] in DIGITOS or (frase[j] == ',' and j + 1 < len(frase) and frase[j + 1] in DIGITOS)):
                j += 1
            n = Fraction(frase[i:j].replace(',', '.'))
            k = j + 1 if j < len(frase) and frase[j] == ' ' else j
            m = k
            while m < len(frase) and frase[m] not in ' ,?;' and not (frase[m] == '.' and (m + 1 == len(frase) or frase[m + 1] == ' ')):
                m += 1
            achados.append((i, m, n, frase[k:m]))
            i = m
        else:
            i += 1
    return achados

def _pedacos(frase):
    sem = frase
    for i, m, _, _ in reversed(_numeros(frase)):
        sem = sem[:i] + '#' + sem[m:]
    t = ' ' + sem.lower() + ' '
    return Counter(t[i:i + TAMANHO] for i in range(len(t) - TAMANHO + 1))

class Classificador:
    """Bayes ingênuo sobre pedaços de quatro letras."""

    def __init__(self):
        self.contagem, self.total, self.classes = defaultdict(Counter), Counter(), Counter()

    def aprender(self, frase, rotulo):
        p = _pedacos(frase)
        self.contagem[rotulo].update(p)
        self.total[rotulo] += sum(p.values())
        self.classes[rotulo] += 1

    def conhecido(self, frase):
        p = _pedacos(frase)
        vistos = set().union(*(c.keys() for c in self.contagem.values())) if self.contagem else set()
        return sum(n for g, n in p.items() if g in vistos) / max(1, sum(p.values()))



CONVERSA = 'conversa'

BORDA = '.,;:!?'

MINIMO_PROPRIOS = 2

MARGEM = 2

MARGEM_PALAVRAS = 0.5

MINIMO_CONHECIDO = 0.6


def palavras(frase):
    """Palavras da frase: (texto sem pontuação de borda, se a palavra termina uma oração)."""
    saida = []
    for bruto in frase.split():
        limpo = bruto.strip(BORDA)
        if limpo:
            saida.append((limpo, bruto[-1] in BORDA))
    return saida


def forma(palavra):
    """As classes presentes na palavra: 'a' letra, '9' algarismo (os outros sinais não contam)."""
    return ''.join(sorted({'a' if c.isalpha() else '9' for c in palavra if c.isalpha() or c in '0123456789'}))


def _baixo(p):
    return p.lower()


class Interprete:
    """Mapa aprendido de pedidos em português para comandos do QUANTUM."""

    def __init__(self, pares):
        self.classificador = Classificador()
        self.moldura = defaultdict(set)      # palavras fora do argumento, por comando
        self.antes = defaultdict(set)        # palavra logo antes do argumento, por comando
        self.formas = defaultdict(set)       # formas das palavras do argumento, por comando
        self.tamanho = Counter()             # maior argumento visto (em palavras), por comando
        self.com_argumento = set()
        self.donos = defaultdict(lambda: defaultdict(set))  # palavra -> comando -> frases (sem argumento)
        nomes = self._nomes(pares)
        for frase, alvo in pares:
            comando, arg = self._separar(alvo, nomes)
            ps = palavras(frase)
            inicio = self._achar(ps, arg) if arg else None
            if arg and inicio is None:
                continue  # argumento que não aparece inteiro na frase: par ignorado
            n = len(palavras(arg)) if arg else 0
            mascarada = frase
            if arg:
                self.com_argumento.add(comando)
                self.tamanho[comando] = max(self.tamanho[comando], n)
                if inicio > 0:
                    self.antes[comando].add(_baixo(ps[inicio - 1][0]))
                self.formas[comando].update(forma(p) for p, _ in ps[inicio:inicio + n])
                mascarada = frase.replace(arg, '#', 1)
            self.moldura[comando].update(_baixo(p) for k, (p, _) in enumerate(ps)
                                         if not (arg and inicio <= k < inicio + n))
            self.classificador.aprender(mascarada, comando)
            for p, _ in palavras(mascarada):
                self.donos[_baixo(p)][comando].add(mascarada.lower())

    @staticmethod
    def _nomes(pares):
        """Nomes de comando: o começo de alvo seguido pelo maior número de continuações diferentes
        (ex.: 'criar nota' em 'criar nota compras' e 'criar nota viagem'); empate fica com o mais longo."""
        alvos = sorted({a for _, a in pares})
        nomes = set()
        for a in alvos:
            p = a.split(' ')
            melhor, quantos = a, 1
            for k in range(1, len(p)):
                inicio = ' '.join(p[:k])
                n = sum(1 for b in alvos if b.startswith(inicio + ' '))
                if n > 1 and n >= quantos:
                    melhor, quantos = inicio, n
            nomes.add(melhor)
        return nomes

    @staticmethod
    def _separar(alvo, nomes):
        if alvo in nomes:
            return alvo, ''
        melhor = max((n for n in nomes if alvo.startswith(n + ' ')), key=len, default=None)
        if melhor is None:
            return alvo, ''
        return melhor, alvo[len(melhor) + 1:]

    @staticmethod
    def _achar(ps, arg):
        alvo = [p for p, _ in palavras(arg)]
        for i in range(len(ps) - len(alvo) + 1):
            if [p for p, _ in ps[i:i + len(alvo)]] == alvo:
                return i
        return None

    def _pelas_palavras(self, frase):
        """Cada palavra conhecida reparte um voto entre os comandos em que apareceu, na proporção
        das frases diferentes do treino; vence quem somar mais, com folga de MARGEM_PALAVRAS."""
        votos = Counter()
        for p, _ in palavras(frase):
            donos = self.donos.get(_baixo(p), {})
            total = sum(len(f) for f in donos.values())
            for comando, frases in donos.items():
                votos[comando] += len(frases) ** 2 / total
        topo = votos.most_common(2)
        segundo = topo[1][1] if len(topo) > 1 else 0
        if not topo or topo[0][1] - segundo < MARGEM_PALAVRAS:
            return None
        return topo[0][0]

    def _pelos_pedacos(self, frase):
        cont = self.classificador.contagem
        classes = list(self.classificador.classes)
        proprios = Counter()
        for g in _pedacos(frase):
            donos = [r for r in classes if cont[r][g]]
            if len(donos) == 1:
                proprios[donos[0]] += 1
        topo = proprios.most_common(2)
        segundo = topo[1][1] if len(topo) > 1 else 0
        if not topo or topo[0][1] < MINIMO_PROPRIOS or topo[0][1] - segundo < MARGEM:
            return None
        return topo[0][0]

    def _decidir(self, frase):
        """Decide pelas palavras e confere pelos pedaços: se os dois decidem e discordam, não sei."""
        a, b = self._pelas_palavras(frase), self._pelos_pedacos(frase)
        if a is not None and b is not None and a != b:
            return None
        return a if a is not None else b

    def _argumento(self, comando, ps):
        """O trecho logo depois de uma palavra aprendida, feito de palavras com forma aprendida."""
        achados = []
        for i in range(1, len(ps)):
            if _baixo(ps[i - 1][0]) not in self.antes[comando]:
                continue
            j = i
            while (j < len(ps) and forma(ps[j][0]) in self.formas[comando]
                   and _baixo(ps[j][0]) not in self.moldura[comando]):
                j += 1
                if ps[j - 1][1]:
                    break
            if j > i:
                achados.append((i, j))
        if len(achados) != 1:
            return None
        i, j = achados[0]
        if j - i > self.tamanho[comando]:
            return None
        return i, j

    def interpretar(self, frase):
        """O comando pedido ('artigos grafeno', 'status' ou 'conversa'), ou None ("não sei").

        Cada leitura possível é conferida: a frase inteira (comando sem argumento) e, para cada
        comando com argumento, a frase com o trecho do argumento trocado por '#'. Só vale a
        leitura em que o classificador confirma o próprio comando; se sobrar mais de uma
        resposta diferente, ou nenhuma, a resposta é "não sei"."""
        ps = palavras(frase)
        respostas = set()
        inteira = self._decidir(frase)
        if (inteira is not None and inteira not in self.com_argumento
                and self.classificador.conhecido(frase) >= MINIMO_CONHECIDO):
            respostas.add(inteira)
        for comando in sorted(self.com_argumento):
            trecho = self._argumento(comando, ps)
            if trecho is None:
                continue
            i, j = trecho
            arg = ' '.join(p for p, _ in ps[i:j])
            if self._decidir(frase.replace(arg, '#', 1)) == comando:
                respostas.add(f'{comando} {arg}')
        return respostas.pop() if len(respostas) == 1 else None

    def bytes_modelo(self):
        c = self.classificador
        texto = sum(len(g) + 4 for cont in c.contagem.values() for g in cont)
        palavras_ = sum(len(p) + 2 * len(d) for p, d in self.donos.items())
        return texto + palavras_ + sum(len(p) for s in (*self.moldura.values(), *self.antes.values()) for p in s)


GERAL = 5

MINIMO_CONHECIDO_V114 = 0.4


class Leitor(Interprete):
    def __init__(self, pares):
        super().__init__(pares)
        self.gerais = {p for p, d in self.donos.items() if len(d) >= GERAL}
        # Quem decide o comando aprende com as frases sem as palavras gerais (fora do argumento),
        # para que as variações de cortesia não contem como frases diferentes.
        nomes = self._nomes(pares)
        limpos = []
        for frase, alvo in pares:
            _, arg = self._separar(alvo, nomes)
            ps = palavras(frase)
            i = self._achar(ps, arg) if arg else None
            if arg and i is None:
                continue
            n = len(palavras(arg)) if arg else 0
            fora = [k for k in range(len(ps)) if not (arg and i <= k < i + n)]
            manter = [p for k, (p, _) in enumerate(ps) if k not in fora or _baixo(p) not in self.gerais]
            if manter:
                limpos.append((' '.join(manter), alvo))
        self.decisor = Interprete(limpos)

    def _limpar(self, ps):
        return ' '.join(p for p, _ in ps if _baixo(p) not in self.gerais)

    def _argumento(self, comando, ps):
        """Depois de uma palavra aprendida (e das gerais que vierem), o trecho com forma aprendida."""
        achados = []
        for i in range(1, len(ps)):
            if _baixo(ps[i - 1][0]) not in self.antes[comando]:
                continue
            j = i
            while j < len(ps) and _baixo(ps[j][0]) in self.gerais and _baixo(ps[j][0]) not in self.antes[comando]:
                j += 1
            inicio = fim = j
            while (j < len(ps) and forma(ps[j][0]) in self.formas[comando]
                   and (_baixo(ps[j][0]) not in self.moldura[comando] or _baixo(ps[j][0]) in self.gerais)):
                j += 1
                if _baixo(ps[j - 1][0]) not in self.gerais:
                    fim = j  # palavra geral só fica dentro do argumento, nunca na ponta ("contas do mês")
                if ps[j - 1][1]:
                    break
            j = fim
            if j > inicio:
                achados.append((inicio, j))
        achados = sorted(set(achados))
        if len(achados) != 1:
            return None
        i, j = achados[0]
        if j - i > self.tamanho[comando]:
            return None
        return i, j

    def interpretar(self, frase):
        """Como na v111, mas decidindo sobre a frase sem as palavras gerais."""
        ps = palavras(frase)
        limpa = self._limpar(ps)
        if not limpa:
            return None
        respostas = set()
        inteira = self.decisor._decidir(limpa)
        if (inteira is not None and inteira not in self.com_argumento
                and self.decisor.classificador.conhecido(limpa) >= MINIMO_CONHECIDO_V114):
            respostas.add(inteira)
        for comando in sorted(self.com_argumento):
            trecho = self._argumento(comando, ps)
            if trecho is None:
                continue
            i, j = trecho
            arg = ' '.join(p for p, _ in ps[i:j])
            resto = self._limpar(ps[:i]) + ' # ' + self._limpar(ps[j:])
            if self.decisor._decidir(resto.strip()) == comando:
                respostas.add(f'{comando} {arg}')
        return respostas.pop() if len(respostas) == 1 else None

    def bytes_modelo(self):
        return super().bytes_modelo() + self.decisor.bytes_modelo() + sum(len(p) for p in self.gerais)


# Pedidos sintéticos de treino (gerados por `teia/auditoria114/cortesia.py`, semente "quantum").
TREINO = (
    ('Ei, o que você sabe fazer?', 'ajuda'),
    ('Mostra a lista de comandos, por favor.', 'ajuda'),
    ('Preciso de ajuda com os comandos aí.', 'ajuda'),
    ('Quais são os comandos?', 'ajuda'),
    ('Me ajuda, não sei o que digitar.', 'ajuda'),
    ('Por favor, busca artigos científicos sobre placas tectônicas.', 'artigos placas tectônicas'),
    ('Quero artigos sobre vulcões ativos.', 'artigos vulcões ativos'),
    ('Por favor, procura artigos científicos de fotossíntese.', 'artigos fotossíntese'),
    ('Tem artigos científicos sobre computação quântica?', 'artigos computação quântica'),
    ('O som do computador não sai.', 'audio'),
    ('Mostra o diagnóstico de áudio.', 'audio'),
    ('O áudio está com problema.', 'audio'),
    ('Não estou ouvindo nada no computador.', 'audio'),
    ('O som parou de funcionar.', 'audio'),
    ('Audita o seu código.', 'auditar codigo'),
    ('Confere o seu próprio código.', 'auditar codigo'),
    ('Faz a auditoria do código.', 'auditar codigo'),
    ('Seu, por favor, código tem algum problema?', 'auditar codigo'),
    ('Ei, busca minhas experiências sobre som sem saída.', 'buscar experiencia som sem saída'),
    ('Já passei por internet lenta? Procura nas experiências.', 'buscar experiencia internet lenta'),
    ('Procura experiências de tela azul.', 'buscar experiencia tela azul'),
    ('O que eu registrei sobre impressora travada?', 'buscar experiencia impressora travada'),
    ('Esse link é seguro? https://noticias.example/artigo618, por favor', 'checar link https://noticias.example/artigo618'),
    ('Confere se este link é perigoso: https://loja.example.com/pagina743', 'checar link https://loja.example.com/pagina743'),
    ('Checa o link https://loja.example.com/artigo786 antes de eu abrir.', 'checar link https://loja.example.com/artigo786'),
    ('Posso confiar neste link? https://noticias.example/artigo139', 'checar link https://noticias.example/artigo139'),
    ('Confere o arquivo setup17.pdf da pasta Downloads.', 'conferir arquivo setup17.pdf'),
    ('O arquivo nota_fiscal50.jpg é confiável?', 'conferir arquivo nota_fiscal50.jpg'),
    ('Verifica o arquivo foto95.zip antes de eu abrir.', 'conferir arquivo foto95.zip'),
    ('Baixei o arquivo foto32.docx, ele é seguro?', 'conferir arquivo foto32.docx'),
    ('Cria uma nota chamada estudos de física.', 'criar nota estudos de física'),
    ('Anota numa nota nova com o nome livros para ler.', 'criar nota livros para ler'),
    ('Cria a nota tarefas da semana.', 'criar nota tarefas da semana'),
    ('Abre uma nota nova chamada livros para ler.', 'criar nota livros para ler'),
    ('Consulta a falha CVE-2016-8632.', 'cve CVE-2016-8632'),
    ('O que é a vulnerabilidade CVE-2023-17431?', 'cve CVE-2023-17431'),
    ('Consulta o CVE CVE-2016-26111.', 'cve CVE-2016-26111'),
    ('Ei, fala da falha de segurança CVE-2023-46995.', 'cve CVE-2023-46995'),
    ('O que você sabe sobre mim?', 'fatos'),
    ('Mostra, por favor, os fatos que guardou sobre mim.', 'fatos'),
    ('Quais fatos você guardou?', 'fatos'),
    ('O que você lembra de mim?', 'fatos'),
    ('Lê esta página: https://loja.example.com/post102', 'ler https://loja.example.com/post102'),
    ('Abre e lê o link https://noticias.example/doc580', 'ler https://noticias.example/doc580'),
    ('Lê o conteúdo do link https://exemplo.com/pagina907', 'ler https://exemplo.com/pagina907'),
    ('Quero que você leia a página https://exemplo.com/post372', 'ler https://exemplo.com/post372'),
    ('Pesquisa na internet sobre abelhas e polinização.', 'pesquisar abelhas e polinização'),
    ('Procura na internet vulcões ativos.', 'pesquisar vulcões ativos'),
    ('Busca na web sobre carros elétricos.', 'pesquisar carros elétricos'),
    ('Faz, por favor, uma pesquisa na web sobre economia circular.', 'pesquisar economia circular'),
    ('Pesquisa sobre computação quântica na internet.', 'pesquisar computação quântica'),
    ('Sugere melhorias para você mesmo.', 'propor melhorias'),
    ('Que melhorias você propõe?', 'propor melhorias'),
    ('Propõe melhorias.', 'propor melhorias'),
    ('O que dá para melhorar em você aí?', 'propor melhorias'),
    ('Quais serviços você pode usar?', 'provedores'),
    ('Mostra os provedores.', 'provedores'),
    ('Quais provedores existem?', 'provedores'),
    ('Que serviços de modelo estão disponíveis?', 'provedores'),
    ('O Windows está protegido?', 'seguranca'),
    ('Mostra a proteção do Windows.', 'seguranca'),
    ('O antivírus está ligado?', 'seguranca'),
    ('O firewall está ligado?', 'seguranca'),
    ('As atualizações do Windows estão em dia?', 'seguranca'),
    ('Por favor, como está o meu computador?', 'sistema'),
    ('Ei, mostra o estado do computador.', 'sistema'),
    ('Quanto de memória o computador está usando?', 'sistema'),
    ('O processador está muito ocupado?', 'sistema'),
    ('Quanto espaço sobra no disco?', 'sistema'),
    ('Mostra as portas abertas do computador.', 'sistema'),
    ('Qual modelo você está usando agora?', 'status'),
    ('Mostra, por favor, o seu status.', 'status'),
    ('Em qual serviço você está agora?', 'status'),
    ('Onde, por favor, ficam os meus dados?', 'status'),
    ('Por favor, qual é o seu status?', 'status'),
    ('Ei, qual é a sua versão?', 'versao'),
    ('Me diz a versão do QUANTUM.', 'versao'),
    ('Que versão está instalada?', 'versao'),
    ('Mostra a versão.', 'versao'),
    ('Procura na Wikipédia sobre origem do universo, por favor.', 'wikipedia origem do universo'),
    ('O que a Wikipédia diz sobre origem do universo?', 'wikipedia origem do universo'),
    ('Busca na Wikipédia dieta mediterrânea aí.', 'wikipedia dieta mediterrânea'),
    ('Abre a Wikipédia sobre ondas gravitacionais.', 'wikipedia ondas gravitacionais'),
    ('Qual é a capital da França?', 'conversa'),
    ('Me conta uma piada.', 'conversa'),
    ('Bom dia!', 'conversa'),
    ('Quanto é sete vezes oito?', 'conversa'),
    ('Pede uma pizza pra mim.', 'conversa'),
    ('Você gosta de música?', 'conversa'),
    ('Explica o que é gravidade.', 'conversa'),
    ('Obrigado pela ajuda!', 'conversa'),
    ('Quem descobriu o Brasil?', 'conversa'),
    ('Escreve um poema sobre o mar, por favor.', 'conversa'),
    ('Liga a luz da sala.', 'conversa'),
    ('Tudo bem com você aí?', 'conversa'),
    ('Quais fatos você guardou?', 'fatos'),
    ('Audita o seu código.', 'auditar codigo'),
    ('Consulta a falha CVE-2018-42932.', 'cve CVE-2018-42932'),
    ('Procura, por favor, artigos científicos de origem do universo.', 'artigos origem do universo'),
    ('Por favor, quais provedores existem?', 'provedores'),
    ('Procura experiências de impressora travada.', 'buscar experiencia impressora travada'),
    ('Procura na Wikipédia sobre origem do universo.', 'wikipedia origem do universo'),
    ('Quais, por favor, serviços você pode usar?', 'provedores'),
    ('O som do computador não sai.', 'audio'),
    ('Faz uma pesquisa na web sobre abelhas e polinização.', 'pesquisar abelhas e polinização'),
    ('Busca artigos científicos sobre economia circular.', 'artigos economia circular'),
    ('Abre e lê o link https://noticias.example/pagina81', 'ler https://noticias.example/pagina81'),
    ('Seu código tem algum problema?', 'auditar codigo'),
    ('Propõe melhorias.', 'propor melhorias'),
    ('O que a Wikipédia diz sobre grafeno?', 'wikipedia grafeno'),
    ('Pesquisa na internet sobre fotossíntese.', 'pesquisar fotossíntese'),
    ('Esse link é seguro? https://noticias.example/artigo953', 'checar link https://noticias.example/artigo953'),
    ('Fala da falha de segurança CVE-2018-19171, por favor.', 'cve CVE-2018-19171'),
    ('Verifica o arquivo relatorio60.jpg antes de eu abrir.', 'conferir arquivo relatorio60.jpg'),
    ('Me ajuda, não sei o que digitar.', 'ajuda'),
    ('Lê o conteúdo do link https://site-teste.org/post689', 'ler https://site-teste.org/post689'),
    ('Confere se este link é perigoso: https://noticias.example/artigo150', 'checar link https://noticias.example/artigo150'),
    ('Abre uma nota nova chamada lembretes.', 'criar nota lembretes'),
    ('Confere o arquivo nota_fiscal40.exe da pasta Downloads.', 'conferir arquivo nota_fiscal40.exe'),
    ('Seu código tem algum problema?', 'auditar codigo'),
    ('Propõe melhorias.', 'propor melhorias'),
    ('Posso confiar neste link? https://site-teste.org/pagina293', 'checar link https://site-teste.org/pagina293'),
    ('Lê o conteúdo do link https://loja.example.com/doc594', 'ler https://loja.example.com/doc594'),
    ('Procura na internet placas tectônicas.', 'pesquisar placas tectônicas'),
    ('Cria uma nota chamada livros para ler aí.', 'criar nota livros para ler'),
    ('Mostra os fatos que guardou sobre mim.', 'fatos'),
    ('Mostra a versão.', 'versao'),
    ('Por favor, o arquivo planilha56.zip é confiável?', 'conferir arquivo planilha56.zip'),
    ('Confere, por favor, o arquivo relatorio98.docx da pasta Downloads.', 'conferir arquivo relatorio98.docx'),
    ('Audita o seu código.', 'auditar codigo'),
    ('Bom dia!', 'conversa'),
    ('Por favor, qual é a sua versão?', 'versao'),
    ('Qual é o seu status?', 'status'),
    ('Checa o link https://blog.teste.net/artigo222 antes de eu abrir.', 'checar link https://blog.teste.net/artigo222'),
    ('Quais são os comandos?', 'ajuda'),
    ('Lê o conteúdo do link https://loja.example.com/doc482', 'ler https://loja.example.com/doc482'),
    ('O processador está muito ocupado?', 'sistema'),
    ('Consulta a falha CVE-2021-43197.', 'cve CVE-2021-43197'),
    ('Checa o link https://site-teste.org/post148 antes de eu abrir.', 'checar link https://site-teste.org/post148'),
    ('Confere se este link é perigoso: https://site-teste.org/artigo395', 'checar link https://site-teste.org/artigo395'),
    ('Procura na internet sono e memória.', 'pesquisar sono e memória'),
    ('Quais fatos você guardou?', 'fatos'),
    ('Tudo bem com você?', 'conversa'),
    ('Quais, por favor, serviços você pode usar?', 'provedores'),
    ('Baixei o arquivo contrato1.exe, ele é seguro?', 'conferir arquivo contrato1.exe'),
    ('Ei, quanto de memória o computador está usando?', 'sistema'),
    ('Que serviços de modelo estão disponíveis?', 'provedores'),
    ('Verifica o arquivo nota_fiscal15.exe antes de eu abrir.', 'conferir arquivo nota_fiscal15.exe'),
    ('Ei, quero que você leia a página https://noticias.example/doc893', 'ler https://noticias.example/doc893'),
    ('Seu código tem algum problema?', 'auditar codigo'),
    ('Anota numa nota nova com o nome receitas.', 'criar nota receitas'),
    ('Qual é o seu status aí?', 'status'),
    ('Abre uma nota nova chamada receitas.', 'criar nota receitas'),
    ('Seu código tem algum problema?', 'auditar codigo'),
    ('Qual é o seu status?', 'status'),
    ('Cria, por favor, a nota tarefas da semana.', 'criar nota tarefas da semana'),
    ('Ei, cria a nota treino.', 'criar nota treino'),
    ('Mostra os fatos que guardou sobre mim.', 'fatos'),
    ('Abre a Wikipédia sobre dieta mediterrânea.', 'wikipedia dieta mediterrânea'),
    ('As atualizações do Windows estão em dia?', 'seguranca'),
    ('Ei, as atualizações do Windows estão em dia?', 'seguranca'),
    ('Busca, por favor, artigos científicos sobre abelhas e polinização.', 'artigos abelhas e polinização'),
    ('Mostra os fatos que guardou sobre mim.', 'fatos'),
    ('O antivírus está ligado, por favor?', 'seguranca'),
    ('Lê esta página: https://site-teste.org/post537', 'ler https://site-teste.org/post537'),
    ('Faz a auditoria do código.', 'auditar codigo'),
    ('Ei, cria a nota metas do ano.', 'criar nota metas do ano'),
    ('Por favor, confere o seu próprio código.', 'auditar codigo'),
    ('Não estou ouvindo nada no computador.', 'audio'),
    ('Obrigado pela ajuda!', 'conversa'),
    ('Mostra os fatos que guardou sobre mim.', 'fatos'),
    ('Ei, audita o seu código.', 'auditar codigo'),
    ('Pesquisa na internet sobre origem do universo.', 'pesquisar origem do universo'),
    ('Já passei por teclado falhando? Procura nas experiências.', 'buscar experiencia teclado falhando'),
    ('Abre e lê o link https://blog.teste.net/post430', 'ler https://blog.teste.net/post430'),
    ('Esse link é seguro? https://noticias.example/pagina294', 'checar link https://noticias.example/pagina294'),
    ('Ei, quero artigos sobre vacinas de RNA.', 'artigos vacinas de RNA'),
    ('Abre uma nota nova chamada livros para ler.', 'criar nota livros para ler'),
    ('Ei, mostra a proteção do Windows.', 'seguranca'),
    ('Mostra a lista de comandos aí.', 'ajuda'),
    ('Procura experiências de backup.', 'buscar experiencia backup'),
    ('O arquivo planilha76.zip é confiável?', 'conferir arquivo planilha76.zip'),
    ('Anota numa nota nova com o nome projeto quantum.', 'criar nota projeto quantum'),
    ('O que você sabe fazer?', 'ajuda'),
    ('O que é a vulnerabilidade CVE-2019-42155?', 'cve CVE-2019-42155'),
    ('Cria uma nota chamada contas do mês aí.', 'criar nota contas do mês'),
    ('Qual é a sua versão?', 'versao'),
    ('Ei, lê esta página: https://blog.teste.net/post702', 'ler https://blog.teste.net/post702'),
    ('Abre e lê o link https://blog.teste.net/pagina875', 'ler https://blog.teste.net/pagina875'),
    ('Mostra o seu status.', 'status'),
    ('Qual é o seu status?', 'status'),
    ('Propõe melhorias.', 'propor melhorias'),
    ('Pede uma pizza pra mim.', 'conversa'),
    ('Obrigado pela ajuda, por favor!', 'conversa'),
    ('Ei, quais serviços você pode usar?', 'provedores'),
    ('Qual modelo você está usando agora?', 'status'),
    ('Ei, audita o seu código.', 'auditar codigo'),
    ('Me conta uma piada.', 'conversa'),
    ('Quais são os comandos?', 'ajuda'),
    ('Abre e lê o link https://exemplo.com/artigo860', 'ler https://exemplo.com/artigo860'),
)

RAIZ = 5        # letras que bastam para reconhecer a mesma palavra ("propõe" e "propõem")
BANAL = 4.0     # raridade (em dobros) que não pesa contra
ESTRANHA = 0.3  # peso das palavras que o comando nunca usou
LIMITE = 19.0   # nota mínima para sugerir


def raiz(palavra):
    p = unicodedata.normalize('NFD', _baixo(palavra))
    return ''.join(c for c in p if not unicodedata.combining(c))[:RAIZ]


class Cuidadoso:
    """O leitor da v114 com a nota da v121 em cima: palavra rara que o comando já usou soma, e palavra rara
    que ele nunca usou desconta."""

    def __init__(self, pares, limite=LIMITE):
        self.leitor, self.limite = Leitor(pares), limite
        self.comum = teia_palavras.contagens()
        self.nomes = self.leitor._nomes(pares)
        self.gerais = {raiz(p) for p in self.leitor.gerais}
        self.frases, self.usos = Counter(), defaultdict(Counter)
        for frase, alvo in pares:
            comando, arg = self.leitor._separar(alvo, self.nomes)
            self.frases[comando] += 1
            self.usos[comando].update(self._fora(frase, arg))

    def raridade(self, r):
        """Em dobros: 10 quer dizer uma vez em cada mil palavras."""
        return -math.log2((self.comum.get(r, 0) + 0.5) / (teia_palavras.TOTAL + 1))

    def _fora(self, frase, arg):
        """As raízes das palavras que não fazem parte do argumento."""
        ps = palavras(frase)
        i = self.leitor._achar(ps, arg) if arg else None
        n = len(palavras(arg)) if i is not None else 0
        return {raiz(p) for k, (p, _) in enumerate(ps) if not (i is not None and i <= k < i + n)}

    def nota(self, frase, comando, arg):
        usos, n, soma = self.usos[comando], self.frases[comando], 0.0
        for r in sorted(self._fora(frase, arg)):
            raro = self.raridade(r)
            if usos[r]:
                soma += max(0.0, raro + math.log2(usos[r] / n))
            elif r not in self.gerais:
                soma -= ESTRANHA * max(0.0, raro - BANAL)
        return soma

    def interpretar(self, frase):
        """O comando pedido, 'conversa', ou None ("não sei")."""
        r = self.leitor.interpretar(frase)
        if r is None or r == CONVERSA:
            return r
        return r if self.nota(frase, *self.leitor._separar(r, self.nomes)) >= self.limite else None


COMANDOS_SUGERIDOS = frozenset({
    'sistema', 'status', 'versao', 'ajuda', 'seguranca', 'auditar codigo', 'propor melhorias', 'fatos',
    'provedores', 'audio', 'pesquisar', 'wikipedia', 'artigos', 'cve', 'ler', 'checar link',
    'conferir arquivo', 'criar nota', 'buscar experiencia',
})
MAX_FRASE = 300


class Sugestor:
    """Aprende com TREINO na primeira consulta (cerca de 15 ms) e sugere um comando ou nada."""

    def __init__(self, pares=TREINO):
        self._pares = pares
        self._leitor = None

    def sugerir(self, frase):
        """O comando completo que a TEIA entende (ex.: 'artigos grafeno'), ou None.

        None quando a TEIA não sabe, quando a frase é conversa ou quando o comando não está na lista
        dos que ela pode sugerir."""
        if not isinstance(frase, str) or not frase.strip() or len(frase) > MAX_FRASE:
            return None
        if self._leitor is None:
            self._leitor = Cuidadoso(list(self._pares))
        try:
            resposta = self._leitor.interpretar(frase.strip())
        except (ArithmeticError, ValueError):
            # Ex.: "1,2,3" vira Fraction('1.2.3') na leitura de números da cópia. A sugestão
            # nunca pode derrubar o QUANTUM: sem leitura, não há sugestão.
            return None
        if resposta is None or resposta == CONVERSA:
            return None
        nome = max((c for c in COMANDOS_SUGERIDOS if resposta == c or resposta.startswith(c + ' ')),
                   key=len, default=None)
        return resposta if nome is not None else None
