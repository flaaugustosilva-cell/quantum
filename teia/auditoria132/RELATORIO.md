# v132: achar o texto certo entre muitos e mostrar a frase, com a fonte. APROVADA na 1ª tentativa

Protocolo e pesos enviados antes da prova. Mesmos números com as duas sementes. As perguntas não são do Claude.

| Prova | Regra simples | v132 | Portão |
|---|---|---|---|
| Resposta completa, 1.000 perguntas novas do SQuAD em 2.067 textos | 54,1% | **62,2%** | +5 pontos: **+8,1** (margem de 2,2) |
| Resposta completa, 359 do FaQuAD em 97 textos | 76,3% | **84,4%** | não perder: **passou** |
| Modo cuidadoso: certas entre as que respondeu | - | **85,4%** (716 de 838) | 80%: **passou** |
| Modo cuidadoso: cala sem o texto certo na biblioteca | - | **94,1%** | 80%: **passou** |
| Achar o resumo certo, 178 do Pirá (sem portão) | 84,3% | 88,2% | |

Custo: 234 KB no total e 14 ms por pergunta com 2 mil textos.

## O que isto não mostra
- No modo cuidadoso ela só responde a 6 de cada 10 perguntas; nas outras diz "não sei". No SQuAD sozinho, 82,5% das dadas estavam certas.
- Mostra a frase do texto. Não conversa nem escreve com as próprias palavras.
- O SQuAD é tradução automática. O FaQuAD repetiu as perguntas da v131 (só os totais tinham sido vistos).

## Olhada nas aulas do Módulo 1 (não é prova)
Dez perguntas do Claude, escritas antes de rodar, sobre 1.016 trechos das unidades 2 a 8. No modo cuidadoso respondeu 3: uma
boa ("falta um grupo de comparação: pessoas parecidas que não tomam") e duas que acharam a parte certa, mas mostraram um
pedaço sem a explicação. Calou certo nas duas fora do assunto (Brasil, pão de queijo). Calou também em cinco que a
aula responde; em duas delas a frase achada já servia ("Uma hipótese é uma resposta provisória a ela").
**Falta:** perguntas do tipo "o que é...?" e textos de aula, com títulos e instruções no meio.

Previsto: 80% a 90%. Resultado: aprovada.
