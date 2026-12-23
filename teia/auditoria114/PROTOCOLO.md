# v114 — a TEIA aprende a ignorar palavras de cortesia (protocolo)

Autorizada pelo Flavio no cartão de 23/12/2026, 05:23 UTC ("Melhorar antes (v114)"): ensinar a TEIA a
ignorar palavras como "por favor" e "preciso", só em `teia/`, até 2 tentativas, nada no QUANTUM.
Base: `ffb385a`. (A v113, ligação ao QUANTUM, continua pedindo autorização.)

## Pergunta

Na v111, a TEIA dizia "não sei" quando o pedido trazia palavras que não dizem qual é o comando ("por
favor", "mesmo"). Se ela aprender do próprio treino quais palavras são GERAIS (aparecem com muitos
comandos) e as ignorar, ela passa a entender mais pedidos com cortesia, sem errar mais?

- **Nula:** utilidade igual ou menor que a da v111 nos pedidos com cortesia, ou mais de 1% de comandos indevidos.
- **Alternativa:** utilidade maior que a da v111 (intervalo de 95% acima de zero), até 1% de comandos
  indevidos, e nada pior nos pedidos sem cortesia.

A meta de 95% de acerto da v111 não é portão aqui: no desenvolvimento, nem a v114 nem a v111 passam
de 90% com cortesias novas (chance de 95% abaixo de 10%). O acerto é relatado.

## Dados

`cortesia.py`: comandos, argumentos e treino da v111 (`auditoria111/pedidos.py`); 30% dos 200 pedidos do
treino levam uma cortesia de `CORTESIA_TREINO` ("Por favor, ", "Ei, ", ", por favor", " aí", e ", por
favor," depois da primeira palavra). O teste final usa modelos de frase novos (`RETIDAS3`) e todos os
pedidos levam uma cortesia de `CORTESIA_RETIDA2` (palavras novas, como "Olá, ", "Com licença, ", " de
novo", ", valeu", " rapidinho", e cortesias do treino em lugares novos). Os mesmos pedidos sem cortesia
medem se nada piorou. As RETIDAS e RETIDAS2 da v111 com `CORTESIA_RETIDA` foram usadas no desenvolvimento.

Sementes `<sha256 de teia1140.py>:<0 a 29>`; 30 instâncias com 60 pedidos. Comparação principal: a v111
(`teia1110.Interprete`) treinada com os mesmos pares. Controle: candidato com comandos embaralhados.
Autoavaliação.

## Linhas de base no desenvolvimento (12 instâncias)

Acerto / erro calado / não sei, em %.

| Frases | v111 | busca | regras |
|---|---|---|---|
| VALIDACAO + CORTESIA_RETIDA | 80,6 / 3,5 / 16,0 | 56,5 / 43,5 / 0 | 92,6 / 7,4 / 0 |
| RETIDAS e RETIDAS2 da v111 + CORTESIA_RETIDA | 79,6 / 2,5 / 17,9 | 59,7 / 40,3 / 0 | 90,7 / 9,3 / 0 |

## Portões, fixados antes do candidato

**Técnico:** suíte sem regressão nas duas modalidades; respostas iguais com outro `PYTHONHASHSEED`;
v111 sem mudança; nenhuma dependência nova; sem `eval` nem `exec`; a TEIA não importa o QUANTUM.

**Científico, todos obrigatórios, em `RETIDAS3` + `CORTESIA_RETIDA2`:**
1. Utilidade (acerto − erro calado) maior que a da v111, com o intervalo de 95% da diferença acima de zero.
2. Comandos indevidos em até 1% dos pedidos.
3. Nenhum "criar nota" indevido, com e sem cortesia.
4. Sem cortesia: limite inferior da diferença de utilidade para a v111 acima de −2 pontos, e até 1% de
   comandos indevidos.
5. Utilidade acima da busca (intervalo acima de zero) e limite inferior da diferença para as regras
   acima de −5 pontos.
6. Controle com acerto de até 20%.
7. Custo: modelo de até 128 KB, treino até 2 s e resposta até 5 ms (p95), pico de memória até 64 MB.

Bootstrap das 30 instâncias, 10.000 repetições. Um segundo candidato exige adendo e teste novo.

## Chance estimada (julgamento, não teste)

Entre 30% e 50%. No desenvolvimento, o candidato ganhou de 3 a 5 pontos de utilidade da v111 com
cortesias, mas teve de 0,7% a 2,9% de comandos indevidos (portão 2 é o risco), quase todos de
"Pesquisa na Wikipédia sobre…" lida como pesquisa na internet e de palavra nova no fim de um tema
("… robôs domésticos mesmo"). Dois casos parecidos no histórico (v111 e v112).

**Correção antes de qualquer número (declarada):** a primeira execução de `avaliar.py` parou com erro
em "Olá!" (frase de uma palavra só, sem "meio" para a cortesia). Nenhum resultado foi visto. A cortesia
do meio passou a ir para o fim nesse caso. Candidato, portões e teste continuam os mesmos.

