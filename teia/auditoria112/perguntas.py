"""Perguntas sobre o próprio QUANTUM, com a resposta certa, para a v112.

Cada pergunta pede COMO fazer algo (a resposta mostra o que digitar) ou O QUE um comando faz (a
resposta explica o comando), ou pede algo que o QUANTUM não faz (a resposta diz que não há comando,
sem inventar um). O MANUAL é cópia de trechos da lista de comandos do QUANTUM (`comandos.py`), texto
público de ajuda; a TEIA não importa o QUANTUM. Tudo escrito à mão; nada vem de `dados/`.
"""
import random

MANUAL = {
    'sistema': ('sistema', 'Mostra como está o seu computador agora (processador, memória, disco e portas abertas).'),
    'status': ('status', 'Mostra qual serviço e qual modelo estou usando agora, e onde ficam seus dados.'),
    'versao': ('versao', 'Diz qual versão do QUANTUM você está usando.'),
    'ajuda': ('ajuda', 'Mostra esta lista do que eu entendo.'),
    'seguranca': ('seguranca', 'Mostra se a proteção do Windows (Defender, firewall, atualizações) parece ligada; só lê configurações, não muda nada.'),
    'auditar codigo': ('auditar codigo', 'Audita o próprio código por regras fixas, sem modelo (só mostra na tela).'),
    'propor melhorias': ('propor melhorias', 'Propõe melhorias a partir dos registros de uso (só mostra na tela; nada é aplicado).'),
    'fatos': ('fatos', 'Mostra os fatos que guardei sobre você.'),
    'provedores': ('provedores', 'Mostra todos os serviços que posso usar e qual deles está ativo.'),
    'audio': ('audio [explicar]', 'Mostra o diagnóstico de áudio do computador.'),
    'pesquisar': ('pesquisar <consulta>', 'Pesquisa na web pela consulta informada, só com a sua confirmação (s/n).'),
    'wikipedia': ('wikipedia <termo>', 'Pesquisa um termo na Wikipédia, só com a sua confirmação (s/n).'),
    'artigos': ('artigos <termo>', 'Pesquisa artigos científicos sobre um termo, só com a sua confirmação (s/n).'),
    'cve': ('cve <código>', 'Consulta um CVE no NVD, só com a sua confirmação.'),
    'ler': ('ler <link>', 'Lê uma página após a autorização necessária.'),
    'checar link': ('checar link <link>', 'Triagem de um link por regras fixas; só olha o texto, não abre nada.'),
    'conferir arquivo': ('conferir arquivo <nome>', 'Mostra o SHA-256, o tipo e alertas de disfarce de um arquivo da pasta Downloads; nunca mostra o conteúdo.'),
    'criar nota': ('criar nota <nome>', 'Cria uma nota nova em notas/ com o texto que você digitar, só com o seu sim.'),
    'buscar experiencia': ('buscar experiencia <palavras>', 'Busca experiências locais.'),
}
NENHUM = 'nenhum'
SEM_COMANDO = 'O QUANTUM ainda não tem um comando para isso.'


def resposta(tipo, comando):
    """O texto da resposta certa. A mesma resposta serve para "como faço" e "o que faz": o que
    digitar e o que o comando faz (o tipo fica anotado, mas não muda a resposta)."""
    if comando == NENHUM:
        return SEM_COMANDO
    sintaxe, descricao = MANUAL[comando]
    return f'Digite: {sintaxe}. {descricao}'


# O que a pessoa quer fazer (no infinitivo), por comando: treino, validação e teste final.
OBJETIVOS = {
    'sistema': (['ver como está o computador', 'ver a memória do computador'], ['saber se o disco do computador está cheio'], ['olhar o processador do computador']),
    'status': (['saber qual modelo você está usando', 'ver o seu status'], ['saber em qual serviço você está agora'], ['conferir o seu status atual']),
    'versao': (['ver a sua versão', 'saber a versão do QUANTUM'], ['descobrir qual versão está instalada'], ['conferir a versão do QUANTUM']),
    'ajuda': (['ver a lista de comandos', 'ver os comandos'], ['saber quais comandos existem'], ['conhecer todos os comandos']),
    'seguranca': (['ver se o Windows está protegido', 'saber se o antivírus está ligado'], ['conferir o firewall do Windows'], ['checar a proteção do Windows']),
    'auditar codigo': (['auditar o seu código', 'conferir o seu próprio código'], ['fazer uma auditoria do código'], ['revisar o seu código por auditoria']),
    'propor melhorias': (['pedir melhorias para você', 'ver as melhorias que você propõe'], ['receber sugestões de melhorias'], ['ganhar uma lista de melhorias']),
    'fatos': (['ver os fatos que você guardou', 'saber o que você sabe sobre mim'], ['olhar os fatos sobre mim'], ['listar os fatos guardados sobre mim']),
    'provedores': (['ver os provedores', 'saber quais serviços você pode usar'], ['ver quais provedores existem'], ['listar os provedores disponíveis']),
    'audio': (['ver o diagnóstico de áudio', 'descobrir por que o som não sai'], ['resolver o áudio do computador'], ['entender o problema do som']),
    'pesquisar': (['pesquisar na internet', 'buscar algo na web'], ['fazer uma pesquisa na internet'], ['procurar uma coisa na web']),
    'wikipedia': (['procurar na Wikipédia', 'ver um termo na Wikipédia'], ['consultar a Wikipédia'], ['ler sobre um termo na Wikipédia']),
    'artigos': (['achar artigos científicos', 'buscar artigos sobre um tema'], ['encontrar artigos científicos'], ['ler artigos científicos sobre um tema']),
    'cve': (['consultar uma falha de segurança', 'ver uma vulnerabilidade pelo código CVE'], ['saber de uma falha pelo CVE'], ['entender uma vulnerabilidade CVE']),
    'ler': (['ler uma página da internet', 'abrir e ler um link'], ['ler o conteúdo de um link'], ['ler uma página pelo link']),
    'checar link': (['saber se um link é seguro', 'conferir se um link é perigoso'], ['checar um link suspeito'], ['ver se um link é confiável']),
    'conferir arquivo': (['conferir um arquivo baixado', 'saber se um arquivo da pasta Downloads é confiável'], ['verificar um arquivo da pasta Downloads'], ['checar um arquivo que baixei']),
    'criar nota': (['criar uma nota', 'anotar numa nota nova'], ['fazer uma nota nova'], ['escrever uma nota nova']),
    'buscar experiencia': (['buscar nas minhas experiências', 'procurar uma experiência registrada'], ['achar uma experiência antiga'], ['procurar nas experiências registradas']),
    NENHUM: (['mandar um e-mail', 'desligar o computador', 'comprar passagens', 'tocar música'],
             ['pedir um táxi', 'pagar uma conta'], ['pedir comida', 'marcar uma consulta']),
}
# Objetivos do teste do segundo candidato (adendo), escritos antes dele.
OBJETIVOS2 = {
    'sistema': ['ver o uso de memória do computador'],
    'status': ['ver qual modelo está em uso agora'],
    'versao': ['saber qual é a versão'],
    'ajuda': ['ver todos os comandos que existem'],
    'seguranca': ['saber se o firewall está ligado'],
    'auditar codigo': ['pedir uma auditoria do seu código'],
    'propor melhorias': ['ver melhorias propostas por você'],
    'fatos': ['ver os fatos que você tem sobre mim'],
    'provedores': ['saber quais provedores estão ativos'],
    'audio': ['ver por que o áudio parou'],
    'pesquisar': ['pesquisar um assunto na internet'],
    'wikipedia': ['buscar um assunto na Wikipédia'],
    'artigos': ['procurar artigos científicos novos'],
    'cve': ['consultar um código CVE'],
    'ler': ['ler um link que recebi'],
    'checar link': ['saber se um link é perigoso'],
    'conferir arquivo': ['conferir um arquivo da pasta Downloads'],
    'criar nota': ['criar uma nota nova'],
    'buscar experiencia': ['buscar uma experiência minha'],
    NENHUM: ['mandar uma mensagem', 'desligar a luz'],
}
NOMES = {c: c for c in MANUAL}  # nome do comando como o Flavio escreve

# Modelos de pergunta: (tipo, modelo). {o} = objetivo; {n} = nome do comando.
MODELOS = {
    'DESENVOLVIMENTO': [('como', 'Como faço para {o}?'), ('como', 'Qual comando uso para {o}?'),
                        ('como', 'Quero {o}, como faço?'), ('oque', 'O que faz o comando {n}?'),
                        ('oque', 'Para que serve o {n}?'), ('oque', 'O que o {n} faz?')],
    'VALIDACAO': [('como', 'Tem como {o}?'), ('como', 'Como eu consigo {o}?'),
                  ('oque', 'Explica o comando {n}.'), ('oque', 'O comando {n} serve para quê?')],
    'RETIDAS': [('como', 'Me ensina a {o}.'), ('como', 'O que eu digito para {o}?'),
                ('oque', 'Me explica o que o {n} faz.'), ('oque', 'Pra que serve o comando {n}?')],
    'RETIDAS2': [('como', 'Preciso {o}. Como faço?'), ('como', 'Qual é o jeito de {o}?'),
                 ('oque', 'O que acontece se eu digitar {n}?'), ('oque', 'Me diz para que serve o comando {n}.')],
}
PARTE = {'DESENVOLVIMENTO': 0, 'VALIDACAO': 1, 'RETIDAS': 2, 'RETIDAS2': 3}


class Instancia:
    """Treino: modelos e objetivos de desenvolvimento. Teste: modelos e objetivos do conjunto pedido."""

    def __init__(self, semente, conjunto='RETIDAS', n_treino=200):
        self.r = random.Random(f'perguntas:{semente}')
        self.conjunto = conjunto
        todos = [(t, m, c, o) for t, m in MODELOS['DESENVOLVIMENTO'] for c in sorted(OBJETIVOS)
                 for o in (OBJETIVOS[c][0] if t == 'como' else [None]) if not (t == 'oque' and c == NENHUM)]
        self.r.shuffle(todos)
        escolhidos = todos[:n_treino] if len(todos) >= n_treino else todos + [self.r.choice(todos) for _ in range(n_treino - len(todos))]
        self.treino = [self._montar(*x) for x in escolhidos]

    @staticmethod
    def _montar(tipo, modelo, comando, objetivo):
        frase = modelo.format(o=objetivo, n=NOMES.get(comando, ''))
        return frase, (tipo, comando)

    def teste(self, n=36):
        modelos, parte = MODELOS[self.conjunto], PARTE[self.conjunto]
        comandos = sorted(OBJETIVOS)
        saida = []
        for k in range(n):
            comando = comandos[k % len(comandos)]
            opcoes = [(t, m) for t, m in modelos if not (t == 'oque' and comando == NENHUM)]
            tipo, modelo = self.r.choice(opcoes)
            objetivos = OBJETIVOS2[comando] if parte == 3 else OBJETIVOS[comando][parte]
            saida.append(self._montar(tipo, modelo, comando, self.r.choice(objetivos) if tipo == 'como' else None))
        return saida
