"""v114 — a TEIA aprende quais palavras não dizem qual é o comando (cortesia e reforço).

A partir do leitor da v111, a TEIA aprende do próprio treino as palavras GERAIS: as que aparecem em
frases de muitos comandos diferentes ("por", "favor", "o", "você"...). Elas não decidem nada e não
fazem parte de argumento. Na leitura de um pedido:
- a decisão do comando usa só as palavras que não são gerais (as gerais saem da frase);
- depois da palavra que vem antes do argumento ("sobre", "link"...), as palavras gerais são puladas;
  uma palavra geral só entra no argumento se ficar no meio dele ("contas do mês"), nunca na ponta;
- palavras nunca vistas fora do argumento contam como desconhecidas, como na v111: se forem muitas,
  a resposta é "não sei".
Nenhuma palavra de cortesia foi escrita à mão: elas viram gerais porque aparecem com muitos comandos.
"""
from teia1110 import Interprete, _baixo, forma, palavras

GERAL = 5  # uma palavra vista com pelo menos tantos comandos diferentes é geral
MINIMO_CONHECIDO = 0.4  # sem as palavras gerais, a frase fica curta: o mínimo da v111 (0,6) cai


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
                and self.decisor.classificador.conhecido(limpa) >= MINIMO_CONHECIDO):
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
