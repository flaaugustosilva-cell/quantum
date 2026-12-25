# v105 — ler a mesma conta em palavras, notação e Python

**Todos os portões foram cumpridos.** Com 120 triplas alinhadas, a v105 disse certo se duas contas mais fundas que as do treino, escritas em linguagens diferentes, são a mesma conta em 97,5% dos casos, em dois domínios novos. Não errou calada nenhuma vez (0,0%) e disse "não sei" em 2,5%. O contraexemplo do Plano Mestre ("a metade de lambda um" não é `2 / lambda_1`) saiu certo nas 30 instâncias, e o par parecido com "o raio" também.

Tudo em contas sintéticas. Isso mede se a TEIA aprende a ler a forma de uma conta em três escritas, não se entende física.

## Por domínio retido

Acerto / erro calado / não sei, em %.

| Domínio | v105 | memória | superfície |
|---|---|---|---|
| `geometria` (com triplo e quadrado, que o desenvolvimento não tem) | 95,7 / 0 / 4,3 | 0 / 0 / 100 | 61,0 / 39,0 / 0 |
| `gases` (com inverso e quadrado) | 99,4 / 0 / 0,6 | 0 / 0 / 100 | 65,1 / 34,9 / 0 |
| **Média** | **97,5 / 0 / 2,5** | **0 / 0 / 100** | **63,0 / 37,0 / 0** |

"Memória" só responde sobre textos vistos; "superfície" compara as variáveis e números das duas contas sem olhar a estrutura.

## Portões

| Portão | Limite | Medido |
|---|---|---|
| 1. Acerto | ≥ 95% | 97,5% |
| 2. Erro calado | ≤ 3% | 0,0% |
| 3. Par do Plano Mestre | 30 de 30 em `ondas` e em `geometria` | 30 e 30 |
| 4. Utilidade | acima da memória e da superfície | +97,5 (95,5 a 99,3) e +71,4 (67,7 a 75,1) |
| 5. Controle (alinhamento embaralhado) | acerto ≤ 20%, erro calado ≤ 10% | 0% e 0% (só "não sei") |
| 6. Custo | 64 KiB, 2 s, 20 ms | 9,6 KiB, 6 ms, 0,9 ms |
| Suíte | sem regressão | 328 testes nas duas modalidades |

## Como funciona

`teia1050.Aprendiz(triplas)` aprende moldes de tradução. Se o trecho "a base" de um texto em palavras corresponde ao trecho `b` da notação (porque os dois formam, sozinhos, outra tripla do treino), trocar os dois por uma lacuna dá um molde: "a soma de #1 e a base" ↔ `(#1+b)`. Um molde visto com recheios diferentes fica. Uma segunda passada transforma moldes com um trecho conhecido fixo em moldes de duas lacunas ("a soma de #1 e #2" ↔ `(#1+#2)`). Os moldes se aplicam um dentro do outro, por isso traduzem contas mais fundas que as do treino.

Para decidir, as duas contas são levadas à notação e calculadas com frações exatas em 8 pontos sorteados. A calculadora é uma ferramenta exata separada da leitura, como pede o Plano Mestre; ela não sabe nada de palavras nem de Python. Se uma das contas não se traduz, a resposta é "não sei".

Sem vocabulário prévio, sem tokens e sem previsão de palavra seguinte: os moldes são trechos de caracteres. Nenhum molde foi escrito à mão.

## Limites

- **Os "não sei" se concentram em 5 das 30 instâncias de `geometria`.** A causa foi achada depois da medição: o molde de duas lacunas só é montado quando os dois recheios aparecem na ordem em que foram encontrados na lista, não na ordem do texto. Em algumas instâncias faltou o molde geral da soma. O erro não vira resposta errada, só "não sei". Pelo método, a correção não entra na v105; fica anotada para a v106.
- **A calculadora é embutida.** Ela conhece os símbolos `+ − · / ²` e parênteses. Os moldes que levam palavras e Python até ela são aprendidos; a conta em si, não.
- **Contas bem formadas e com o mesmo vocabulário do treino.** Uma palavra nova (como "ômega") ou um número que nunca apareceu dá "não sei".
- **Autoavaliação**, só Linux e Python 3.13.

## Incidente no candidato

O primeiro candidato congelado (`f768a4e`) parou com erro antes de produzir qualquer número: o Python considera `²` um algarismo (`str.isdigit`). A correção foi aceitar só `0` a `9`, com um teste novo, em `bb23813`. As sementes saem do SHA-256 do candidato corrigido. Nenhum resultado foi visto antes da correção.

## Decisão

O módulo fica opcional; os anteriores não mudaram. Previsão: 55% a 75% de chance. Resultado: positivo. O lote continua na v106.

## Evidências

- [Protocolo](PROTOCOLO.md) em `de7b236`; candidato em `bb23813`; SHA-256 de `teia1050.py` em [bruto.json](bruto.json). Duas rodadas com `PYTHONHASHSEED` 1 e 2 deram as mesmas respostas.
- [Contas refeitas à parte](revisao_separada.py) e [saída](revisao.log); suítes [nativa](testes-nativos.log) e [Python puro](testes-python.log).
