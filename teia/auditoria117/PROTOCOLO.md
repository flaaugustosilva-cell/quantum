# v117 — tirar os detalhes do pedido (protocolo)

Autorizada pelo Flavio no cartão de 23/12/2026, 06:28 UTC ("Autorizar v117 a v121"). Só em `teia/`, com o
texto público da v116. Base: `cfcfc56`.

## Pergunta

A mesma estrutura leve da v116, aplicada palavra por palavra, separa os detalhes de um pedido escrito por uma pessoa
(data, hora, nome, lugar e mais 50 tipos) e, junto com a intenção, entende o pedido inteiro?

- **Nula:** não supera com folga um dicionário de palavras, ou não cabe no orçamento.
- **Alternativa:** supera, com "não sei" honesto e dentro do orçamento.

## Dados

MASSIVE 1.1 pt-PT, divisões oficiais. **Declarado:** o teste já foi aberto uma vez, na v116, para as
intenções; os erros de intenção dele foram contados por tipo. Os detalhes do teste nunca foram medidos. Nada foi
ajustado com o teste. A receita da intenção é a da v116.

F1 dos detalhes: um detalhe só conta se o trecho e o nome estiverem exatos. Pedido inteiro: intenção certa e
todos os detalhes exatos.

## Na validação

| Leitor | F1 dos detalhes | Pedido inteiro |
|---|---|---|
| Dicionário (marca mais comum da palavra) | 49,7 | não medido |
| Candidato `teia1170.py` | 73,4 | 60,4% |

Publicado para o teste pt-PT, não medido aqui: XLM-R Base com 73,3 de F1 e 64,6% de pedidos inteiros
(<https://arxiv.org/abs/2204.08582>). Oito ajustes foram comparados na validação antes deste protocolo.

## Portões, fixados antes de abrir o teste para os detalhes

1. F1 dos detalhes com limite inferior de 95% de pelo menos 68.
2. Pedido inteiro com limite inferior de pelo menos 55%.
3. F1 mais de 10 pontos acima do dicionário (limite inferior), e pedido inteiro melhor (acima de zero).
4. "Não sei" honesto: até 18% de erro entre as leituras inteiras dadas, respondendo pelo menos 45%.
5. Controle com marcas embaralhadas dentro de cada frase: F1 de até 20.
6. Computador fraco: resposta até 5 ms (p95), arquivo até 4 MB, memória até 128 MB, treino até 5 min.
7. Modelo salvo e reaberto responde igual.
Técnico: como na v116.

Bootstrap das frases, 1.000 repetições. Chance estimada (julgamento): entre 65% e 85%.
