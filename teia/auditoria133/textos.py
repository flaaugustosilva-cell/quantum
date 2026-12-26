"""Perguntas de definição para a v133, montadas por programa a partir de textos escritos por pessoas.

- Wikipédia em português (CC BY-SA 4.0): a pergunta vem do título do artigo, e a resposta é a primeira frase dele.
- Aulas do Módulo 1: a pergunta vem dos termos que o autor da aula explicou.
Alternativas de exercício e instruções não entram na biblioteca: as erradas pareceriam respostas.
"""
import pathlib
import random
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from teia1310 import frases

ARTIGOS = {'a': ('uma', 'a'), 'o': ('um', 'o'), 'as': ('', 'as'), 'os': ('', 'os'), 'um': ('um', 'o'), 'uma': ('uma', 'a')}
JEITOS_TREINO = ['O que é {um}{x}?', 'O que é {x}?', 'o que é {x}', 'O que significa {x}?', 'Defina {x}.', 'Me explica o que é {um}{x}',
                 'Qual é a definição de {x}?', 'Explique o que é {x}.', 'Quero saber o que é {x}', 'O que quer dizer {x}?']
JEITOS_PROVA = ['O que é {um}{x}?', 'Que é {x}?', 'me diz o que é {x}', 'Qual o conceito de {x}?', 'Você sabe o que é {um}{x}?',
                'O que vem a ser {x}?', 'Quero entender o que é {x}', 'Explica pra mim o que é {um}{x}', 'o que significa {x} mesmo?',
                'Fale sobre {x}']

JEITOS_NOVOS = ['Tem como me dizer o que é {um}{x}?', 'Preciso saber o que é {x}', 'Qual é a ideia de {x}?', 'O que você sabe sobre {x}?',
                'Me ajuda a entender {x}', 'O que é {um}{x} para a ciência?', 'Teia, o que é {um}{x}?', 'Me fala o que é {x}',
                'O que é {um}{x}, afinal?', 'Qual é o significado de {x}?']


def perguntar(x, artigo, jeitos, sorteio):
    um = ARTIGOS.get(artigo, ('', ''))[0]
    return sorteio.choice(jeitos).format(um=um + ' ' if um else '', x=x)


def do_artigo(titulo, texto):
    """(artigo gramatical, parágrafos) se a primeira frase define o título; senão, None."""
    if re.search(r'[\d(:,/]|^Lista|^Anexo', titulo) or len(titulo.split()) > 4:
        return None
    ps = [' '.join(p.split()) for p in texto.split('\n') if len(p.strip()) >= 60]
    if len(ps) < 3 or len(ps[0]) < 120:
        return None
    m = re.match(r'(?:(O|A|Os|As|Um|Uma) )?' + re.escape(titulo) + r'\b.{0,160}?\b(?:é|são|foi|eram|era|foram)\b', ps[0], re.I)
    return ((m.group(1) or '').lower(), [p[:1200] for p in ps[:5]]) if m else None


def da_wikipedia(linhas, quantos, semente, jeitos, com_titulo=.5):
    """{'textos': [(título, texto)], 'questoes': [{'pergunta', 'certas'}]}; certas = [(texto, frase)]."""
    sorteio, textos, questoes = random.Random(semente), [], []
    for r in sorteio.sample(linhas, len(linhas)):
        if len(questoes) == quantos:
            break
        lido = do_artigo(r['title'], r['text'])
        if not lido:
            continue
        artigo, ps = lido
        titulo = r['title'] if sorteio.random() < com_titulo else ''
        pessoa = re.search(r'\((?:[^)]*\b1\d{3}\b|[^)]*\b20\d\d\b)', ps[0][:200])
        pergunta = ('Quem foi ' + r['title'] + '?') if pessoa else perguntar(r['title'], artigo, jeitos, sorteio)
        questoes.append({'pergunta': pergunta, 'certas': [[len(textos), 0]],
                         'assunto': list(range(len(textos), len(textos) + len(ps)))})
        textos += [[titulo, p] for p in ps]
    return {'textos': textos, 'questoes': questoes}


def limpar(t):
    return re.sub(r'\*\*', '', t).strip()


def da_aula(percurso):
    """[(título, texto)] de uma unidade. Cada termo explicado é um texto com o termo no título."""
    saida = [[termo, d] for termo, d in percurso.get('termos', {}).items()]

    def bloco(b, titulo):
        ps = []
        for campo in ('texto', 'textoDepois'):
            v = b.get(campo) or []
            ps += [v] if isinstance(v, str) else [x for x in v if isinstance(x, str)]
        if ps:
            saida.append([re.sub(r'^\d+\.\s*', '', b.get('titulo') or titulo), ' '.join(ps)])
        c = b.get('contraste')
        if isinstance(c, dict):
            saida.append([b.get('titulo') or titulo, (f"Exemplo de {c['ideia']}: {c['sim']} Não é {c['ideia']}: {c['nao']} {c['porque']}")])
    for passo in percurso.get('passos', []):
        for b in passo.get('blocos') or []:
            bloco(b, passo.get('titulo', ''))
        for b in passo.get('consulta') or [] if isinstance(passo.get('consulta'), list) else []:
            if isinstance(b, dict):
                bloco(b, passo.get('titulo', ''))
    return saida


def das_aulas(percursos, semente, jeitos, com_termos=True):
    """Certas: a explicação do termo (qualquer frase dela) e a frase da aula em que o autor pôs o termo em negrito.

    Com `com_termos=False` as explicações saem da biblioteca: a resposta tem de vir do texto corrido."""
    sorteio, textos, questoes = random.Random(semente), [], []
    for p in percursos:
        brutos = da_aula(p)
        termos = p.get('termos', {})
        if not com_termos:
            brutos = brutos[len(termos):]
        inicio = len(textos)
        textos += [[limpar(t), limpar(x)] for t, x in brutos]
        for termo in termos:
            certas = []
            for k, (titulo, x) in enumerate(brutos):
                partes = frases(limpar(x))
                if titulo == termo:
                    certas += [[inicio + k, f] for f in range(len(partes))]
                elif '**' + termo + '**' in x.lower():
                    certas += [[inicio + k, f] for f, (i, j) in enumerate(partes) if termo in limpar(x)[i:j].lower()]
            if certas:
                questoes.append({'pergunta': perguntar(termo, '', jeitos, sorteio), 'certas': certas})
    return {'textos': textos, 'questoes': questoes}


def juntar(casos):
    """As mesmas aulas com jeitos de perguntar diferentes."""
    return {'textos': casos[0]['textos'], 'questoes': [q for c in casos for q in c['questoes']]}
