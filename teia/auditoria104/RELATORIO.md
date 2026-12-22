# v104 — aprender gramática com recursão

**Todos os portões foram cumpridos no primeiro candidato.** Com 120 textos válidos e 60 contraexemplos, a v104 acertou 95,7% em seis gramáticas novas, com textos mais longos e mais fundos que os do treino. Errou calada em 1,8% e disse "não sei" em 2,5%. A v103, no mesmo teste, acertou 50,0% e se calou em 48,8%.

Tudo em linguagens artificiais. Isso mede se a TEIA aprende a forma de uma língua com recursão, não o significado.

## Por gramática retida

Acerto / erro calado / não sei, em %.

| Gramática | v104 | v103 | n-gramas |
|---|---|---|---|
| `Espelhada` (x S x \| y S y \| w) | 100 / 0 / 0 | 0 / 0 / 100 | 53,1 / 46,9 / 0 |
| `Dyck` (parênteses em sequência e dentro) | 100 / 0 / 0 | 51,1 / 0 / 48,9 | 63,0 / 37,0 / 0 |
| `SeEntao` (i S e S) | 98,6 / 0 / 1,4 | 52,6 / 0 / 47,4 | 57,9 / 42,1 / 0 |
| `Bloco` (palavras e yⁿzⁿ) | 88,7 / 10,8 / 0,5 | 47,3 / 0 / 52,7 | 67,0 / 33,0 / 0 |
| `Logica` (negação e conectivos) | 86,6 / 0 / 13,3 | 50,0 / 7,2 / 42,8 | 87,8 / 12,2 / 0 |
| `Registro` (vigia, sem recursão) | 100 / 0 / 0 | 98,9 / 0 / 1,1 | 97,4 / 2,6 / 0 |
| **Média** | **95,7 / 1,8 / 2,5** | **50,0 / 1,2 / 48,8** | **71,0 / 29,0 / 0** |

## Portões

| Portão | Limite | Medido |
|---|---|---|
| 1. Acerto | ≥ 85% | 95,7% |
| 2. Erro calado | ≤ 5% | 1,8% |
| 3. Utilidade | acima da v103 e dos n-gramas | +45,1 (42,7 a 47,2) e +51,8 (47,8 a 55,6) |
| 4. Vigia | perda de até 5 pontos | +1,1 |
| 5. Falsa estrutura no controle | ≤ 10% | 0 de 30 |
| 6. Custo | 64 KiB, 2 s, 5 ms | 49 KiB, 0,39 s, 0,14 ms |
| Suíte | sem regressão | 320 testes nas duas modalidades |

## Como funciona

`teia1040.Aprendiz(validos, contraexemplos)` aprende reduções: se dois trechos aparecem exatamente no mesmo contexto em textos válidos, o maior pode ser trocado pelo menor (substituição, como em Clark e Eyraud, 2007). Repetir isso faz surgir classes de palavras e recursão: um trecho que contém uma versão menor de si mesmo se reduz a ela. Um texto é aceito quando se reduz à forma de algum texto do treino. Um contraexemplo que chegaria a essa forma derruba a redução responsável.

Para saber se pode confiar em textos maiores que o treino, a v104 aprende só com os 60% mais curtos e confere se os 20% mais longos se reduzem. Se sim, forma desconhecida vira recusa; se não, texto maior com forma desconhecida vira "não sei".

Sem vocabulário prévio e sem previsão do próximo símbolo: as reduções são trechos de caracteres. Operadores embutidos: igualdade de trechos e de contextos, substituição e ordem por tamanho.

## Limites

- **Generaliza demais quando a língua não é "substituível".** Em `Bloco`, aceitou 10,8% de inválidos. No teste de unidade, aceitou `casa(rio)(lua)` numa língua de parênteses só aninhados, porque `casa(rio)` e `casa` aparecem nos mesmos contextos.
- **Expressões ficaram fora.** Na gramática de desenvolvimento `Expressoes`, acertou só 37,7% e errou calada em 37,2%: os parênteses aparecem pouco no treino e a checagem de extrapolação não percebeu. Isso não entra nos portões, mas é o maior risco para a v105, que lê contas.
- **Mais pesada que a v101.** A representação mediana tem 49 KiB, contra cerca de 300 bytes da v101: são de mil a duas mil reduções literais. Ainda é leve, mas é o primeiro aumento grande.
- **Usa contraexemplos.** As versões anteriores aprendiam só com válidos. A comparação com a v103 favorece a v104 nesse ponto.
- **Autoavaliação**, só Linux e Python 3.13.

## Incidente na avaliação

A primeira rodada não se repetiu: o gerador de contraexemplos sorteava de um conjunto cuja ordem muda a cada processo. O candidato não mudou; só os dados dos comparadores variavam. O gerador foi corrigido (ordem fixa) e a avaliação foi refeita duas vezes, com `PYTHONHASHSEED` diferentes e as mesmas respostas. A rodada inválida também passou em todos os portões e está guardada em [bruto-rodada1-nao-reproduzivel.json](bruto-rodada1-nao-reproduzivel.json).

## Decisão

O módulo fica opcional; os anteriores não mudaram. Previsão: 25% a 45% de chance. Resultado: positivo. O lote continua na v105.

## Evidências

- [Protocolo](PROTOCOLO.md) em `3ad3c0b`; candidato congelado em `953bb27`; SHA-256 de `teia1040.py` em [bruto.json](bruto.json).
- [Contas refeitas à parte](revisao_separada.py) e [saída](revisao.log); suítes [nativa](testes-nativos.log) e [Python puro](testes-python.log).
