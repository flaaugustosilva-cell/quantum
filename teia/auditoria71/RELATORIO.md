# v71 — triagem inicial para CSR nativo

**Portões técnico e científico aprovados no escopo pré-registrado.** No grafo disperso, a v71 reduziu o p50 de 114,655 ms da v68 para 31,674 ms (−72,4%). O CSR nativo direto obteve 31,619 ms. No grafo local, o p50 subiu 11,8%, dentro do limite de 20%. O RSS ficou abaixo de 1,25× da v68 nos três estratos. No controle de hub, o custo permaneceu 5,03 vezes o do CSR direto. A nova política está disponível pela API opt-in `teia710.Teia.preparar_lote_triado`.

Protocolo publicado em `14fe1ad58afed75e8205b0c65e64c49e2c2cb304`. Candidato congelado em `351473a443f2f9a6b829d43acdf659a7c3608502`. A avaliação formal foi executada pelo coordenador em fase separada. Outro agente, com contexto compartilhado, executou controles próprios cobrindo os dois limites de atividade, a distribuição dos IDs entre bytes, ordem de contextos, quatro trabalhadores e validação de entrada.

Os 2.304 controles formais pequenos e as 3.888 comparações em escala passaram byte a byte. As primeiras saídas de escala (432 estados, incluídos nas 3.888 comparações) também foram verificadas com oráculo de arestas planas. Os 27 processos concluíram. As 135 fontes anteriores foram preservadas na árvore Git. GCC/OpenMP aprovou 260 testes. Python puro aprovou 254, com seis skips esperados.

## Desempenho

Medianas de construção, primeira chamada, CPU/parede e RSS entre três processos. Cada p50/p95 aquecido agrega 24 lotes por política e estrato. Cada lote tem 16 contextos e oito rodadas. A construção inclui índices e biblioteca. A consulta foi medida depois da reinjeção de sementes e antes da comparação com o oráculo. O RSS inclui o processo, a carga gerada, os índices e estados retidos. Quota cgroup de duas CPUs, um trabalhador por política, Linux x86-64, Python 3.12.14 e GCC 14.2.0.

| Estrato | Política | Construção ms | Frio ms | p50 ms | p95 ms | CPU/parede | RSS MiB |
|---|---|---:|---:|---:|---:|---:|---:|
| local | v68 | 41.783 | 1.173 | 1.185 | 1.456 | 1.000 | 24.25 |
| local | csr | 96.542 | 6.069 | 5.924 | 7.446 | 1.000 | 24.38 |
| local | v71 | 48.273 | 1.317 | 1.325 | 2.538 | 1.000 | 24.25 |
| disperso | v68 | 271.484 | 163.645 | 114.655 | 137.418 | 1.000 | 48.57 |
| disperso | csr | 302.781 | 33.817 | 31.619 | 37.388 | 0.999 | 48.00 |
| disperso | v71 | 245.978 | 33.070 | 31.674 | 37.543 | 1.000 | 48.00 |
| hub | v68 | 25.151 | 24.642 | 20.939 | 27.240 | 1.000 | 20.99 |
| hub | csr | 22.799 | 4.482 | 4.092 | 6.494 | 1.000 | 20.50 |
| hub | v71 | 23.381 | 22.832 | 20.584 | 29.873 | 1.000 | 20.99 |

O payload CSR, com um estado e sem o índice Python de saída, foi 223.249 B no local (8.193 nós, 24.576 arestas), 642.065 B no disperso (12.289 nós, 98.304 arestas) e 172.724 B no hub (8.193 nós, 14.471 arestas).

O p95 local subiu de 1,456 para 2,538 ms (+74,2%), fora da métrica decisória pré-registrada. Com 24 lotes aquecidos por grupo, esse percentil descreve a cauda observada. A contagem de bytes ocupados é um limite inferior do número de nós ativos e varia com a ordem dos IDs. Uma semente isolada num hub de alto grau pode permanecer abaixo do limiar, mesmo quando o CSR direto é muito mais rápido. Os resultados cobrem as topologias sintéticas e o modo de um trabalhador. Os controles com quatro trabalhadores medem equivalência funcional.

## Reprodução

Na raiz, com as bibliotecas compiladas pelos comandos da [auditoria68](../auditoria68/RELATORIO.md):

```sh
python -B -S auditoria71/avaliar.py
python -B -S auditoria71/avaliar.py --resumir
python -B -S -m unittest discover -q
TEIA_NATIVE="$PWD/build/paralelo260.so" TEIA_NATIVE27="$PWD/build/paralelo270.so" TEIA29_LIB="$PWD/build/paralelo270.so" TEIA_NATIVE45="$PWD/build/paralelo450.so" OMP_NUM_THREADS=2 python -B -S -m unittest discover -q
PYTHONPATH=. python -B -S auditoria71/revisao_separada.py
```

[Protocolo](PROTOCOLO.md) e [dados brutos](bruto.json).
