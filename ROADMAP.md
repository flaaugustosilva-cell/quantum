# Roteiro experimental v66–v70
Base do lote v65: dff0e88399e70c349e7ba52975988a686d9c81a9. Lote encerrado na v70. A composição opt-in cumpriu os portões de avanço. Resultados e limites das cinco versões estão no [relatório consolidado](auditoria70/RELATORIO.md). As linhas são hipóteses de trabalho, não garantias de resultado.

| Versão | Pergunta | Implementação mínima e validação |
|---|---|---|
| 66 | Como raciocinar com evidências incompletas, ruidosas ou contraditórias? | Proveniência, grupos de fontes correlacionadas, ponderação reversível, conflito/desconhecido explícitos, hipótese de classe aberta e abstenção. Comparar descarte rígido v65 com política tolerante a ruído; controles com verdade fora da lista, ruído, duplicação e incompatibilidade. Medir precisão/recall/F1, cobertura, risco seletivo e calibração se houver probabilidade declarada; custo de evidência e RAM. |
| 67 | A hierarquia pode comprimir sem inventar fatos? | Representações compartilhadas de padrões/abstrações, expansão lossless quando prometida, proveniência e exceções. Controles de homônimos, conflito, viés latente; medir qualidade, bytes completos e custo de compressão/expansão. |
| 68 | Quando a teia ganha com relações simultâneas? | Comparar caminhos esparsos/CSR e lotes concorrentes; escolha adaptativa de estratégia, isolamento de contexto e equivalência de resultados exatos. Medir execução real, overhead, grau extremo, sessão contínua, RSS e CPU/parede em 1 e 4 trabalhadores; não paralelizar por princípio se piorar custo. |
| 69 | Aprender continuamente sem degradar o conhecimento? | Atualização incremental, proteção contra evidência repetida e esquecimento indevido, reversão/recuperação e persistência. Testar deriva/distribuição nova, perturbação, conflitos, reversão e conservação dos casos prévios; medir crescimento e custo. |
| 70 | O conjunto é útil, eficiente e reproduzível? | Integrar APIs experimentais sem alterar os caminhos estáveis. Avaliação combinada com dados retidos, ablações, comparação v50/v60/v65 e alternativas simples, custo total, sessão longa e cenários difíceis. Consolidar relatório v66–v70 com resultados negativos, limites, reprodutibilidade e próximos passos. Não mesclar. |

As cinco versões são o limite aprovado para este lote. Definir critérios quantitativos no protocolo anterior à implementação de cada versão, fundamentados nos baselines reais; não escolher metas depois de ver os resultados. Se uma hipótese não for apoiada, registrar isso sem promovê-la como melhoria.

## Extensão autorizada v71

A v71 foi concluída em `experimental/v71`. A triagem opt-in atingiu os limites de equivalência, p50 e RSS. O p95 local subiu e o hub ainda favoreceu CSR direto. [Relatório v71](auditoria71/RELATORIO.md).

## Extensão v72–v73

A v72 testou triagem por grau e registrou resultado composto negativo. A v73 atingiu o marco significativo de redução de latência de aquisição durável em lote nos dois estratos, com reversão atômica e compatibilidade com v69. A execução encerrou no checkpoint v73. [Triagem por grau](auditoria72/RELATORIO.md) e [aquisição durável](auditoria73/RELATORIO.md).

## Extensão v74

A composição contextual com prova revisável atingiu o marco de ganho de cobertura e qualidade sob regras explícitas. A execução encerrou na v74. [Relatório de inferência contextual](auditoria74/RELATORIO.md).

## Extensão v75

O aprendizado supervisionado de um marcador de exceção cumpriu o marco pré-registrado em dois domínios retidos. A execução encerrou na v75. [Relatório de exceção contextual](auditoria75/RELATORIO.md).
