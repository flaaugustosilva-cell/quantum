# v84 — amortização ao longo da sessão

Portão técnico aprovado, hipótese composta não confirmada. Totais medianos SQL/cache imediato/adaptativo: 425,5/51,3/92,5 ms na sessão estável e 189,8/784,3/153,2 ms em revisões frequentes. A adaptação quase eliminou a penalidade de materialização inicial no estável, mas levou 1,80× da melhor alternativa na sessão inteira, ultrapassando 1,30×. Em revisões, evitou construção e ficou dentro do limite. Todas as respostas coincidiram com o lote de referência e com as revisões explícitas. RSS máximo mediano ficou abaixo de 25 MiB.

Protocolo `d52ca6a0b85a1c6f184b98180505d415eff7d383`, candidato `85d9ec5457c1dee3715ff9a4afd0b93d6717ef4e`. Avaliação em fase separada e revisão própria por outro agente em contexto compartilhado. A refatoração v81 preservou a consulta pública. GCC/OpenMP 277 aprovados, Python puro 271 e seis skips. Política adaptativa permanece opt-in. Reproduza com `python -B -S auditoria84/avaliar.py` e `PYTHONPATH=. python -B -S auditoria84/revisao_separada.py`. [Dados](bruto.json).

## Correção posterior à primeira publicação

O controle sobre 65.537 chaves detectou que a troca de estratégia inicialmente interrompia consultas válidas. A segunda candidata `f55a097df3fc4b8e4ea881047235da823b8b526b` volta ao SQL ao atingir o limite da fotografia e evita novas tentativas nessa geração. Após uma revisão que trouxe o contexto novamente para 65.536 chaves, o cache pôde ser materializado. A avaliação separada reexecutou os controles na correção. Suíte: 278 aprovações nativas e 272 no Python puro, mais seis skips.

A repetição formal manteve o resultado científico negativo. Sessão estável, medianas SQL/cache/adaptativa: 401,3/46,1/75,6 ms (1,64× a melhor). Revisões: 163,5/816,1/175,9 ms. Os valores da primeira candidata ficam preservados no histórico. Os dados nesta ponta correspondem à segunda candidata.
