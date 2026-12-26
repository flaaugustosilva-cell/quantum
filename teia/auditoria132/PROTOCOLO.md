# Protocolo da v132: achar o texto certo entre muitos e mostrar a frase, com a fonte

Mesma autorização da v131 (cartão de 26/12/2026): até 2 tentativas, só em `teia/`. Enviado com os pesos, antes da prova.

## Treino e prova
- Treino: 4.500 perguntas do `train` do SQuAD em português, em três bibliotecas. A frase vem da v131, sem mudança.
- Desenvolvimento (textos fora do treino da v131): resposta completa certa em 67,5% (regra simples 58,0%); no FaQuAD, 81,7% (72,8%).
- Prova do SQuAD: 1.000 perguntas novas, procuradas em todos os textos da parte `validation`. Nenhuma saiu na prova da v131.
- FaQuAD: as mesmas 359 da v131 (só vi totais), agora procuradas em todos os textos da reserva. Pirá: 178 perguntas de
  especialistas; só mede achar o resumo certo, sem portão.
- **Resposta completa** = texto certo e frase certa. A regra simples é o BM25 nos dois passos.
- **Modo cuidadoso:** só responde quando calcula 60% de chance ou mais de estar certa; se não, diz "não sei".

## Portões
1. SQuAD: resposta completa pelo menos 5 pontos acima da regra simples (sem o modo cuidadoso).
2. FaQuAD: não perde da regra simples.
3. No modo cuidadoso, pelo menos 80% das respostas dadas estão certas (as duas origens juntas).
4. No modo cuidadoso, sem o texto certo na biblioteca, ela cala em pelo menos 80%. Os textos vizinhos do assunto ficam.
5. Até 2 MB e até 100 ms em 95% das perguntas, com cerca de 2 mil textos.
6. Mesmos números com PYTHONHASHSEED 1 e 2.

Os portões 3 e 4 não estavam no plano; entram por serem o que protege quem usa. O limite de 20 ms do plano era para um
texto só. Chance estimada: 80% a 90% (no cartão, antes do desenvolvimento, 35% a 55%).
