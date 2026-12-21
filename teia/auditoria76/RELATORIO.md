# v76 — busca de prova alternativa

Portões aprovados. Nos dois estratos, a busca recuperou 24/24 provas alternativas, preservou 32/32 controles negativos e manteve 8/8 primeiras provas permitidas. A v75 se abstinha nos 48 casos recuperados. Os 128 casos compararam ambas as políticas contra replay independente. O limite, a retirada, a reativação e a consistência em presença de outro escritor também passaram. O 256º intermediário é elegível. Uma alternativa exclusivamente no 257º produz `limite`.

Protocolo `6176ef61adbdc9fb14f2879572dc5a21b0e358ca`, candidato `432aa2bd541897d5f99df828c3464155117431b4`. Avaliação em fase separada pelo coordenador e controles adicionais por outro agente com contexto compartilhado. Suíte: 269 aprovações GCC/OpenMP, 263 aprovações Python e seis skips esperados. As 145 fontes anteriores foram preservadas.

Com 8.192 observações e 192 caminhos, p95 0,461 ms na v76, abaixo de 5 ms, versus 0,293 ms na v75. O p50 foi de 0,111 para 0,326 ms, custo da busca que encontra a última alternativa. RSS mediano de 21,17 MiB e banco de 1.032.192 B na v76. A base v75 usa a mesma representação. A v76 ainda pode aceitar exceções sem marcador observado. Resultado experimental por API opt-in. Reproduzir com `python -B -S auditoria76/avaliar.py` e `PYTHONPATH=. python -B -S auditoria76/revisao_separada.py`. [Dados](bruto.json).
