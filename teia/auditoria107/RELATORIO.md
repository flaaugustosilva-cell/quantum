# v107 — responder em português a partir da relação

**Resultado negativo, sem nenhum erro calado.** O segundo candidato escreveu certo, letra por letra, 96,1% das respostas de valor, 96,1% das respostas com premissa e só 63,3% das respostas que dizem qual dado falta. A meta era 11 em 12 (91,7%) em cada forma. Quando não sabia escrever, disse "não sei"; nunca escreveu uma frase errada. As duas comparações sem a TEIA erraram quase tudo.

Como a v106 também foi negativa, são duas versões negativas seguidas e **o lote v103 a v107 para aqui**, como o Flavio definiu.

## Resultados no teste retido

Frase exatamente certa / frase errada (erro calado) / não sei, em %. 30 instâncias, 12 respostas por forma.

| Forma | 1º candidato | 2º candidato | copia | troca |
|---|---|---|---|---|
| Valor | 100 / 0 / 0 | 96,1 / 0 / 3,9 | 0 / 100 / 0 | 0 / 100 / 0 |
| Com premissa | 0 / 0 / 100 | 96,1 / 0 / 3,9 | 0 / 100 / 0 | 0 / 99,4 / 0,6 |
| Falta | 65,6 / 0 / 34,4 | 63,3 / 0 / 36,7 | 0 / 100 / 0 | 0 / 100 / 0 |
| **Média** | **55,2 / 0 / 44,8** | **85,2 / 0 / 14,8** | 0 / 100 / 0 | 0 / 99,8 / 0,2 |

No teste, as grandezas mudam de papel: a pedida passa a ser frequência ou velocidade, e a premissa ou o que falta passa a ser frequência, comprimento de onda ou período. "Trocar os números" da resposta parecida, que acerta 100% no desenvolvimento, erra tudo aqui, porque escreve o nome errado.

## Portões do segundo candidato

| Portão | Limite | Medido |
|---|---|---|
| 1. Frases certas por forma | ≥ 91,7% nas três | 96,1%, 96,1% e 63,3% ✗ |
| 2. Erro calado | ≤ 3% | 0% ✓ |
| 3. Utilidade | acima da copia e da troca | +185 pontos (182 a 188) e +185 (182 a 188) ✓ |
| 4. Controle (textos embaralhados) | acerto ≤ 5% | 0% ✓ |
| 5. Custo | 64 KiB, 2 s, 20 ms, 32 MiB | 26 KiB, 34 ms, 9,1 ms, 2,3 MiB ✓ |
| Suíte | sem regressão | 342 testes nas duas modalidades ✓ |

O primeiro candidato reprovou no portão 1 e no custo (escrita p95 de 45 ms, medida com o `tracemalloc` ligado; ver o adendo do protocolo).

## Como funciona

`teia1070.Aprendiz(pares)` recebe respostas como árvores formais e o português de cada parte. Ele usa o mesmo aprendiz de moldes da v105, no sentido contrário: "com(v;#1)" ↔ "com a velocidade constante, #1". Uma frase nova sai encaixando moldes uns nos outros; os números são copiados e a primeira letra vira maiúscula. Nenhuma palavra é escolhida por probabilidade. O segundo candidato acrescentou uma regra: um item do léxico fixo dentro de um molde pode virar lacuna ("com(#1;#2)" ↔ "com #1 constante, #2").

## Por que falhou

Na forma "falta", o treino só mostra a velocidade faltando. A resposta tem duas grandezas fixas no molde: a que falta e a que se calcula. O segundo candidato generaliza um item do léxico por vez. Por isso, aprendeu "falta(#1;cond(T;…))" e "falta(v;cond(#1;…))", mas não "falta(#1;cond(#2;…))". Quando as duas mudam ao mesmo tempo, ele fica sem molde e diz "não sei". Isso explica quase todas as falhas: 146 das 160 respostas sem molde tinham a velocidade como grandeza calculada, papel que ela nunca teve no treino (132 na forma "falta" e 14 na forma "valor"). A correção natural é repetir a generalização até não surgir molde novo. Pelo método, ela não entra nesta versão.

## O que deu certo

- **Nenhuma frase errada** em 1.080, nas duas medições. Quando não sabe, a TEIA diz "não sei".
- As grandezas trocaram de papel nas formas "valor" e "com premissa" e saíram certas em 96%.
- Leve e rápida: 26 KiB, treino em 34 ms e uma frase em 1,3 ms (mediana).

## Decisão

A v107 fica registrada como negativa; o módulo é opcional e os anteriores não mudaram. Previsões: 45% a 65% (1º) e 55% a 75% (2º). Resultado: negativo nos dois. Com duas negativas seguidas (v106 e v107), o lote para. Uma nova versão precisa de nova autorização do Flavio.

## Evidências

- [Protocolo e adendo](PROTOCOLO.md) em `b61c4c3` e `db26ba7`; 1º candidato em `a96081e` ([saída](bruto-candidato1.json)); 2º candidato em `db26ba7` ([saída](bruto.json)). As duas medições do 2º, com `PYTHONHASHSEED` 1 e 2, deram as mesmas respostas.
- [Contas refeitas à parte](revisao_separada.py) e [saída](revisao.log); suítes [nativa](testes-nativos.log) e [Python puro](testes-python.log).
- Autoavaliação: a mesma IA escreveu o gerador, os candidatos e a avaliação. Só Linux e Python 3.13.
