# Era II — inteligência linguística relacional (planejamento a partir da v101)

**Status: proposta de roteiro registrada em 20/12/2026; nenhuma versão pós-v100 executada ou autorizada por este documento.**

Base científica congelada: `experimental/v100` @ `5609403a9ad63ab00f7fb1bdf6fa462775c10402`. A Era I (v1–v100) investigou a infraestrutura relacional. A Era II deverá investigar a finalidade original: um modelo de linguagem independente de LLM no núcleo, inteligente, rápido, leve, capaz de aprender linguagem matemática, formal/artificial, natural e programação. Preservar o checkpoint encerrado e os resultados negativos; iniciar novo lote apenas com autorização explícita de escopo, branch e limite.

## Hipótese central

Uma representação relacional de estruturas e significados, adquirida e revisada a partir de exemplos e observações, consegue aprender, interpretar e gerar expressões em linguagens distintas, generalizar composições inéditas e operar com baixo custo, **sem depender de vocabulário fixo de subpalavras nem de predição autorregressiva do próximo token**.

Comparar com a hipótese nula de que não há ganho de qualidade/eficiência frente a alternativas simples sob o mesmo orçamento e o mesmo acesso aos dados. Separar aquisição de conhecimento, inferência e geração; não confundir acerto estruturado com compreensão ampla. Bytes/caracteres são codificação, não uma afirmação de ausência de unidades discretas. Segmentos, categorias ou símbolos aprendidos são admissíveis quando sua formação e custo são medidos; documentar como são criados e usados. A hipótese é falsificável, não uma garantia de que a Teia atual será suficiente.

## Arquitetura-alvo (experimental)

```text
Entradas natural, matemática, formal/artificial e programação
   ↓ codificação reversível e descoberta de estruturas
   ↓ análise sintática e interpretação contextual
Teia de significado compartilhada (hipóteses, relações, tipos, escopos, provas)
   ↔ aprendizagem incremental, memória, inferência, revisão e abstenção
   ↓ planejamento composicional da expressão + realização superficial
Saída na linguagem solicitada, com verificação semântica
```

Exemplo de alinhamento em domínio restrito: “dois mais três é igual a cinco”, `2+3=5`, `2 + 3 == 5` (expressão booleana Python) e `IGUAL(SOMA(2,3),5)` podem compartilhar uma proposição de igualdade aritmética. Preservar diferenças de tipo, contexto, efeitos e semântica; não assumir equivalência de quaisquer textos semelhantes. A representação intermediária deve preservar escopo, argumentos, ordem, negação, variáveis ligadas e tipos quando exigidos pela tarefa. A saída não deve depender de um LLM oculto. LLMs podem ser comparadores ou ferramentas externas na pesquisa, sem alimentar o candidato com respostas retidas nem substituir sua inteligência.

## Fases ordenadas por dependência

As fases são marcos científicos, não intervalos de versões previamente aprovados. Cada marco pode demandar um ou vários experimentos, retornar resultado negativo ou exigir reformulação.

| Fase | Pergunta / experimento mínimo | Evidência de avanço e controles |
|---|---|---|
| I — aquisição de símbolos e padrões | Aprender unidades composicionais a partir de sequências de bytes/caracteres, incluindo Unicode e símbolos nunca vistos | Round-trip exato; generalização de padrões em estruturas retidas; custo total versus bytes/caracteres diretos e segmentação fixa; sem dicionário externo de respostas |
| II — sintaxe | Induzir gramáticas pequenas a partir de exemplos e contraprovas, com composição, recursão limitada e ambiguidades | Aceitação/rejeição e recuperação de estruturas inéditas, comparadas a n-gramas, memorização e parser de gramática fornecida; distinguir gramática aprendida e escrita |
| III — semântica | Adquirir relações, papéis, tipos, escopos e significados a partir de contextos e resultados observáveis | Correspondência semântica com oráculos independentes, pares mínimos, ambiguidade, negação, revisão e abstenção; avaliar nova associação forma-significado |
| IV — matemática | Aprender a interpretar expressões, equivalências, regras e transformações matemáticas; começar por aritmética e crescer para álgebra e lógica | Resultados e derivações verificáveis com oráculos exatos, expressões aninhadas e combinações inéditas; controles de precedência, domínio, divisão por zero e variáveis; comparar a parser/avaliador convencional |
| V — linguagens formais/artificiais | Aprender uma DSL e sistemas formais não conhecidos na implementação | Inferir produções e comportamento a partir de exemplos; interpretar e gerar expressões válidas e semanticamente equivalentes; domínios e gramáticas retidos |
| VI — programação | Aprender sintaxe e semântica de um subconjunto de linguagem inicialmente pequeno e puro; evoluir para composição de funções | AST/semântica, testes unitários retidos, propriedades e exemplos adversariais; execução exclusivamente em sandbox isolada, sem rede, arquivos pessoais ou efeitos externos; comparar a parsers e síntese simples |
| VII — linguagem natural | Aprender relações entre construções em português inicialmente, depois outros idiomas; avançar de frases delimitadas a contexto e diálogo | Tarefas de paráfrase, resolução de referência, negação, ambiguidade, inferência, perguntas e respostas; textos inéditos e dados reais licenciados; avaliar significado e fluência separadamente |
| VIII — transferência entre linguagens | Usar conhecimento aprendido em uma linguagem para interpretar ou resolver tarefas em outra, sem treino específico equivalente | Pares e composições retidos, zero/few-shot claramente definidos; comparar aprendizado isolado e representação compartilhada; detectar falsas equivalências |
| IX — geração | Produzir respostas por construção de estruturas significativas e realização na linguagem-alvo, sem predição autorregressiva de tokens de subpalavras | Verificação semântica e sintática, round-trip, naturalidade avaliada cegamente quando possível, novidade, coerência e latência; não premiar reprodução literal |
| X — integração | Avaliar sistema completo com aquisição, interpretação, inferência, revisão, geração e aprendizado incremental | Benchmark ponta a ponta com mesmas tarefas/qualidade/orçamento; estabilidade, custo, generalização, falhas, segurança, suporte a CPU comum e portabilidade; não promover se ganhos não forem demonstrados |

A ordem é uma proposta, não uma restrição à experimentação: resultados poderão mostrar que duas fases precisam evoluir juntas. Introduzir o mínimo necessário por versão, opt-in até validação.

## Primeiro ciclo proposto: v101 (não implementado)

Investigar a fase I com entradas UTF-8 e sequências sintéticas cujas regras de composição sejam conhecidas apenas pelo avaliador. Candidato deve aprender unidades/padrões a partir de treino, preservando a entrada original, criar representações reutilizáveis e testar reconstrução e descoberta em combinações e alfabetos retidos. A separação por famílias estruturais deve impedir que apenas renomeações contem como generalização. Comparar a representação direta e um método de segmentação/compactação simples sob mesmo orçamento; incluir controle de memorização, ruído, Unicode composto/decomposto, caracteres inéditos e sequências sem estrutura; avaliar custo de formação, armazenamento completo e consulta. Não chamar compressão de compreensão. Se não houver evidência de generalização útil ou de ganho de custo condicionado à qualidade, manter a base anterior e documentar a hipótese negativa.

Antes de programar, reproduzir a suíte da v100, caracterizar baselines, definir dados, oráculo, tamanho de amostra, métricas e limiares quantitativos em protocolo pré-registrado separado. O texto acima **não** é o protocolo final congelado: parâmetros e limiares exigem dados de linha de base, definidos antes de implementar e de olhar o conjunto retido.

## Critérios comuns a todos os ciclos

- **Inteligência:** acerto em problemas inéditos, composição e generalização; separar estruturas corretas de verdade semântica; testar transferência, mudança de distribuição, exceções invisíveis, fontes dependentes e hipóteses fora da lista. Medir precisão, revocação, F1, cobertura, risco seletivo e calibração quando cabível; separar abstenções.
- **Aprendizagem:** custo de aquisição, quantidade de exemplos, atualização localizada, repetição idempotente, retenção de casos antigos, esquecimento e resistência a dados conflitantes. Comparar com regras escritas previamente; não injetar o oráculo nas estruturas internas.
- **Velocidade:** CPU/parede, latência fria/quente p50/p95 e dispersão, custo de treinamento/atualização/consulta/geração, throughput e custo de índices/construção. Paralelizar só se medição apoiar; sem extrapolar microbenchmarks.
- **Leveza:** RSS de pico, tamanho em disco, representação completa (metadados, índices, caches), memória de trabalho, custo cumulativo e qualidade por orçamento. Priorizar CPU sem GPU; posteriormente testar Windows/Android e máquina-alvo (8 GB RAM), sem prometer desempenho antes de medir.
- **Linguagem e generalização:** validade sintática, fidelidade semântica, preservação de significado, robustez e geração composicional. Avaliar conjuntos sintéticos e, quando apropriado, corpora reais licenciados com separação por fonte/domínio; documentar contaminação, privacidade e origem. Não confundir reprodução com aquisição.
- **Baselines e reprodutibilidade:** alternativas convencionais fortes e simples; comparadores externos de linguagem quando viáveis e equivalentes, com qualidade e recursos explicitados. Ablar módulos para identificar contribuição de cada mecanismo. Protocolos, código congelado por hash, logs, resultados brutos, comandos, falhas e intervalos de incerteza. Avaliador separado quando disponível; se for o mesmo fluxo, declarar autoavaliação.

Seguir [protocolo científico](PROTOCOLO_CIENTIFICO.md), [critérios de avanço](CRITERIOS_DE_AVANCO.md), [instruções](AGENTS.md) e [limites](LIMITES_DE_AUTONOMIA.md) vigentes. Conferir SHA, branch e estado remoto; não concorrer, não force-push, não mesclar nem alterar main ou PRs. Preservar interfaces anteriores, executar a suíte completa Python puro e GCC/OpenMP, não publicar código não testado, registrar resultados negativos e preservar o padrão anterior quando não houver ganho.

**Condição de retomada:** a autorização desta atualização é documental. O checkpoint v100 permanece encerrado; nenhuma v101, automação, mudança de permissão, custo, ação externa ou integração ao agente pessoal foi autorizada. Antes de começar um novo lote, registrar a autorização e os respectivos limites num checkpoint e nas instruções de execução próprios, sem reescrever o histórico da Era I.
