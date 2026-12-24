# Protocolo da v126: causas e efeitos do dia a dia

Autorizada pelo Flavio em 24/12/2026 (cartão), com a v127: até 2 tentativas, só em `teia/`. Portões
escritos antes de treinar qualquer modelo.

## Por quê
A v124 e a v125 falharam porque a TEIA conhece poucas causas (74, escritas à mão). Aqui ela aprende sozinha
que coisa costuma levar a que outra, lendo histórias simples.

## Textos
- **Pequenas Estórias** (`DominuZ/TinyStories-pt-BR`, CDLA-Sharing 1.0): histórias infantis curtas, feitas por
  IA e traduzidas por IA. Só uma parte é lida; o texto não entra no repositório.
- **COPA em pt-BR** (`PORTULAN/extraglue`, MIT no cartão; a licença do original não aparece na página): 1.000
  perguntas "qual foi a causa?" ou "o que aconteceu depois?", com duas alternativas. Tradução automática.
  As respostas da parte de teste não vêm no pacote; saem do `balanced-copa` (CC BY 4.0), pela ordem.

## Desenvolvimento e prova
Desenvolvimento: as 500 perguntas de treino e validação. Prova: as 500 de teste, abertas uma vez por
tentativa. As respostas são de pessoas, e não do Claude.

Regra simples para comparar: palavras que aparecem juntas nas mesmas histórias, sem olhar quem vem antes
(é a base clássica do COPA). Chutar acerta 50%.

## Portões (congelados)
1. Acerta pelo menos 60% das 500.
2. Pelo menos 3 pontos acima da regra simples treinada nos mesmos textos.
3. Quando diz que tem certeza (em pelo menos 25% das perguntas), acerta 70% ou mais.
4. Modelo até 5 MB comprimido, resposta até 20 ms (95% das vezes) e até 60 MB de memória.
5. Mesmos números com PYTHONHASHSEED 1 e 2.

Se passar, a próxima etapa é usar isso na resposta escrita, com prova própria. **Passar aqui não quer dizer
que ela explica causas**: escolher entre duas alternativas é mais fácil do que propor uma.
Chance estimada no cartão: 35% a 55%.
