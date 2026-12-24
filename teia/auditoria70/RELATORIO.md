# v70 — avaliação integrada e consolidação do lote v66–v70

**Portões técnico e científico aprovados para a composição experimental.** Em 24 processos, 49.152 respostas coincidiram com os oráculos de proveniência, contagens e dinâmica, incluindo 12.288 respostas da API composta. A latência p50 da composição foi 12,9% maior que a dos componentes chamados em sequência no estrato local e 0,4% maior no hub, abaixo do limite de 25% em ambos. As quatro versões acertaram 192/192 consultas cada na tarefa comum sobre fatos verificados.

Protocolo publicado em `170d390c2684175b850f778e628866b61f3e84c9`. Candidato congelado em `47e2c701ac60484a6f45045171c55d1f36aeac1a`. O coordenador executou a avaliação formal separadamente da implementação. Outro agente, com contexto compartilhado, revisou o candidato congelado e confirmou snapshot consistente do apoio enquanto um segundo escritor confirmava uma aquisição, leitura sem mutação e rejeição de lotes acima do limite. Uma transação já aberta é preservada e o SQLite retorna erro ao tentar começar outra. A versão dos três componentes é escolhida pelo chamador. A garantia de snapshot vale para o registro SQLite em cada chamada.

## Carga combinada e ablações

O local usou 129 nós, 384 arestas e 224 alegações. O hub usou 257 nós, 577 arestas e 52 alegações. O conjunto temporal por processo teve 32 aquisições, 64 revisões, duas reaberturas e 128 lotes com 16 chaves. Um contexto desconhecido e ordem alternada testaram ausências e isolamento a cada lote. Os controles independentes foram calculados fora do trecho temporizado. O payload CSR com um estado foi 3.505 B e 6.038 B, respectivamente, sem contar o índice de saída em Python. O RSS inclui o processo e o oráculo. CPU/parede refere-se à chamada completa, com um trabalhador e sem instrumentação de ALU.

| Estrato | Política | Construção ms | Frio ms | p50 ms | p95 ms | CPU/parede | Atualizações ms | RSS MiB | Snapshot B | SQLite B |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| local | composta | 6.786 | 0.485 | 0.316 | 0.495 | 0.997 | 128.87 | 16.88 | 780 | 16384 |
| local | direta | 6.019 | 0.501 | 0.280 | 0.418 | 0.999 | 110.00 | 16.75 | 780 | 16384 |
| local | plano | 7.365 | 0.472 | 0.284 | 0.434 | 0.998 | 124.17 | 16.88 | 1179 | 16384 |
| local | csr | 7.008 | 6.003 | 6.074 | 8.456 | 0.999 | 123.56 | 16.88 | 780 | 16384 |
| hub | composta | 7.155 | 6.341 | 6.315 | 7.967 | 0.999 | 142.92 | 16.88 | 642 | 16384 |
| hub | direta | 7.645 | 5.883 | 6.291 | 9.490 | 1.000 | 130.89 | 16.88 | 642 | 16384 |
| hub | plano | 7.331 | 5.692 | 6.372 | 9.020 | 0.999 | 143.64 | 16.88 | 642 | 16384 |
| hub | csr | 7.124 | 12.411 | 11.161 | 15.990 | 0.999 | 115.83 | 16.88 | 642 | 16384 |

| API de consulta | Acertos | p50 µs |
|---|---:|---:|
| teia500 | 192/192 | 10.225 |
| teia600 | 192/192 | 10.361 |
| teia650 | 192/192 | 10.336 |
| teia700 | 192/192 | 10.300 |
| dicionario | 192/192 | 0.070 |

Por política e estrato, p50/p95 agregam 381 lotes aquecidos. Construção, primeira consulta, somatório das atualizações e RSS são medianas por processo. O custo total inclui preparação, persistência, consulta e reabertura, cronometradas separadamente. O replay de validação não integra as latências reportadas.

- O snapshot local em trie ocupou 780 B contra 1.179 B no plano, redução de 33,8%. No hub a seleção manteve a representação plana de 642 B.
- O CSR Python forçado foi mais lento que o caminho adaptativo na carga local e no hub. A comparação usa os mesmos índices em memória. O resultado se aplica aos grafos e à configuração Python do ensaio. A v68 observou desempenho diferente na malha maior com CSR nativo.
- Última observação ocultou 960 conflitos em cada sessão e retornou sinal negativo em outros 960 casos em que a revisão tinha desativado esse sinal. A composição preservou os 1.920 estados afetados e as 128 ausências por sessão. Os controles com escritor concorrente cobrem consistência da leitura do registro.
- A consulta comum fez três passagens de 64 perguntas por versão, com 16 sinais positivos, 16 negativos e 32 ausências por passagem. A tabela mede apenas a consulta textual compartilhada. O dicionário é referência para consulta exata com a pergunta já preparada como chave.

## Balanço do lote

| Versão | Evidência | Limite medido |
|---|---|---|
| [66](../auditoria66/RELATORIO.md) | Revisão causal elevou F1 de 0,222 a 0,594 e baixou Brier de 0,232 a 0,183 no ensaio pareado. | FP subiram de 5 a 10 e ECE de 0,118 a 0,130. Hipóteses omitidas e confiabilidade errada ainda induzem erro. |
| [67](../auditoria67/RELATORIO.md) | Fidelidade de 100% no snapshot. Redução de 38,86% aninhada e 3,64% parcial ante formato plano. | Falhou o limiar composto e zlib plano produziu menos bytes nos dois estratos. |
| [68](../auditoria68/RELATORIO.md) | Propagação exata e CPU/parede de 1,893 na estrela com quatro trabalhadores solicitados. | Ganho de 9,2% na estrela, abaixo de 20%, e regressão de 3,17× na malha frente ao CSR nativo sequencial. |
| [69](../auditoria69/RELATORIO.md) | 1.358 consultas exatas, 64 conflitos detectados, 576 retenções e recuperação persistente. | Escrita durável mais consulta foi 9,45× mais lenta que o replay em memória no quarto final. |
| [70](RELATORIO.md) | Composição opt-in exata, controles de snapshot e sobrecusto dentro do protocolo. | Cargas sintéticas pequenas, cada estado fornecido explicitamente e cada revisão acionada pelo chamador. |

O lote deixa questões testáveis sobre custo de durabilidade, seleção de kernel nativo fora dos estratos já medidos e revisão quando fontes têm confiabilidade incerta. A decisão experimental da v70 cobre a composição e não altera a classificação científica da v67, v68 ou v69. Nenhum ensaio do lote estabelece generalização para linguagem aberta ou aprendizagem causal em domínio real.

## Reprodução

Linux x86-64, AMD EPYC 9V74, Python 3.12.14, SQLite 3.53.1 e GCC 14.2.0. Compile as três bibliotecas com os comandos da [auditoria68](../auditoria68/RELATORIO.md). As 133 fontes Python/C de raiz anteriores foram preservadas por comparação da árvore Git. A suíte coletou 258 testes. Em Python puro passaram 252 com seis skips esperados. Em GCC/OpenMP passaram 258.

```sh
python -B -S -m unittest discover -q
TEIA_NATIVE="$PWD/build/paralelo260.so" TEIA_NATIVE27="$PWD/build/paralelo270.so" TEIA29_LIB="$PWD/build/paralelo270.so" TEIA_NATIVE45="$PWD/build/paralelo450.so" OMP_NUM_THREADS=2 python -B -S -m unittest discover -q
PYTHONPATH=. python -B -S auditoria70/revisao_separada.py
python -B -S auditoria70/avaliar.py
python -B -S auditoria70/resumir.py
```

[Dados brutos](bruto.json) e [protocolo](PROTOCOLO.md).
