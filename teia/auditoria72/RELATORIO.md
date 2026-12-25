# v72 — triagem por grau

Portão técnico aprovado. O marco composto não foi atingido. O p50 caiu 92,7% no bipartido e 7,1% no realimentado, ante exigência de 50% em ambos. A v72 ficou dentro de 1,25× do CSR direto nos dois. O realimentado teve forte redução na primeira chamada (142,849 → 13,127 ms), mas a v71 já migrava a CSR nos lotes aquecidos. O p95 da v72 no realimentado foi 35,427 ms contra 12,321 ms da v71. Os limites de p50 local/disperso e RSS foram cumpridos. A nova API permanece opt-in.

Protocolo `15fd8a85f10bb123fbbb7c9650ff7607b37ec6a6`, candidato `80de61d47385d91d44dde1879e0b3d8b35d77b9d`. A avaliação formal ocorreu em fase separada, com revisão adicional por outro agente em contexto compartilhado. Passaram 3.072 comparações pequenas e 5.184 em escala. As 576 primeiras saídas verificadas pelo oráculo plano já estão incluídas nas comparações em escala. Os 36 processos concluíram. Foram preservadas as 137 fontes Python/C anteriores. GCC/OpenMP: 261 testes aprovados. Python puro: 255 aprovados e seis skips esperados.

## Medições

p50/p95 agregam 24 lotes aquecidos por política e estrato. RSS inclui o processo e objetos Python, reservas do benchmark e os índices. CPU e parede medem propagação com um trabalhador. As máscaras adicionais ocuparam uma entrada no bipartido e quatro no realimentado. CSR, incluindo um estado: 221.129 B no bipartido, 334.380 B no realimentado, 264.209 B no local e 764.945 B no disperso. A triagem observa a atividade inicial. Hubs ativados durante a propagação permanecem sujeitos à política anterior.

| Estrato | Política | Construção ms | Frio ms | p50 ms | p95 ms | CPU/parede | RSS MiB |
|---|---|---:|---:|---:|---:|---:|---:|
| bipartido | v71 | 41.154 | 97.517 | 104.165 | 117.284 | 0.999 | 23.16 |
| bipartido | csr | 35.189 | 8.537 | 7.352 | 9.170 | 1.000 | 22.91 |
| bipartido | v72 | 36.311 | 7.177 | 7.628 | 12.539 | 1.000 | 22.91 |
| realimentado | v71 | 70.379 | 142.849 | 9.252 | 12.321 | 1.000 | 27.41 |
| realimentado | csr | 80.405 | 12.513 | 9.070 | 11.133 | 1.000 | 27.41 |
| realimentado | v72 | 74.794 | 13.127 | 8.595 | 35.427 | 1.000 | 27.41 |
| local | v71 | 73.671 | 1.747 | 1.887 | 2.365 | 1.000 | 26.38 |
| local | csr | 52.865 | 6.233 | 6.192 | 6.567 | 0.998 | 26.50 |
| local | v72 | 61.499 | 1.776 | 1.976 | 2.213 | 1.000 | 26.38 |
| disperso | v71 | 353.016 | 37.328 | 35.476 | 40.727 | 1.000 | 54.12 |
| disperso | csr | 333.325 | 36.666 | 34.912 | 39.938 | 0.998 | 54.12 |
| disperso | v72 | 334.959 | 37.027 | 35.342 | 47.275 | 1.000 | 54.12 |

Mesmo ambiente e bibliotecas da [v71](../auditoria71/RELATORIO.md). Reproduza com `python -B -S auditoria72/avaliar.py` e `python -B -S auditoria72/avaliar.py --resumir`. Controle separado com `PYTHONPATH=. python -B -S auditoria72/revisao_separada.py`. [Dados brutos](bruto.json).
