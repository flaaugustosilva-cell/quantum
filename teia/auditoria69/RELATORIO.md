# v69 — aprendizagem incremental persistente

Portão técnico aprovado. Hipótese composta não confirmada. O registro foi fiel ao replay com revisões, mas o p50 do último quarto foi 9,45 vezes o do replay em memória. O resultado mantém a API opt-in. A comparação inclui o custo de gravar cada aquisição em transação durável. O replay em memória serve como referência de simplicidade e custo de CPU, com uma garantia de durabilidade diferente.

Protocolo publicado em `5aaffc5fb430a33d57d50c70c36feacaea121f40`. A revisão por outro agente identificou que a primeira candidata local `ffd30e7dae559190d488af3c76b33963b017d818` materializava a chave inteira antes de validar a aridade. Ela foi rejeitada no portão de entrada. A segunda candidata `d2154751aac2c5d4847bff694f15bc9315a2f89c` limita o consumo a cinco itens e rejeita strings usadas como chave. Os critérios foram preservados. As métricas se referem à segunda candidata, avaliada em fase separada pelo coordenador. Os controles escritos pelo avaliador foram reexecutados na segunda candidata e passaram com dois escritores, falha entre gravações e retry de revisão após reativação.

Em dois estratos, 1.358 consultas reproduziram as contagens e classificações do replay integral. Foram conservadas 576/576 consultas históricas elegíveis, detectados 64/64 conflitos ativos e ignorados 128/128 retries. Quatro reaberturas preservaram a equivalência. Última observação acertou 1.262/1.358 consultas (92,9%), com 64 conflitos mascarados e 32 erros adicionais de classificação associados a revisão. As matrizes por estrato estão nos dados brutos. Cada uma das seis execuções de escala retornou a mesma série de 4.096 contagens.

| Política | p50 último quarto | p95 último quarto | CPU/parede | RSS mediano | Bytes finais |
|---|---:|---:|---:|---:|---:|
| Incremental SQLite | 1.003,36 µs | 1.484,16 µs | 0,245 | 17,25 MiB | 204.800 |
| Replay em memória | 106,14 µs | 145,42 µs | 1,000 | 17,13 MiB | 228.539 (JSONL equivalente) |

O arquivo incremental ficou em 89,6% do JSONL equivalente, abaixo do limite de 8×. Os bytes do replay correspondem à serialização da mesma sequência, sem escrita durável incluída na medição. Pico RSS inclui o processo Python e dados da avaliação. A v66 tem uma tarefa causal distinta e fica como referência qualitativa para revisão. A v69 depende de IDs estáveis e revisão explícita. Registra sinais contraditórios sem resolver sua proveniência por inferência causal. Cada escritor usa sua conexão SQLite. Resultados sobre dados sintéticos de escala curta.

## Reprodução

Python 3.12.14, SQLite 3.53.1, GCC 14.2.0, Linux x86-64, AMD EPYC 9V74. Bibliotecas e variáveis de ambiente de [v68](../auditoria68/RELATORIO.md). A base de 131 fontes Python/C foi preservada. Python puro: 251 aprovações + seis skips esperados. GCC/OpenMP: 257 aprovações.

```sh
python -B -S -m unittest discover -q
TEIA_NATIVE="$PWD/build/paralelo260.so" TEIA_NATIVE27="$PWD/build/paralelo270.so" TEIA29_LIB="$PWD/build/paralelo270.so" TEIA_NATIVE45="$PWD/build/paralelo450.so" OMP_NUM_THREADS=2 python -B -S -m unittest discover -q
PYTHONPATH=. python -B -S auditoria69/revisao_separada.py
python -B -S auditoria69/avaliar.py
```

[Dados brutos](bruto.json).
