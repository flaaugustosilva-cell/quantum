# v135 — treino automático no PC, com barreira (relatório)

**A versão que vale passou nos quatro portões, mas foi ajustada depois da primeira prova.** A revisão independente achou defeitos de
funcionamento; o conserto mudou o candidato, e a prova foi refeita com sementes novas e os mesmos portões. Cada linha é a média de 16 sorteios:

| Portão | Limite | 1º candidato (sementes 100 a 115) | ajuste intermediário (200 a 215) | **versão final (300 a 315)** |
|---|---|---|---|---|
| Ganho quando a nova entra | 5 pontos | 10,1 | 10,4 | **5,9** |
| Pior sorteio | −1 ponto | 0,0 | 0,0 | **0,0** |
| Sugestões erradas a mais | 0,5 ponto | −1,1 | −1,7 | **−1,1** |
| Entra em pelo menos | 4 de 16 | 12 | 13 | **12** |

Na versão final, em 400 pedidos novos, os acertos foram de 30,0% para 34,5%; sugestões erradas em conversa, de 5,8% para 4,8%.
Antes da primeira prova, o programa parou por um argumento com nome repetido, sem mostrar resultado.

**O que mudou:** repetidas contam uma vez; pedido com assunto ("criar nota X") fica com a TEIA de sempre; o limite de certeza ficou mais
severo; a prova pública da barreira ganhou 144 pedidos com assunto. Aprende menos por vez, mas erra menos e a barreira aprova mais.

**Comandos do QUANTUM, 77 lições escritas pelo Claude:** a barreira aprovou 11 de 20 sorteios. Na prova pública, os certos foram de 166 para uns
190 de 304. Estes números serviram para ajustar: são diagnóstico, não prova.

**O que não mostra:** a pessoa é simulada, as frases são de um conjunto já usado antes, e não se sabe quantas lições úteis o uso real rende.
Uma recusa não quer dizer que as frases não serviram: um erro a mais basta para recusar, e ela tenta de novo na semana seguinte.
