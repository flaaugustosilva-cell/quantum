"""Linhas de base da v111: busca da frase mais parecida e regras escritas à mão."""
CONVERSA = 'conversa'
BORDA = '.,;:!?'


def palavras(frase):
    """(palavra sem pontuação de borda, se termina uma oração), como na leitura da TEIA."""
    return [(b.strip(BORDA), b[-1] in BORDA) for b in frase.split() if b.strip(BORDA)]


def _gramas(frase):
    t = ' ' + frase.lower() + ' '
    return {t[i:i + 4] for i in range(len(t) - 3)}


class Busca:
    """Responde com o comando da frase de treino mais parecida (pedaços de quatro letras em comum);
    o argumento é o maior trecho de palavras que a frase vizinha não tem."""

    def __init__(self, pares):
        self.pares = [(f, a, _gramas(f), {p.lower() for p, _ in palavras(f)}) for f, a in pares]
        self.nomes = {a.split(' ')[0] for _, a in pares}

    def interpretar(self, frase):
        g = _gramas(frase)
        f, alvo, _, vizinhas = max(self.pares, key=lambda p: (len(g & p[2]) / len(g | p[2]), p[0]))
        ps = palavras(frase)
        tem_arg = any(f2 == f for f2, a, _, _ in self.pares) and ' ' in alvo and alvo.split(' ')[0] in (
            'pesquisar', 'wikipedia', 'artigos', 'cve', 'ler', 'checar', 'conferir', 'criar', 'buscar')
        if not tem_arg:
            return alvo
        nome = ' '.join(alvo.split(' ')[:2]) if alvo.split(' ')[0] in ('checar', 'conferir', 'criar', 'buscar') else alvo.split(' ')[0]
        melhor, atual = [], []
        for p, _ in ps:
            if p.lower() in vizinhas:
                atual = []
            else:
                atual.append(p)
                if len(atual) > len(melhor):
                    melhor = list(atual)
        return f'{nome} {" ".join(melhor)}' if melhor else nome


# Regras escritas à mão a partir das frases de DESENVOLVIMENTO: palavra-chave -> comando, em ordem.
REGRAS = [
    (('cve-',), 'cve'), (('wikipédia',), 'wikipedia'), (('artigos',), 'artigos'),
    (('experiências', 'registrei'), 'buscar experiencia'), (('nota',), 'criar nota'),
    (('arquivo',), 'conferir arquivo'),
    (('seguro', 'perigoso', 'confiar', 'checa'), 'checar link?'), (('link', 'página', 'http'), 'ler'),
    (('internet', 'web', 'pesquisa'), 'pesquisar'),
    (('versão',), 'versao'), (('comandos', 'ajuda', 'ajuda,'), 'ajuda'),
    (('windows', 'antivírus', 'firewall'), 'seguranca'), (('código',), 'auditar codigo'),
    (('melhorias', 'melhorar'), 'propor melhorias'), (('fatos', 'mim', 'mim?'), 'fatos'),
    (('provedores', 'serviços'), 'provedores'), (('som', 'áudio', 'ouvindo'), 'audio'),
    (('computador', 'disco', 'processador', 'memória', 'portas'), 'sistema'),
    (('status', 'modelo', 'dados'), 'status'),
]
ANTES = ('sobre', 'de', 'por', 'link', 'página', 'arquivo', 'chamada', 'nome', 'nota', 'falha', 'vulnerabilidade',
         'cve', 'internet', 'wikipédia', 'seguro', 'perigoso')
COM_ARGUMENTO = ('cve', 'wikipedia', 'artigos', 'buscar experiencia', 'criar nota', 'conferir arquivo',
                 'checar link', 'ler', 'pesquisar')


class Regras:
    def __init__(self, pares=None):
        pass

    def interpretar(self, frase):
        ps = palavras(frase)
        baixo = frase.lower()
        for chaves, comando in REGRAS:
            if any(c in baixo for c in chaves):
                break
        else:
            return CONVERSA
        if comando == 'checar link?':
            comando = 'checar link' if 'link' in baixo or 'http' in baixo else None
            if comando is None:
                return CONVERSA
        if comando not in COM_ARGUMENTO:
            return comando
        for k, (p, fim) in enumerate(ps):
            if p.startswith('http') or p.upper().startswith('CVE-') or ('.' in p and comando == 'conferir arquivo'):
                return f'{comando} {p}'
        for k in range(len(ps) - 1, -1, -1):
            if ps[k][0].lower() in ANTES and k + 1 < len(ps):
                fim = k + 1
                while fim < len(ps) and not ps[fim - 1][1] and ps[fim][0].lower() not in ANTES:
                    fim += 1
                return f'{comando} {" ".join(p for p, _ in ps[k + 1:fim])}'
        return None
