# v131: achar no texto a frase que responde, ou dizer "não sei". APROVADA na 1ª tentativa

Protocolo e modelo enviados antes da prova. Mesmos números com as duas sementes. As perguntas não são do Claude.

| Prova | Regra simples (BM25) | v131 | Portão |
|---|---|---|---|
| 1.000 perguntas do SQuAD em português | 71,0% | **77,5%** | +5 pontos: **+6,5** (margem de 2,1) |
| 359 perguntas do FaQuAD, do Brasil | 83,8% | **89,4%** | não perder: **passou** |
| "Não sei" quando o texto não responde (1.359) | nunca diz | **80,9%** | 80%: **passou por pouco** |

Custo: 233 KB e 1,2 ms por pergunta.

## O que ela ainda não faz
- Quando o texto **não** responde, ela ainda mostra uma frase errada em 1 de cada 5 vezes (no FaQuAD, 27%), e o texto da
  prova costumava ser de outro assunto. Com um texto parecido deve errar mais: não foi medido.
- Mostra a frase do texto; não escreve a resposta com as próprias palavras nem junta duas frases.
- Nos erros lidos no desenvolvimento, faltam sinônimos ("morreu" e "passou") e saber quem é "ele". Em alguns, a frase
  escolhida também respondia, mas a prova só aceita a marcada.
- O treino e a prova do SQuAD são tradução automática. O modelo foi treinado com dados derivados do SQuAD (CC BY-SA 4.0):
  conferir a licença antes de distribuir.

Previsto: 60% a 75%. Resultado: aprovada.
