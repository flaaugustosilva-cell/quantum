# QUANTUM Teia Cognitiva v65 — seleção ativa de experimentos causais

Base `c7c86069ed706e586099a0e0a737ec85f82c9b4b`. O [protocolo](PROTOCOLO.md) foi registrado em `cce8d86` antes da implementação e da avaliação final. O núcleo usa Python, regras relacionais booleanas e bitsets, sem LLM. A v54 e a v64 continuam acessíveis por suas APIs anteriores.

## Modelo e seleção

`teia650.SessaoCausal` recebe hipóteses identificadas, cada uma com equações booleanas em DNF para o mesmo vocabulário, e contextos com variáveis exógenas completamente conhecidas. O construtor valida os DAGs usando a validação da v54. Depois compila as dependências na ordem topológica para máscaras de bits. Escolher os alvos e valores admissíveis, os contextos e o máximo de uma ou duas fixações define as intervenções. A sessão limita o espaço a 512 intervenções, 64 hipóteses, 64 variáveis, 32 leituras, 16 contextos e 1.024 registros.

Cada intervenção substitui as equações dos alvos fixados. Para cada experimento, o motor agrupa as hipóteses sobreviventes pela assinatura prevista nas leituras. A pontuação é o número de pares de hipóteses em grupos distintos, `(n² − Σ tamanho_do_grupo²)/2`. Empates favorecem menos fixações, depois a ordem canônica de contexto e literais. A escolha é gulosa, com peso igual por hipótese e sem custo físico estimado. O cache guarda as assinaturas por contexto e fixação. A escolha não consulta respostas do mundo nem executa ações.

`observar` e `registrar_intervencao` recebem resultados de uma fonte declarada. Resultados parciais eliminam apenas modelos incompatíveis com os valores medidos e permitem completar o conjunto de leituras depois. Cada registro separa tipo de evidência, contexto, fixações, medidas, fonte e hipóteses eliminadas. Esses dados ficam na sessão. As conclusões são inferências sobre a lista de modelos e o livro de fatos SQLite permanece intacto. Sem sobreviventes, o estado fica inconsistente e mantém a trilha para auditoria.

O diagnóstico constrói classes de equivalência observacional e experimental sobre os sobreviventes. Com vários modelos na mesma classe experimental, a sessão pode reportar que o espaço não os distingue. Um singleton após evidência é `identificada_no_conjunto`. Uma lista que começa com apenas uma hipótese recebe `hipotese_unica`. Identificar um singleton entre candidatos é uma inferência condicional à família de modelos, à exatidão das medidas e ao desenho declarado.

## Avaliação em dados independentes

O oráculo de avaliação usa tabelas de verdade por acesso direto, separado das equações compiladas pelo seletor. As políticas receberam exatamente a mesma calibração inicial e até quatro ações adicionais. A ativa usou o critério de separação de pares, a aleatória amostrou uniformemente sem reposição e a passiva leu contextos adicionais em ordem fixa, sem intervenção. Uma função de medição recebeu apenas a ação escolhida e devolveu suas leituras. A identidade verdadeira e seus valores retidos permaneceram no oráculo. Os testes unitários usam outros mecanismos e não serviram de entrada ao corpus final.

Foram seis cenários com cinco sementes, total de 30 casos. As sementes variam a tabela verdadeira e a identidade textual dos modelos, mantendo o desenho causal de cada cenário. Vinte verdades estavam na lista candidata. Um oráculo exaustivo de assinaturas identificou dez desses casos como unívocos quando se consideram todas as intervenções e observações passivas permitidas. A coluna de cobertura conta todos os singletons emitidos, inclusive incorretos. A revocação usa como denominador as 20 verdades presentes; os casos sem mecanismo verdadeiro na lista podem produzir FP, mas ficam fora desse denominador.

| Política | TP | FP | FN | Precisão | Revocação | F1 | Cobertura | Acertos entre 10 identificáveis |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ativa | 10 | 5 | 10 | 0,667 | 0,500 | 0,571 | 50,0% | 10 |
| Aleatória | 0 | 3 | 20 | 0,000 | 0,000 | 0,000 | 10,0% | 0 |
| Passiva | 5 | 0 | 15 | 1,000 | 0,250 | 0,400 | 16,7% | 5 |

| Política | Intervenções totais | Mediana por caso | Observações totais, incluindo calibração |
| --- | ---: | ---: | ---: |
| Ativa | 60 | 2 | 30 |
| Aleatória | 105 | 4 | 30 |
| Passiva | 0 | 0 | 120 |

A seleção ativa poupou 45 intervenções frente à aleatória e obteve os cinco acertos mascarados que o caminho passivo perdeu. Uma realização aleatória por semente mede o desempenho dessa política sob o orçamento e o grande número de alternativas redundantes. O resultado não estima a probabilidade geral de acerto de sorteios. No caso passivo informativo, quatro observações por caso resolveram os cinco mecanismos. A seleção ativa alcançou a mesma identificação com uma observação e três intervenções por caso. Escolher apenas pela capacidade discriminante pode pagar um custo experimental evitável quando uma observação informativa está disponível.

### Controles e resultados inconclusivos

- **Equivalência observacional.** Nos cinco casos mascarados, as 16 hipóteses tinham a mesma assinatura passiva. A seleção ativa distinguiu todas em quatro intervenções por caso.
- **Alvo inerte.** As 16 hipóteses permaneceram indistinguíveis e a ativa encerrou sem intervenções em todos os cinco casos. A aleatória gastou quatro intervenções por caso.
- **Acesso parcial.** A ativa executou duas intervenções por caso, eliminou 12 das 16 hipóteses e devolveu quatro sobreviventes indistinguíveis. Eliminar 75% dos candidatos não identificou o mecanismo.
- **Mecanismo ausente e detectável.** Nos cinco casos, uma intervenção revelou a discordância da sentinela com a resposta, uma combinação que nenhuma hipótese previa. A ativa e a aleatória chegaram ao estado inconsistente.
- **Mecanismo ausente com assinatura idêntica.** A v65 chegou a um singleton nos cinco casos com duas intervenções por caso. Cada singleton estava errado frente à verdade retida. O rótulo `identificada_no_conjunto` significa unicidade dentro da lista, mesmo quando uma alternativa externa tem a mesma assinatura em todo o espaço permitido.
- **Orçamento aleatório.** Em 14 casos, a aleatória terminou com hipóteses separáveis por uma intervenção ainda disponível. Esses estados são inconclusivos por orçamento, distintos de uma classe que o espaço não pode separar.

[Problemas, verdades retidas, traços e agregados](resultados.json)

## Comparação direta com v54 e v64

O ensaio de ligação reutilizou os dois modelos retidos da v64, propagação `b = a, c = b` e cancelamento `b = a, c = b ∧ ¬a`. A v64 apresentou a mesma hipótese analógica nos dois casos, pois suas sondas indiretas eram idênticas. A v54, chamada com cada modelo e a intervenção `do(a = verdadeiro)`, previu valores distintos para `c`. A v54 executa uma intervenção fornecida para um modelo fornecido, sem escolher entre alternativas nem atualizar uma família de modelos.

A v65 recebeu os dois modelos, o contexto e a leitura de `c`. A observação inicial deixou ambos vivos. Alterar somente `b` não os distinguia. O planejador escolheu `do(a = verdadeiro)`, e a resposta retida separou propagação e cancelamento corretamente nos dois casos. Aqui a leitura mede o efeito total de interesse no contexto dado e foi registrada como intervenção. O exemplo retoma casos conhecidos da v64 para comparar capacidades. A estimativa de qualidade acima vem dos 30 casos separados.

## Latência, RAM e armazenamento

Linux x86-64, Python 3.12.14 e SQLite 3.53.1. O benchmark mediu o planejador ativo inteiro para 72 alternativas com 16 e 64 hipóteses, em três processos por tamanho e cinco planejamentos por processo. A primeira chamada inclui calcular assinaturas e o p50 aquecido mede reutilização da cache, sem alterar as evidências entre repetições. A montagem inicial foi medida após ler o JSON. O histórico serializado usa uma observação e uma intervenção. Os custos medidos não incluem execução física de intervenções.

| Hipóteses | Montagem p50 (ms) | Primeira seleção (ms) | Parede aquecida p50 (ms) | CPU aquecida p50 (ms) | Pico VmHWM (MiB) | SQLite (KiB) | Problema JSON (bytes) | Histórico JSON (bytes) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 | 1,064 | 2,294 | 0,206 | 0,206 | 16,52 | 108 | 4.540 | 514 |
| 64 | 3,039 | 9,179 | 0,650 | 0,652 | 16,57 | 108 | 19.900 | 899 |

Ambas as cargas ficaram abaixo de 32 MiB. A cache guarda uma assinatura por intervenção e hipótese, e o primeiro planejamento aumenta trabalho com hipóteses, alternativas e regras. O SQLite de 108 KiB é o banco padrão da Teia, sem gravação das sessões. Os arquivos JSON representam custos de serialização externa. O resultado se limita à carga avaliada, com poucas variáveis e duas leituras.

## Limites e reprodução

As políticas foram medidas sobre modelos booleanos determinísticos, resultados exatos e contextos conhecidos. Uma medição ruidosa pode eliminar o modelo correto. A regra de separação por pares não prova otimalidade global da sequência e não compara custos físicos ou riscos. Aplicações a populações, mecanismos estocásticos ou variáveis não medidas exigem modelos, protocolos e dados adicionais. A sessão não descobre que uma variável inexistente no vocabulário atua como confundidora.

```sh
python -B -S auditoria65/experimento.py
mkdir -p build-v65
for v in 260 270 450; do gcc -O3 -fopenmp -shared -fPIC "paralelo$v.c" -o "build-v65/paralelo$v.so"; done
TEIA_NATIVE="$PWD/build-v65/paralelo260.so" \
TEIA_NATIVE27="$PWD/build-v65/paralelo270.so" \
TEIA29_LIB="$PWD/build-v65/paralelo270.so" \
TEIA_NATIVE45="$PWD/build-v65/paralelo450.so" python -B -S -m unittest discover -q
```

A suíte passou em **238 testes** com GCC/OpenMP, incluindo os 231 anteriores. Em Python puro passaram 232, com seis saltos de testes nativos. Os testes novos verificam equivalência, seleção, medição parcial, rejeição de intervenções fora do espaço, conjunto inconsistente, proteção de fatos e paridade de previsão com a v54. [Log nativo](testes-nativos.log) · [Log Python](testes-python.log)
