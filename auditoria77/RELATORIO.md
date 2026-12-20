# v77 — leitura conservadora

Portões aprovados. Nos dois estratos, os 12 falsos positivos da política permissiva foram eliminados. A leitura conservadora manteve 32 positivos com contraprova do marcador, incluiu os oito caminhos alternativos verificáveis e se absteve em oito positivos sem marcador observado. Cobertura de aceitação por domínio: 52/68 → 32/68. Risco entre aceitas: 12/52 → 0/32. Revocação: 40/40 → 32/40. O novo modo é opt-in.

Protocolo `2d1fcf4a8eee5543fc63892f1373ec8405a44986`, candidato `67657ea0c97e9caa19f90ae28517c76dd90ff3a9`. A avaliação foi feita em fase separada. Outro agente em contexto compartilhado testou 16 combinações, os limites e a consistência de testemunhas durante uma revisão concorrente. O comportamento permissivo v76 foi preservado. A única alteração nos fontes existentes foi a extensão interna prevista na v76.

Em 8.192 observações e 384 consultas aquecidas por política e domínio, o p95 v77 ficou em 0,133 e 0,145 ms frente a 0,099 e 0,129 ms na v76. RSS mediano 19,38 MiB e bytes persistidos iguais por domínio. Suíte GCC/OpenMP 270 aprovados. Python puro 264 aprovados e seis skips esperados. Reproduza com `python -B -S auditoria77/avaliar.py` e `PYTHONPATH=. python -B -S auditoria77/revisao_separada.py`. [Dados](bruto.json).
