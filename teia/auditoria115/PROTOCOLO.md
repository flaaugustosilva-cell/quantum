# v115 — menos "não sei", sem mais erros (protocolo)

Autorizada pelo Flavio no cartão de 23/12/2026, 06:19 UTC ("Autorizar a v115"): tentar reduzir o "não
sei" (1 em 5 pedidos na v114) sem aumentar os erros. Só em `teia/`, sem rede, até 2 tentativas.
Base: `801eee2`.

## O que causa o "não sei" (medido nas respostas já publicadas da v114)

- Em "Abre a Wikipédia sobre X" a v114 vê dois argumentos ("X" e "sobre X") e desiste: 49 de 49 pedidos
  de Wikipédia nas 15 primeiras instâncias.
- Link depois de palavra nova ("Lê esta página para mim: …", "… é perigoso mesmo? …").
- Argumento depois de palavra nunca vista nesse lugar ("experiências com …").

## Pergunta

Se a TEIA aprender dos pares de treino quais trechos são neutros, qual é a forma do argumento, qual
palavra é a marca de um comando e o que é um argumento novo, ela diz menos "não sei" sem errar mais?

- **Nula:** "não sei" não cai pelo menos 5 pontos, ou os erros passam dos limites abaixo.
- **Alternativa:** cai, com utilidade maior que a da v114 e erros dentro dos limites.

## Dados

`pedidos115.py`. Treino: o da v114 (200 pedidos) mais 36 pares de contraste, um por palavra solta de
`SOLTAS`. Todos os métodos recebem o mesmo treino. Teste final: `RETIDAS4`, modelos de frase novos, com
três condições: **puro**; **ensinada** (palavra solta do treino em frases novas); **nova** (palavra solta
que o treino não ensina, `SOLTAS_NOVAS`). As conversas incluem armadilhas ("Minha nota na prova foi boa.").
`avaliar.py` se recusa a rodar se uma frase do teste já tiver sido usada antes. VALIDACAO, RETIDAS,
RETIDAS2, RETIDAS3 e `SOLTAS_AJUSTE` foram usadas no desenvolvimento.

Sementes `<sha256 de teia1150.py>:<0 a 29>`; 30 instâncias, 60 pedidos em cada condição. Comparação
principal: v114 com o mesmo treino. Controle: comandos embaralhados. Autoavaliação.

## Linhas de base no desenvolvimento (12 instâncias por conjunto, 4 conjuntos)

v114, acerto / erro / não sei, faixa entre conjuntos: puro 78 a 86 / 0,4 a 3,2 / 11 a 21; ensinada
71 a 79 / 4,2 a 6,9 / 15 a 24; nova 75 a 83 / 0,8 a 4,4 / 13 a 24.

## Portões, fixados antes do candidato

**Técnico:** suíte sem regressão nas duas modalidades; respostas iguais com outro `PYTHONHASHSEED`;
v111 e v114 sem mudança; nenhuma dependência nova; sem `eval` nem `exec`; a TEIA não importa o QUANTUM.

**Científico, todos obrigatórios:**
1. "Não sei" menor que o da v114 em puro e em ensinada: limite superior da diferença abaixo de −5 pontos.
2. Utilidade (acerto − erro calado) maior que a da v114 nas três condições (intervalo de 95% acima de zero).
3. Comandos indevidos em até 1% (puro e ensinada) e até 3% (nova).
4. Nenhum "criar nota" indevido, nas três condições.
5. Em puro e ensinada: utilidade acima da busca (intervalo acima de zero) e limite inferior da diferença
   para as regras escritas à mão acima de −5 pontos.
6. Controle com acerto de até 20%.
7. Custo: modelo de até 128 KB, treino até 2 s e resposta até 5 ms (p95), pico de memória até 64 MB.

Bootstrap das 30 instâncias, 10.000 repetições. Um segundo candidato exige adendo e teste novo.

## Chance estimada (julgamento, não teste)

Entre 40% e 60%, com base em três tarefas parecidas (v111, v112 e v114, uma aprovada em cinco
candidatos). No desenvolvimento, o "não sei" caiu para 5% a 9% (puro) com 0 a 1,1% de erro. O risco são
os portões 3 e 4: conversas com armadilha nunca foram usadas no ajuste.
