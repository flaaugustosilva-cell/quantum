"""Pedidos com palavras de cortesia e de reforço, para a v114.

Usa os comandos, argumentos e modelos de frase da v111 (`auditoria111/pedidos.py`) e acrescenta
palavras que não dizem qual é o comando ("por favor", "ei", "aí"...), no começo, no fim ou depois da
primeira palavra. No treino, 30% dos pedidos levam uma cortesia de `CORTESIA_TREINO`. No teste final,
todos os pedidos levam uma cortesia de `CORTESIA_RETIDA2` (palavras novas e cortesias do treino em
lugares novos), com modelos de frase novos (`RETIDAS3`). Tudo escrito à mão; nada vem de `dados/`.
"""
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'auditoria111'))
from pedidos import DESENVOLVIMENTO, RETIDAS, RETIDAS2, VALIDACAO, Instancia as InstanciaV111  # noqa: E402,F401

CORTESIA_TREINO = {
    'comeco': ['Por favor, ', 'Ei, '],
    'fim': [', por favor', ' aí'],
    'meio': [', por favor,'],
}
CORTESIA_RETIDA = {
    'comeco': ['Oi, ', 'Então, ', 'Por gentileza, '],
    'fim': [' mesmo', ', obrigado', ', por favor'],
    'meio': [' aí', ', por favor,'],
}
# Teste final: modelos de frase novos (RETIDAS3) e cortesias novas (CORTESIA_RETIDA2), escritos antes
# do candidato. As RETIDAS e RETIDAS2 da v111 com CORTESIA_RETIDA foram usadas no desenvolvimento.
RETIDAS3 = {
    'sistema': ['Como ficou o computador hoje?', 'Quanto de disco ainda tenho no computador?'],
    'status': ['Qual é o modelo que você usa agora?', 'Quero ver o seu status.'],
    'versao': ['Mostra qual é a versão.', 'Essa versão do QUANTUM é qual?'],
    'ajuda': ['Lista os comandos para mim.', 'Preciso de ajuda, quais são os comandos?'],
    'seguranca': ['O Windows tem proteção ligada?', 'O firewall e o antivírus estão ligados?'],
    'auditar codigo': ['Audita todo o seu código.', 'Faz uma auditoria rápida do código.'],
    'propor melhorias': ['Tem melhorias para propor?', 'Sugere umas melhorias.'],
    'fatos': ['Mostra o que você guardou sobre mim.', 'Que fatos você sabe de mim?'],
    'provedores': ['Mostra os provedores que você tem.', 'Quais serviços você usa?'],
    'audio': ['O áudio do computador sumiu.', 'Faz um diagnóstico de áudio.'],
    'pesquisar': ['Pesquisa na internet sobre {a} hoje.', 'Faz uma busca na web sobre {a}.'],
    'wikipedia': ['Abre a Wikipédia sobre {a}.', 'Procura um verbete na Wikipédia sobre {a}.'],
    'artigos': ['Busca artigos sobre {a}.', 'Acha artigos científicos sobre {a}.'],
    'cve': ['Consulta a vulnerabilidade {a}.', 'Fala sobre a falha {a}.'],
    'ler': ['Lê esta página para mim: {a}', 'Lê o link {a} inteiro.'],
    'checar link': ['Esse link é perigoso mesmo? {a}', 'Checa este link: {a}'],
    'conferir arquivo': ['Confere o arquivo {a} que está em Downloads.', 'O arquivo {a} é seguro de abrir?'],
    'criar nota': ['Cria uma nota com o nome {a}.', 'Abre uma nota nova chamada {a}.'],
    'buscar experiencia': ['Busca nas experiências sobre {a}.', 'Procura minhas experiências com {a}.'],
    None: ['Qual é a cor do céu?', 'Me conta uma novidade.', 'Olá!', 'Quanto é cinco mais cinco?',
           'Chama um carro pra mim.', 'Você dorme?', 'Explica o que é som.'],
}
CORTESIA_RETIDA2 = {
    'comeco': ['Olá, ', 'Bom, ', 'Com licença, '],
    'fim': [' de novo', ', valeu', ', por favor'],
    'meio': [' aí', ', por favor,', ' rapidinho'],
}
TESTE = RETIDAS3
BORDA_FINAL = '.?!'


def enfeitar(frase, lugar, palavra):
    """Põe a cortesia no lugar pedido sem mexer no argumento."""
    if lugar == 'comeco':
        return palavra + frase[0].lower() + frase[1:]
    if lugar == 'fim':
        if frase[-1] in BORDA_FINAL:
            return frase[:-1] + palavra + frase[-1]
        return frase + palavra
    if ' ' not in frase:  # frase de uma palavra só ("Olá!"): não há meio, a cortesia vai para o fim
        return enfeitar(frase, 'fim', palavra.rstrip(','))
    primeira, resto = frase.split(' ', 1)
    return primeira + palavra + ' ' + resto


class Instancia(InstanciaV111):
    """Treino da v111 com 30% de cortesias do treino; teste com cortesia em todos os pedidos."""

    def __init__(self, semente, modelos=TESTE, cortesia=CORTESIA_RETIDA2):
        super().__init__(semente, modelos=modelos)
        self.cortesia = cortesia
        r = random.Random(f'cortesia:{semente}')
        self.treino = [(self._enfeitar(f, CORTESIA_TREINO, r), a) if r.random() < .3 else (f, a)
                       for f, a in self.treino]

    @staticmethod
    def _enfeitar(frase, cortesia, r):
        lugar = r.choice(sorted(cortesia))
        return enfeitar(frase, lugar, r.choice(cortesia[lugar]))

    def teste(self, n=60, com_cortesia=True):
        """n pedidos; com_cortesia=False dá os mesmos pedidos sem cortesia (para ver se nada piorou)."""
        r = random.Random(f'cortesia-teste:{self.r.random()}')
        puros = super().teste(n)
        return [(self._enfeitar(f, self.cortesia, r), a) for f, a in puros] if com_cortesia else puros
