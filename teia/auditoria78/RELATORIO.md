# v78 — cobertura marginal de exceções

Portões aprovados. Em entregas e coleções, a seleção escolheu os dois mecanismos esperados e descartou o alias redundante. FP caíram de 16 para 4 por domínio, redução de 75%, com 32/32 positivos preservados. Os quatro erros por estrato não tinham marcador. O p95 foi 0,200 e 0,179 ms com 8.192 observações, frente a 0,141 e 0,183 ms na v76 com ajuste unitário. Ajuste mediano abaixo de 1 ms na v78. O banco manteve 888.832 B. RSS mediano ficou abaixo de 20 MiB.

Protocolo `003139f8615b66bd47220c31e51260ebdfc7757e`, candidato `e26366635925c52cd4302822a703732ef17bf0ee`, avaliação em fase distinta e revisão por outro agente em contexto compartilhado. 120 decisões retidas e 1.548 verificações de escala de ambas as políticas coincidiram com o replay. A alteração predefinida na v75 preserva o ajuste unitário. GCC/OpenMP: 271 aprovados. Python puro: 265 aprovados e seis skips esperados. API opt-in.

Reproduza com `python -B -S auditoria78/avaliar.py` e `PYTHONPATH=. python -B -S auditoria78/revisao_separada.py`. [Dados](bruto.json).
