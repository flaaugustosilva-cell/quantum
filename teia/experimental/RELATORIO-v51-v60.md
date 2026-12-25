# QUANTUM Teia Cognitiva — relatório experimental das versões 51 a 60

## Resumo

A consulta experimental atingiu **16,96 MiB de pico de RSS** com **1.000.000 de conceitos e 4.000.000 de arestas de ativação** no Linux. A mediana de 11 consultas aquecidas foi **0,520 ms**, frente a **34,137 ms** da v50 com quatro trabalhadores OpenMP, para a mesma pergunta e os mesmos valores lógicos. A consulta esparsa examinou 72 arestas em duas rodadas. A base SQLite ocupou **359,34 MiB em disco**. A medição sustenta o objetivo de RAM para essa consulta e esse armazenamento em disco. A experiência inteira em memória, grafos densos e os demais subsistemas ainda precisam de medição em escala.

A maior limitação de qualidade apareceu na transferência. O alinhamento recuperou quatro analogias válidas e propôs quatro transferências inválidas em domínios deliberadamente indistinguíveis pelas relações de ancoragem. A formação de conceitos também incluiu uma associação espúria. Os resultados semânticos foram medidos executando o código sobre entradas controladas, com referências preparadas no próprio ensaio.

## Base e regressão

O checkout de trabalho tinha 142 arquivos rastreados e o HEAD era `91b046f7fe74b1ef3e47dc7f27d1db3729601aa9`, identificado como v50.0. O `git fsck --full` terminou sem erros. A suíte executou 205 testes. Com Python puro houve seis saltos nativos. Com as três bibliotecas compiladas com GCC e OpenMP, os 205 passaram. A branch `experimental/v51-v60` foi criada em um clone local sem remoto.

Na v60, os **215 testes passaram com GCC/OpenMP**. Em Python puro, passaram 209, com seis saltos nativos. Um teste abriu diretamente um banco criado pela v50 e comparou a semântica legada com a experimental, incluindo alegações. As implementações da v50 e de suas dependências anteriores permanecem disponíveis. A suíte cobre comportamento conhecido e o teste de abertura cobre o banco produzido pela v50 neste ensaio. Consulte o [log das suítes](testes.log).

## Hipóteses, resultados e limitações por versão

| Versão | Hipótese e intervenção | Observação medida e limite |
| --- | --- | --- |
| 51 | A ativação síncrona de uma vizinhança indexada permite recuperar evidências sem materializar todo o grafo. | Recuperou o fim de uma cadeia e a inibição anulou a propagação no controle. Um hub com 129 arestas atingiu o limite de fronteira. |
| 52 | Coocorrência dos mesmos pares em documentos de fontes distintas reduz a necessidade de exemplos rotulados ou fatos de referência. | Dos 18 conectores, oito eram mapeáveis. O ensaio recuperou oito e acertou a relação nos oito pares retidos. Os dez controles por conflito ou repetição geraram zero propostas. A v50, usando os mesmos pares e uma base de alegações sem fatos, registrou zero exemplos. Identificadores distintos de fonte podem corresponder a material copiado ou correlacionado. |
| 53 | Coocorrência de pares de atributos permite extrair assinaturas de conceitos sem rótulos de classe. | Recuperou duas assinaturas de classe e incluiu um par espúrio, com precisão de 2/3 e revocação de 2/2 nesta amostra. O método usa pares e ignora perfis individuais muito largos. |
| 54 | Equações booleanas e intervenções explícitas separam observação de alteração de mecanismo. | Acertou o par factual e contrafactual nas 16 combinações testadas. O modelo precisa de regras conhecidas, dados suficientes para as raízes e um grafo acíclico. O ensaio verifica a execução das regras. |
| 55 | Papéis relacionais tipados e únicos podem sustentar transferência de arestas ausentes. | Emitiu oito hipóteses, quatro positivas e quatro falsos positivos frente a uma referência com estruturas observáveis idênticas. A precisão foi 50% nesse controle de identificabilidade. |
| 56 | Gênero e número explícitos da oração anterior permitem resolver algumas referências com abstenção. | Resolveu seis de 12 casos, sem erros de referência. Os seis restantes foram recusados conforme a referência. A v50 aceitou zero das 12 orações pronominais. O corpus usa construções curtas em português. Inclui como controle negativo uma flexão verbal que a gramática desconhece. |
| 57 | Uma mesma análise pode sustentar diferentes apresentações sem mudar o estado lógico. | Os três formatos preservaram o estado nos sete casos. Um teste separado verificou a marcação de interpretação condicional. A geração textual usa formas fixas. |
| 58 | Grupos de disjunção permitem localizar lacunas e propor rotas mínimas de confirmação. | As rotas coincidiram com a referência em sete casos, incluindo um ramo que exigiria confirmar simultaneamente uma proposição e sua negação. O diagnóstico não atribui probabilidade, custo de coleta ou valor externo de verdade. |
| 59 | Um ajuste escolhido no treino e aprovado na validação pode elevar a relevância sem mudanças permanentes. | A configuração de três rodadas elevou o F1 médio de 0,8 para 1,0 nos três casos retidos. Reverter restaurou 0,8. O controle de validação com alvos mais rasos rejeitou a alteração. As três partições usam cadeias estruturalmente idênticas com nós distintos. |
| 60 | Semântica, seleção, resposta e diagnóstico podem compartilhar a mesma fotografia SQLite com RAM limitada. | Todos os modos devolveram os quatro valores lógicos esperados nos três tamanhos. O caminho experimental encerrou a consulta de um milhão de conceitos com 16,96 MiB de pico de RSS. O contexto associativo passou a depender da vizinhança e do orçamento da pergunta. |

Consulte os [resultados semânticos brutos](resultados-semantica.json) e o [diário técnico](DIARIO.md).

## Medições de escala

Cada tamanho usou um único banco SQLite em disco com IDs consecutivos, quatro arestas dirigidas de ativação por conceito e um fato adicional de posse. As arestas seguem deslocamentos circulares determinísticos. O ensaio fez a mesma pergunta composta com quatro proposições e duas rodadas de ativação em todos os modos. Cada par de modo e tamanho executou em um processo próprio, com uma consulta inicial e 11 consultas aquecidas. A preparação do banco ficou fora dos processos medidos. A medição inicial inclui trabalho de primeira consulta, sem limpeza explícita do cache de páginas do sistema operacional. O agendamento e o cache do SO podem influenciar a comparação.

Linux x86-64, Intel Xeon Platinum 8370C, Python 3.12.14 e SQLite 3.53.1. A latência usa `perf_counter_ns`. O pico do processo usa `getrusage(RUSAGE_SELF).ru_maxrss` em MiB no Linux. Os valores abaixo foram arredondados para apresentação.

| Conceitos | Caminho | Primeira consulta (ms) | Mediana aquecida (ms) | Pico RSS (MiB) |
| ---: | --- | ---: | ---: | ---: |
| 1.000 | v60 esparso | 1,490 | 0,410 | 14,75 |
| 1.000 | v50 OpenMP, 1 trabalhador | 11,799 | 0,659 | 15,13 |
| 1.000 | v50 OpenMP, 4 trabalhadores | 9,918 | 1,289 | 15,12 |
| 100.000 | v60 esparso | 1,146 | 0,772 | 16,88 |
| 100.000 | v50 OpenMP, 1 trabalhador | 762,810 | 4,916 | 20,63 |
| 100.000 | v50 OpenMP, 4 trabalhadores | 759,600 | 5,538 | 20,63 |
| 1.000.000 | v60 esparso | 1,433 | 0,520 | 16,96 |
| 1.000.000 | v50 OpenMP, 1 trabalhador | 7.972,098 | 34,998 | 37,75 |
| 1.000.000 | v50 OpenMP, 4 trabalhadores | 9.733,229 | 34,137 | 37,75 |

Na escala máxima, o snapshot compacto da v50 usou 20.250.004 bytes de payload, cerca de 19,31 MiB, além de Python, SQLite, buffers e demais estruturas do processo. O caminho esparso evita alocar esse snapshot ao ler a vizinhança via índices. “Capacidade por bit” foi tratada como conservar as quatro decisões lógicas enquanto se reduz o RSS. O ensaio não quantifica capacidade cognitiva geral por bit.

A diferença de aproximadamente 65,6 vezes na mediana aquecida compara caminhos com a mesma saída lógica e saídas associativas diferentes. A v50 pode acumular ativação de sessão e classifica nós sobre o grafo completo. A v60 seleciona arestas locais sem acumular ativação entre consultas. O novo laço esparso é serial no Python e usa a mesma fotografia de ativação para todas as contribuições de uma rodada. A execução paralela efetiva fica disponível pelo motor legado. Com quatro trabalhadores, a melhora aquecida em um milhão de conceitos foi de aproximadamente 2,5% em relação a um trabalhador. Nos dois tamanhos menores, quatro trabalhadores foram mais lentos. Uma única execução por configuração e uma única topologia limitam qualquer generalização de escalabilidade. Consulte os [dados brutos de latência, RSS e contexto](resultados-escala.json).

## Reprodução e API

Na raiz do clone, o código usa Python 3.10+ e SQLite da biblioteca padrão. O motor opcional C usa GCC/OpenMP. A interface experimental funciona sem LLM, GPU, rede ou geração autorregressiva. Windows e Android não foram testados. O núcleo Python evita APIs Unix específicas. O ensaio de escala usa `resource` e `/proc/cpuinfo` no Linux.

```sh
python -B -S -m unittest discover
gcc -O3 -fopenmp -shared -fPIC paralelo270.c -o paralelo270.so
python -B -S experimental/medir_escala.py ./paralelo270.so
python -B -S experimental/avaliar_semantica.py
python -B -S teia600.py
```

Na interface, `:contextual manual|A bomba influencia o tanque. Ela possui a válvula.` registra duas alegações do manual. `:pesquisa bomba possui válvula?` retorna a avaliação, o diagnóstico e as evidências associativas. Os comandos anteriores passam por `ciclo`. Para opções nativas da CLI legada, use `teia500.py`.

| Versão | Método Python em `teia600.Teia` |
| --- | --- |
| 51 | `selecionar_evidencias(sementes)` |
| 52 | `induzir_conectores(texto, fonte)`, produz um léxico de propostas para inspeção |
| 53 | `formar_conceitos(suporte=2)` |
| 54 | `contrafactual(regras, observacoes, intervencoes)` |
| 55 | `transferir_conhecimento(origem, destino, ancoras=..., transferiveis=...)` |
| 56 | `interpretar_texto(texto)` ou `aprender_texto_contextual(texto, fonte)` |
| 57 | `comunicar(avaliacao, formato='breve')` |
| 58 | `autoavaliar(avaliacao)` |
| 59 | `ajustar_selecao(treino, validacao)` e `reverter_ajuste()` |
| 60 | `pesquisar(pergunta, formato='detalhado')` |

Os ensaios de qualidade usam dados pequenos e elaborados pelo projeto. Eles verificam hipóteses específicas, sem estimar desempenho em textos livres, grafos reais, bases modificadas concorrentemente ou dispositivos móveis. Alegações, propostas semânticas e resultados contrafactuais preservam seus respectivos estatutos. A promoção para fato continua exigindo ensino explícito.
