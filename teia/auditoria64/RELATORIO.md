# QUANTUM Teia Cognitiva v64 — transferência seletiva entre domínios

Base `12a23d69010f3e2683355cf5e23a023ae629605a`. O [protocolo](PROTOCOLO.md) foi registrado em `b035538` antes da implementação e da execução final. Os critérios foram mantidos após observar os resultados. A v64 usa o alinhamento relacional da v55 para gerar candidatos e avalia separadamente as evidências sobre o mecanismo. Propostas são hipóteses associadas a um contexto e permanecem em memória. O motor usa Python e SQLite, sem dependência de LLM.

## Alinhamento e evidência

`teia640.Teia.transferir_hipoteses` refina papéis com as relações de ancoragem, direção, sinal e rótulos contextuais opcionais. Um par estruturalmente equivalente indica que a hipótese pode ser formulada no domínio de destino. A v55 continua disponível com o comportamento anterior. O destino mantém precedência quando já existe um registro local para a relação candidata.

Para cada hipótese, o chamador declara previamente sondas indiretas, cada uma com intervenção, leitura e condição. A sonda compartilha um extremo com a hipótese e mede outro par de entidades. O plano rejeita o par-alvo em ambos os sentidos e sondas repetidas sobre o mesmo par. O motor leva as sondas da origem ao destino pelos papéis alinhados. Mede a direção de cada contraste informado como `tratamento − controle`, em resultados booleanos. A compatibilidade é entre **contrastes medidos**, e a direção do contraste da sonda pode ser negativa. Observações e evidências de outro contexto não contam para replicação.

Uma proposta requer dois contrastes indiretos compatíveis, não nulos, com pelo menos duas unidades de proveniência por domínio e sem unidade compartilhada naquela sonda. Duas sondas compatíveis dão confiança ordinal moderada, e três ou mais, reforçada. O resultado inclui o alinhamento, o contexto, a proposição de origem, a motivação, as sondas mapeadas, os sinais e as fontes, unidades, controles e tratamentos considerados. O grau sumariza quantidade de evidência indireta e não é uma probabilidade.

Um contraste divergente replicado, inclusive um nulo no destino diante de efeito não nulo na origem, leva à decisão de incompatibilidade das evidências de mecanismo para aquele plano. Uma divergência sem replicação, contradições dentro de uma sonda, falta de fontes independentes ou ausência de alinhamento geram abstenção. Identificadores de unidade e qualificação metodológica são fornecidos externamente. A v64 não verifica o desenho experimental, a independência real nem a completude do conjunto de intervenções.

## Avaliação final

Foram usados 12 cenários sintéticos e cinco sementes, em 60 tarefas. As observações, nomes e grafos são separados dos testes unitários. As sementes alteram identificadores e ordem, preservando os mecanismos de cada cenário. O rótulo é o sinal da resposta de `c` ao intervir diretamente em `a` no modelo booleano de destino. Esse contraste do alvo fica fora da entrada dos motores. O sinal no alvo mede o efeito total naquele modelo e contexto. Os grafos estruturais usam relações de composição, que não impõem uma semântica causal. A v55 recebeu os mesmos fatos e suas entradas originais. A v64 recebeu também papéis, proveniência e as sondas indiretas declaradas por cenário. A ablação conservou papéis e removeu os contrastes.

| Método | TP | FP | FN | Precisão | Revocação | F1 | Cobertura de propostas | Cobertura decisiva |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| v55 | 30 | 20 | 10 | 0,600 | 0,750 | 0,667 | 83,3% | 83,3% |
| v64 sem contrastes | 0 | 0 | 40 | indefinida | 0,000 | 0,000 | 0,0% | 0,0% |
| v64 completa | 10 | 5 | 30 | 0,667 | 0,250 | 0,364 | 25,0% | 41,7% |

As métricas são microagregadas por tarefa. Cobertura de propostas é o número de hipóteses emitidas dividido por 60. Cobertura decisiva inclui também incompatibilidades verificadas. As 10 incompatibilidades da v64 corresponderam a alvos negativos no oráculo. Abstenções em alvos positivos contam como FN. Houve 55 candidatos estruturais com a v64 e 50 com a v55. Das 30 perdas em positivos na v64, cinco vieram de falta de alinhamento e 25 de evidência insuficiente ou contraditória.

| Controle, cinco permutações cada | v55 | v64 |
| --- | --- | --- |
| Compatível e replicado | 5 propostas corretas | 5 propostas corretas |
| Primeiro contraste invertido ou segundo contraste nulo | 10 falsos positivos somados | 10 incompatibilidades corretas somadas |
| Positivo e negativo indistinguíveis, sem sondas | 5 acertos e 5 falsos positivos | 10 abstenções |
| Só observação, outro contexto, conflito ou pseudorreplicação | 20 acertos | 20 abstenções |
| Papéis contextuais em estrutura simétrica | 5 omissões | 5 propostas corretas |
| Estrutura diferente | 5 omissões | 5 abstenções |
| Mecanismo latente com sondas iguais | 5 falsos positivos | 5 falsos positivos |

A v64 retirou 15 dos 20 falsos positivos da v55. A melhora de precisão foi menor que a queda de revocação e o F1 piorou. A recuperação dos cinco casos simétricos mostra um ganho de cobertura no alinhamento, enquanto o custo dominante veio dos requisitos de evidência. O conjunto é balanceado por desenho experimental e não estima a prevalência de mecanismos incompatíveis em um domínio real.

### Resultado negativo de identificabilidade

Foram verificados dois pares de conjuntos, com entradas idênticas dentro de cada semente e rótulos opostos. Sem sondas, a v64 se absteve em ambos os modelos. Com as sondas disponíveis, `b = a, c = b` e `b = a, c = b ∧ ¬a` deram os mesmos contrastes para as três sondas. Ao fixar `b` em uma sonda com `a = falso`, `c` acompanha `b` nos dois modelos. Na intervenção-alvo que altera `a` e deixa `b` variar, `c` responde apenas no primeiro modelo. A v64 atribuiu confiança reforçada aos dois, gerando cinco falsos positivos no segundo. Compatibilidade de sondas sustenta uma hipótese condicional, e estes dados não identificam o efeito-alvo. Sondas adicionais que variem condições de fundo e testem interações são uma hipótese de pesquisa para um novo conjunto retido. [Casos, contrastes, rótulos e decisões brutas](resultados.json)

## Latência, RAM e armazenamento

Linux x86-64, Python 3.12.14 e SQLite 3.53.1. Foram usados três processos separados por tamanho e método, com cinco chamadas em cada processo. Os grafos têm 31 e 7.087 arestas totais, respectivamente. O segundo inclui relações de fundo fora do alinhamento e da transferência. As colunas de tempo usam medianas. O pico de RAM é o maior VmHWM por configuração. A preparação do banco ficou fora dos processos medidos. Os valores em bytes do JSON incluem a seleção dos domínios para a v55 e, para a v64, também papéis, plano, proveniência e contrastes.

| Nós por domínio | Método | Primeira (ms) | Parede aquecida (ms) | CPU aquecida (ms) | Carga JSON (ms) | Pico RAM (MiB) | SQLite (KiB) | Entrada JSON (bytes) |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | v55 | 0,557 | 0,213 | 0,214 | 0,131 | 16,50 | 108 | 185 |
| 8 | v64 | 0,631 | 0,357 | 0,358 | 0,301 | 16,53 | 108 | 2.926 |
| 64 | v55 | 14,973 | 11,238 | 11,245 | 0,232 | 17,50 | 492 | 1.305 |
| 64 | v64 | 17,714 | 11,614 | 11,620 | 0,220 | 17,65 | 492 | 4.046 |

A v64 preservou o tamanho SQLite porque recebe as evidências à parte. A entrada serializada aumentou 2.741 bytes. O custo aquecido subiu cerca de 67% no grafo menor e 3% no maior, onde a leitura do grafo domina. As medidas de carga variam por processo. A diferença de 0,012 ms observada no grafo maior entre os modos fica na escala dessa variação. O pico medido da v64 ficou abaixo de 32 MiB nas duas cargas. O ensaio usa apenas uma hipótese candidata por caso e não caracteriza a pior combinação de contrastes, planos simultâneos ou grafos. Também não há validação em Windows ou Android nesta versão.

## Reprodução

```sh
python -B -S auditoria64/experimento.py
mkdir -p build-v64
for v in 260 270 450; do gcc -O3 -fopenmp -shared -fPIC "paralelo$v.c" -o "build-v64/paralelo$v.so"; done
TEIA_NATIVE="$PWD/build-v64/paralelo260.so" \
TEIA_NATIVE27="$PWD/build-v64/paralelo270.so" \
TEIA29_LIB="$PWD/build-v64/paralelo270.so" \
TEIA_NATIVE45="$PWD/build-v64/paralelo450.so" python -B -S -m unittest discover -q
```

Os 225 testes anteriores foram preservados. A suíte atual passou em **231 testes** com GCC/OpenMP. Em Python puro passaram 225, com seis saltos nativos. [Log nativo](testes-nativos.log) · [Log Python](testes-python.log)
