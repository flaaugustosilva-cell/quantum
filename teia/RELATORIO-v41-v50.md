# QUANTUM Teia Cognitiva — v41.0 a v50.0

**Data:** 19/12/2026  
**Base:** QUANTUM Teia v40.0 preservada no pacote cumulativo.  
**Propósito:** diminuir custos de memória e processamento, aproximar raciocínio relacional simultâneo, aprendizagem e comunicação, sem substituir o protótipo por um LLM.

## 1. Síntese

O avanço principal não foi apenas adicionar comandos. A v45 substitui a avaliação repetida de hipóteses por consultas independentes ao SQLite por uma única amostra relacional, convertida em máscaras de bits; um motor opcional em C/OpenMP calcula regras concorrentes em paralelo sobre essa mesma amostra. A v49 evita propagação repetida para cada proposição de uma pergunta composta: avalia as proposições sob uma fotografia de leitura e ativa a união dos conceitos relevantes.

No caso sintético de quatro proposições sobre 100 mil conceitos e 400 mil relações, a consulta integrada já carregada foi de **941,17 ms na v40 (Python) para 228,68 ms na v50 (Python)** e **1,74 ms na v50 com motor C/OpenMP**. O caso de 1 milhão de conceitos e 4 milhões de relações registrou **15,61 ms de mediana por consulta já carregada**, com **37,25 MiB de pico RSS do processo**. O carregamento inicial da fotografia desse último caso custou aproximadamente 4,29 s, não 15,61 ms.

Esses resultados são específicos da tarefa e do ambiente de teste. A memória total do conhecimento não é dois bits por conceito: dois bits representam o estado de ativação; os rótulos, as arestas e os dados persistentes têm custos adicionais.

## 2. Comparação dos incrementos

| Versão | Resultado implementado | Limite / condição |
|---|---|---|
| 41 | Memória persistente de exemplos linguísticos; dicionário de lexemas com IDs inteiros e pares sem duplicação | 128 conectores, 32 exemplos por relação; não migra exemplos antigos exclusivamente voláteis |
| 42 | Aprender conector de um par de conceitos com uma única relação positiva explicitamente registrada | Supervisão indireta, não aprendizagem irrestrita de texto; exige exemplos diversos |
| 43 | Hierarquia de perfis observados por inclusão estrita de conjuntos de características, com arestas imediatas | Agrupamento depende de perfis exatos e observados; não prova classes universais |
| 44 | Quantificar padrões relacionais entre conjuntos de entidades, distinguindo positivo, negativo, conflito e ausente | Grupos fornecidos pelo usuário/API; sem descoberta causal ou imputação de ausentes |
| 45 | Amostra única e bitsets para até oito hipóteses; cálculo independente de regras em OpenMP opcional | Busca de uma ou duas características; união de exemplos limitada; extração SQLite sequencial |
| 46 | Plano auditável de resposta: consultar, se necessário avaliar hipótese, indicar evidência faltante | Planejamento de consulta, não planejamento autônomo de ações no PC/celular |
| 47 | Registro explícito de previsões e revisão segundo novas alegações, com detecção de contraexemplo e conflito | Estado local persistente limitado, não autoaperfeiçoamento de código nem verificação externa |
| 48 | Gramática de conjunção/disjunção e interpretação aprendida condicional | Até oito proposições completas; não entende linguagem aberta, quantificadores ou anáforas |
| 49 | Fotografia única de leitura, sementes coletivas, cache invalidado e busca esparsa no estado de saída | Mudança deliberada no cálculo associativo; a verdade simbólica permanece separada |
| 50 | Entrada única, comandos explícitos para hipóteses, previsões e revisão; testes, scripts e ensaios integrados | Avaliação por referência algorítmica independente; não é avaliação humana externa de linguagem ou inteligência geral |

## 3. Validação

- v40 histórica: 179 testes, 176 aprovados e 3 pulados sem compilação dos motores.
- v50: **205 testes descobertos, 205 aprovados, 0 falhas, 0 pulados** com as bibliotecas 260, 270 e 450 compiladas e configuradas. Sem motores opcionais, **199 aprovados, 6 pulados, 0 falhas**.
- 26 novos métodos de teste verificam persistência após reinício, conflito linguístico, supervisão indireta, grupos hierárquicos, contagens relacionais, indução conjunta, planos, revisão, recusa de negacão coordenada, lógica trivalente, cache, permutação de conjunções, concorrência externa e equivalência C/Python.
- `avaliar500.py` gerou 150 cenários sintéticos por semente fixa, com quatro alvos por cenário (600 avaliações), entidades novas separadas dos exemplos, propriedades conflitantes/ausentes e estruturas positivas e negativas. Uma referência **separada, implementada por enumeração direta de entidades e regras** comparou sinal, antecedentes, totais, positivos, negativos e conflitos. **150/150 cenários coincidiram integralmente** tanto na implementação Python quanto com C/OpenMP. Isto é equivalência algorítmica, não uma taxa de acerto da IA em linguagem natural.
- Os cenários foram elaborados no mesmo ciclo; não são uma avaliação cega por terceiro nem corpus independente de português. O marco v50 de avaliação independente da arquitetura foi parcialmente atendido pela referência separada, mas **continua aberto como avaliação externa**.

Ambiente: Linux x86-64, Python 3.12.16, GCC 14.2, OpenMP; disponibilidade reportada de 9 processadores lógicos. Benchmarks usam Python -S, não o notebook ou Android do usuário. Não há medida de energia.

## 4. Memória linguística persistente (v41)

Ensaio isolado de armazenamento SQLite: 4.096 exemplos (128 conectores × 32 pares), mesmos registros, esquemas equivalentes, banco compactado por VACUUM.

| Representação | Arquivo SQLite |
|---|---:|
| Rótulos textuais repetidos | 241.664 bytes |
| Léxico internado + IDs inteiros | 65.536 bytes |
| Redução neste ensaio | 72,9% |

Essa comparação isola o armazenamento dos exemplos linguísticos; não é uma comparação direta com a RAM da v40, que guardava equivalências em um dicionário de sessão, nem mede o banco completo. A base de fatos e alegações histórica continua compatível, sem migração geral da tabela de alegações para IDs. Os novos exemplos persistem em arquivo SQLite e são limitados; o índice de relação é versionado no código e precisará de migração se o vocabulário canônico mudar.

## 5. Hipóteses simultâneas (v45)

### Representação

Cada entidade de treino ocupa uma posição numérica. Uma característica positiva é um conjunto de bits. Para um atributo candidato existem três máscaras (positivo, negativo, conflito), e a ausência é implícita. A conjunção de duas características é a interseção bit a bit. Para o conjunto de entidades que satisfaz os antecedentes, contamos presença, negação e conflito mediante popcount.

O C/OpenMP dispõe as tarefas por combinação de alvo e regra: cada thread lê as mesmas máscaras imutáveis e escreve uma saída exclusiva. No Python, o inteiro arbitrário e bit_count fornecem uma referência sem bibliotecas. A seleção dos exemplos, a preparação dos bitsets e a decisão final sobre cobertura e contradição ainda são executadas sequencialmente. O limite da v45 é mais conservador que o da v25 (união dos exemplos), e a API pode abster-se mais cedo por limite de orçamento.

### Medição integrada: 512 entidades, 8 características e 8 alvos

Carga idêntica; mediana de 3 amostras após aquecimento. Para a base v40, 8 chamadas ao método de indução v25 com orçamento de 20M instruções por chamada; na v50, uma coleta com orçamento de 20M instruções. O resultado completo (incluindo regras e contagens) coincidiu.

| Implementação | Mediana | Pico RSS |
|---|---:|---:|
| v40 Python | 110,30 ms | 14,75 MiB |
| v50 Python | 15,91 ms | 15,00 MiB |
| v50 C/OpenMP (4 threads) | 13,86 ms | 15,38 MiB |

Ganho de aproximadamente **6,93×** com o método novo em Python; **7,96×** com C/OpenMP em comparação com o método histórico. Os picos RSS são próximos e não mostram economia de RAM neste caso específico. Nenhuma regra foi promovida a fato.

### Medição isolada das máscaras

16.384 entidades, 16 características, 8 alvos e 136 regras (1.088 combinações de tarefas), mediana de 11 amostras após aquecimento. Inclui conversão das máscaras e carregamento da biblioteca, sem SQLite.

| Motor | Tempo |
|---|---:|
| Python bit_count | 2,283 ms |
| C, 1 thread | 2,416 ms |
| C, 4 threads | 0,940 ms |

C com quatro threads foi **2,57×** mais rápido que C com uma thread e **2,43×** que Python neste caso. O C sequencial não foi superior ao Python isolado. Por isso conservamos o Python como padrão sem configuração obrigatória do compilador. Isso não demonstra que todos os processos cognitivos sejam simultâneos: o trabalho paralelizado é identificável e restrito.

## 6. Consulta integrada e consumo (v49–50)

O núcleo v27 usa duas unidades binárias por estado de ativação e arestas esparsas compactas. Antes, a v40 executava o raciocínio e a propagação separadamente por oração. Agora, a v50 resolve todas as proposições em uma transação de leitura e faz uma propagação coletiva de sementes, com busca de saídas ignorando bytes de ativação nulos. O cache é guardado somente após a consulta; mudanças do banco invalidam-no. O teste concorrente em WAL verifica que uma escrita externa durante a leitura leva à recusa do resultado e limpeza do cache.

Medição: quatro proposições completas sobre uma rede de topologia sintética, com quatro relações de influência/inibição por nó. Cada processo mede o início (base já gerada, mas fotografia ainda não construída) e mediana de 5 consultas após a primeira. Todas as proposições da pergunta são fatos registrados na base, e o estado lógico é confirmado. A v40 e v50 diferem intencionalmente na ativação associativa: a v40 propaga duas rodadas por oração; a v50 propaga duas rodadas para todas as sementes combinadas. Portanto não se alega equivalência bit a bit desses estados nem uma comparação de exatamente o mesmo número de rodadas; a comparação é da experiência de consulta composta.

| Escala | Motor | Primeira consulta | Mediana quente | Pico RSS |
|---|---|---:|---:|---:|
| 100 mil conceitos / 400 mil arestas | v40 Python | 1,342 s | 941,17 ms | 20,00 MiB |
| 100 mil / 400 mil | v50 Python | 0,632 s | 228,68 ms | 19,97 MiB |
| 100 mil / 400 mil | v50 C4 | 0,411 s | 1,74 ms | 20,10 MiB |
| 1 milhão / 4 milhões | v50 C4 | 4,289 s | 15,61 ms | 37,25 MiB |

No caso de 100 mil nós, a v50 Python reduz a latência quente por consulta em cerca de 75,7% (4,12×); o motor nativo v50 é aproximadamente 131× mais rápido que a própria v50 Python nessa carga. A medição de 1M inclui a composição das respostas e seleção das associações, não só o cálculo da rodada. Não medimos v40 com 1M neste ciclo. Na escala maior, não atingimos o alvo de 32 MiB de RAM total. O pico RSS inclui bibliotecas, SQLite, alocadores e fotografia; a base em disco, gerada antes da consulta, tem seu próprio custo.

## 7. O que é aprendizagem aqui?

- A memória registra exemplos linguísticos e deriva uma equivalência somente se houver diversidade e ausência de relações concorrentes; ainda pode errar por coincidência semântica ou contexto.
- Modelos de propriedades são construídos computacionalmente a partir de alegações. São hipóteses sujeitas a lacunas, vieses e erros de fonte. Não são conhecimento causal.
- Uma previsão registrada pode tornar-se compatível, receber contraexemplo ou ficar conflitante quando chegam novos relatos. Isso ajuda a auditar o processo, mas não demonstra autoaperfeiçoamento autônomo: a revisão é explícita, e o programa não altera seu código nem corrige fatos automaticamente.
- Uma pergunta interpretada por equivalência aprendida recebe resposta condicional. A gramática nova dá precedência a conjunção antes da disjunção e distingue as proposições. Não há decodificação autorregressiva de tokens, mas há análise textual e composição por regras. A linguagem livre continua uma meta aberta.
- Planejamento é uma recomendação de próximos passos internos de evidência. Não usa ferramentas, credenciais, arquivos do usuário ou automações externas.

## 8. Situação das metas

| Meta | Estado |
|---|---|
| Grafo esparso, dois bits de ativação por nó | Demonstrado até 1M conceitos, 4M relações no ensaio de ativação |
| Memória semântica persistente | Implementada para exemplos linguísticos e previsões; ativação continua de sessão |
| Execução física paralela | Demonstrada no motor de ativação e contagem de regras |
| Compartilhamento de trabalho e menor latência | Demonstrado em cargas sintéticas integradas |
| Consulta estruturada <10 µs | Demonstração histórica v22, não repetida neste ciclo; distinto de consulta composta |
| Pico global <32 MiB com 1M / 4M | **Não atingido** (37,25 MiB medidos) |
| Aprender por textos naturais sem supervisão | Parcial: gramática controlada e exemplos com supervisão indireta |
| Compreender e comunicar livremente | Não demonstrado |
| Raciocínio inteiramente paralelo | Parcial: ativação/contagens paralelas; leitura e dedução simbólica sequenciais |
| Autoaperfeiçoamento | Não demonstrado; revisão explícita de previsões apenas |
| Validação independente e domínio aberto | Referência algorítmica separada implementada; corpus externo e problemas reais ainda pendentes |
| Integração ao QUANTUM principal / Windows/Android | Não realizada; nenhum código principal, permissão ou guardião modificado |

Decisões técnicas tomadas sem solicitar aprovação: manter compatibilidade dos módulos anteriores, não fazer migração destrutiva de memória, limitar regras e tamanhos de amostra para prevenção de consumo excessivo, não usar LLM como dependência, optar por C apenas explicitamente e manter fatos/alegações/hipóteses separados. A v50 recusa listas com negação de escopo ambíguo que versões antigas podiam aceitar. As novas APIs foram implementadas no protótipo separado, não no agente principal.

Próximos marcos devem ser medidos por critérios científicos, não por incrementar versões artificialmente: reduzir pico de RAM em escala 1M sem perder equivalência; incorporar seleção auditável de provas ao núcleo paralelo; avaliar textos reais com anotação independente e controles de domínio; testar generalização e previsão fora da amostra, com abstinência calibrada; validar execução no notebook Windows e Android. Nenhum resultado permite afirmar cognição humana em um bit ou inteligência geral.

## 9. Entrega e reprodução

O ZIP cumulativo preserva arquivos anteriores e acrescenta os módulos teia410–teia500, motor paralelo450, testes, scripts, logs e JSONs de resultado. Instruções em LEIA-ME-v50.md. As bibliotecas nativas compiladas e as bases sintéticas grandes não foram incluídas. Resultados de benchmark são reproduzíveis pelo usuário em Linux e representam apenas a carga local testada.
