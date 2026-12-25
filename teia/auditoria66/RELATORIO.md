# QUANTUM Teia Cognitiva v66 — revisão causal diante de ruído

Base `dff0e88399e70c349e7ba52975988a686d9c81a9`. O [protocolo](PROTOCOLO.md) foi registrado em `3c6bca6` antes da implementação e da avaliação final. As regras de inferência ficaram fixas. A v66 reutiliza o compilador booleano e o espaço experimental da v65. A API da v65 mantém o descarte rígido disponível.

## Representação, revisão e pedidos

`teia660.SessaoRevisavel` recebe modelos, contextos e uma tabela de fontes. Cada `Fonte` declara a unidade de proveniência e a acurácia simétrica do canal. Uma `Medicao` contém um valor booleano ou ausente e pode baixar o teto de acurácia. A acurácia é declarada, entre 0,5 e 0,999. O histórico inclui operação, contexto, fixações, fonte, metadados de proveniência e medidas originais. `revisar` acrescenta um evento de desativação ou reativação com motivo e autor. A confiança é recomputada sem apagar o registro e sem modificar os fatos SQLite.

Relatos de uma unidade sobre a mesma variável e operação entram num único bloco. Relatos iguais são deduplicados. Relatos distintos produzem a média dos log-odds assinados. Um bloco equilibrado não vota, e as leituras persistem no histórico. Esses votos alimentam uma pontuação relativa entre candidatos com prior uniforme. Os pesos normalizados somam um dentro da lista, mesmo diante de dados incompatíveis com todos os modelos. Sua interpretação é a de confiança relativa e condicionada à lista e ao canal declarado. O tratamento da dependência vale dentro da célula de experimento e variável. Ao agregar células, o escore usa uma verossimilhança composta, que pode concentrar pesos demais se células diferentes compartilham mecanismos de falha.

O diagnóstico preserva quatro distinções.

- **Ausência de evidência** conta valores ausentes e mantém o estado insuficiente quando faltam votos efetivos.
- **Contradição** marca leituras opostas na mesma célula, incluindo as vindas da mesma unidade.
- **Possível erro** marca votos minoritários quando há pelo menos dois votos de apoio ao líder admissível naquela célula. A classificação depende do modelo e das fontes declaradas.
- **Possível inadequação do conjunto** surge quando cada candidato falha em alguma célula. O teste usa a cauda Poisson-binomial dos votos divergentes, pelo menos três unidades e limiar de 0,01 dividido pelo número de células com voto. O cálculo tem interpretação de diagnóstico condicionado às acurácias e unidades declaradas. Falsas declarações, agregação de relatos conflitantes, dependência entre unidades e coleta adaptativa limitam sua leitura inferencial.

A v66 só emite preferência se o líder da lista completa passar no diagnóstico, tiver confiança relativa de pelo menos 0,90 e houver ao menos duas unidades efetivas. `solicitar` prioriza conferir a célula de maior incompatibilidade, depois replicar a contradição. Em outros casos, escolhe a leitura de maior desacordo ponderado, desempatando por menos unidades existentes, menor número de fixações e ordem canônica. O pedido distingue a operação solicitada e lista unidades a evitar. A sessão recebe resultados do chamador e não executa experimentos.

## Replay pareado com a v65

Os 45 casos finais foram gerados por tabelas booleanas externas ao motor, com nove cenários e cinco sementes. O código do simulador só entrega leituras programadas. Os rótulos do mecanismo e os valores verdadeiros foram reservados à avaliação. As sementes repetem a estrutura dos cenários, variando realizações quando o cenário tem escolhas aleatórias. Os casos unitários de desenvolvimento são diferentes. Não houve dados de campo.

Ambas as versões receberam a mesma sequência de **305 ensaios físicos**, dos quais **155 intervenções**. Cópias compartilham o ID do ensaio original. A v65 recebe apenas os valores presentes, pois sua API é binária. A v66 recebe também ausências, acurácias e unidades. O replay continua mesmo depois de um mecanismo preferido para testar revisão diante de evidência posterior. Portanto, as quantidades são iguais por desenho e não estimam economia com seleção ativa.

| Política | TP | FP | FN | Precisão | Revocação | F1 | Cobertura |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| v65, descarte rígido | 5 | 5 | 30 | 0,500 | 0,143 | 0,222 | 22,2% |
| v66, revisão tolerante | 19 | 10 | 16 | 0,655 | 0,543 | 0,594 | 64,4% |

Um candidato correto conta como TP, escolha incorreta como FP, e uma verdade presente na lista sem escolha correta como FN. Mecanismos ausentes da lista não entram no denominador da revocação. Cobertura é a fração dos casos com escolha, inclusive as incorretas. Em sete grupos de cenário havia um candidato verdadeiro, total de 35 casos.

| Controle, cinco casos por linha | Resultado v65 | Resultado v66 |
| --- | --- | --- |
| Leituras limpas | 5 corretos | 5 corretos |
| Ruído independente | 5 inconsistentes | 4 corretos e 1 inconclusivo |
| Cópias com unidade compartilhada | 5 inconsistentes | 5 corretos |
| Sensor com baixa qualidade declarada | 5 inconsistentes | 5 corretos |
| Sensor defeituoso com qualidade e independência superestimadas | 5 inconsistentes | 5 escolhas erradas |
| Leituras ausentes | 5 sem escolha | 5 diagnósticos de evidência insuficiente |
| Contradição equilibrada | 5 inconsistentes | 5 inconclusivos |
| Verdade ausente e distinguível | 5 inconsistentes | 5 diagnósticos de possível inadequação |
| Verdade ausente e indistinguível no espaço | 5 escolhas erradas | 5 escolhas erradas |

A v66 reduziu o efeito de duplicatas com metadados corretos e aumentou cobertura correta em ruído independente. Em contrapartida, transformou cinco inconsistências do controle com falha sistemática em preferências incorretas. Quando o modelo real estava fora da lista e imitava um candidato no espaço permitido, nenhum mecanismo sinalizou a omissão. A arquitetura pode sugerir rechecagem, e a capacidade de identificar uma falha depende do espaço de experimentos e da qualidade das novas medições.

Na coleta guiada, o controle de ruído terminou com o candidato correto em **cinco pedidos, três intervenções**. O controle de inadequação terminou inconclusivo em **cinco pedidos, uma intervenção**. A reprodução pareada forneceu cinco intervenções focadas nesse segundo controle, com as duas leituras em cada intervenção, e detectou possível inadequação. Sob orçamento curto, a regra de desacordo concentrou pedidos em discriminar candidatos e deixou cobertura insuficiente para falsificar todos. Essa diferença entre discriminar e procurar evidência de inadequação é uma limitação medida.

## Calibração prequencial

As probabilidades são previsões do **próximo valor binário relatado**, calculadas antes de o motor receber o valor. Não representam probabilidade de o mecanismo escolhido ser verdadeiro. O comparador v65 com canal aplica a mesma acurácia declarada apenas à previsão. Seu descarte permanece rígido. Para previsões 0 ou 1, a log loss foi limitada numericamente pelo piso de 10⁻¹². O ECE usa cinco faixas de largura igual e inclui as cópias como relatos, não como novos ensaios.

| Previsão da leitura observada | Leituras | Brier | Log loss | ECE |
| --- | ---: | ---: | ---: | ---: |
| v65, previsão rígida | 580 | 0,232 | 2,565 | 0,118 |
| v65, mesmo canal declarado só para previsão | 580 | 0,213 | 0,605 | 0,087 |
| v66, revisão e canal declarado | 580 | 0,183 | 0,519 | 0,130 |

A v66 reduziu Brier e log loss, e piorou o ECE agregado mesmo frente à referência rígida. Sobre valores físicos retidos, o Brier da previsão latente foi 0,374 na v65 e 0,294 na v66. A distribuição de cenários, as dependências entre relatos e as cinco faixas fixas limitam a inferência sobre calibração em aplicações externas. Os dados incluem resultados por cenário e faixa. [Leituras, previsões prévias e resultados brutos](resultados.json)

## Tempo, RAM e armazenamento

Linux x86-64. Três processos por método e tamanho, 64 leituras por sessão e cinco chamadas de diagnóstico por processo. As medianas aquecidas usam as quatro últimas chamadas. A primeira inclui derivação ou preenchimento de cache após inserir as leituras. A v65 calcula classes de equivalência em todo o espaço disponível. A v66 diagnostica adequação nas células medidas e reutiliza seus agregados enquanto o diário permanece igual. Os tempos caracterizam suas APIs completas e cobrem escopos diagnósticos diferentes. O tempo de decisão sobre uma intervenção real fica fora da medição.

| Hipóteses | Modo | Primeira (ms) | Parede aquecida (ms) | CPU aquecida (ms) | Pico VmHWM (MiB) | SQLite (KiB) | Entrada JSON (bytes) | Histórico JSON (bytes) |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 | v65 | 3,132 | 0,033 | 0,033 | 16,86 | 108 | 8.193 | 10.909 |
| 16 | v66 | 0,492 | 0,018 | 0,018 | 16,87 | 108 | 8.193 | 14.126 |
| 64 | v65 | 8,814 | 0,035 | 0,035 | 16,89 | 108 | 23.553 | 11.675 |
| 64 | v66 | 1,118 | 0,029 | 0,029 | 16,93 | 108 | 23.553 | 14.126 |

A v66 ficou abaixo de 32 MiB nas cargas medidas. O histórico serializado cresceu ao incluir identidade da unidade, acurácia e leituras explícitas, e o armazenamento SQLite ficou inalterado. As sessões ficaram em memória durante o ensaio. O código limita fontes a 128 e eventos a 1.024, além dos limites do espaço herdados da v65. A auditoria cobre apenas modelos booleanos e canais simétricos. Sensores com erro direcional ou dependência entre unidades precisam de modelagem adicional.

## Reprodução

```sh
python -B -S auditoria66/experimento.py
mkdir -p build-v66
for v in 260 270 450; do gcc -O3 -fopenmp -shared -fPIC "paralelo$v.c" -o "build-v66/paralelo$v.so"; done
TEIA_NATIVE="$PWD/build-v66/paralelo260.so" \
TEIA_NATIVE27="$PWD/build-v66/paralelo270.so" \
TEIA29_LIB="$PWD/build-v66/paralelo270.so" \
TEIA_NATIVE45="$PWD/build-v66/paralelo450.so" python -B -S -m unittest discover -q
```

Passaram **244 testes com GCC/OpenMP**, incluindo os 238 anteriores. Em Python puro passaram 238, com seis saltos nativos. [Log nativo](testes-nativos.log) · [Log Python](testes-python.log)
