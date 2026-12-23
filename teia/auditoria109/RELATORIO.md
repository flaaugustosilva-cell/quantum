# v109 — ler perguntas da aula de ondas com coerência

**Resultado negativo, por pouco.** O segundo candidato acertou 94,4% dos problemas com frases novas (91,9% com dados suficientes, 100% com informação insuficiente e 91,4% na revisão). Ficou a 0,3 ponto da meta de 11 em 12 na revisão e errou calado em 5,6% (limite 3%). Todos os erros vieram de uma única frase. É bem melhor que a v106 no mesmo teste: 72,0% de acerto e 24,1% de "não sei".

Problemas sintéticos da aula de ondas, com frases escritas por mim.

## Resultados no teste retido

Acerto / erro calado / não sei, em %. 30 instâncias, 12 problemas por condição.

| Condição | 1º candidato (`RETIDAS3`) | 2º candidato (`RETIDAS4`) | v106 | regras | busca |
|---|---|---|---|---|---|
| Suficiente | 50,8 / 0 / 49,2 | 91,9 / 8,1 / 0 | 69,2 / 6,1 / 24,7 | 33,6 / 16,1 / 50,3 | 5,0 / 95,0 / 0 |
| Insuficiente | 50,0 / 0 / 50,0 | 100 / 0 / 0 | 76,1 / 0 / 23,9 | 52,8 / 0 / 47,2 | 81,1 / 18,9 / 0 |
| Revisão | 46,9 / 0 / 53,1 | 91,4 / 8,6 / 0 | 70,8 / 5,6 / 23,6 | 36,4 / 10,3 / 53,3 | 16,9 / 83,1 / 0 |
| **Média** | **49,3 / 0 / 50,7** | **94,4 / 5,6 / 0** | 72,0 / 3,9 / 24,1 | 40,9 / 8,8 / 50,3 | 34,4 / 65,6 / 0 |

v106, regras e busca na tabela são da medição do 2º candidato.

## Portões do segundo candidato

| Portão | Limite | Medido |
|---|---|---|
| 1. Acerto por condição | ≥ 91,7% nas três | 91,9%, 100% e 91,4% ✗ |
| 2. Erro calado | ≤ 3% | 5,6% ✗ |
| 3. Conclusão obsoleta | 0 | 0 ✓ |
| 4. Utilidade | acima da busca e da v106; não abaixo das regras mais de 5 | +120, +20,7 (18,6 a 22,9) e +56,8 ✓ |
| 5. Controle | acerto ≤ 20%, erro calado ≤ 10% | 0,1% e 0% ✓ |
| 6. Custo | 64 KiB, 2 s, 20 ms | 9,3 KiB, 17 ms, 0,5 ms ✓ |
| Suíte | sem regressão | 352 testes nas duas modalidades ✓ |

## O que mudou em relação à v106

- **Uma pergunta por problema.** O treino sempre tem uma pergunta. Se a leitura acha mais de uma, fica a frase com mais pedaços próprios de pergunta e as outras são lidas de novo sem esse papel. Empate dá "não sei".
- **Frase sem conteúdo** (2º candidato). Uma frase que não se consegue ler, sem número e sem apoio para nenhum papel com conteúdo, conta como frase sem dado. O primeiro candidato dizia "não sei" para o problema inteiro por causa de frases como "Veja a figura do livro.", e isso explica os seus 50,7% de "não sei".

## Por que falhou

Todos os 60 erros do segundo candidato vêm de "A fonte segue a mesma.", lida como uma **mudança** da frequência. O pedaço "segu" só aparecia no treino em "Em seguida, a frequência dobra.", uma frase de mudança. A leitura aceitou o papel "mudança" sem nenhum pedaço que dissesse *qual* mudança: nada de "dobr", "tripl" ou "metade".

**Lição:** uma leitura só deve valer se cada parte dela tem apoio próprio: o papel, a grandeza e, numa mudança, o fator. Sem isso, palavras de moldura ("Em seguida", "segue") decidem sozinhas.

## Decisão

A v109 fica registrada como negativa; o módulo é opcional e os anteriores não mudaram. Previsões: 40% a 60% (1º) e 45% a 65% (2º). Resultado: negativo nos dois, o segundo por pouco. É a primeira negativa do lote v108 a v110; a v110 pode ser tentada e, se falhar, o lote para.

## Evidências

- [Protocolo e adendo](PROTOCOLO.md) em `0e19fa0` e `515c67c`; 1º candidato em `cb75d81` ([saída](bruto-candidato1.json)); 2º candidato em `e8636f4` ([saída](bruto.json)). As duas medições do 2º, com `PYTHONHASHSEED` 1 e 2, deram as mesmas respostas.
- [Contas refeitas à parte](revisao_separada.py) e [saída](revisao.log); suítes [nativa](testes-nativos.log) e [Python puro](testes-python.log).
- Autoavaliação: a mesma IA escreveu as frases, os candidatos e a avaliação. Só Linux e Python 3.13.
