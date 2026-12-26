# Protocolo da v134: perguntas abertas

Autorização do Flavio no cartão de 26/12/2026 ("Perguntas abertas e depois os erros"): até 2 tentativas. Enviado com os pesos,
antes de abrir a prova.

## O que ela faz
Mostra o trecho que trata da pergunta, ou fica calada. Não escreve texto novo e não responde "sim" ou "não".
- Diferença entre dois termos: regra, sem treino; mostra as duas explicações. Conferida só em testes, sem portão.
- "Como se chama...?": procura só entre os termos explicados, com chance mínima menor. Também só em testes.
- O resto: pesos treinados para escolher o texto e para saber quando falar (chance de 35% ou mais e duas palavras do assunto no texto).

## Treino
11.000 perguntas de pessoas: SQuAD em português (`train`), contos (FairytaleQA pt-BR, `train`, Apache 2.0) e oceanos (Pirá, `train`,
CC BY 4.0); 3.464 frases de conversa (MASSIVE `train` e OpenAssistant), em que ela deve calar com os textos das aulas à vista.
Tentado antes e descartado no ensaio: vetores de palavras (48 e 100 números por palavra). Sozinhos acharam 13% dos textos dos contos,
contra 47% da regra simples, e somados quase não ajudaram.
O limite de 35% foi escolhido vendo os 100 pedidos do Flavio (10 respostas novas, todas certas) e 4.256 frases de conversa (4 à toa).

## Prova (nenhuma pergunta lida)
- **Contos:** `test` do FairytaleQA pt-BR, perguntas abertas de professores (causa, desfecho, sentimento, previsão, ação); tradução automática.
- **Frases:** `validation` do SQuAD em português, com uma frase por texto, como nas aulas. Já usada em outras versões (só totais).
- **Buscas:** Quati, 50 perguntas de brasileiros e cerca de 100 páginas para cada (nota 2 ou 3 = boa). Nunca usada.
- **Conversa:** frases do MASSIVE `test` e `dev`, com as aulas à vista: qualquer resposta é à toa. Usadas hoje de manhã em outra parte da TEIA.

## Portões
1. Contos: quando fala, 65% certas ou mais; e escolhe mais textos certos que a regra simples.
2. Frases: quando fala, 88% certas ou mais; e pelo menos 2 pontos acima da regra simples.
3. Buscas: não escolher menos páginas boas que a regra simples.
4. Conversa: no máximo 0,5% de respostas à toa.
5. Até 2 MB e até 100 ms em 95% das perguntas.
6. Mesmos números com PYTHONHASHSEED 1 e 2.

Chance estimada: 60% a 75% (julgamento; o portão 1 é o mais apertado: no ensaio, 70,7% e 55,8 contra 52,6).
