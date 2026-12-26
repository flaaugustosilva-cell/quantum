# Protocolo da v121: pedidos do QUANTUM em conversa de verdade

Autorizada no lote v117 a v121. Escrito e enviado antes de rodar `avaliar.py`.

## Por que mudou
A ideia era medir pedidos reais do Flavio ao QUANTUM. Nas 1.716 frases dele quase não há pedido desse
tipo (são conversas com outros assistentes). Mas elas mostram outra coisa: a v114, que está na ligação
ao QUANTUM, sugeriu um comando em 163 delas, quase sempre sem motivo. A v121 ataca isso.

## Modelo
`teia1210.py`: só recusa sugestões da v114, por uma nota de prova contra o português comum.
Fundo: MASSIVE pt-PT (treino), Porttinari e DANTEStocks (treino), palavras vistas 2 vezes ou mais.
Desenvolvimento: partes `dev` desses textos (3.375 frases) e os modelos RETIDAS, RETIDAS2 e RETIDAS3 das
v111 e v114. Lá, as sugestões falsas foram de 233 para perto de 5 a 10, perdendo perto de 4% das certas.

## Provas
- Frases do Flavio (privadas, fora do repositório): 1.716. O Claude já tinha visto quais a v114 errava,
  mas não as usou para escolher nada. Toda sugestão conta como falsa, mesmo se alguma fizer sentido.
- Textos públicos, partes `test`: MASSIVE e jornal com tweets.
- `pedidos.txt`: 76 pedidos (4 por comando) escritos pelo Claude antes do código, sem conferir depois.
- 30 lotes novos do gerador da v114 (1.800 pedidos).

## Portões (congelados)
1. Conversa do Flavio: sugestão em até 1,5% (a v114 fez 9,5%).
2. Textos públicos: até 0,5% em cada um.
3. Pedidos escritos: mantém 90% ou mais dos acertos da v114, sem erro novo.
4. Lotes: perde até 5 pontos de acerto, com até 1% de erro.
5. Tabela até 100 KB e resposta até 5 ms.
6. Mesmos números com PYTHONHASHSEED 1 e 2.
