# QUANTUM Teia Cognitiva v62 — processamento contextual adaptativo

A v62 parte de `3eb7939e394261cf5cfbdb4864d7725196a9093f` e conserva o contrato de perguntas, níveis de ativação, ordem e desempate da v50 no modo exato. A API em `teia620.Teia` usa SQLite e o núcleo Python, com C/OpenMP opcional. As APIs v50, v60 e v61 permanecem disponíveis.

## Origem das abstenções

O registro bruto da v61 mostra **9 estouros diretos** e **123 abstenções herdadas** nas 270 consultas com sessão. Nos estouros, a consulta observou a 16.385ª aresta, acima do orçamento de 16.384. Nas abstenções herdadas foram visitadas zero arestas.

| Topologia | Estouro direto | Sessão interrompida | Total |
| --- | ---: | ---: | ---: |
| Cadeia e anel de grau 2 | 0 | 0 | 0 |
| Anel de grau 24 | 3 | 36 | 39 |
| Aleatório | 3 | 36 | 39 |
| Estrela | 3 | 51 | 54 |
| **Total** | **9** | **123** | **132** |

O hub da estrela possui 32.767 saídas e pode exceder o limite sozinho. No anel de grau 24 e no grafo aleatório, os primeiros turnos couberam no orçamento. A propagação acumulou atividade e aumentou o número de arestas revisitadas por rodada. A primeira interrupção de cada processo deixou o estado anterior intacto. A v61 recusou os turnos seguintes para impedir que uma trajetória incompleta fosse apresentada como exata. [Recontagem e controles](bruto-diagnosticos.json)

## Decisões de implementação

A primeira estratégia consulta as arestas dos nós ativos em blocos de até 128 IDs. O algoritmo esparso trabalha com um mapa ID → nível. Cada rodada lê o estado anterior e acumula contribuições assinadas, aplica decaimento inclusive aos novos destinos e só então limita os níveis de 0 a 3. O orçamento conta visitas a arestas, inclusive quando uma aresta é lida novamente em outra rodada.

Ao exceder o orçamento, a v62 verifica se o grafo tem até 131.072 conceitos e 1.000.000 de arestas de ativação. Se couber, constrói a representação CSR existente, converte o estado anterior para dois bits por nó, insere as sementes e executa a pergunta inteira com as mesmas regras da v50. Essa transição descarta todo cálculo esparso provisório da pergunta. A reconstrução do snapshot tem custo inicial. A sessão mantém a representação compacta e reutiliza o snapshot. A classificação percorre níveis 3, 2 e 1, em ordem decrescente de ID, e encerra quando obtém o limite solicitado de resultados, excluindo as sementes.

As etapas usam a mesma fotografia SQLite. Uma alteração de revisão invalida o snapshot e o estado persistente. A política é adaptativa por **orçamento e revisão**, sem temporizador, heurística probabilística ou poda de contribuições no modo exato. A comparação com a execução esparsa de 65.536 visitas é uma ablação do orçamento e da mudança de representação. Os limites de nós e arestas restringem o payload do snapshot e a fase de construção. RSS inclui Python, SQLite e outras alocações e precisa ser medido em cada carga.

O modo esparso é serial. Em CSR, o caminho Python é serial e o caminho nativo usa a rotina OpenMP da v50. Cada trabalhador escreve bytes distintos e lê o mesmo buffer anterior. C1 e C4 são medidos separadamente. A busca do top-k e a fase SQLite continuam seriais.

## Contrato de qualidade

| `qualidade_contexto` | O que o resultado significa |
| --- | --- |
| `exato` | Todas as rodadas solicitadas terminaram, partindo de uma trajetória exata. |
| `aproximado` | Com `aproximar=True`, a resposta pode usar a última rodada completa disponível quando o caminho exato esgota os recursos. Uma trajetória persistida em modo aproximado continua marcada como aproximada. |
| `interrompido` | A propagação não completou o contrato, ou a sessão requer resolver um turno pendente. O campo `contexto` fica vazio, e o estado anterior permanece disponível para repetir o turno. |

O campo `semantica` é calculado separadamente. `rodadas_concluidas`, `motor`, `motivo` e `arestas_esparsas` tornam a degradação observável. Por padrão a aproximação fica desativada. Se uma primeira rodada nem sequer terminou, o modo aproximado também se abstém. Uma consulta que usa as mesmas sementes e a mesma profundidade pode repetir o turno interrompido com recursos maiores. Turnos diferentes exigem concluir a trajetória pendente ou reiniciar a sessão. Em modo sem persistência cada consulta avalia uma trajetória independente.

No controle de cadeia de quatro rodadas, uma visita de orçamento com aproximação desligada retornou `interrompido`. Habilitar a aproximação usou uma rodada completa, com precisão 1,00, revocação 0,333 e F1 0,50. Com orçamento suficiente, a resposta exata obteve F1 1,00. O controle usa o ranking completo pedido à v50 como referência. [Resultados do controle](bruto-diagnosticos.json)

Exemplo de uso:

```python
from teia620 import Teia

t = Teia("quantum.db")
try:
    resultado = t.pesquisar_contexto("bomba possui rotor?")
    print(resultado["qualidade_contexto"], resultado["contexto"])
finally:
    t.close()
```

`biblioteca` deve apontar para uma biblioteca nativa local confiável. O conjunto de opções padrão usa Python. `max_arestas` governa o caminho esparso, e o caminho CSR tem sua própria proteção de tamanho. Use `compactar=False` para manter o orçamento esparso como limite de propagação.

## Resultados na matriz de cinco grafos

Cada modo produziu **540 avaliações semânticas idênticas à v50**, sendo 270 com sessão contínua e 270 com reinício. A listagem de contexto foi comparada com a v50 C1 por nó, nível e posição. Precisão, revocação e F1 usam conjuntos de nós e agregação micro, incluindo uma saída vazia nas interrupções. Cobertura exata é a fração de consultas cuja lista inteira coincide. As duas configurações CSR da v62 entregaram **540 de 540** listas exatas, **132 contextos a mais** que a v61 com sessão e mais 54 com reinício.

| Modo (sessão contínua) | Exatos / 270 | Interrompidos | Precisão | Revocação | F1 | Pico VmHWM (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| v50 C1 | 270 | 0 | 1,000 | 1,000 | 1,000 | 22,13 |
| v61 esparsa | 138 | 132 | 1,000 | 0,494 | 0,661 | 18,72 |
| v62 apenas esparsa, 65.536 visitas | 174 | 96 | 1,000 | 0,632 | 0,774 | 23,52 |
| v62 adaptativa C1 | 270 | 0 | 1,000 | 1,000 | 1,000 | 22,57 |
| v62 adaptativa C4 | 270 | 0 | 1,000 | 1,000 | 1,000 | 22,60 |

Os picos são máximos entre processos. A aproximação ficou desligada nos benchmarks comparativos. O consumo máximo da matriz inteira foi 23,53 MiB, na ablação esparsa de orçamento maior com reinício.

| Grafo | Banco (MiB) | Exatos v61 / 54 | Exatos v62 C1 / 54 | v50 C1 p50 (ms) | v61 p50 completo (ms) | v62 C1 p50 (ms) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Cadeia | 3,61 | 54 | 54 | 1,242 | 0,440 | 0,482 |
| Anel de grau 2 | 6,22 | 54 | 54 | 1,279 | 0,714 | 1,224 |
| Anel de grau 24 | 63,62 | 15 | 54 | 6,598 | 13,281 | 5,872 |
| Aleatório | 11,09 | 15 | 54 | 23,763 | 8,128 | 2,145 |
| Estrela | 5,82 | 0 | 54 | 29,098 | — | 0,755 |

A tabela usa consultas aquecidas em sessão. A mediana da v61 exclui abstenções para deixar explícito o custo das respostas que chegaram a produzir contexto. As medianas incluem a mistura de fases nos modos adaptativos. A v62 permaneceu esparsa em todos os turnos da cadeia e do anel de grau 2. Nos dois grafos intermediários, mudou para CSR no sexto turno de cada processo. Na estrela, precisou de CSR já no primeiro turno.

O custo inicial foi relevante. No anel de grau 24, a primeira resposta CSR da v62 C1 levou **1,99–3,69 s**, com mediana de **2,90 s**, frente a **1,71 s** na primeira consulta da v50 C1. O pico também subiu de 22,13 MiB na v50 para 22,57 MiB na v62 C1. O CSR amortizou o custo em turnos seguintes, mas uma sessão com poucos turnos pode terminar sem amortização. Só elevar o orçamento esparso conservou 48 de 54 resultados no anel de grau 24 e levou **44,236 ms** de mediana nos turnos que produziram contexto, cerca de 6,7 vezes a mediana da v50 C1. Na estrela com reinício, a ablação esparsa produziu 36 de 54 listas exatas por **114,435 ms** de mediana nos turnos completos, frente a **13,531 ms** da v62 C1 adaptativa. Na sessão contínua, a estrela se absteve nos 54 casos da configuração apenas esparsa. Esses controles separam ganhar cobertura de simplesmente aumentar trabalho e RAM.

Nas rodadas CSR aquecidas, após excluir o turno de construção, os p50 C1/C4 foram 5,002/7,310 ms no anel de grau 24, 2,072/6,844 ms no aleatório e 0,755/1,859 ms na estrela. A razão de CPU por parede da v62 C4 foi 1,06, 0,97 e 1,07, respectivamente. O host tinha afinidade de três CPUs e quota de duas CPUs. Quatro trabalhadores produziram listas idênticas, com latência maior nas três cargas medidas. Um trabalhador é o padrão. A relação CPU/parede é da consulta total, abrangendo SQL e classificação, e não representa isoladamente o kernel OpenMP.

[Dados brutos](bruto-matriz.json) · [Agregados, p90, RAM, disco, precisão e revocação](resumo-matriz.json)

## Controle de um milhão de conceitos

A mesma pergunta composta de quatro proposições foi executada em 12 consultas por modo, com reinício de contexto. Todas as listas ordenadas, níveis e estruturas semânticas coincidiram com a v50 C1. A base tem quatro milhões de arestas de ativação e ocupa 359,34 MiB no disco. A v62 ficou no caminho esparso em todos os turnos. A sessão contínua em escala de um milhão ficou fora deste controle.

| Modo | Primeira (ms) | p50 aquecida (ms) | Pico VmHWM (MiB) |
| --- | ---: | ---: | ---: |
| v50 C1 | 9.562,135 | 39,429 | 37,88 |
| v50 C4 | 11.723,109 | 58,140 | 38,00 |
| v61 esparsa | 2,282 | 0,417 | 14,99 |
| v62 adaptativa C1 | 5,653 | 0,706 | 15,00 |

A v62 ficou abaixo de 32 MiB com equivalência funcional neste traço, mas a mediana medida foi maior que a da v61. Também houve aumento medido em consultas esparsas com sessão na cadeia e no anel de grau 2. O ensaio de um milhão teve um processo por modo e ordem fixa, com cache do SO sem limpeza. Os dados indicam regressão de latência nesta execução, sem isolar custo adicional da política e variação operacional. O cenário confirma pouca RAM com estado esparso e banco em disco, sem estender a conclusão a todos os grafos com um milhão de conceitos.

[Dados brutos de um milhão](bruto-1m.json)

## Testes

A suíte completa incluiu os 217 testes anteriores e quatro testes novos. Eles verificaram transição esparso → CSR com IDs descontínuos, inibição, paridade do estado entre rodadas, alternância entre Python e OpenMP, aproximação explícita, reexecução de turno interrompido e invalidação por escrita de outra conexão. Com os três motores nativos, passaram os **221 testes**. Em Python puro, passaram **215**, com seis saltos nativos.

[Log nativo](testes-nativos.log) · [Log Python](testes-python.log)

## Reprodução

```sh
mkdir -p build-v62
for v in 260 270 450; do gcc -O3 -fopenmp -shared -fPIC "paralelo$v.c" -o "build-v62/paralelo$v.so"; done
TEIA_NATIVE="$PWD/build-v62/paralelo260.so" \
TEIA_NATIVE27="$PWD/build-v62/paralelo270.so" \
TEIA29_LIB="$PWD/build-v62/paralelo270.so" \
TEIA_NATIVE45="$PWD/build-v62/paralelo450.so" python -B -S -m unittest discover
python -B -S auditoria61/matriz.py build-v62/paralelo270.so --v62 > auditoria62/bruto-matriz.json
python -B -S auditoria61/resumir.py auditoria62/bruto-matriz.json > auditoria62/resumo-matriz.json
python -B -S auditoria61/matriz.py build-v62/paralelo270.so --v62 --escala-equivalente > auditoria62/bruto-1m.json
python -B -S auditoria62/diagnosticar.py
```

A matriz usa o gerador, os cinco grafos, os seis enunciados, a duração de sessão, os estados de reinício e as três repetições da v61. O traço de um milhão de conceitos usa a pergunta composta da auditoria v61, com reinício de contexto em cada consulta. O pico `VmHWM` é do processo Linux pós-exec. O banco, seus índices e a preparação em outro processo são contabilizados separadamente. A comparação está delimitada a grafos sintéticos e uma máquina Linux. Não houve novo teste de Windows ou Android.
