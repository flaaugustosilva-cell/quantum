# v97 — recuperação de processo

Portões aprovados. 24 processos de teste foram interrompidos em bancos temporários. Antes da confirmação, as duas operações conservaram estado anterior. Depois da confirmação, conservaram o novo estado e aceitaram retry idempotente. Os 12 controles WAL com leitor concorrente mantiveram a fotografia prévia até fechar a transação. Contagens, histórico e integrity_check conferiram. A interrupção foi do processo próprio e não simula falha de energia. Candidato avaliador `dc7c536`. GCC/OpenMP 285, Python 279 e seis skips. [Dados](bruto.json).
