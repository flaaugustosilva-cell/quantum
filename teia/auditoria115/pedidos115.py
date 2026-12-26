"""Pedidos da v115: treino com pares de contraste e teste final novo.

Treino: 200 pedidos da v111 com 30% de cortesias da v114, mais um par de contraste por palavra solta
de `SOLTAS`: a mesma frase com e sem ela, com o mesmo comando. As palavras soltas ("hoje", "de novo",
"valeu"...) são uma classe fechada do português; ensiná-las faz parte dos dados.
Teste final: modelos de frase novos (`RETIDAS4`), sem nenhum igual aos anteriores, em três condições:
pedidos puros, com palavras soltas ensinadas (em frases e lugares novos) e com palavras soltas nunca
ensinadas (`SOLTAS_NOVAS`). Tudo escrito à mão; nada vem de `dados/`.
"""
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'auditoria114'))
import cortesia as C  # noqa: E402

SOLTAS = {
    'comeco': ['Por favor, ', 'Ei, ', 'Oi, ', 'Olá, ', 'Então, ', 'Bom, ', 'Por gentileza, ', 'Agora, ',
               'Escuta, ', 'QUANTUM, ', 'Rápido, '],
    'fim': [', por favor', ' aí', ' hoje', ' agora', ' de novo', ' mesmo', ', obrigado', ', valeu', ' rapidinho',
            ' logo', ' primeiro', ' também', ' outra vez', ' com calma', ' já', ' então', ' pra mim', ' para mim'],
    'meio': [', por favor,', ' aí', ' rapidinho', ' agora', ' logo', ' pra mim', ' para mim'],
}
# Só para ajustar o candidato: palavras soltas que o treino não ensina.
SOLTAS_AJUSTE = {
    'comeco': ['Bora, ', 'Fala, ', 'Meu caro, '],
    'fim': [' sem demora', ', hein', ' assim que der', ', tá bom'],
    'meio': [' depressa', ', se possível,'],
}
# Teste final, escrito antes de medir o candidato. O último grupo tem conversas com armadilha: frases
# com palavra-chave de um comando que não pedem o comando.
RETIDAS4 = {
    'sistema': ['Quero saber como está o meu computador.', 'Vê quanto espaço tem no disco.'],
    'status': ['Qual é o seu status agora?', 'Me diz qual modelo está em uso.'],
    'versao': ['Quero saber a sua versão.', 'O QUANTUM está em que versão?'],
    'ajuda': ['Me mostra a lista de comandos.', 'Quais comandos existem?'],
    'seguranca': ['Vê se o Windows está protegido.', 'O antivírus do computador está ligado?'],
    'auditar codigo': ['Quero uma auditoria do seu código.', 'Audita o código do QUANTUM.'],
    'propor melhorias': ['Quais melhorias você propõe?', 'Quero que você sugira melhorias para você.'],
    'fatos': ['Quero ver os fatos que você guardou.', 'O que você já sabe sobre mim?'],
    'provedores': ['Lista os provedores.', 'Quais são os provedores disponíveis?'],
    'audio': ['O som não está saindo.', 'Quero o diagnóstico de áudio.'],
    'pesquisar': ['Quero uma pesquisa na internet sobre {a}.', 'Vê na internet o que há sobre {a}.'],
    'wikipedia': ['Consulta a Wikipédia sobre {a}.', 'Me mostra a Wikipédia de {a}.'],
    'artigos': ['Lista artigos sobre {a}.', 'Existem artigos científicos de {a}?'],
    'cve': ['O que é o {a}?', 'Me explica a falha de segurança {a}.'],
    'ler': ['Lê a página {a} e me conta.', 'Quero que você leia este link: {a}'],
    'checar link': ['O link {a} é seguro?', 'Dá para confiar neste link? {a}'],
    'conferir arquivo': ['Posso abrir o arquivo {a}?', 'Checa o arquivo {a} da pasta Downloads.'],
    'criar nota': ['Quero criar uma nota chamada {a}.', 'Faz uma nota com o nome {a}.'],
    'buscar experiencia': ['Vê nas minhas experiências sobre {a}.', 'Já registrei algo sobre {a}?'],
    None: ['Qual é o animal mais rápido?', 'Me conta uma história engraçada.', 'Oi, tudo certo?',
           'Quanto é doze menos cinco?', 'Você gosta de ler?', 'Explica o que é calor.',
           'Minha nota na prova foi boa.', 'Meu computador é azul.', 'Gosto de artigos de papelaria.',
           'A internet mudou o mundo.'],
}
SOLTAS_NOVAS = {
    'comeco': ['Perdão, ', 'Opa, ', 'Beleza, ', 'Vamos lá, '],
    'fim': [' quando puder', ', tá', ' ainda hoje', ', obrigada'],
    'meio': [', quando puder,', ' só', ' depois'],
}


def todas_as_anteriores():
    """Os modelos de frase já usados em qualquer treino, ajuste ou teste anterior, sem a borda."""
    grupos = (C.DESENVOLVIMENTO, C.VALIDACAO, C.RETIDAS, C.RETIDAS2, C.RETIDAS3)
    return {f.lower().strip('.?! ') for g in grupos for fs in g.values() for f in fs}


class Instancia(C.Instancia):
    def __init__(self, semente, modelos):
        super().__init__(semente, modelos=modelos)
        r = random.Random(f'contraste:{semente}')
        com_comando = [(f, a) for f, a in self.treino if a]
        contraste = []
        for lugar in sorted(SOLTAS):
            for solta in SOLTAS[lugar]:
                f, a = r.choice(com_comando)
                contraste += [(f, a), (C.enfeitar(f, lugar, solta), a)]
        self.treino = self.treino + contraste
        self._puros = super().teste(60, com_cortesia=False)

    def teste(self, soltas=None):
        """Os 60 pedidos da instância, puros ou com uma palavra solta em cada um."""
        r = random.Random('soltas:' + repr(self._puros[0]) + repr(sorted((soltas or {}).items())))
        return [(self._enfeitar(f, soltas, r) if soltas else f, a) for f, a in self._puros]


# --- Segundo candidato (adendo) ---
def juntar(*grupos):
    return {c: [f for g in grupos for f in g[c]] for c in RETIDAS4}


USADAS = (C.VALIDACAO, C.RETIDAS, C.RETIDAS2, C.RETIDAS3, RETIDAS4)


class InstanciaAmpla(Instancia):
    """Como Instancia, com um pedido de treino a mais para cada modelo de frase de `extras`.

    Os testes já gastos viram treino; o teste continua com modelos e temas que o treino não viu."""

    def __init__(self, semente, modelos, extras=USADAS):
        super().__init__(semente, modelos)
        self.r = random.Random(f'amplo:{semente}')
        amplo = juntar(*extras)
        self.treino = self.treino + [self._preencher(c, f, self._temas_treino) for c in amplo for f in amplo[c]]
