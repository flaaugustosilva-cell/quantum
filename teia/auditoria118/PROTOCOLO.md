# v118 — aprender usando, sem esquecer (protocolo)

Autorizada pelo Flavio no cartão de 23/12/2026, 06:28 UTC ("Autorizar v117 a v121"). Só em `teia/`. Base: `957584c`.

## Pergunta

Começando com pouco, a TEIA melhora sozinha com as correções de quem usa, aprende intenções que não existiam e
não esquece as antigas?

- **Nula:** as correções não ajudam, ou ela esquece o que sabia.
- **Alternativa:** ela chega perto do que conseguiria se tivesse estudado tudo desde o começo.

## Uso simulado (`fluxo.py`)

A TEIA começa com 1.000 pedidos, sem 10 das intenções. Recebe 5.000 pedidos, um por vez. Quando erra, é
corrigida; quando acerta, ninguém diz nada. No fim, faz uma prova com 2.000 pedidos que não viu. Consolida a
cada 300 correções. Condições mais duras: a pessoa deixa passar metade dos erros; 20% das correções vêm erradas.

Comparações: parada (não aprende), só correção na hora, e **teto** (treino com a resposta certa dos 6.000).

**Dados:** divisão de treino oficial do MASSIVE. Em português, essas frases já serviram de treino na v116 e na
v117, e três sementes `dev` ajustaram este candidato. **Em espanhol, nada foi medido nem ajustado antes:** é a prova
mais limpa. A receita de traços continua a do português. O teste oficial não é usado.
Sementes `<sha256 de teia1180.py>:<0 a 7>`, 8 simulações por língua.

**Limite declarado:** é uma pessoa simulada. Não corrigir um acerto conta como sinal de que estava certo, quando a TEIA
tinha certeza; no uso real esse sinal é mais fraco, e por isso existe a condição "deixa passar metade dos erros".

## No desenvolvimento (português, 3 sementes)

Acerto na prova: parada 50,9%; só na hora 70,4%; completo 78,5%; teto 80,3%; metade calada 74,0%; corrige errado 76,0%.
Um primeiro desenho da consolidação nunca trocava de modelo (a conferência favorecia o modelo em uso) e foi refeito.

## Portões, fixados antes da prova, um conjunto para cada língua

1. Ganho sobre a parada com limite inferior de 95% de pelo menos 20 pontos.
2. Diferença para o teto com limite inferior acima de −4 pontos.
3. Não esquece: nas intenções antigas, melhor que a parada (acima de zero).
4. Intenções novas: limite inferior de pelo menos 65% de acerto.
5. Consolidar ajuda: melhor que só corrigir na hora (acima de zero).
6. Com metade dos erros calados e com 20% de correções erradas: ganho de pelo menos 15 pontos em cada uma.
7. Custo: correção até 5 ms (p95); consolidação até 60 s.
Técnico: como na v116. Bootstrap das simulações, 10.000 repetições.

Chance estimada (julgamento): entre 60% e 80%; o risco é o espanhol, com a receita feita para o português.
