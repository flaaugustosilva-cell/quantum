# v83 — cache de fotografias invalidado por geração

Portões aprovados. O p50 caiu de 10,032 para 0,314 ms com revisões locais e de 9,512 para 0,306 ms com escritor WAL, redução superior a 96% em ambos. O p95 cresceu de 15,712 para 17,128 ms e de 14,699 para 17,510 ms, pois invalidações ainda exigem reconstrução. RSS subiu cerca de 16%, abaixo do limite de 50%. Bytes em disco iguais. Foram comparadas 25.344 respostas sem divergência e o limite LRU permaneceu em quatro entradas.

Protocolo `f8737a7ca391ab919ca7ec7ae599ad0ee60f7b9e`, candidato `1ca151be0101492fa8c6b681ee810c06db409cb3`. Avaliação em fase separada e revisão por outro agente em contexto compartilhado, com corrida durante captura e commit entre leituras. Uma fotografia capturada durante mudança pode permanecer válida como leitura histórica da chamada, mas não é instalada no cache quando a mudança é detectada. Escritas em qualquer contexto invalidam todas as entradas. Preservadas 159 fontes. GCC/OpenMP 276 aprovados, Python puro 270 e seis skips.

Reproduza com `python -B -S auditoria83/avaliar.py` e `PYTHONPATH=. python -B -S auditoria83/revisao_separada.py`. [Dados](bruto.json).
