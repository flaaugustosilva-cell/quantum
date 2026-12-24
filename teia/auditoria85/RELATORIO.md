# v85 — perfil comparável de sessão durável

Portões aprovados após corrigir o avaliador. Lote com SQL reduziu a soma das escritas em 87,0% no perfil intermitente e 91,4% no frequente frente ao commit individual. O custo total mediano caiu de 269,1 para 227,5 ms e de 469,8 para 194,6 ms, respectivamente. As 36.864 respostas coincidiram com o oráculo. O journal e a sincronização foram iguais. Os bytes persistidos foram iguais entre políticas em cada cenário.

| Perfil | Política | Sessão ms | CPU ms | Escritas ms | p50 leitura ms | p95 leitura ms | RSS MiB | Banco B |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Intermitente | Individual + SQL | 269,1 | 170,8 | 71,0 | 1,499 | 2,122 | 18,12 | 569344 |
| Intermitente | Lote + SQL | 227,5 | 154,4 | 9,2 | 1,364 | 1,841 | 18,12 | 569344 |
| Intermitente | Lote + adaptativo | 211,0 | 153,9 | 7,5 | 0,836 | 9,563 | 21,07 | 569344 |
| Frequente | Individual + SQL | 469,8 | 190,0 | 296,6 | 0,261 | 2,136 | 18,12 | 598016 |
| Frequente | Lote + SQL | 194,6 | 118,8 | 25,5 | 0,232 | 1,798 | 18,12 | 598016 |
| Frequente | Lote + adaptativo | 183,2 | 112,6 | 29,3 | 0,337 | 1,801 | 18,12 | 598016 |

A v81 melhora filtragem de fronteiras inelegíveis. A v82 troca custo de construção e RAM por lotes aquecidos baratos. A v83 melhora p50 com cache e ainda reconstrói depois de revisão. A v84 limita reconstruções em escritas frequentes, com perda em sessão estável. Na v85, lote de aquisição melhorou o custo total em ambos os perfis. As cargas combinam topologia e frequência de escrita, então diferenças entre perfis não isolam esses fatores. A comparação científica é entre políticas dentro do mesmo perfil. O total soma trechos instrumentados de criação, escrita e leitura. Geração de dados, verificação e fechamento ficam fora.

Protocolo `2bb50b429e386ec6eb5ad1944a68a262f4295494`. Revisão separada identificou que o primeiro avaliador `1ed9ed5` mudava a frequência de escrita e apenas permutava a mesma topologia, desviando do protocolo. O candidato `874b31a7ca3c1dfd7ac7e6d2104d638463a4a282` corrigiu a carga frequente para usar 16 intermediários compartilhados por 256 chaves, frente a 256 intermediários separáveis na intermitente. Os dados deste relatório vêm da reexecução completa com critérios originais. A v85 não altera APIs. GCC/OpenMP 278 aprovados, Python puro 272 e seis skips. Reproduza com `python -B -S auditoria85/avaliar.py`. [Dados](bruto.json).
