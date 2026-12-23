"""v109 — ler perguntas da aula de ondas só quando a leitura é coerente com o problema inteiro.

A v106 lia cada frase sozinha. O segundo candidato leu frases sem dado ("Faça a conta com calma.")
como uma segunda pergunta e respondeu à pergunta errada sem avisar. A v109 lê cada frase como a
v106 e depois confere o problema inteiro contra regras de coerência que o treino mostra:
- quantas perguntas um problema tem (no treino, sempre uma);
- que nenhuma premissa se repete e que só se retira uma premissa dita (como na v106).
Uma frase que não se consegue ler, sem número e sem apoio para nenhum papel com conteúdo, conta
como frase sem dado (segundo candidato). Se há mais perguntas do que o treino permite, fica a frase com mais pedaços próprios de pergunta e
as outras são lidas de novo sem esse papel; empate, nenhuma pergunta ou leitura impossível dão
"não sei".

Operadores embutidos: os da v106 e a contagem de fatos por problema.
"""
from teia1060 import MINIMO_PROPRIOS, Aprendiz as Leitor, _numeros, _pedacos


class Aprendiz(Leitor):
    def __init__(self, problemas):
        super().__init__(problemas)
        # Regra de coerência aprendida: quantas perguntas um problema tem no treino.
        self.perguntas_por_problema = sorted({sum(f[0] == 'pergunta' for f in p['fatos']) for p in problemas})

    def apoio(self, frase, papel):
        """Pedaços da frase que, no treino, só aparecem em frases desse papel."""
        c = self.papel
        return sum(1 for g in _pedacos(frase)
                   if c.contagem[papel][g] and all(not c.contagem[r][g] for r in c.classes if r != papel))

    def _sem_conteudo(self, frase):
        if _numeros(frase):
            return False
        return all(self.apoio(frase, r) < MINIMO_PROPRIOS for r in self.papel.classes
                   if r not in (('nada',), ('pergunta',)))

    def responder(self, frases):
        leituras = [self.ler(f) for f in frases]
        # Frase estranha sem número e sem apoio para nenhum papel com conteúdo: frase sem dado.
        leituras = [('nada',) if x is None and self._sem_conteudo(f) else x for f, x in zip(frases, leituras)]
        if any(x is None for x in leituras):
            return None
        perguntas = [k for k, x in enumerate(leituras) if x[0] == 'pergunta']
        limite = max(self.perguntas_por_problema)
        if len(perguntas) > limite:
            apoios = sorted(((self.apoio(frases[k], ('pergunta',)), k) for k in perguntas), reverse=True)
            if apoios[limite - 1][0] == apoios[limite][0]:
                return None  # empate: não dá para saber qual é a pergunta
            for _, k in apoios[limite:]:
                leituras[k] = self.ler(frases[k], {('pergunta',)})
                if leituras[k] is None and self._sem_conteudo(frases[k]):
                    leituras[k] = ('nada',)  # sem número e sem apoio para nenhum papel com conteúdo
                if leituras[k] is None:
                    return None
        if sum(x[0] == 'pergunta' for x in leituras) not in self.perguntas_por_problema:
            return None
        return self._responder_lidas(frases, leituras)

    def _responder_lidas(self, frases, leituras):
        """O mesmo caminho da v106 (coerência de premissas), partindo das leituras já feitas."""
        fatos = []
        for frase, fato in zip(frases, leituras):
            ditas = {f[1] for f in fatos if f[0] == 'constante'} - {f[1] for f in fatos if f[0] == 'retira'}
            if fato[0] == 'retira' and not ditas:
                fato = self.ler(frase, {('retira',), ('pergunta',)} if fato != ('pergunta',) else {('retira',)})
            elif fato[0] == 'constante' and fato[1] in ditas:
                fato = self.ler(frase, {('constante',), ('pergunta',)})
            if fato is None:
                return None
            if fato[0] == 'retira':
                var = self.grandeza.decidir(frase, ditas) if ditas else None
                if var is None:
                    return None
                fato = ('retira', var)
            fatos.append(fato)
        return self.raciocinar(fatos)
