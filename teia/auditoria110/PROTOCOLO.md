# v110 — o problema de ondas completo, da pergunta à resposta em português (protocolo)

Lote v108 a v110, autorizado pelo Flavio em 23/12/2026 (ver `ESTADO_ERA_II.json`). Base: `2dc9398`. A v109 foi negativa; se a v110 também for, o lote para.

## Pergunta

Treinada com 96 problemas anotados (frases com fatos, resposta em árvore e o português de cada parte da resposta), a TEIA lê um problema com frases novas e escreve a resposta certa em português, letra por letra, em 11 de 12 problemas de cada condição da seção 14 do Plano Mestre?

- **Nula:** menos de 91,7% de respostas exatamente certas em alguma condição, ou erro calado acima de 3%.
- **Alternativa:** pelo menos 91,7% em cada condição, com erro calado de até 3%.

## Dados

`completo.py` junta o gerador da v106 (perguntas) e a forma de resposta da v107/v108. A resposta certa é montada pelo gerador com as relações da física (λ = v/f e T = 1/f), em quatro formas: valor, com premissa, falta com suposição ("Supondo que não mude, ...") e falta sem suposição. Uma resposta com um número, nome, unidade ou premissa diferente conta como erro.

Os modelos de frase `DESENVOLVIMENTO` (treino) e `RETIDAS` a `RETIDAS4` (já vistos) são desenvolvimento. O teste final usa só `RETIDAS5`, escrito agora, antes do candidato, em `completo.py`.

Controle (anotações de fatos embaralhadas entre as frases do treino), sementes (`<sha256 de teia1100.py>:<0 a 29>`) e 30 instâncias com 12 problemas por condição, como na v106. Autoavaliação.

## Linha de base no desenvolvimento (12 instâncias por grupo de frases)

Acerto / erro calado / não sei, em %, média das três condições. [Arquivo](linha-de-base.txt).

| Frases | busca (resposta do problema mais parecido) | regras (leitura escrita à mão; montagem e escrita do gerador) | v109+v108 |
|---|---|---|---|
| DESENVOLVIMENTO | 9,5 / 90,5 / 0 | 100 / 0 / 0 | 100 / 0 / 0 |
| RETIDAS | 12,3 / 87,7 / 0 | 39,6 / 10,0 / 50,5 | 100 / 0 / 0 |
| RETIDAS2 | 12,5 / 87,5 / 0 | 39,6 / 10,0 / 50,5 | 100 / 0 / 0 |
| RETIDAS3 | 13,4 / 86,6 / 0 | 42,8 / 7,6 / 49,5 | 100 / 0 / 0 |
| RETIDAS4 | 13,2 / 86,8 / 0 | 42,8 / 7,6 / 49,5 | 94,2 / 5,8 / 0 |

## Portões, fixados antes do candidato

**Técnico:** suíte sem regressão nas duas modalidades; respostas iguais com outro `PYTHONHASHSEED`; nenhuma dependência nova; módulos anteriores intactos; sem `eval` nem `exec`.

**Científico, todos obrigatórios, em `RETIDAS5`:**
1. Pelo menos 91,7% de respostas exatamente certas em cada condição.
2. Erro calado médio de até 3%.
3. Nenhuma conclusão obsoleta: na revisão, nunca escrever a resposta de antes da correção (0 em 360).
4. Utilidade acima da busca e da composição v109+v108, com os dois intervalos de 95% acima de zero, e limite inferior da diferença para as regras acima de −5 pontos.
5. Controle: acerto de até 20% e erro calado de até 10%.
6. Representação mediana de até 128 KiB (leitura e escrita juntas), treino p95 de até 2 s, resposta p95 de até 50 ms e pico de memória de até 64 MiB (medido numa passada separada).

**Estimativa:** entre 40% e 60%. Julgamento calibrado; cada parte já passou sozinha no desenvolvimento, mas frases novas pegaram a leitura nas v106 e v109, e no problema completo um erro em qualquer parte estraga a resposta. Utilidade acima da v109+v108 pode não ser possível se as frases novas não tiverem o tipo de armadilha que a regra de apoio corrige; nesse caso, o portão 4 reprova e isso fica registrado.

## Adendo: segundo candidato (antes de escrevê-lo)

O primeiro candidato (`b1c9d29`) reprovou nos portões 1 e 4: 74,7% de respostas certas, 0% de erro calado e 25,3% de "não sei", igual à composição v109+v108 (a armadilha que a regra de apoio corrige não apareceu em `RETIDAS5`). [Saída](bruto-candidato1.json). Ao olhar, todos os "não sei" vieram de uma frase sem dado nova, "Leia com cuidado.", que tinha dois pedaços próprios de algum papel com conteúdo e por isso não contou como frase sem dado. Um teste de unidade com valor esperado errado (4 m em vez de 2 m) foi corrigido; o candidato não mudou.

O segundo candidato aplica a regra de apoio por parte também à grandeza: uma frase sem número só tem conteúdo se algum pedaço próprio aponta uma grandeza (todo papel com conteúdo sem número fala de uma grandeza). `RETIDAS5` passa a ser desenvolvimento; o segundo candidato é medido com `RETIDAS6`, escrito agora, antes dele, em `completo.py`. Portões, comparadores, controle e número de instâncias não mudam.

**Estimativa para o segundo candidato:** entre 35% e 55%. O portão 4 pede ganho sobre a v109+v108, e esse ganho só aparece se as frases novas tiverem armadilhas que as regras novas corrigem.
