# QUANTUM Teia Cognitiva v61 — auditoria científica e técnica

**Base:** `31e0de95a9939b6837a913d03e506f110df9db4b`. **Protocolo:** `529924b`, registrado antes dos ensaios novos. A v61 acrescenta `teia610.Teia.pesquisar_contexto`, com ativação esparsa de sessão, critérios de ordenação da v50 e limite explícito de trabalho. O núcleo usa Python e SQLite. A v50, a v60 e a API anterior continuam disponíveis.

## Reprodução da v60

Os 215 testes originais passaram com GCC/OpenMP. O avaliador semântico reproduziu o JSON versionado byte a byte. O benchmark de escala original foi reexecutado para 1.000, 100.000 e 1.000.000 conceitos. Na escala máxima, a v60 registrou **0,554 ms** aquecidos e **16,69 MiB** de pico RSS, frente a 0,520 ms e 16,96 MiB no registro anterior. A v50 C4 registrou **31,587 ms** e **37,50 MiB**, frente a 34,137 ms e 37,75 MiB. Os quatro valores lógicos e as saídas associativas de cada modo foram reproduzidos. As medidas de tempo e RAM variam entre execuções.

O script original usa `ru_maxrss`. Na matriz nova, preservei esse valor e adotei `VmHWM` de `/proc/self/status` para isolar o pico do processo após `exec`. O pico herdado da preparação no processo pai pode elevar o piso de `ru_maxrss`. Nenhum dos dois inclui o cache de arquivos mantido pelo kernel fora do processo. A meta de 32 MiB se aplica aqui ao processo de consulta com base em disco.

[Suíte v60](testes-v60.log) · [Reprodução semântica](repro-semantica-v60.json) · [Reprodução de escala](repro-escala-v60.json)

## Equivalência funcional e contexto

O benchmark anterior igualava as perguntas e os valores lógicos. A comparação de contexto exige a mesma lista de nós com níveis, ordem, desempate, número de rodadas e histórico de consultas. A v60 original retorna arestas locais, usa ordenação própria, deixa de carregar o estado anterior e omite a penalidade de um ponto em destinos ainda inativos. A projeção de arestas em nós serve para medir sobreposição e conserva os níveis reportados. Uma coincidência de conjuntos pode coexistir com diferença de níveis e ordem.

No teste de três vizinhanças, a segunda pergunta mencionou `recife` e `chave`. A v50 com sessão trouxe `abrigo` e `rota` da consulta precedente. Com a sessão reiniciada, ambos desapareceram. A v60 também os omitiu e marcou `areia` com ativação 3. A v50 e a v61 a marcaram com 1. A v61 com sessão reproduziu a lista e os níveis da v50. Em cadeia, um oráculo escalar independente e ambos os motores devolveram a mesma lista em 1, 2, 4 e 8 rodadas. O maior nó ativo não coincide sempre com a profundidade, pois a penalidade elimina níveis baixos.

Para cada nó (i), a regra comum calcula, a partir da rodada anterior,
(x'_i = \operatorname{clip}_{[0,3]}(x_i - 1 + \sum_{j\to i} s_{ji}x_j)), com (s_{ji}) igual a +1 para influência e −1 para inibição. As sementes recebem nível 3 antes da primeira rodada. A representação esparsa omite (x_i=0) ao armazenar o estado, mas mantém o termo de decaimento para esses nós ao receberem contribuições. A classificação exclui as sementes e usa o maior ID como desempate.

A v61 soma contribuições de uma fotografia imutável por rodada e filtra apenas após a soma. Em leitura concorrente, compara a revisão SQLite antes e depois do snapshot e rejeita uma leitura cuja versão mudou. Ao consumir o orçamento, devolve a semântica, sinaliza abstenção no contexto e conserva o estado anterior sem reutilizá-lo como se o turno tivesse acontecido. A sessão associativa só retoma com reinício explícito ou mudança de revisão. Sessões sem persistência continuam independentes. `limpar_contexto()` descarta o estado.

[Casos de contexto e profundidade](bruto-independentes.json)

## Matriz de topologias

Cada grafo tem 32.768 conceitos de rede e um alvo isolado das arestas de ativação. Os grafos cobrem grau quase unitário, regularidade de grau 2 e 24, distribuição heterogênea de graus 1/2/6/32 com cerca de 20% de relações de inibição, e um hub bidirecional de grau 32.767. Cada configuração usou três processos e 18 consultas por processo. Os seis enunciados do traço incluem confirmação, refutação e desconhecido. Em cada modo, os **540 resultados lógicos** foram corretos e suas estruturas semânticas coincidiram com a v50 C1. O banco em disco e o protocolo foram os mesmos para todos os modos por topologia.

| Grafo | Arestas | Disco (MiB) | v50 C1 p50 (ms) / RSS (MiB) | v60 p50 (ms) / RSS (MiB) | v61 p50 geral (ms) / RSS (MiB) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cadeia | 32.767 | 3,61 | 0,757 / 18,33 | 0,214 / 14,88 | 0,391 / 14,88 |
| Anel grau 2 | 65.536 | 6,22 | 0,840 / 19,48 | 0,245 / 14,91 | 0,773 / 15,13 |
| Anel grau 24 | 786.432 | 63,62 | 4,957 / 22,00 | 0,822 / 15,00 | 0,056 / 15,45 |
| Aleatório | 133.677 | 11,09 | 21,027 / 19,73 | 0,384 / 14,92 | 0,087 / 18,62 |
| Estrela | 65.534 | 5,82 | 24,386 / 19,32 | 1,025 / 15,02 | 0,054 / 16,42 |

A tabela usa sessão contínua, mediana aquecida e maior pico VmHWM entre os três processos. As medianas baixas da v61 nos últimos três grafos incluem retornos rápidos após interrupção da sessão. Entre consultas aquecidas que produziram uma avaliação de contexto, o p50 foi **8,143 ms no anel de grau 24** e **4,659 ms no aleatório**. Na estrela, nenhuma completou o contexto. Com reinício a cada pergunta, a v61 tentou novamente a cada turno na estrela, com mediana de **19,068 ms**, ainda sem devolver contexto. Esse custo de abstenção indica que vale verificar o grau antes de iniciar a propagação e estudar uma estratégia adaptativa com orçamento de RAM explícito.

| Grafo | v60 exatos em 54 | v60 F1 | v61 exatos em 54 | v61 abstenções | v61 precisão / revocação / F1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cadeia | 0 | 0,129 | 54 | 0 | 1,000 / 1,000 / 1,000 |
| Anel grau 2 | 0 | 0,143 | 54 | 0 | 1,000 / 1,000 / 1,000 |
| Anel grau 24 | 0 | 0,000 | 15 | 39 | 1,000 / 0,278 / 0,435 |
| Aleatório | 0 | 0,038 | 15 | 39 | 1,000 / 0,278 / 0,435 |
| Estrela | 0 | 0,000 | 0 | 54 | indefinida / 0,000 / 0,000 |

A referência de contexto é a v50 C1. As listas da v50 C4 coincidiram em todos os casos. F1 compara conjuntos de nós, e exatidão também exige ordem e níveis. Abstenções entram como resultados vazios nessa comparação. Sob reinício, a v61 obteve **216 de 270** contextos exatos. As 54 abstenções ocorreram na estrela. Sob sessão contínua, obteve **138 de 270**. Todos os contextos que a v61 concluiu foram exatos neste ensaio. A v60 com reinício obteve 27 de 270 listas exatas, embora sua projeção em conjuntos tenha atingido F1 1,0 na cadeia e no anel de grau 2. Essa diferença isola a penalidade inicial e o ranqueamento das diferenças decorrentes de histórico.

O ensaio mede um único traço de seis perguntas e uma realização aleatória. As três repetições caracterizam variação operacional, mantendo fixos o grafo e as consultas. A primeira consulta é uma medida de construção e execução, com o cache de arquivos do sistema operacional disponível. Os p90, tempos de CPU, histogramas de graus, amostras e estados completos estão nos arquivos publicados.

[Matriz bruta](bruto-matriz.json) · [Agregados](resumo-matriz.json)

## Escala com contrato equivalente

O ensaio adicional usou a topologia original de um milhão de conceitos, com 4 milhões de arestas e 359,34 MiB em disco. Cada processo recebeu a mesma pergunta de quatro proposições e duas rodadas em 12 consultas. A ativação foi reiniciada a cada consulta e a v50 conservou seu snapshot aquecido. Foram **12 de 12 resultados idênticos** na semântica e na lista ordenada de nós e níveis da v61 em cada execução. Os dois motores nativos também produziram as mesmas listas.

| Execução | Modo | Primeira (ms) | Mediana das 11 aquecidas (ms) | Pico VmHWM (MiB) |
| --- | --- | ---: | ---: | ---: |
| Inicial | v50 C1 | 14.700,519 | 95,580 | 37,63 |
| Inicial | v50 C4 | 15.895,215 | 50,607 | 37,63 |
| Inicial | v61 | 1,182 | 0,397 | 14,88 |
| Repetição isolada | v50 C1 | 8.688,034 | 35,746 | 37,88 |
| Repetição isolada | v50 C4 | 8.662,987 | 31,557 | 37,75 |
| Repetição isolada | v61 | 3,090 | 0,427 | 14,87 |

A execução inicial coincidiu em parte com a matriz de topologias. A repetição decorreu sem outro ensaio desta auditoria em paralelo. As duas foram preservadas. A v61 ficou abaixo de 32 MiB com saída equivalente nesta carga sem contexto acumulado. A variação da v50 entre execuções desaconselha extrapolar fatores de aceleração. Na repetição isolada, a razão de respostas exatas por Mibit de pico foi 0,101 para a v61 e 0,040 para a v50 C1, com 12 respostas por processo. Por Mibit em disco ambos tiveram 0,00417. A repetição de uma única pergunta torna esses números específicos desta carga.

[Execução inicial](bruto-1m-equivalente.json) · [Repetição isolada](bruto-1m-equivalente-repeticao.json)

## Validade da generalização

Os dois conjuntos sintéticos foram produzidos com semente fixa 61027, sem reutilizar exemplos do desenvolvimento e sem calibrar critérios sobre as saídas. Os rótulos vêm de mecanismos e famílias latentes. O código publica os perfis, mecanismos, rótulos e propostas para auditoria. A independência é de dados, e os rótulos foram definidos pelo experimento. Falta validação externa com dados reais e anotadores independentes.

| Tarefa | TP | FP | FN | Precisão | Revocação | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Transferência de relações (48 domínios) | 12 | 12 | 12 | 0,50 | 0,50 | 0,50 |
| Formação de conceitos (96 perfis) | 8 | 8 | 0 | 0,50 | 1,00 | 0,667 |

Na transferência, os 24 grafos equivalentes ao de origem produziram propostas. Em 12 deles o mecanismo oculto contrariava a relação transferida. A simetria dos outros 24 grafos impediu propostas, deixando 12 casos compatíveis sem resposta. O teste separa ambiguidade estrutural de insuficiência de informação para validar a analogia. Uma hipótese de pesquisa é exigir uma segunda fonte de evidência sobre o mecanismo antes de elevar a confiança.

Na formação de conceitos, os quatro pares de código e selo identificam lotes, e associações adicionais cruzam lote e família. Todos os oito falsos positivos envolvem um atributo de lote. Suporte marginal por par mede recorrência, e a propagação do viés de coleta é um efeito esperado desse estimador. Um teste futuro pode verificar estabilidade em fontes ou lotes retidos e controlar a distribuição por atributo. As correções propostas exigem um conjunto novo para validação.

## Paralelismo

A v61 tem sincronismo lógico, com leitura do mesmo estado anterior para cada contribuição. O laço Python executa em uma thread. A v50 nativa usa `omp parallel for` com escrita em bytes disjuntos do novo estado. Um binário diagnóstico compilado com o mesmo GCC/OpenMP observou equipes de 1 e 4, com 8.192 iterações em uma thread e 2.048 em cada uma das quatro, respectivamente. Esse diagnóstico confirma o runtime, e a razão CPU de processo por tempo de parede mede o trabalho efetivo de cada caminho inteiro. O host disponibilizou três CPUs na afinidade e quota de duas CPUs por período. Na matriz com sessão, o anel de grau 24 teve razão CPU/parede de 1,45 em C4 e 1,00 em C1, com p50 de 5,183 e 4,957 ms. Houve sobreposição de CPU sem ganho de latência nesse caso. A v61 ficou aproximadamente em 1,00. A v50 C4 foi mais rápida na repetição de um milhão de conceitos, e a direção do efeito variou por topologia e porte.

[Saída do diagnóstico OpenMP](bruto-openmp.txt)

## Windows e Android

O smoke test abriu e reabriu um banco de caminho Unicode, testou persistência e propagação em Linux x86-64 com Python 3.12.14 e SQLite 3.53.1. As buscas de Wine, compilador MinGW, ADB, emulador, alvo Clang Android e indicadores de SDK/NDK ficaram vazias. Não houve execução em Windows ou Android.

O primeiro caminho a validar em Windows é CPython com SQLite da distribuição oficial. A ativação esparsa dispensa biblioteca C. A v50 nativa já contém a macro de exportação Windows, e ainda requer compilação da DLL, verificação de ABI e disponibilidade de um runtime OpenMP. Em Android, o primeiro ensaio pode usar CPython/SQLite em Termux ou um aplicativo com Python embarcado em armazenamento privado. Um app distribuível também requer teste de ciclo de vida, medição de memória do processo no dispositivo e políticas de arquivos do Android. As bibliotecas opcionais precisam de builds por ABI com o NDK e um runtime OpenMP compatível. Para ambos, execute o smoke test, a suíte Python e depois, separadamente, a suíte nativa. O benchmark de RSS Linux usa `/proc` e precisa de um coletor adequado no Windows. Bytes de working set do Windows e PSS no Android devem vir acompanhados de suas definições.

[Inventário e smoke test](bruto-plataformas.json)

## Métricas operacionais de capacidade por bit

Fixar corpus, distribuição, ordem, limites e perfil de qualidade antes da coleta. Publicar valores separados para lógica, recuperação de contexto, formação de conceitos e transferência. Usar o seguinte conjunto de métricas.

| Dimensão | Numerador e denominador |
| --- | --- |
| Qualidade cognitiva | Macro-F1 por tarefa, precisão, revocação, cobertura, e proporção de consultas com resultado exato. Contar abstenções como falhas de cobertura e FN quando houver alvo esperado. |
| Memória de processo | Consultas exatas no corpus fixo por (8 × bytes de pico RSS). Publicar em separado bytes de estado, payload, pico total e método de medição. |
| Armazenamento | Consultas exatas no corpus fixo por (8 × bytes persistidos). Incluir índices e arquivos de journal/WAL existentes. Medir explicitamente a relação entre compressão e latência. |
| Processamento | Consultas exatas por segundo de CPU e por segundo de parede. Publicar p50/p90, CPU/parede e, quando observável, arestas examinadas por consulta. |
| Eficiência de aprendizado | Ganho em F1 no conjunto retido por milhão de bits adicionais persistidos, reportado junto de suporte, cobertura e custo de processamento. Um ganho com armazenamento constante fica com razão indefinida e deve ser reportado como deltas separados. |

Uma medida escalar pode mascarar perda de cobertura ou mudanças na saída. O critério de comparação proposto é a fronteira de Pareto com cobertura mínima e contrato de saída fixo. A auditoria usa exatidão de contexto em um corpus fixo como um exemplo de unidade operacional. Ela mede comportamento em tarefas definidas e deixa capacidade cognitiva geral em aberto.

## Reprodução

Para usar o caminho experimental e manter uma sessão:

```python
from teia610 import Teia

teia = Teia("quantum.db")
try:
    resultado = teia.pesquisar_contexto("bomba possui rotor?")
    print(resultado["semantica"], resultado["contexto"], resultado["truncado"])
finally:
    teia.close()
```

Use `persistir=False` para consultas isoladas. O orçamento padrão é de 16.384 arestas visitadas por consulta, contabilizando releituras em rodadas distintas.

Da raiz do projeto, em Linux:

```sh
mkdir -p build-v61
for v in 260 270 450; do gcc -O3 -fopenmp -shared -fPIC "paralelo$v.c" -o "build-v61/paralelo$v.so"; done
TEIA_NATIVE="$PWD/build-v61/paralelo260.so" \
TEIA_NATIVE27="$PWD/build-v61/paralelo270.so" \
TEIA29_LIB="$PWD/build-v61/paralelo270.so" \
TEIA_NATIVE45="$PWD/build-v61/paralelo450.so" python -B -S -m unittest discover
python -B -S experimental/medir_escala.py build-v61/paralelo270.so
python -B -S auditoria61/matriz.py build-v61/paralelo270.so > auditoria61/bruto-matriz.json
python -B -S auditoria61/resumir.py
python -B -S auditoria61/matriz.py build-v61/paralelo270.so --escala-equivalente
python -B -S auditoria61/independentes.py
python -B -S auditoria61/plataformas.py
gcc -O3 -fopenmp auditoria61/equipe.c -o build-v61/equipe
./build-v61/equipe
```

Para reproduzir os 215 testes da v60 original, execute a primeira suíte com as mesmas bibliotecas a partir de um checkout isolado de `31e0de9`. Na v61, foram executados 217 casos com GCC/OpenMP. Em Python puro, 211 passaram e seis nativos foram saltados. [Log v61 nativo](testes-v61.log) · [Log v61 Python](testes-v61-python.log)
