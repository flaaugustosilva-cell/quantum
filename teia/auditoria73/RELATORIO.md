# v73 — aquisições atômicas em lotes duráveis

**Marco de ganho significativo atingido.** Na carga de 32 aquisições mais leitura das chaves afetadas, o p50 caiu 95,1% em instalações e 93,8% em roteamento ante a v69. O p95 caiu 93,5% e 93,7%, respectivamente. Todos superaram o limiar de 70%. Os tamanhos do banco final e o RSS mediano foram iguais entre as versões em cada cenário. Nos lotes unitários, o sobrecusto p50 foi 7,1% e 17,2%, dentro do limite de 30%.

A opção `teia730.Teia.abrir_registro_em_lotes` reutiliza o formato SQLite v69. A chamada `observar_lote` confirma o lote inteiro ou reverte todas as observações e contagens. IDs repetidos com conteúdo idêntico não geram votos adicionais. Um ID reutilizado com conteúdo diferente invalida o lote inteiro. As aquisições do lote tornam-se visíveis juntas na confirmação. O tempo de reunir as entradas ficou fora da medição.

## Validação

Protocolo pré-registrado em `f114fc5ef730bfa3e19198b4a688e6a60682d4c2`. Candidato congelado em `8129997ab279d40ac745ca08c9a7dbc23afbcc83`. O coordenador executou a avaliação formal em fase separada. Outro agente, com contexto compartilhado, verificou rollback depois de uma primeira atualização de contagem, concorrência entre escritores com ID compartilhado e ida e volta v69→v73→v69. O controle repetiu uma revisão antiga depois da reativação e confirmou que ela não foi reaplicada.

Nos 24 processos houve 50.688 verificações de retorno de aquisição, 49.860 comparações de contagens contra o replay e 48 reaberturas do fluxo. Nenhuma divergência. Preservadas as 139 fontes Python/C de raiz da base. Suíte completa: GCC/OpenMP 263 aprovações e Python puro 257 aprovações com seis skips esperados.

## Desempenho

SQLite 3.53.1, modo de journal `delete`, `synchronous=FULL` nas duas políticas. Linux x86-64, Python 3.12.14 e GCC 14.2.0. Tempo de uma leitura de todas as chaves distintas do lote incluído. p50 e p95 agregam 381 lotes aquecidos por cenário e política. RSS e demais colunas representam medianas de três processos. O ganho mede a mudança da unidade de confirmação, mantendo a mesma configuração de durabilidade do SQLite. Falhas de escrita após alteração parcial foram simuladas via trigger. O ensaio não simulou perda física de energia.

| Estrato | Lote | Política | Criação ms | Frio ms | p50 ms | p95 ms | CPU/parede | RSS MiB | Banco B |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| instalacoes | 32 | v69 | 4.385 | 51.311 | 34.964 | 51.151 | 0.232 | 17.75 | 245760 |
| instalacoes | 32 | v73 | 4.815 | 1.707 | 1.698 | 3.340 | 0.391 | 17.75 | 245760 |
| instalacoes | 1 | v69 | 4.264 | 1.186 | 1.041 | 2.888 | 0.242 | 17.38 | 24576 |
| instalacoes | 1 | v73 | 4.269 | 1.673 | 1.116 | 2.901 | 0.230 | 17.38 | 24576 |
| roteamento | 32 | v69 | 4.787 | 40.471 | 25.988 | 38.448 | 0.238 | 17.38 | 172032 |
| roteamento | 32 | v73 | 8.075 | 4.126 | 1.599 | 2.407 | 0.387 | 17.38 | 172032 |
| roteamento | 1 | v69 | 5.762 | 1.148 | 0.846 | 1.277 | 0.247 | 17.00 | 24576 |
| roteamento | 1 | v73 | 4.379 | 1.323 | 0.992 | 1.549 | 0.246 | 17.00 | 24576 |

## Reprodução

Use as bibliotecas compiladas pelos comandos da [auditoria68](../auditoria68/RELATORIO.md).

```sh
python -B -S auditoria73/avaliar.py
python -B -S auditoria73/avaliar.py --resumir
PYTHONPATH=. python -B -S auditoria73/revisao_separada.py
python -B -S -m unittest discover -q
TEIA_NATIVE="$PWD/build/paralelo260.so" TEIA_NATIVE27="$PWD/build/paralelo270.so" TEIA29_LIB="$PWD/build/paralelo270.so" TEIA_NATIVE45="$PWD/build/paralelo450.so" OMP_NUM_THREADS=2 python -B -S -m unittest discover -q
```

[Protocolo](PROTOCOLO.md), [dados brutos](bruto.json) e [controle separado](revisao_separada.py). Para o ensaio anterior de propagação, veja [resultado v72](../auditoria72/RELATORIO.md).
