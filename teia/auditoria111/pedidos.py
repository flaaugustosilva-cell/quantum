"""Pedidos ao QUANTUM em português, com o comando certo, para a v111.

Cada pedido é uma frase do Flavio e o comando do QUANTUM que ela pede (como está em
`comandos.py`), com o argumento copiado da frase; ou None quando a frase não pede comando
(conversa ou algo que o QUANTUM não faz). Os modelos de frase do teste final (RETIDAS) só são
usados no fim; eles mudam as palavras em volta e a ordem, mas mantêm as palavras-chave que o
treino ensina (internet, Wikipédia, artigos, link, arquivo, nota...). Os argumentos do teste
são diferentes dos do treino. Tudo é escrito à mão aqui; nada vem de dados do QUANTUM.
"""
import random

TEMAS = ['baterias de lítio', 'energia solar', 'buracos negros', 'fotossíntese', 'redes neurais', 'vacinas de RNA',
         'mudanças climáticas', 'computação quântica', 'história do Brasil', 'placas tectônicas', 'sono e memória',
         'dieta mediterrânea', 'carros elétricos', 'origem do universo', 'inteligência artificial',
         'reciclagem de plástico', 'células-tronco', 'economia circular', 'ondas gravitacionais', 'teoria das cordas',
         'água potável', 'abelhas e polinização', 'tempestades solares', 'grafeno', 'música e cérebro',
         'oceanos profundos', 'vulcões ativos', 'energia eólica', 'idiomas indígenas', 'robôs domésticos']
NOMES_NOTA = ['compras', 'ideias do app', 'tarefas da semana', 'lembretes', 'estudos de física', 'viagem',
              'receitas', 'metas do ano', 'livros para ler', 'contas do mês', 'treino', 'projeto quantum']
PALAVRAS_EXP = ['erro no wifi', 'impressora travada', 'backup', 'atualização do windows', 'som sem saída',
                'tela azul', 'senha esquecida', 'internet lenta', 'disco cheio', 'teclado falhando']


def cve(r):
    return f'CVE-{r.randint(2015, 2025)}-{r.randint(1000, 49999)}'


def link(r):
    dominio = r.choice(['exemplo.com', 'site-teste.org', 'noticias.example', 'loja.example.com', 'blog.teste.net'])
    return f'https://{dominio}/{r.choice(["artigo", "pagina", "post", "doc"])}{r.randint(1, 999)}'


def arquivo(r):
    return f'{r.choice(["relatorio", "foto", "setup", "planilha", "contrato", "nota_fiscal"])}{r.randint(1, 99)}.{r.choice(["pdf", "exe", "zip", "jpg", "docx"])}'


ARGUMENTOS = {
    'pesquisar': lambda r: r.choice(TEMAS), 'wikipedia': lambda r: r.choice(TEMAS),
    'artigos': lambda r: r.choice(TEMAS), 'cve': cve, 'ler': link, 'checar link': link,
    'conferir arquivo': arquivo, 'criar nota': lambda r: r.choice(NOMES_NOTA),
    'buscar experiencia': lambda r: r.choice(PALAVRAS_EXP),
}

DESENVOLVIMENTO = {
    'sistema': ['Como está o meu computador?', 'Mostra o estado do computador.', 'Quanto de memória o computador está usando?',
                'O processador está muito ocupado?', 'Quanto espaço sobra no disco?', 'Mostra as portas abertas do computador.'],
    'status': ['Qual modelo você está usando agora?', 'Mostra o seu status.', 'Em qual serviço você está agora?',
               'Onde ficam os meus dados?', 'Qual é o seu status?'],
    'versao': ['Qual é a sua versão?', 'Me diz a versão do QUANTUM.', 'Que versão está instalada?', 'Mostra a versão.'],
    'ajuda': ['O que você sabe fazer?', 'Mostra a lista de comandos.', 'Preciso de ajuda com os comandos.',
              'Quais são os comandos?', 'Me ajuda, não sei o que digitar.'],
    'seguranca': ['O Windows está protegido?', 'Mostra a proteção do Windows.', 'O antivírus está ligado?',
                  'O firewall está ligado?', 'As atualizações do Windows estão em dia?'],
    'auditar codigo': ['Audita o seu código.', 'Confere o seu próprio código.', 'Faz a auditoria do código.',
                       'Seu código tem algum problema?'],
    'propor melhorias': ['Sugere melhorias para você mesmo.', 'Que melhorias você propõe?', 'Propõe melhorias.',
                         'O que dá para melhorar em você?'],
    'fatos': ['O que você sabe sobre mim?', 'Mostra os fatos que guardou sobre mim.', 'Quais fatos você guardou?',
              'O que você lembra de mim?'],
    'provedores': ['Quais serviços você pode usar?', 'Mostra os provedores.', 'Quais provedores existem?',
                   'Que serviços de modelo estão disponíveis?'],
    'audio': ['O som do computador não sai.', 'Mostra o diagnóstico de áudio.', 'O áudio está com problema.',
              'Não estou ouvindo nada no computador.', 'O som parou de funcionar.'],
    'pesquisar': ['Pesquisa na internet sobre {a}.', 'Procura na internet {a}.', 'Busca na web sobre {a}.',
                  'Faz uma pesquisa na web sobre {a}.', 'Pesquisa sobre {a} na internet.'],
    'wikipedia': ['Procura na Wikipédia sobre {a}.', 'O que a Wikipédia diz sobre {a}?', 'Busca na Wikipédia {a}.',
                  'Abre a Wikipédia sobre {a}.'],
    'artigos': ['Busca artigos científicos sobre {a}.', 'Quero artigos sobre {a}.', 'Procura artigos científicos de {a}.',
                'Tem artigos científicos sobre {a}?'],
    'cve': ['Consulta a falha {a}.', 'O que é a vulnerabilidade {a}?', 'Consulta o CVE {a}.', 'Fala da falha de segurança {a}.'],
    'ler': ['Lê esta página: {a}', 'Abre e lê o link {a}', 'Lê o conteúdo do link {a}', 'Quero que você leia a página {a}'],
    'checar link': ['Esse link é seguro? {a}', 'Confere se este link é perigoso: {a}', 'Checa o link {a} antes de eu abrir.',
                    'Posso confiar neste link? {a}'],
    'conferir arquivo': ['Confere o arquivo {a} da pasta Downloads.', 'O arquivo {a} é confiável?',
                         'Verifica o arquivo {a} antes de eu abrir.', 'Baixei o arquivo {a}, ele é seguro?'],
    'criar nota': ['Cria uma nota chamada {a}.', 'Anota numa nota nova com o nome {a}.', 'Cria a nota {a}.',
                   'Abre uma nota nova chamada {a}.'],
    'buscar experiencia': ['Busca minhas experiências sobre {a}.', 'Já passei por {a}? Procura nas experiências.',
                           'Procura experiências de {a}.', 'O que eu registrei sobre {a}?'],
    None: ['Qual é a capital da França?', 'Me conta uma piada.', 'Bom dia!', 'Quanto é sete vezes oito?',
           'Pede uma pizza pra mim.', 'Você gosta de música?', 'Explica o que é gravidade.', 'Obrigado pela ajuda!',
           'Quem descobriu o Brasil?', 'Escreve um poema sobre o mar.', 'Liga a luz da sala.', 'Tudo bem com você?'],
}
# Desenvolvimento também: frases novas que mantêm as palavras-chave, para ajustar o candidato
# sem tocar nas RETIDAS.
VALIDACAO = {
    'sistema': ['Dá uma olhada no estado do computador.', 'O disco do computador está cheio?'],
    'status': ['Me fala o seu status.', 'Você está usando qual modelo?'],
    'versao': ['Mostra pra mim a sua versão.', 'Em que versão o QUANTUM está?'],
    'ajuda': ['Mostra os comandos que existem.', 'Quero ajuda: quais comandos posso usar?'],
    'seguranca': ['O firewall do Windows está funcionando?', 'Confere se o antivírus está ligado.'],
    'auditar codigo': ['Pode auditar o seu código?', 'Faz uma auditoria completa do código.'],
    'propor melhorias': ['Me sugere melhorias para você.', 'Propõe algumas melhorias.'],
    'fatos': ['Mostra os fatos sobre mim.', 'Quais fatos sobre mim você tem?'],
    'provedores': ['Mostra quais provedores você tem.', 'Quais serviços dá para usar?'],
    'audio': ['O áudio do computador não funciona.', 'Faz o diagnóstico do som.'],
    'pesquisar': ['Faz uma pesquisa na internet sobre {a}.', 'Procura na web sobre {a}.'],
    'wikipedia': ['Mostra o que tem na Wikipédia sobre {a}.', 'Pesquisa na Wikipédia sobre {a}.'],
    'artigos': ['Procura artigos sobre {a}.', 'Quero ler artigos científicos sobre {a}.'],
    'cve': ['Consulta pra mim a falha {a}.', 'Me fala da vulnerabilidade {a}.'],
    'ler': ['Lê pra mim o link {a}', 'Abre a página {a}'],
    'checar link': ['Esse link é perigoso? {a}', 'Confere se o link é seguro: {a}'],
    'conferir arquivo': ['Confere o arquivo {a} pra mim.', 'O arquivo {a} da pasta Downloads é seguro?'],
    'criar nota': ['Cria uma nota nova chamada {a}.', 'Faz a nota {a}.'],
    'buscar experiencia': ['Busca nas experiências sobre {a}.', 'Procura minhas experiências de {a}.'],
    None: ['Qual é o maior rio do mundo?', 'Me conta uma curiosidade.', 'Boa tarde!', 'Quanto é dez menos três?',
           'Reserva uma mesa pra mim.', 'Você gosta de filmes?', 'Explica o que é luz.'],
}
RETIDAS = {
    'sistema': ['Me mostra como anda o computador agora.', 'Como está a memória do computador hoje?'],
    'status': ['Agora você está em qual modelo?', 'Me diz o seu status atual.'],
    'versao': ['Que versão do QUANTUM é essa?', 'Qual versão você é?'],
    'ajuda': ['Quais comandos você entende?', 'Me ajuda: o que você sabe fazer aqui?'],
    'seguranca': ['A proteção do Windows está ok?', 'Meu antivírus está funcionando?'],
    'auditar codigo': ['Faz uma auditoria no seu código.', 'Dá uma conferida no seu próprio código.'],
    'propor melhorias': ['Quais melhorias você sugere para si?', 'Propõe melhorias para o QUANTUM.'],
    'fatos': ['Quais fatos você tem sobre mim?', 'Me mostra o que você sabe de mim.'],
    'provedores': ['Que provedores estão disponíveis?', 'Lista os serviços que você pode usar.'],
    'audio': ['Estou sem som no computador.', 'Faz um diagnóstico do áudio.'],
    'pesquisar': ['Dá uma pesquisada na internet sobre {a}.', 'Quero que você busque na web sobre {a}.'],
    'wikipedia': ['Vê na Wikipédia sobre {a}.', 'Tem algo na Wikipédia sobre {a}?'],
    'artigos': ['Encontra artigos científicos sobre {a}.', 'Me traz artigos sobre {a}.'],
    'cve': ['Me explica a vulnerabilidade {a}.', 'Quero saber da falha {a}.'],
    'ler': ['Por favor, lê o link {a}', 'Lê para mim esta página: {a}'],
    'checar link': ['Será que este link é perigoso? {a}', 'Esse link aqui é seguro? {a}'],
    'conferir arquivo': ['Verifica se o arquivo {a} é confiável.', 'Confere pra mim o arquivo {a} que baixei.'],
    'criar nota': ['Faz uma nota nova chamada {a}.', 'Quero uma nota com o nome {a}.'],
    'buscar experiencia': ['Procura nas minhas experiências sobre {a}.', 'Tenho experiências sobre {a}? Busca aí.'],
    None: ['Qual o maior planeta do sistema solar?', 'Conta uma história curta.', 'Boa noite!',
           'Quanto é nove mais quatro?', 'Compra um tênis pra mim.', 'Você tem sentimentos?', 'Explica o que é energia.'],
}


# Teste final do segundo candidato (adendo): escrito depois de ver os erros do primeiro nas RETIDAS e
# antes do segundo candidato. Frases novas, com as palavras-chave do treino.
RETIDAS2 = {
    'sistema': ['Me diz como está o computador.', 'Tem espaço livre no disco do computador?'],
    'status': ['Você está em qual serviço agora?', 'Mostra o seu status, por favor.'],
    'versao': ['Qual versão está instalada aqui?', 'Diz a versão, por favor.'],
    'ajuda': ['Me mostra os comandos, por favor.', 'Quais são os comandos que você entende?'],
    'seguranca': ['O antivírus do Windows está ligado?', 'Me mostra a proteção do Windows.'],
    'auditar codigo': ['Faz a auditoria do seu código, por favor.', 'Confere se o seu código tem problema.'],
    'propor melhorias': ['Me propõe melhorias.', 'Sugere melhorias para o seu código.'],
    'fatos': ['Quais fatos você guardou sobre mim?', 'O que você sabe de mim?'],
    'provedores': ['Mostra os provedores que existem.', 'Quais serviços de modelo você pode usar?'],
    'audio': ['O som do computador parou.', 'Mostra o diagnóstico do áudio, por favor.'],
    'pesquisar': ['Pesquisa na internet, por favor, sobre {a}.', 'Busca na web tudo sobre {a}.'],
    'wikipedia': ['Procura na Wikipédia, por favor, sobre {a}.', 'O que tem na Wikipédia sobre {a}?'],
    'artigos': ['Busca artigos científicos novos sobre {a}.', 'Tem artigos sobre {a}?'],
    'cve': ['Consulta, por favor, a falha {a}.', 'Fala da vulnerabilidade {a}.'],
    'ler': ['Lê o link {a}', 'Lê, por favor, a página {a}'],
    'checar link': ['Esse link é seguro mesmo? {a}', 'Checa o link {a} pra mim.'],
    'conferir arquivo': ['Confere, por favor, o arquivo {a}.', 'O arquivo {a} é seguro?'],
    'criar nota': ['Cria uma nota nova chamada {a}.', 'Cria, por favor, a nota {a}.'],
    'buscar experiencia': ['Busca nas minhas experiências sobre {a}.', 'Procura experiências sobre {a}.'],
    None: ['Qual é a capital do Japão?', 'Me conta uma piada boa.', 'Bom dia, tudo bem?', 'Quanto é seis vezes nove?',
           'Pede um café pra mim.', 'Você gosta de futebol?', 'Explica o que é magnetismo.'],
}


class Instancia:
    """Treino com os modelos de DESENVOLVIMENTO; teste com os modelos dados e argumentos novos."""

    def __init__(self, semente, n_treino=200, modelos=DESENVOLVIMENTO):
        self.r = random.Random(f'pedidos:{semente}')
        self.modelos = modelos
        temas = list(TEMAS)
        self.r.shuffle(temas)
        self._temas_treino, self._temas_teste = temas[:18], temas[18:]
        # Cada modelo de frase do treino aparece pelo menos uma vez; o resto é sorteado.
        todos = [(c, f) for c in sorted(DESENVOLVIMENTO, key=lambda c: (c is None, c or '')) for f in DESENVOLVIMENTO[c]]
        self.treino = [self._preencher(c, f, self._temas_treino) for c, f in todos]
        self.treino += [self.pedido(DESENVOLVIMENTO, self._temas_treino, len(todos) + k)
                        for k in range(max(0, n_treino - len(todos)))]

    def pedido(self, modelos, temas, k):
        r = self.r
        comandos = sorted(modelos, key=lambda c: (c is None, c or ''))
        comando = comandos[k % len(comandos)] if k < len(comandos) else r.choice(comandos)
        return self._preencher(comando, r.choice(modelos[comando]), temas)

    def _preencher(self, comando, frase, temas):
        r = self.r
        if comando in ARGUMENTOS:
            arg = r.choice(temas) if comando in ('pesquisar', 'wikipedia', 'artigos') else ARGUMENTOS[comando](r)
            return frase.format(a=arg), f'{comando} {arg}'
        return frase, comando

    def teste(self, n=60):
        """n pedidos com os modelos da instância: todos os comandos e conversas, com argumentos novos."""
        return [self.pedido(self.modelos, self._temas_teste, k) for k in range(n)]
