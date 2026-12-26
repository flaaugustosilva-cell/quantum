# v133: responder "o que é...?" e ler textos de aula. APROVADA na 2ª tentativa

Protocolo e pesos enviados antes de cada prova. Mesmos números com as duas sementes.

| Prova da 2ª tentativa | v132 | v133 | Portão |
|---|---|---|---|
| 1.000 definições da Wikipédia, com jeitos de perguntar escritos por pessoas | 47,4% | **92,8%** | +20 pontos: **passou** |
| 79 termos das unidades 2 a 8 do Módulo 1 | 58,2% | **84,8%** (67) | 80%: **passou** |
| Outras 1.359 perguntas (SQuAD e FaQuAD) | 925 certas | 932 certas | não perder: **passou** |
| Com segurança, definições e aulas | - | **96,8%** certas (915 de 945), respondendo a 87,6% | 90% e 70%: **passou** |
| Cala sem nenhum texto do assunto | - | **98,8%** | 80%: **passou** |

Custo: 235 KB e 9 ms por pergunta.

A 1ª tentativa reprovou (`candidato1/`): 80,3% nas definições, 48 de 79 nas aulas. Ela não reconhecia jeitos novos de
perguntar. A 2ª aprendeu a moldura do pedido com frases escritas por pessoas.

## O que os totais escondem
- **Nas aulas, ela acha a resposta certa em 67 de 79, mas só tem segurança em 29** (26 certas). O portão 4 passou por causa das
  definições da Wikipédia. Hipótese, ainda não testada: o mesmo termo aparece explicado em mais de uma unidade e divide a chance.
- **Sem as explicações prontas**, tirando a resposta do texto corrido da aula, ela piorou: 29 de 75, contra 34 da v132.
  Na prática, ela depende de a aula ter o termo explicado.
- As outras perguntas e os termos das aulas já tinham sido usados na v132 ou na 1ª tentativa (só totais vistos).
- As perguntas usam os jeitos de pessoas de Portugal; o assunto foi encaixado por programa.
- Os pesos vêm de dados da Wikipédia e do SQuAD (CC BY-SA) e do MASSIVE (CC BY 4.0): conferir antes de distribuir.

Previsto: 65% a 80%. Resultado: aprovada na última tentativa.
