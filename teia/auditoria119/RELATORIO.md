# v119 — escrever frases naturais (relatório)

**Resultado: negativa, por um portão.** O segundo candidato passou em tudo no italiano e em cinco dos seis portões no francês.
Falhou no portão 7: 30,1% das frases em francês tinham alguma palavra particular que ninguém pediu (limite 25%). O
primeiro candidato tinha sido reprovado por perder um detalhe em 3 de 5.948 frases.

Protocolo e adendo: [PROTOCOLO.md](PROTOCOLO.md) (`33a31e3` e `e2e9bfa`). Francês e italiano decidem; português e espanhol
já tinham sido vistos e são só relatados.

## Números do segundo candidato (testes oficiais, 2.974 pedidos por língua)

Médias nos pedidos cuja combinação de detalhes já tinha molde. Parecida / entendida pelo juiz / com palavra particular, em %.

| Quem escreve | Francês | Italiano | Português | Espanhol |
|---|---|---|---|---|
| **v119** | 43,0 / 94,5 / **30,1** | 45,2 / 89,8 / 21,0 | 44,4 / 94,3 / 19,5 | 44,1 / 93,9 / 21,9 |
| Molde mais comum | 39,5 / 81,0 / 51,1 | 42,3 / 87,5 / 42,3 | 41,7 / 78,8 / 50,7 | 39,5 / 80,4 / 49,9 |
| Molde sorteado | 38,3 / 79,9 / 77,8 | 40,6 / 80,8 / 71,6 | 40,0 / 78,7 / 73,8 | 39,7 / 80,7 / 74,1 |
| Pessoa | 100 / 79,9 / 79,1 | 100 / 80,2 / 71,5 | 100 / 80,8 / 73,6 | 100 / 79,4 / 74,6 |

- **Fidelidade:** todos os detalhes pedidos apareceram em 100% das 11.896 frases.
- **Entendida mais que a pessoa** porque ela escolhe o jeito mais típico; a pessoa varia mais e às vezes é vaga.
- **Frases montadas** (combinação de detalhes nunca vista): 84% a 86% entendidas nas quatro línguas.
- **Custo:** treino de 3,5 s, frase em 2,5 ms (p95), 26 MB de memória.

Técnico: respostas iguais com `PYTHONHASHSEED` 1 e 2; suíte da TEIA nas duas modalidades. Recontagem:
[revisao_separada.py](revisao_separada.py) e [revisao.log](revisao.log).

## O que as frases mostram

Boas: "que horas são em lisboa", "o que é um circuito de smartphone", "remover o artigo da lista".
Ruins: "que horas são em china" (falta a concordância "na China"), "enviar um email ao mãe".

## Lições

- A concordância entre o molde e o detalhe ("na", "ao", "à") é o próximo problema da escrita.
- O limite de "palavra particular" foi ajustado só em português e não serviu igual em francês: precisa sair dos dados de cada língua.
- Nenhuma pessoa julgou as frases.
- São pedidos, não respostas: isto ainda não é conversar. Serve para criar exemplos de treino e para repetir um pedido
  de volta, confirmando o que entendeu. O módulo é opcional e não está ligado ao QUANTUM.
