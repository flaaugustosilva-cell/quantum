# QUANTUM Teia Cognitiva v63 — estabilidade na formação de conceitos

A partir da v62 (`a30c02a`), a v63 reduz propostas que só parecem associadas quando se misturam lotes, fontes ou contextos. Nos ensaios sintéticos finais, os falsos positivos caíram de **160 para 5** e o F1 subiu de **0,333 para 0,800**. A revocação caiu de **1,00 para 0,75**, porque o método abstém quando falta evidência contrastiva ou quando as fontes entram em conflito. O [protocolo](PROTOCOLO.md) foi registrado no commit `5f8f601` antes da implementação e da execução final. Os critérios ficaram fixos.

## Método e proveniência

`teia630.Teia.formar_conceitos_estaveis(fontes)` lê as alegações de posse das fontes selecionadas. Cada fonte tem metadados de partição, grupo e contexto. A API recusa entidades que aparecem em partições ou células distintas. Alegações duplicadas concordantes de uma entidade contribuem com um único sinal por atributo. Positivo e negativo juntos produzem conflito. Uma alegação ausente permanece desconhecida.

O motor usa interseções de bitsets para descobrir pares com pelo menos dois positivos conjuntos. Para cada candidato, constrói tabelas 2×2 nos estratos definidos por grupo, contexto e conjunto de fontes que observaram a entidade. Em cada partição, exige pelo menos dois estratos informativos e diversidade de grupos, contextos e assinaturas de fontes. Um estrato informativo precisa de oito observações conjuntas resolvidas e variação dos dois atributos. Exige dois positivos conjuntos e phi de pelo menos 0,30 em cada estrato informativo. Mais de 20% de conflitos entre as observações conjuntas da partição impedem a proposta. Estratos sem contraste ficam registrados e não entram no cálculo de phi. Se todas as evidências são positivas ou constantes, a associação fica indeterminada.

A confiança publicada é o menor coeficiente phi dos estratos informativos, um escore descritivo de estabilidade. Cada proposta inclui partição, grupo, contexto, fontes, as quatro contagens de sinais, conflitos, faltantes e phi por estrato. O conjunto de fontes descreve quem observou as entidades do estrato. As abstenções incluem o motivo por partição e contagens agregadas. A saída distingue truncamento de orçamento, abstinência por evidência e candidatos que excedem o limite de exibição.

O diagnóstico indica atributos cuja prevalência observada difere pelo menos 0,50 entre níveis comparáveis de grupo, contexto ou fonte. Grupos e contextos usam sinais resolvidos por entidade. O diagnóstico de fonte usa as alegações originais assinadas e pode incluir os dois sinais de um conflito. Diferenças de prevalência também podem representar diferenças reais da população. A sinalização é descritiva, e o filtro de associação exige contraste dentro dos estratos. Propostas e diagnósticos ficam em memória. A formação da v53 continua disponível pela API anterior.

## Avaliação final sem ajuste de critérios

A avaliação usou cinco cenários e cinco sementes, totalizando 25 casos com 128 perfis cada. Os geradores e rótulos vieram de um desenho separado dos testes unitários de desenvolvimento. As sementes permutam entidades dentro dos estratos e preservam as margens planejadas. Por isso, 25 casos oferecem verificações de invariância, com cinco desenhos estruturais distintos. As referências são relações definidas pelo gerador, sem revisão humana nem dados externos. Compostos os pares de descoberta, a confirmação ocorreu em outras entidades e fontes. Os dois motores receberam o mesmo banco e orçamento no comparador principal. A v53 também foi executada só sobre o subconjunto de descoberta.

| Método | TP | FP | FN | Precisão | Revocação | F1 | Cobertura |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| v53, banco completo | 40 | 160 | 0 | 0,200 | 1,000 | 0,333 | 58,0% |
| v53, só descoberta | 40 | 160 | 0 | 0,200 | 1,000 | 0,333 | 58,0% |
| v63, descoberta e confirmação separadas | 30 | 5 | 10 | 0,857 | 0,750 | 0,800 | 10,1% |

As métricas são microagregadas por par e caso. Cobertura é a fração dos 345 candidatos de descoberta que aparece na saída. A v63 publicou 35 e absteve-se em 310. Uma abstenção em um par relevante conta como falso negativo. O limite comum de 16 saídas também reduz a cobertura da v53 no cenário de amostragem.

| Controle | TP / FP / FN na v53 | TP / FP / FN na v63 | Observação |
| --- | --- | --- | --- |
| Grupo, contexto e fonte | 10 / 70 / 0 | 10 / 0 / 0 | Etiquetas recorrentes ficaram constantes dentro dos estratos. As duas relações relevantes permaneceram. |
| Reversão na confirmação | 5 / 25 / 0 | 5 / 0 / 0 | O candidato com associação invertida na confirmação foi recusado. |
| Conflito explícito | 10 / 20 / 0 | 5 / 0 / 5 | O conflito na confirmação removeu uma relação de referência. |
| Negativos ausentes | 10 / 20 / 0 | 5 / 0 / 5 | O segundo par relevante perdeu testabilidade com a ausência de negativos. |
| Viés latente estável | 5 / 25 / 0 | 5 / 5 / 0 | O par `rubrica/selo` persistiu em todos os estratos e passou nas cinco permutações. |

A estabilidade condicionada aos metadados observados pode preservar um confundidor latente estável. Fontes com nomes diferentes também podem compartilhar coleta ou critérios. Os limiares de suporte, conflito e estabilidade não são testes de significância nem garantias causais. A fragmentação em estratos deixa populações pequenas e fontes sobrepostas mais propensas à abstenção. A política foi mantida inclusive nos casos em que reduziu revocação. Avaliações futuras precisam de dados externos, estratos mais variados e metadados coletados antes da análise. [Saídas brutas, referências e métricas por caso](resultados.json)

## RAM, armazenamento e tempo

Linux x86-64, Python 3.12.14 e SQLite 3.53.1. Foram usados três processos por configuração, cada um com uma chamada inicial e quatro aquecidas. As colunas apresentam medianas e maior pico VmHWM. Preparação do banco ocorreu fora do processo medido. O banco completo usa quatro alegações por entidade. A v53 só descoberta lê metade das entidades, em um banco separado. O armazenamento contabiliza o arquivo SQLite e seus índices. Na v63, os metadados entram como argumento e permanecem fora do banco; nenhum índice ou tabela adicional é criado.

| Entidades na base completa | Método | Primeira (ms) | Parede aquecida (ms) | CPU aquecida (ms) | Pico RAM (MiB) | Banco (MiB) |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1.024 | v53, completo | 14,595 | 11,170 | 11,176 | 16,71 | 0,93 |
| 1.024 | v53, descoberta | 6,779 | 5,170 | 5,174 | 15,72 | 0,52 |
| 1.024 | v63 | 37,796 | 30,534 | 30,539 | 16,78 | 0,93 |
| 4.096 | v53, completo | 118,261 | 92,724 | 92,716 | 23,50 | 3,32 |
| 4.096 | v53, descoberta | 36,450 | 23,327 | 23,323 | 18,76 | 1,70 |
| 4.096 | v63 | 93,196 | 130,931 | 130,923 | 23,60 | 3,32 |

Na escala máxima, a v63 ficou abaixo de 32 MiB e manteve o tamanho do banco completo, com custo aquecido cerca de 1,41 vez maior que o da v53. Os resultados de primeira chamada oscilaram entre configurações. A comparação de latência se apoia na mediana aquecida, sem inferir determinismo temporal a partir dessas três repetições. A escala manteve quatro atributos. Mais diversidade de vocabulário e estratos pode elevar custos mesmo no mesmo número de entidades. Os limites explícitos são 16.384 alegações (4.096 por padrão), 512 atributos, 32 estratos e 1.024 candidatos. No limite de candidatos o método devolve estado interrompido em vez de ranquear uma amostra incompleta. O código é serial em Python e usa bitsets de inteiros.

## Uso e reprodução

```python
from teia630 import Teia

teia = Teia("amostras.sqlite")
try:
    resultado = teia.formar_conceitos_estaveis({
        "sensor-a": ("descoberta", "grupo-a", "contexto-a"),
        "sensor-b": ("descoberta", "grupo-b", "contexto-b"),
        "sensor-c": ("confirmacao", "grupo-a", "contexto-a"),
        "sensor-d": ("confirmacao", "grupo-b", "contexto-b"),
    })
finally:
    teia.close()
```

Os identificadores de fontes devem coincidir com os das alegações e a amostra deve satisfazer os critérios de contraste. O gerador reconstrói entradas e referências sob as sementes publicadas.

```sh
python -B -S auditoria63/experimento.py
mkdir -p build-v63
for v in 260 270 450; do gcc -O3 -fopenmp -shared -fPIC "paralelo$v.c" -o "build-v63/paralelo$v.so"; done
TEIA_NATIVE="$PWD/build-v63/paralelo260.so" \
TEIA_NATIVE27="$PWD/build-v63/paralelo270.so" \
TEIA29_LIB="$PWD/build-v63/paralelo270.so" \
TEIA_NATIVE45="$PWD/build-v63/paralelo450.so" python -B -S -m unittest discover -q
```

Com GCC/OpenMP, passaram os **225 testes**, incluindo os 221 anteriores. Em Python puro, passaram 219, com seis saltos de testes nativos. [Log nativo](testes-nativos.log) · [Log Python](testes-python.log)
