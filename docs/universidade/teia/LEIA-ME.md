# Exercícios da M01.U01 para a TEIA (24/12/2026)

`treino.jsonl`: um exercício por linha, 115 ao todo. Escritos à mão pelo Claude; **não há respostas do Flavio aqui**.

| Tipo | Treino | Prova | O que pede |
|---|---|---|---|
| `registra_ou_conclui` | 48 | 28 | A mesma frase em duas situações: numa conta o que se percebeu, na outra vai além |
| `outra_causa` | 44 | 20 | A mesma pista com um detalhe trocado; muda a causa que serve, como conferir e a que não serve |
| `quatro_partes` | 8 | 4 | Estímulo, sensação, percepção e inferência da mesma cena |
| `atencao_ou_experiencia` | 15 | 9 | O que explica a diferença: atenção, experiência ou outra coisa |

- `grupo` junta os pares. Um par nunca se divide entre treino e prova.
- Cada cena de `outra_causa` traz **uma** causa que serve e uma que não serve (o pedido da TEIA era de 2 a 3 que servem).
- **A prova não fica no repositório.** Está nos arquivos do projeto, em `teia/m01u01/prova-NAO-ABRIR.jsonl` (61 linhas), SHA-256
  `45cfddc15978f26b3fe7529f1030a7f3a60f88230d715dc2d6487c7de8c67785`. Quem treina não abre; só recebe o número.

## Regras bobas testadas na prova

| Regra | Acertos | Acaso |
|---|---|---|
| Olhar só a frase | 14 de 28 | 14 |
| A frase repete palavras da situação | 17 de 28 | 14 |
| "Você vê, ouve ou sente" indica registro | 14 de 28 | 14 |
| Tamanho da situação, com o melhor corte escolhido na própria prova | 18 de 28 | 14 |
| Contagem de palavras aprendida no treino | 15 de 28 | 14 |
| Causa mais longa; com "porque" ou "talvez"; que mais repete a cena | 10 de 20 cada | 10 |
| Contagem de palavras, atenção ou experiência | 4 de 9 | 3 |

**Limites.** No treino, repetir palavras ainda acerta 33 de 48. As causas têm pares espelhados (a que serve num caso é a que não serve
no outro), então regras que olham só a causa ficam no acaso por construção. A prova é pequena e tem o mesmo autor do treino e das regras:
um bom resultado nela não basta para dizer que a TEIA entendeu. A TEIA ainda não treinou com isto; precisa da autorização do Flavio.
