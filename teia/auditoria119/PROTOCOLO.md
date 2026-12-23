# v119 — escrever frases naturais (protocolo)

Autorizada pelo Flavio no cartão de 23/12/2026, 06:28 UTC ("Autorizar v117 a v121"). Só em `teia/`. Base: `80bde01`.

## Pergunta

A partir da intenção e dos detalhes, a TEIA escreve um pedido como uma pessoa escreveria?

- **Nula:** não fica mais parecida com o que as pessoas escrevem do que um molde sorteado, ou perde o sentido.
- **Alternativa:** fica mais parecida, é entendida e não perde nenhum detalhe.

## Dados e juiz

MASSIVE 1.1, português e espanhol, testes oficiais. O escritor estuda uma metade do treino. O **juiz**, a leitora de
intenções da v116, estuda só a outra metade, e o medidor de fluência também. **Declarado:** o teste em português já foi
aberto na v116 e na v117, para leitura; o teste em espanhol nunca foi aberto. Nada foi ajustado com eles.

Medidas por frase: **parecida** com a que a pessoa escreveu (chrF2, pedaços de 1 a 6 letras); **entendida** (o juiz lê a
intenção pedida); **fluência** (log da chance por palavra); **fiel** (todos os detalhes aparecem inteiros).
Comparações: molde sorteado e molde mais comum, os dois de pessoas.

**Limite declarado:** nenhuma pessoa julga as frases. Medida automática não vê todo erro de concordância.

## No desenvolvimento (validação em português)

| | Parecida | Entendida |
|---|---|---|
| Pessoa | 100 | 80,3% |
| v119 | 47,3 | 96,0% |
| Mais comum | 41,9 | 78,1% |
| Sorteio | 40,3 | 79,7% |

93,4% das combinações já tinham molde; 6,5% foram montadas; uma de 2.033 ficou sem frase. Quatro ajustes de peso comparados.
A v119 é mais entendida que a pessoa porque escolhe o jeito mais típico de dizer; a pessoa varia mais.

## Portões, fixados antes da prova, um conjunto para cada língua

1. Mais parecida que o sorteio em pelo menos 3 pontos (limite inferior de 95%) e que o mais comum (acima de zero).
2. Entendida: diferença para a frase da pessoa com limite inferior acima de −2 pontos.
3. Todos os detalhes presentes em 100% das frases, escrevendo pelo menos 97% dos pedidos.
4. Montadas: diferença para a frase da pessoa, no juiz, com limite inferior acima de −10 pontos.
5. Fluência maior que a do sorteio (acima de zero).
6. Computador fraco: treino até 5 min, frase até 50 ms (p95), memória até 128 MB.
Técnico: como na v116. Bootstrap das frases, 2.000 repetições.

Chance estimada (julgamento): entre 70% e 85%.

## Adendo: segundo candidato (23/12/2026)

**Primeiro candidato (`33a31e3`): reprovado no portão 3 nas duas línguas.** Passou nos outros cinco, mas perdeu um
detalhe em 3 de 5.948 frases. Causa: erro de contagem quando o pedido tem dois detalhes do mesmo tipo e a frase é
montada. Resumo e as 3 frases em `candidato1/bruto.json`.

Lendo as frases, achei um defeito que nenhum portão media: ela às vezes traz um detalhe que ninguém pediu ("lojas com
música num raio de dez milhas"). O segundo candidato corrige a contagem e descarta moldes com palavra particular,
usada em menos de 10 frases daquela intenção. Na validação em português, frases com palavra particular (para o juiz) caíram de
35,7% para 18,1% (mais comum: 50,2%; pessoa: 72,1%); parecida foi de 47,3 para 45,2 e entendida de 96,0% para 94,9%.

**Prova nova:** testes oficiais em **francês e italiano**, nunca abertos nem usados. Eles decidem. Português e espanhol são
medidos de novo e relatados, sem decidir, porque já foram vistos. Portões 1 a 6 iguais. **Portão novo, 7:** no
máximo 25% das frases com palavra particular, e menos que o molde mais comum (acima de zero).
Não há terceira tentativa. Chance estimada (julgamento): entre 65% e 80%.
