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

## Extensão autorizada v76–v100

Cada etapa exige protocolo próprio, comparação com alternativa simples, revisão do candidato congelado e publicação dos resultados. Um resultado negativo documentado orienta a versão seguinte quando o portão técnico foi aprovado. O portão científico rege promoção do comportamento, não a contagem de versões.

| Versão | Meta verificável |
|---|---|
| 76 | Recuperar provas alternativas permitidas quando o primeiro caminho tem exceção. |
| 77 | Diferenciar marcador explícito, ausente e contraditório sob uma política conservadora. |
| 78 | Comparar vários marcadores simples com uma exceção única, controlando sobreajuste. |
| 79 | Transferir regras entre contextos com validação de domínio e abstenção. |
| 80 | Reproduzir os ganhos de inferência em domínios e perturbações retidos. |
| 81 | Medir e limitar custo de consultas com fanout extremo. |
| 82 | Comparar planos SQLite e representação compacta para lotes de inferência. |
| 83 | Avaliar cache de provas com invalidação por revisão e por escritor concorrente. |
| 84 | Testar amortização da construção de índices e custo total em sessão longa. |
| 85 | Consolidar o perfil de tempo, memória e durabilidade sob orçamento comum. |
| 86 | Medir se aquisições e revisões preservam conhecimento anterior em fluxos com deriva. |
| 87 | Testar proteção contra fontes correlacionadas e evidências repetidas. |
| 88 | Avaliar revisão de hipóteses contraditas com histórico reversível. |
| 89 | Medir se a seleção de observações reduz o custo de resolver dúvidas. |
| 90 | Integrar aprendizagem, revisão e inferência em simulação com dados retidos. |
| 91 | Comparar generalização relacional em estruturas inéditas. |
| 92 | Avaliar composição em múltiplos passos com orçamento explícito. |
| 93 | Medir comportamentos sob lacunas, vieses e mudanças de distribuição. |
| 94 | Comparar capacidades e custos com alternativas simples e versões anteriores. |
| 95 | Consolidar evidências e resultados negativos com scripts reproduzíveis. |
| 96 | Verificar compatibilidade de bancos, versões e APIs experimentais. |
| 97 | Verificar recuperação sob interrupção e concorrência em fluxos completos. |
| 98 | Testar escala e limites de degradação em sessões longas. |
| 99 | Congelar a candidata à consolidação e repetir controles independentes. |
| 100 | Publicar consolidação experimental, relatório comparativo e checkpoint final. |

## Encerramento v100

A consolidação experimental v100 foi validada e encerra o roteiro v76–v100. [Relatório final](auditoria100/RELATORIO.md).

## Era II — proposta de roteiro linguístico a partir da v101 (20/12/2026)

A v100 permanece congelada como referência científica. O encerramento do lote não significa conclusão do modelo de linguagem originalmente pretendido.

O novo objetivo de pesquisa é aprender linguagens sem dependência de tokenização fixa de subpalavras e predição autorregressiva do próximo token, com inteligência, velocidade, leveza, aprendizagem contínua e generalização. Os marcos propostos são: (I) símbolos e padrões; (II) sintaxe aprendida; (III) semântica; (IV) matemática; (V) linguagens artificiais/formais; (VI) programação; (VII) linguagem natural; (VIII) transferência; (IX) geração semântica; (X) integração comparativa.

- [Avaliação científica e tecnológica da v100](AVALIACAO_V100.md)
- [Planejamento detalhado da Era II e proposta de v101](PLANEJAMENTO_ERA_II.md)
- [Objetivo científico atualizado](OBJETIVO_CIENTIFICO.md)

Este registro não equivale a autorização de iniciar v101 ou agendamento de novo lote. O estado encerrado em ESTADO_ATUAL.json continua válido para a Era I.

### v101 concluída (22/12/2026)

Autorizada pelo Flavio só para esta versão e encerrada com os portões cumpridos no primeiro candidato. [Relatório](auditoria101/RELATORIO.md) e [estado da Era II](ESTADO_ERA_II.json). A v102 depende de nova autorização.

### v102 concluída (22/12/2026)

Autorizada pelo Flavio só para esta versão e encerrada com os portões cumpridos no primeiro candidato. [Relatório](auditoria102/RELATORIO.md). A v103 depende de nova autorização.

### Lote v103 a v107 (autorizado em 22/12/2026)

- v103: resultado negativo no erro calado. [Relatório](auditoria103/RELATORIO.md).
- v104: aprovada; gramática com recursão. [Relatório](auditoria104/RELATORIO.md).
- v105: aprovada; a mesma conta em três escritas. [Relatório](auditoria105/RELATORIO.md).
- v106: negativa nos dois candidatos; leitura de frases novas. [Relatório](auditoria106/RELATORIO.md).
- v107: negativa nos dois candidatos, sem frase errada; escrita em português. [Relatório](auditoria107/RELATORIO.md).

**Lote encerrado em 22/12/2026** por duas negativas seguidas (v106 e v107). Saldo: duas aprovadas (v104, gramática com recursão; v105, a mesma conta em três escritas) e três negativas, todas publicadas. Nenhum erro calado nas v105 e v107. Para continuar: repetir a generalização de moldes até o ponto fixo (v107), exigir leitura coerente com o problema inteiro (v106) e só então voltar ao português da aula de ondas. Qualquer versão nova exige nova autorização.

### Lote v108 a v110 (autorizado em 23/12/2026)

- v108: aprovada; escrita de todas as formas de resposta. [Relatório](auditoria108/RELATORIO.md).
- v109: negativa por pouco (94,4%, erro calado 5,6%); leitura com coerência. [Relatório](auditoria109/RELATORIO.md).
- v110: negativa sem resposta errada (92,9%); problema completo. [Relatório](auditoria110/RELATORIO.md).

**Lote encerrado em 23/12/2026** por duas negativas seguidas (v109 e v110). Saldo: v108 aprovada (escrita, 100%); v109 e v110 perto da meta (94,4% e 92,9%). A TEIA já vai da pergunta à resposta em português num problema da aula de ondas, sem tokens e sem erro calado na v110. Para continuar: aplicar o apoio por parte a todas as partes da leitura (papel, grandeza e fator), tratar palavras de moldura e só então ampliar para outras aulas. Qualquer versão nova exige nova autorização.

### Lote v111 e v112: a TEIA no QUANTUM (autorizado em 23/12/2026)

Pedido do Flavio: primeiro implementar a TEIA no QUANTUM, depois na Universidade. Só `teia/`; a ligação (v113) pede nova autorização.

- v111: negativa (87,9%, meta 95%), sem nenhum comando errado; pedido em português para comando do QUANTUM. [Relatório](auditoria111/RELATORIO.md).
- v112: negativa (85,7%, meta 91,7%), sem nenhuma resposta errada; perguntas sobre o próprio QUANTUM. [Relatório](auditoria112/RELATORIO.md).

**Lote encerrado em 23/12/2026** (as duas versões autorizadas foram feitas). Saldo: duas negativas, as duas sem resposta errada no segundo candidato, rápidas (0,2 ms) e leves (17 a 31 KB). A TEIA ainda diz "não sei" demais com frases novas. Para continuar: aprender as palavras de moldura (que aparecem com muitos comandos) e ignorá-las na decisão; medir a distância do teste ao treino. A ligação ao QUANTUM (v113, só sugestão, desligada por padrão) pede nova autorização; com a v111 em 87,9% e zero erro, a sugestão já seria segura, mas apareceria em só 9 de cada 10 pedidos.

### v114: ignorar palavras de cortesia (autorizada em 23/12/2026)

- v114: aprovada; palavras gerais aprendidas do treino e ignoradas (+12,6 pontos sobre a v111 com cortesia, 0,6% de erro). [Relatório](auditoria114/RELATORIO.md).

Próximo passo: a v113 (o QUANTUM mostra a sugestão da TEIA, desligada por padrão, sem executar nada) pede autorização.

### v115 (autorizada em 23/12/2026)

- v115: negativa; entende mais, mas erra 3,8% (limite 1%). [Encerramento](auditoria115/ENCERRAMENTO.md).

### v116 a v121: treinar sozinha com português natural (pedidos e cartão de 23/12/2026)

Só `teia/`, textos públicos de licença livre, nada no QUANTUM nem no main. Para se duas seguidas falharem.

- v116: aprovada; estrutura leve de pesos com folga e ciclo autônomo, 82,8% em pedidos de pessoas. [Relatório](auditoria116/RELATORIO.md).
- v117: aprovada; tira os detalhes do pedido (data, hora, nome, lugar), F1 de 72,5. [Relatório](auditoria117/RELATORIO.md).
- v118: aprovada; aprende com a correção de quem usa, sem esquecer (54,6% para 77,8%, teto 79,5%). [Relatório](auditoria118/RELATORIO.md).
- v119: negativa por um portão; escreve frases naturais sem perder detalhe, mas às vezes inventa um. [Relatório](auditoria119/RELATORIO.md).
- v120: aprovada no 2º candidato; reconhece o tipo da mensagem do Flavio em 76,9% de 458 frases novas. [Relatório](auditoria120/RELATORIO.md).
- v121: os pedidos do QUANTUM com tudo isso junto.
- v122 (pedido direto do Flavio, 23/12/2026): negativa; fez a unidade 1 do módulo 1 e acertou 6 de 15, igual ao acaso. Próximo passo: aprender um conceito por vez. [Relatório](auditoria122/RELATORIO.md).
- v123 (pedido direto do Flavio, 23/12/2026): portões cumpridos, entendimento não demonstrado, nas questões fechadas da unidade 1 (23 de 24 inéditas; 21 sem exercícios parecidos; 11 de 15 atuais), 40 KB. Falta a resposta escrita. [Relatório](auditoria123/RELATORIO.md).
- v121 (23/12/2026): aprovada; sugestões de comando sem motivo caem de 163 para 9 em 1.716 frases reais. Falta medir com pedidos reais ao QUANTUM. [Relatório](auditoria121/RELATORIO.md).
- v124 (23/12/2026): negativa; escreve o que foi percebido, o que foi concluído e outra possibilidade: 70,9% dos pontos (regra simples 58,1%), mas causa sem sentido em 35%. [Relatório](auditoria124/RELATORIO.md).
- v125 (23/12/2026): negativa; 74,4% (regra simples 58,1%), causa sem sentido em 12,5%, boa causa só em 35%. Duas negativas seguidas: a frente para. [Relatório](auditoria125/RELATORIO.md).

### v126 e v127: textos livres novos (cartão de 24/12/2026)

- v127 (24/12/2026): negativa nas 2 tentativas; entende 85 de 114 pedidos (v121: 64), mas erra onde começa e termina o assunto. [Relatório](auditoria127/RELATORIO.md).
- v126 (24/12/2026): negativa; causas aprendidas de histórias, até 58% no desenvolvimento (mínimo 60%); prova não aberta. Duas negativas seguidas: a frente para. [Relatório](auditoria126/RELATORIO.md).
- v128 (24/12/2026): negativa nas 2 tentativas; acerta 83 de 114 pedidos (v121: 60) com 1 erro, mas passa do limite em dois portões. Três negativas seguidas: esperar pedidos reais. [Relatório](auditoria128/RELATORIO.md).
- Prova nas aulas (25/12/2026, sem treino): a v123 acerta 67 de 162 nas unidades 2 a 8 (acaso 60): não demonstrado. [Relatório](provas_aulas/RELATORIO.md).
- v129 (pedido direto do Flavio, 25/12/2026): negativa; aprende fazendo as atividades e lembra 182 de 184, mas em exercícios novos acerta 82 de 144 (mínimo 87). Quatro negativas seguidas. [Relatório](auditoria129/RELATORIO.md).
- v130 (25/12/2026): negativa nas 2 tentativas; lê os fatos da unidade 5 e acerta 61 e 63 de 80 exercícios novos (acaso 40), mas na 2ª a comparação de palavras fez 62. O treino para até haver pedidos reais. [Relatório](auditoria130/RELATORIO.md).

### Próximo passo proposto: responder com o texto (26/12/2026)

- Pedidos (v127, v128): parados. Os textos públicos quase não têm as expressões que faltam ("assim que", "quando puder", "pra gente": zero vez em 11.514 frases). Só a coleta no QUANTUM traz isso.
- Prova nova, com perguntas que o Claude não escreveu, pronta e fechada: [provas_publicas](provas_publicas/LEIA-ME.md).

### v131 e v132: responder com o texto (autorizadas no cartão de 26/12/2026)

- v131: aprovada; acha no texto a frase que responde (77,5%, regra simples 71,0%) ou diz "não sei". [Relatório](auditoria131/RELATORIO.md).
- v132: aprovada; acha também o texto certo entre 2 mil (62,2%, regra simples 54,1%); quando responde com segurança, acerta 85,4%. [Relatório](auditoria132/RELATORIO.md).

**Lote encerrado em 26/12/2026** com as duas aprovadas na 1ª tentativa. Para continuar: perguntas "o que é...?" sobre aulas e a ligação na conversa do QUANTUM. As duas coisas pedem nova autorização.
- v133 (cartão de 26/12/2026): aprovada na 2ª tentativa; responde "o que é...?" (92,8%, v132 47,4%) e acha 67 de 79 termos das aulas, mas só com segurança em 29. [Relatório](auditoria133/RELATORIO.md).
- v134 (cartão de 26/12/2026, "Perguntas abertas e depois os erros"): aprovada na 1ª tentativa; sabe quando falar em perguntas abertas (72,9% certas nos contos, 91,9% nas frases curtas) e mostra os dois termos em "qual a diferença entre...?". [Relatório](auditoria134/RELATORIO.md).
- v136 (cartão de 27/12/2026, "TEIA própria"): aprovada na 1ª tentativa; com 8 exemplos por pedido, 74,2% (v116 65,0%), quase tudo por saber quais palavras são comuns; no treino semanal da v135 não ajudou. [Relatório](auditoria136/RELATORIO.md).
