# Memória científica — ponto de partida v67
Fontes: relatórios do repositório e PR #2. Métricas referem-se aos respectivos ensaios sintéticos; não são comparáveis entre tarefas diferentes sem protocolo comum.

| Versão | Avanço | Limite que permanece |
|---|---|---|
| 50 | Núcleo CPU/SQLite, relações e ativação, gramática restrita, hipóteses | Sem linguagem aberta e sem generalização demonstrada |
| 60 | 1M nós/4M arestas: 16,96 MiB RAM, 0,520 ms p50 aquecido; SQLite 359,34 MiB | Contexto das consultas não equivalia integralmente ao da v50 |
| 61 | 12/12 saídas isoladas equivalentes, 14,87 MiB e 0,427 ms | 138/270 contínuas; 132 abstenções; estrela excedeu orçamento |
| 62 | 270/270 contínuas e 270/270 reiniciadas na matriz; 1M isolado exato, 15,00 MiB | 0,706 ms p50 no 1M, até 3,69 s na primeira conversão CSR; sessão contínua densa de 1M não demonstrada |
| 63 | Formação: v53→v63 FP 160→5, precisão 20→85,7%, F1 0,333→0,800 | Revocação 100→75%, cobertura 58→10,1%, viés oculto persistente |
| 64 | Transferência: v55→v64 FP 20→5, precisão 60→66,7% | Revocação 75→25%, F1 0,667→0,364; sondas idênticas não distinguem mecanismo |
| 65 | Seleção ativa: 10 acertos identificáveis, 5 FP, 60 intervenções; F1 0,571; 16,57 MiB/p50 0,650 ms na carga 64 hipóteses/72 alternativas | Verdade fora da lista pode imitar candidata; evidência ruidosa pode eliminar modelo correto; seleção gulosa sem custo físico |
| 66 | Revisão tolerante: replay pareado, F1 0,222→0,594; precisão 50→65,5%, revocação 14,3→54,3%; Brier 0,232→0,183 | FP 5→10; ECE 0,118→0,130; confiabilidade incorreta e verdade fora da lista ainda induzem erro; escopos diagnósticos não idênticos; resultados mistos. |
| 67 | Snapshot lossless opt-in: 51.132 tuplas e 56.640 consultas exatas por modo; redução de arquivo adaptativo 38,86% aninhada e 3,64% parcial vs plano; 251 testes nativos e 245 + 6 skips Python | Hipótese composta não confirmada (limiar 20% em ambas), zlib plano menor nas duas; sem ganho demonstrado de RAM, custo de construção maior, somente dados sintéticos; v66 preservada. |

Referências: [v50](LEIA-ME-v50.md), [v60](experimental/RELATORIO-v51-v60.md), [v61](auditoria61/RELATORIO.md), [v62](auditoria62/RELATORIO.md), [v63](auditoria63/RELATORIO.md), [v64](auditoria64/RELATORIO.md), [v65](auditoria65/RELATORIO.md), [v66](auditoria66/RELATORIO.md), [v67](auditoria67/RELATORIO.md).

Verificação de onboarding (19/12/2026, horário de São Paulo): em cópia descartável, 125 arquivos-fonte Python/C de raiz verificados contra os blobs do commit v65 (95 reutilizados de cópia local v50 idênticos, 30 recuperados do GitHub); Python 3.12.16, GCC 14.2.0: 238 testes coletados, 232 passaram e 6 skips no Python puro; 238 passaram nativos com OpenMP. Isso não reexecutou os benchmarks semânticos ou de escala e não verifica todos os artefatos históricos.

Após avanço concorrente da v66, mais dois arquivos foram recuperados e os 127 fontes de raiz foram conferidos contra a árvore de 326f130069e698e74f1fac3fd5f53b41d6ecfa51. Python puro: 238 aprovados + 6 skips; GCC/OpenMP: 244 aprovados. A avaliação semântica v66 não foi reexecutada nesta verificação.

Execução v67 (20/12/2026, horário de São Paulo): protocolo prévio `c8b651aea00db66c52c123e927d678074b56e4bf`, código validado `fcbfdc73298b95500b8f548c2dff0c17ad798102`; 127 fontes anteriores preservados e duas novas conferidas; 251 testes nativos aprovados, 245 Python + 6 skips. Portão de qualidade aprovado (54 ensaios, 169.920 consultas somadas, 100% estado/proveniência); não atingiu limiar científico, publicado opt-in sem promover padrão. Autoavaliação em fases separadas. Dados e comandos em auditoria67.

A cada versão acrescentar resultados reais, limitações e links a protocolo/dados brutos. Não substituir resultados anteriores; correções devem indicar fonte e motivo.

v68: 5.376 comparações formais de controle e 6.864 em escala sem divergência. Estrela em 4 trabalhadores: p50 11,246 ms contra 12,389 ms no CSR sequencial (−9,2%), CPU/parede 1,893. Malha: 266,327 ms contra 83,965 ms, CPU/parede 1,224. Esparso forçado na malha excedeu o orçamento nos três processos. Local com 4 trabalhadores: 2,660 ms contra 1,478 ms esparso. Portão científico não confirmado, opt-in. GCC/OpenMP 254 aprovados, Python puro 248 + 6 skips. [Protocolo](auditoria68/PROTOCOLO.md), [relatório](auditoria68/RELATORIO.md), [dados](auditoria68/bruto.json).

v69: 1.358 consultas iguais ao replay, 576/576 casos históricos preservados, 64/64 conflitos detectados, 128/128 retries idempotentes e quatro reaberturas conferidas. Escala 4.096 aquisições: p50 final 1.003 µs transacional contra 106 µs replay em memória; 204.800 B SQLite contra 228.539 B JSONL equivalente. O controle última observação ocultou os 64 conflitos. Hipótese de desempenho não confirmada e API opt-in. Segunda candidata corrigiu limite de aridade antes da avaliação final. GCC/OpenMP 257 aprovados, Python puro 251 + 6 skips. [Protocolo](auditoria69/PROTOCOLO.md), [relatório](auditoria69/RELATORIO.md), [dados](auditoria69/bruto.json).

v70: 49.152 respostas exatas em 24 ensaios pareados, 12.288 na API composta. Sobrecusto p50 de 12,9% no local e 0,4% no hub, dentro do portão de 25%. v50/v60/v65/v70: cada versão com 192/192 sinais exatos na tarefa comum. Revisão separada confirmou a consistência de leitura com escritor concorrente. GCC/OpenMP 258 aprovados, Python puro 252 + 6 skips. Portões aprovados para composição opt-in. Lote encerrado na v70. [Protocolo](auditoria70/PROTOCOLO.md), [relatório consolidado](auditoria70/RELATORIO.md), [dados](auditoria70/bruto.json).

v71: triagem inicial nativa com 2.304 controles e 3.888 comparações em escala sem divergência. Disperso p50 114,655 → 31,674 ms (CSR direto 31,619 ms). Local p50 1,185 → 1,325 ms e p95 1,456 → 2,538 ms. Hub p50 20,584 ms contra 4,092 ms CSR direto. Portões técnicos e científicos pré-registrados aprovados. API opt-in, base v70 preservada. [Protocolo](auditoria71/PROTOCOLO.md), [relatório](auditoria71/RELATORIO.md), [dados](auditoria71/bruto.json).

v72: triagem de hubs com 8.256 comparações exatas. Bipartido 104,165 → 7,628 ms p50; realimentado 9,252 → 8,595 ms. Primeiro lote realimentado 142,849 → 13,127 ms, com p95 aquecido 12,321 → 35,427 ms. Exigência de redução de 50% em ambos não cumprida. Opt-in. GCC/OpenMP 261 aprovados, Python puro 255 + 6 skips. [Relatório](auditoria72/RELATORIO.md).

v73: aquisição durável em lotes de 32 reduziu p50 de 34,964 → 1,698 ms e 25,988 → 1,599 ms em dois estratos, respectivamente. Reduções de 93,5% e 93,7% no p95, com mesmos bytes em disco e RSS mediano. 49.860 contagens iguais ao replay e reabertura compatível com v69. Fora do ensaio: tempo de formar o lote. Portões aprovados e execução encerrada no marco. [Relatório](auditoria73/RELATORIO.md).

v74: composição de duas premissas no mesmo contexto, com prova ativa e retirada após revisão. F1 0,400 → 1,000 nos dois domínios sob as regras declaradas. Composição ingênua teve 32 falsos positivos por domínio. A v74 derivou incorretamente os dois contraexemplos com exceção ausente dos dados. p95 até 0,284 ms para 8.192 observações, índice adicional de 405.504 B. Portões aprovados e versão opt-in. [Relatório](auditoria74/RELATORIO.md).

v75: aprendizagem supervisionada de marcador de exceção sob regras explícitas. Em dois domínios retidos, FP 20→4, F1 0,783→0,947 e revocação preservada em 100%. Cobertura 71,4%, risco entre aceitas 10,0%; as quatro exceções sem marcador por domínio permaneceram indevidamente aceitas. p95 até 0,139 ms com 8.192 observações. Marco atingido e API opt-in. [Relatório](auditoria75/RELATORIO.md).

v76: 48/48 alternativas recuperadas sem falso apoio nos 64 controles negativos. p95 0,461 ms. [Relatório](auditoria76/RELATORIO.md).

v77: marcador explícito reduziu FP de 12 a zero por estrato e TP de 40 a 32. p95 até 0,145 ms. [Relatório](auditoria77/RELATORIO.md).

v78: 2 mecanismos aprendidos, FP 16→4 e TP 32/32 por domínio. p95 até 0,200 ms. [Relatório](auditoria78/RELATORIO.md).

v79: sondas explícitas preservaram 24/24 TP e reduziram FP 32→4 por estrato. Sondas indistinguíveis deixam mecanismo latente. [Relatório](auditoria79/RELATORIO.md).

v80: composição recuperou 24/24 TP e baixou FP 32→8 por domínio, contra 20 nas duas ablações. [Relatório](auditoria80/RELATORIO.md).

v81: índice parcial reduziu p50 em 93,7% e 95,8% em frontes filtradas, com controle 1,47×. [Relatório](auditoria81/RELATORIO.md).

v82: fotografia em memória baixou p50 de lotes aquecidos em 95,0% e 90,4%. Construção deve ser amortizada e visão é histórica. [Relatório](auditoria82/RELATORIO.md).

v83: cache LRU reduziu p50 em 96,9% e 96,8% com invalidação local e WAL. p95 de reconstrução subiu. [Relatório](auditoria83/RELATORIO.md).

v84: política adaptativa ajuda sob revisões, mas leva 1,80× do cache imediato em sessão estável. [Relatório](auditoria84/RELATORIO.md).

v84 segunda candidata: fallback SQL preserva consultas acima do limite de fotografia. Repetição confirma resultado composto negativo. [Correção](auditoria84/RELATORIO.md).

v85: lote durável reduz soma das escritas em 87,0% e 91,4% em dois perfis sob as mesmas configurações SQLite. 36.864 respostas equivalentes. [Relatório](auditoria85/RELATORIO.md).

v86: substituição atômica preservou histórico e fontes com 2.880 contagens exatas. As duas escritas sequenciais expuseram 192 estados intermediários. [Relatório](auditoria86/RELATORIO.md).

v87: agrupamento explícito recuperou 20/20 casos de amplificação por domínio. Correlações ocultas permaneceram problemáticas. [Relatório](auditoria87/RELATORIO.md).

v88: Aprovado: 48/48 diagnósticos e 16 revisões reversíveis. [Relatório](auditoria88/RELATORIO.md).

v89: Aprovado: 32/32 identificações; custos medianos 27→4 e 43→4. [Relatório](auditoria89/RELATORIO.md).

v90: Aprovado: 48/48 provas deliberadas, contra 12/48 da primeira regra. [Relatório](auditoria90/RELATORIO.md).

v91: Aprovado: 240 grafos e 240 renomeações equivalentes ao oráculo. [Relatório](auditoria91/RELATORIO.md).

v92: Aprovado: 384 consultas orçamentadas sem transbordamento e provas exatas. [Relatório](auditoria92/RELATORIO.md).

v93: Resultado negativo sob inversão de marcador e cadastro enviesado; 256 saídas equivalentes às políticas. [Relatório](auditoria93/RELATORIO.md).

v94: Aprovado: equivalência 128/128 por corpus e custo pareado; v81 perde no fanout baixo. [Relatório](auditoria94/RELATORIO.md).

v95: Aprovado com correção auditável do SHA v81; seis avaliações reproduzidas. [Relatório](auditoria95/RELATORIO.md).

v96: Aprovado: 12 bancos históricos e API v50 preservados. [Relatório](auditoria96/RELATORIO.md).

v97: Aprovado: 24 recuperações e 12 leituras WAL sem divergência. [Relatório](auditoria97/RELATORIO.md).

v98: Aprovado: 147.456 respostas exatas e fallback verificado perto do limite. [Relatório](auditoria98/RELATORIO.md).

v99: Aprovado: entrada v100 congelada; recuperação, compatibilidade e evidências repetidas em árvore limpa. [Relatório](auditoria99/RELATORIO.md).

v100: Consolidação aprovada: 24 checkpoints conferidos, entrada congelada e suíte final validada. [Relatório](auditoria100/RELATORIO.md).

v101 (Era II, fase I): aprendizado de padrões só com textos válidos. 80,0% nas seis famílias retidas contra 67,8% dos n-gramas de caracteres; ganho de 12,2 pontos (intervalo 10,9 a 13,2) com 300 bytes medianos. Falhou em aninhamento mais profundo e em inversão sem se abster; sem `Retomada` o ganho cai a 4,7 pontos e com 30 textos perde por 17,1. Portões aprovados, módulo opcional. [Relatório](auditoria101/RELATORIO.md).

v102 (Era II): terceira resposta, "não sei". Em oito famílias retidas novas, erros silenciosos de 17,0% para 2,4%, utilidade +11,2 pontos sobre a v101 e perda de 0,4 ponto nas vigias. Acerto médio caiu 3,3 pontos e "não sei" subiu de 13,3% para 31,2%. Não detecta proibições (`Diferentes`). Portões aprovados, módulo opcional. [Relatório](auditoria102/RELATORIO.md).

v103 (Era II): relações de inversão, dobro e giro, propriedades do texto, proibição de repetir e encaixe. Resultado negativo: 64,1% dos "não sei" da v102 viraram acerto, mas o erro calado ficou em 11,2% (limite 3%), quase todo herdado da gramática, que recusa calada textos mais fundos. Falhou em `Dobrada` e `Cruzada`. Opcional. [Relatório](auditoria103/RELATORIO.md).

v104 (Era II, fase II): gramática aprendida como sistema de reduções por substituição, com 120 válidos e 60 contraexemplos. Em seis gramáticas retidas com textos mais fundos que o treino: 95,7% de acerto, 1,8% de erro calado, contra 50,0% da v103. Generaliza demais em línguas não substituíveis (`Bloco`, 10,8%) e falhou em expressões no desenvolvimento. Representação de 49 KiB. [Relatório](auditoria104/RELATORIO.md).

v105 (Era II, fase II): a mesma conta em palavras, notação e Python. Moldes de tradução aprendidos por substituição entre linguagens e uma calculadora exata separada. Em dois domínios retidos, com operações que o desenvolvimento não tem: 97,5% de acerto, 0,0% de erro calado; par do Plano Mestre certo 30 de 30. Os "não sei" (2,5%) vêm de um defeito achado depois da medição na montagem de moldes de duas lacunas. Representação de 9,6 KiB. [Relatório](auditoria105/RELATORIO.md).

v106 (Era II, fase III): perguntas da aula de ondas em português viram fatos e relações. Resultado negativo nos dois candidatos. O 1º acertou 61,9% sem nenhum erro calado, mas disse "não sei" diante de palavras em volta novas; o 2º acertou 81,3% com 18,7% de erro calado, porque leu frases sem dado como uma segunda pergunta. Unidades, fatores e as relações λ·f = v e T = 1/f foram aprendidos certos só dos dados. Lição: aceitar a leitura só quando é coerente com o problema inteiro. [Relatório](auditoria106/RELATORIO.md).

v107 (Era II, fases IX e X): da relação para o português com moldes de escrita, sem escolher palavra por palavra. Resultado negativo nos dois candidatos, sem nenhuma frase errada: o 2º escreveu certo 96,1% das respostas de valor e com premissa, mas só 63,3% das que dizem qual dado falta, porque generaliza um item do léxico por vez e ali mudavam dois. 26 KiB, 1,3 ms por frase. Duas negativas seguidas encerram o lote v103 a v107. [Relatório](auditoria107/RELATORIO.md).

v108 (Era II): escrita de todas as formas de resposta. A maiúscula de começo de frase passou a ser um sinal separado, e os moldes da forma "falta" se alinharam. 100% de frases certas nas três formas, com papéis novos, e nenhuma errada; a v107 ficava em 64,7% na forma "falta". [Relatório](auditoria108/RELATORIO.md).

v109 (Era II): leitura das perguntas da aula de ondas conferida contra a coerência do problema (uma pergunta só; frase sem conteúdo vira frase sem dado). Negativa por pouco: 94,4% de acerto com frases novas (v106: 72,0%), mas 5,6% de erro calado, todo de uma frase ("A fonte segue a mesma." lida como mudança por causa de "segu"). Lição: cada parte da leitura precisa de apoio próprio. [Relatório](auditoria109/RELATORIO.md).

v110 (Era II): problema de ondas completo, da pergunta em português à resposta em português, juntando leitura (v109 com apoio por parte), montagem da conta aprendida e escrita (v108). Negativa, sem nenhuma resposta errada em 2.160: 92,9% certas com frases novas (90,0% numa condição, meta 91,7%) e empate com a junção v109+v108. Lição: o apoio por parte deve valer também para a grandeza da pergunta; palavras de moldura são o problema que se repete. [Relatório](auditoria110/RELATORIO.md).

v111 (Era II): a TEIA lê um pedido em português e diz o comando do QUANTUM, com o argumento copiado da frase, ou "não sei". Negativa nos dois candidatos (meta: 95% de acerto). O 2º acertou 87,9% com frases novas, sem nenhum comando errado em 1.800 e sem "criar nota" indevido; as regras escritas à mão acertam 91,0%, mas erram calado em 9,0%. 17 KB, 0,2 ms por pedido. O "não sei" vem de palavras de cortesia ("por favor", "mesmo") entre a palavra-guia e o argumento. [Relatório](auditoria111/RELATORIO.md).

v112 (Era II): a TEIA responde perguntas sobre o próprio QUANTUM ("como faço para…", "para que serve…") com o que digitar e o que o comando faz, copiados do manual, ou dizendo que não há comando. Negativa nos dois candidatos (meta 91,7%). O 2º acertou 85,7% sem nenhuma resposta errada em 1.080, mas a busca da pergunta mais parecida acertou 100%, porque o teste ficou perto demais do treino. O 1º errou 2,7% ao achar o verbo "ler" como nome de comando. Lição: separar palavras de moldura das de conteúdo e medir a distância do teste ao treino antes de rodar. [Relatório](auditoria112/RELATORIO.md).

v114 (Era II): a TEIA aprende do treino as palavras gerais (as que aparecem com 5 ou mais comandos, como "por favor") e as ignora ao ler um pedido. Aprovada: com cortesias novas, +12,6 pontos de utilidade sobre a v111 e 0,6% de comandos indevidos (v111: 2,5%); sem cortesia, igual à v111 e com menos erro. Ainda diz "não sei" em 21% dos pedidos, por palavras nunca vistas perto do argumento. 34 KB, 0,16 ms. [Relatório](auditoria114/RELATORIO.md).

v115 (Era II): palavras neutras aprendidas por contraste, forma do argumento, marca do comando e argumento novo. Negativa: utilidade maior que a da v114 nas três condições (+4,9, +14,8 e +4,1 pontos), mas 3,8% de comandos indevidos (limite 1%), quase todos em conversas com armadilha. Lição: frases escritas à mão pelo autor ensinam pouco. [Encerramento](auditoria115/ENCERRAMENTO.md).

v116 (Era II, fase VII): primeira prova com texto de pessoas (MASSIVE pt-PT, CC BY 4.0) e com teste que o autor não escreveu. Entre seis estruturas sem tokens, venceu a de pesos corrigidos com folga; um ciclo autônomo escolheu os traços (palavras e começos de 5 letras). Aprovada: 82,8% em 60 intenções (TEIA anterior 45,3%; XLM-R Base publicado 86,7%), 230 KB, 5 MB de memória e 0,06 ms. [Relatório](auditoria116/RELATORIO.md).

v117 (Era II, fase VII): a estrutura da v116, palavra por palavra, tira os detalhes do pedido (54 tipos). Aprovada: F1 de 72,5 no teste oficial (dicionário 47,5; XLM-R Base publicado 73,3) e 59,6% dos pedidos inteiros certos; 1,4 MB, 43 MB de memória, 0,5 ms. Quando diz ter certeza ainda erra 16,1% das leituras inteiras: serve para sugerir, não para agir. [Relatório](auditoria117/RELATORIO.md).

v118 (Era II): a TEIA aprende usando. Corrige os pesos na hora e, a cada 300 correções, treina de novo com o que sabia, as correções e as respostas certas de que tinha certeza, trocando só se não piorar numa conferência separada. Aprovada em português e em espanhol: de 54,6% para 77,8% (teto 79,5%), 10 intenções novas aprendidas e as antigas melhores. Lição: estudar só os erros piora os casos comuns. Pessoa simulada. [Relatório](auditoria118/RELATORIO.md).

v119 (Era II): escreve um pedido a partir da intenção e dos detalhes, escolhendo entre moldes de pessoas o mais típico, fluente e bem entendido. Negativa por um portão: 100% de fidelidade em 11.896 frases e 90% a 95% entendidas por um juiz independente, mas no francês 30,1% traziam palavra particular que ninguém pediu (limite 25%). O 1º candidato perdia um de dois detalhes do mesmo tipo. Lição: ler as frases achou um defeito que nenhuma medida pegava; falta concordância ("em china"). [Relatório](auditoria119/RELATORIO.md).

v120 (Era II): tipo da mensagem (perguntar, trabalho, criar, mudar, seguir, contar) em 787 frases do Flavio, que não ficam no repositório. Primeiro candidato reprovado por um portão: 75,0% (receita da v116 66,9%, regra à mão 65,3%), mas a vantagem de 4,7 pontos sobre o Bayes não ficou provada (−0,4 a 10,6). Lição: com poucas frases, a forma como a frase abre vale muito e uma prova de 236 frases só enxerga diferenças acima de uns 5 pontos. Rótulos do Claude. [Relatório](auditoria120/RELATORIO.md).

v120, segundo candidato: aprovado nos seis portões com frases novas (mensagens do Flavio ao Gemini): 76,9% em 458, contra 69,9% do Bayes (+7,0; 3,1 a 10,7) e 69,7% da receita da v116; média por tipo 70,2%. Treino com 1.283 frases em 17 s, 130 KB. Lição: mais frases dele renderam mais que traços novos; o que foi aprendido do MASSIVE não ajudou aqui. Ponto fraco: pergunta sobre o projeto (20 de 43). [Relatório](auditoria120/RELATORIO.md).

v122 (Era II): a TEIA estudou 27 textos do Flavio (4.575 frases) e fez a M01.U01. Negativa: 6 de 15 itens (acaso 6), diagnóstico 8 de 16 antes e depois, 5 erros em 10 respostas dadas com certeza. Lição: associação de palavras aprende o assunto (55% em escolher a frase seguinte; acaso 33%), mas não o conceito, e a aula usa de propósito alternativas com as mesmas palavras. Falta aprender conceito por definição e exemplos. [Relatório](auditoria122/RELATORIO.md).

v123 (Era II): gramática pelo final das palavras (textos da internet) + ideia percebido/concluído + pedido da pergunta. Aprovada nas questões fechadas da M01.U01: 23 de 24 inéditas, 11 de 15 atuais, 40 KB, 4 ms. Lição: 384 frases marcadas ensinaram mais que 4.575 frases soltas (v122) e que 50 mil avaliações da internet; e exercício escrito por quem conhece a unidade fica parecido com a prova: é preciso medir sem os parecidos (21 de 24). [Relatório](auditoria123/RELATORIO.md).

v121 (Era II): cada sugestão ganha uma nota contra o português comum. Aprovada: 163 para 9 sugestões sem motivo em 1.716 frases reais. Lição: medir em conversa de verdade mostra falhas que frases escritas para o teste escondem.

v124 e v125 (Era II): resposta escrita de três partes em relatos reais de loja. Negativas por um portão (70,9% e 74,4%; regra simples 58,1%). Lição: separar o percebido do concluído se aprende com poucos exemplos (95%); sugerir outra causa exige conhecimento do mundo, e 74 causas escritas à mão não bastam.

Revisão externa da v123: uma regra de palavras montada depois quase empata na prova A. No teste que quebra a pista, a v123 fez 30 de 40 e a regra 8. Lição: toda prova precisa de itens em que a pista fácil dá a resposta errada.

v127 (Era II): treinar com conversa de verdade junto dos pedidos sobe de 64 para 85 acertos em 114, quase sem sugestão à toa. Negativa: o limite do argumento ("logo", "agora", "pra mim") continua frágil. Lição: medir comando e argumento separados.

v126 (Era II): contar palavras que andam juntas em 300 mil histórias dá até 58% no COPA em pt-BR. Negativa, prova guardada. Lição: coocorrência mostra assunto, não causa; faltam exemplos que digam também o que não é a causa.

v128 (Era II): classe das palavras aprendida de textos anotados e leitura por oração acertam o assunto do pedido. Negativa por dois portões: uma expressão nunca vista ("assim que der") causou 35 de 46 erros. Lição: cortesias inventadas pelo Claude não acabam; é preciso ouvir pedidos reais.

v129 (Era II): guardar cada exercício corrigido e responder por semelhança dá memória quase perfeita e pouca transferência (57% em exercícios novos). Negativa. Lição: num par com um detalhe trocado, semelhança de palavras não vê a relação que mudou, e mais exercícios iguais não ajudam; falta ler a situação como fatos.

v130 (Era II): ler a situação como fatos (de um grupo, do outro, de todos) ensina "uma coisa muda só?" com poucos exemplos: 61 de 80 contra 52 das palavras. Com quase o dobro de exemplos do mesmo autor, as palavras alcançam (62 contra 63). Negativa. Lição: treino e prova do mesmo autor medem também o estilo; a prova precisa de outro autor.
