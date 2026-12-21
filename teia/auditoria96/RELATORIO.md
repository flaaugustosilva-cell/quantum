# v96 — compatibilidade

Portões aprovados. Foram reabertos 12 bancos de artefatos reais da v69 e v73, cobrindo delete, WAL e truncate, com e sem escrita atual. Após substituição atômica, versões antigas leram os contadores, a proveniência e o ID de revisão esperados. `integrity_check` passou em todas as reaberturas. A API v50 manteve a consulta de fatos com registro dedicado separado. São bancos sintéticos e não indicam compatibilidade com alterações manuais de esquema. Candidato avaliador `33bf66e`. GCC/OpenMP 285, Python 279 e seis skips. [Dados](bruto.json).
