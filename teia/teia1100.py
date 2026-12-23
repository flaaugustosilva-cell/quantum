"""v110 — o problema de ondas completo: da pergunta em português à resposta em português.

Junta três partes aprendidas:
1. a leitura da v109, com uma regra nova: cada parte da leitura precisa de apoio próprio. Uma
   frase sem número só tem conteúdo se algum pedaço próprio aponta uma grandeza (2º candidato). Uma
   frase lida como mudança precisa de pedaços que digam qual mudança (dobra, triplica, metade);
   sem isso, é lida de novo sem esse papel (a falha da v109 foi "A fonte segue a mesma.");
2. o raciocínio da v106 (relações aprendidas, correções, premissas e o que falta), que agora
   também monta a conta da resposta: o molde da conta de cada grandeza pedida é aprendido das
   respostas do treino, trocando cada número pela grandeza cujo valor final ele é;
3. a escrita da v108, da árvore da resposta para o português.

Operadores embutidos: os das v106, v108 e v109, a escrita de números com vírgula (até 3 casas) e
as formas da resposta (valor, com premissa, falta com suposição, falta sem suposição).
"""
from collections import Counter
from fractions import Fraction

from teia1060 import MINIMO_PROPRIOS, _numeros, _pedacos
from teia1080 import Aprendiz as Escritor
from teia1090 import Aprendiz as Leitor


def numero(x):
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    return f'{float(x):.3f}'.rstrip('0').replace('.', ',')


def _apoio(classificador, frase, classe):
    c = classificador
    return sum(1 for g in _pedacos(frase)
               if c.contagem[classe][g] and all(not c.contagem[r][g] for r in c.classes if r != classe))


def _subarvore(texto, inicio):
    """O trecho de `texto` que começa em `inicio` e fecha o parêntese que ele abre."""
    i = texto.find(inicio)
    if i < 0:
        return None
    nivel = 0
    for j in range(i, len(texto)):
        nivel += {'(': 1, ')': -1}.get(texto[j], 0)
        if nivel == 0 and texto[j] == ')':
            return texto[i:j + 1]
    return None


class LeitorApoiado(Leitor):
    def __init__(self, problemas):
        super().__init__(problemas)
        # Pedaços de nome de grandeza: os que aparecem com a mesma grandeza em pelo menos dois
        # papéis diferentes. Pedaços de um papel só ("Em seguida") são moldura, não nome.
        papeis = {}
        for p in problemas:
            for frase, fato in zip(p['frases'], p['fatos']):
                if len(fato) > 1:
                    papel = fato[0] + (fato[2] if fato[0] == 'dado' else '')
                    for g in _pedacos(frase):
                        papeis.setdefault((g, fato[1]), set()).add(papel)
        self.nomes = {chave for chave, ps in papeis.items() if len(ps) >= 2}

    def _sem_conteudo(self, frase):
        """Sem número e sem pedaços de nome de nenhuma grandeza (2º candidato)."""
        if _numeros(frase):
            return False
        c = self.grandeza
        def apoio(v):
            return sum(1 for g in _pedacos(frase) if (g, v) in self.nomes
                       and all(not c.contagem[o][g] for o in c.classes if o != v))
        # Conteúdo pede apoio para o papel (regra da v109) e para a grandeza; faltando um, não há.
        return super()._sem_conteudo(frase) or all(apoio(v) < MINIMO_PROPRIOS for v in c.classes)

    def ler(self, frase, excluir=()):
        fato = super().ler(frase, excluir)
        if fato and fato[0] == 'muda' and _apoio(self.fator, frase, fato[2]) < MINIMO_PROPRIOS:
            return self.ler(frase, set(excluir) | {('muda',)})
        return fato


class Aprendiz:
    """`Aprendiz(problemas, pares)`: problemas anotados (com 'fatos' e 'formal') e os pares
    (forma, português) das respostas. `responder(frases)` devolve a frase de resposta ou None."""

    def __init__(self, problemas, pares):
        self.leitor = LeitorApoiado(problemas)
        self.escritor = Escritor(pares)
        self.contas = self._moldes_de_conta(problemas)

    def _moldes_de_conta(self, problemas):
        """Para cada grandeza pedida, o molde da conta: números trocados por {grandeza}."""
        votos = {}
        for p in problemas:
            if not p.get('formal', '').startswith(('valor(', 'com(')):
                continue
            estado, _, alvo = self._estado(p['fatos'])
            if estado is None:
                continue
            conta = _subarvore(p['formal'], 'igual(')
            if conta is None:
                continue
            molde, ok = conta, True
            for var, valor in sorted(estado['f'].items()):
                n = f'q({numero(valor)};'
                if [v for v, x in estado['f'].items() if numero(x) == numero(valor)] != [var]:
                    continue
                molde = molde.replace(n, 'q({' + var + '};')
            if any(ch.isdigit() and ch != '1' for ch in molde.replace('{', '').replace('}', '')):
                ok = False
            if ok:
                votos.setdefault(alvo, Counter())[molde] += 1
        return {a: c.most_common(1)[0][0] for a, c in votos.items()}

    def _estado(self, fatos):
        m = self.leitor
        estado, fator, const, alvo = {'i': {}, 'f': {}}, {}, set(), None
        for f in fatos:
            if f[0] == 'dado':
                estado[f[2]][f[1]] = f[3]
            elif f[0] == 'muda':
                fator[f[1]] = f[2]
            elif f[0] == 'constante':
                const.add(f[1])
            elif f[0] == 'retira':
                if f[1] not in const:
                    return None, None, None
                const.discard(f[1])
            elif f[0] == 'pergunta':
                alvo = f[1]
        for _ in range(6):
            for s in estado.values():
                m._completar(s)
            for v, k in fator.items():
                if v in estado['i']:
                    estado['f'].setdefault(v, k * estado['i'][v])
            for v in const:
                if v in estado['i']:
                    estado['f'].setdefault(v, estado['i'][v])
        return estado, const, alvo

    def forma(self, fatos):
        """A árvore da resposta, como texto formal, ou None."""
        resposta = self.leitor.raciocinar(fatos)
        if resposta is None:
            return None
        estado, const, alvo = self._estado(fatos)
        if alvo not in self.contas:
            return None
        if resposta[0] == 'valor':
            s = {k: numero(v) for k, v in estado['f'].items()}
            try:
                conta = self.contas[alvo].format(**s)
            except KeyError:
                return None
            no = f'valor({alvo};{conta})'
            return f'com({sorted(const)[0]};{no})' if const else no
        x = resposta[1]
        suposto = {k: dict(v) for k, v in estado.items()}
        if x in suposto['i']:
            suposto['f'].setdefault(x, suposto['i'][x])
            for _ in range(3):
                self.leitor._completar(suposto['f'])
        if alvo in suposto['f']:
            unidade = self.contas[alvo].rsplit(';', 1)[1].rstrip(')')
            return f'falta({x};cond({alvo};q({numero(suposto["f"][alvo])};{unidade})))'
        return f'faltaso({x})'

    def ler(self, frases):
        """Os fatos lidos (com a coerência da v109), ou None."""
        leitor, fatos = self.leitor, []
        capturados = []
        original = leitor.raciocinar
        leitor.raciocinar = lambda f: capturados.append(list(f)) or original(f)
        try:
            leitor.responder(frases)
        finally:
            leitor.raciocinar = original
        return capturados[-1] if capturados else None

    def responder(self, frases):
        fatos = self.ler(frases)
        if fatos is None:
            return None
        forma = self.forma(fatos)
        return self.escritor.escrever(forma) if forma else None

    def bytes_modelo(self):
        return self.escritor.bytes_modelo() + len(repr(self.contas)) + sum(
            len(g.encode()) + 4 for c in (self.leitor.papel, self.leitor.grandeza, self.leitor.fator)
            for cont in c.contagem.values() for g in cont)
