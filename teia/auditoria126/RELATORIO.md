# v126: causas e efeitos do dia a dia. NEGATIVA, parada antes da prova

A TEIA leu até 300 mil histórias infantis curtas em português do Brasil e contou que palavras aparecem na mesma
frase, na frase seguinte e na mesma história. Depois escolheu, entre duas alternativas, a causa ou o efeito.

| Nas 500 perguntas de desenvolvimento | Acertos |
|---|---|
| chute | 50% |
| palavras na mesma frase (regra simples, 100 mil histórias) | 55% a 58% |
| palavras na frase seguinte (quem vem antes, quem vem depois) | 52% a 57% |
| todos os sinais juntos, com pesos aprendidos (300 mil histórias) | 57% a 58% |
| proximidade de sentido (300 direções) | até 58% |
| **mínimo do protocolo na prova** | **60%** |

Escolhi o melhor de dezenas de ajustes nas mesmas perguntas, então esses números já são otimistas. Olhar quem
vem antes também não ganhou da regra simples, e o protocolo pedia 3 pontos a mais. **Não abri as 500 perguntas
de prova**: gastá-las não mudaria a decisão, e elas ficam para uma ideia melhor.

`explorar.py` refaz as contagens simples; os ajustes de pesos e de proximidade foram testes descartados.

## Por que não deu
- Juntar palavras mostra assunto, não causa: as duas alternativas costumam falar do mesmo assunto.
- As histórias são de criança pequena, e as perguntas falam de trabalho, saúde e dinheiro.
- As perguntas são tradução automática.

## O que pode funcionar
Casos escritos para isso, com "o que causou" e "o que não causou e por quê" (o banco de casos sugerido
para a unidade 1), em vez de só mais texto. Previsto: 35% a 55%. Resultado: negativa.

São duas negativas seguidas (v127 e v126): **a frente para**, e qualquer versão nova pede autorização.
