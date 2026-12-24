# QUANTUM Teia Cognitiva — evolução v24.0 a v28.0

**Data:** 19/12/2026 · **Base:** v23.0 · **Entrega:** protótipo independente, cumulativo e reproduzível.

## 1. Resultado executivo

O objetivo deste ciclo foi transformar os próximos marcos da v23 em código e ensaios: interpretação com abstinência, indução relacional combinatória e limitada, integração do paralelismo real com o grafo persistente, redução do espaço de representação e comunicação composicional. O sistema continua experimental, sem modelo de linguagem generativo externo e sem acesso ao computador ou celular do usuário.

**Resultado principal:** uma fotografia de **1.000.000 de nós e 4.000.000 de arestas** pode ser propagada pelo núcleo esparso v27 com **20.250.004 bytes de dados úteis** (20,25 MB decimais; inclui um vetor de estado), **38,95 MiB de pico RSS do processo** e mediana de **3,53 ms por rodada** com quatro threads no Linux testado. O resultado foi idêntico ao motor v26 e à referência Python em quatro rodadas sobre o mesmo estado inicial. A construção da fotografia custou 4,25 s; não se deve confundir o tempo da rodada com o tempo total de uma consulta de linguagem ou de carregamento.

## 2. Evolução das versões

| Versão | Implementação | Validação neste ciclo | Fronteira |
|---|---|---|---|
| v23 (base) | Indução com uma característica e alegações separadas dos fatos; gramática permissiva | Base preservada, reavaliada nos mesmos casos deste ciclo | Pode inferir apesar de muitos ausentes; interpretação inadequada em frases não contempladas |
| v24 | Gramática controlada de afirmações atômicas, com recusa explícita de construções não suportadas; correção de cópula duplicada | 4 novos testes; 50 casos construídos para a comparação | Cobertura deliberadamente estreita; não entende prosa geral |
| v25 | Busca de implicações de uma ou duas propriedades, exclusão do alvo, mínimo de exemplos, cobertura, contagem de ausentes e contradições, orçamento de operações, perfil e exemplos | 8 novos testes; 120 tarefas sintéticas, outras três provas de limite | O alvo da hipótese deve ser indicado; regras não são causalidade nem fatos verificados |
| v26 | Grafo esparso CSR a partir dos fatos do SQLite; vetor de estado de 2 bits/nó; núcleo C/OpenMP com leitura da rodada anterior e escrita por byte exclusivo | 7 novos testes; escala de 100 mil e 1 milhão de nós; paridade Python/C 1, 2 e 4 threads | Apenas ativação associativa; consultas lógicas não migradas para o motor |
| v27 | Sinal da aresta empacotado no índice de 32 bits; identificação implícita quando IDs contíguos; menor quantidade de cópias e construção mais rápida | 4 novos testes; comparações v26/v27 em duas escalas | IDs esparsos exigem tabela; latência nativa do caso de 1M subiu ligeiramente |
| v28 | Mensagens semânticas estruturadas, composição textual determinística, comandos explícitos de ensino e observação, interface local em terminal | 5 novos testes e demonstração com respostas de fato e alegação | Não é conversa livre nem geração criativa de linguagem |

**Regressão acumulada:** 133 testes descobertos na v23; 161 descobertos na v28. Com os dois motores nativos compilados: **161 aprovados, 0 falhas, 0 pulados**. Com Python somente: 159 aprovados, 2 testes nativos pulados. A íntegra está nos logs. Os testes antigos foram preservados como arquivos separados; os módulos versionados permanecem importáveis.

## 3. Comunicação e aprendizagem: comparação controlada

Ensaio `avaliar240_250.py`; dados e saídas por caso: `resultados240_250.json`.

### Interpretação

Conjunto de 50 frases elaborado especificamente para esta comparação: 20 expressáveis na gramática adotada e 30 que exigem abstinência sob seu contrato. Alguns dos 30 enunciados são perfeitamente válidos em português; a restrição é do programa, não da língua.

| Métrica | v23 | v24 |
|---|---:|---:|
| Frases aceitas | 35 | 20 |
| Aceitas com tupla exatamente esperada | 13 | 20 |
| Exatidão sobre frases aceitas | 37,1% | 100% |
| Cobertura das 20 frases expressáveis | 65% | 100% |
| Recusas corretas sobre 30 fora do contrato | 15/30 | 30/30 |

**Limitação decisiva:** casos e rótulos foram escritos no mesmo ciclo de implementação; não são corpus natural independente, nem medida de desempenho em português livre. O resultado documenta um contrato restrito, não inteligência linguística geral. Aceitar a forma gramatical de uma afirmação tampouco comprova que ela é verdadeira.

### Indução

120 tarefas sintéticas (24 por categoria), com propriedades variando por semente fixa, 4 a 8 exemplos por estrutura e entidade-alvo excluída da contagem. Os dois modelos recebem os mesmos registros de cada tarefa; para a v23 avalia-se a hipótese sobre o atributo designado, entre as hipóteses geradas. O gabarito mede decisão ou abstinência conforme as condições do protocolo.

| Categoria | v23 | v25 |
|---|---:|---:|
| Conjunção positiva (A e B em conjunto) | 0/24 | 24/24 |
| Conjunção negativa | 0/24 | 24/24 |
| Dados esparsos: abster-se | 0/24 | 24/24 |
| Contradição observada: abster-se | 24/24 | 24/24 |
| Evidência suficiente simples | 24/24 | 24/24 |
| **Total** | **48/120 (40%)** | **120/120 (100%)** |

O ganho decorre da capacidade de condicionar pela interseção de duas propriedades e contabilizar explicitamente dados faltantes. O padrão sintético favorece essa arquitetura; o ensaio não é independente, não prova generalização semântica, nem permite extrapolar o percentual para o mundo real. Uma regra mesmo que sem contraexemplos registrados não é garantidamente verdadeira. O método legado `induzir` da v23 é mantido para compatibilidade; o novo caminho recomendado é `inferir_atributo`.

### Limites de execução

Com o limite fixado em 4.096 exemplos, a v25 recusou corretamente hipóteses em três grupos maiores (10 mil, 100 mil, 500 mil entidades; até 1.000.001 alegações), em aproximadamente 4,6–4,7 ms por consulta. O pico RSS do processo, medido cumulativamente durante carga e consulta, chegou a 16,13 MiB. São casos de índice favorável com uma característica; interseções, distribuições reais e armazenamento lento podem ter custos diferentes. O limite de operações usa o callback de progresso do SQLite, não é um prazo absoluto de relógio ou um limite rígido de RAM. Resultados: `resultados250-limites.json`.

## 4. Arquitetura simultânea

A v26 lê a teia persistente e gera uma fotografia das relações positivas de influência e inibição, excluindo alegações sem confirmação e relações negadas (negar uma influência não significa inibir). Cada nó tem estado de ativação de 0 a 3; quatro nós são empacotados em um byte. A rodada usa:

```
estado_novo(i) = limitar_0_a_3(
    estado_anterior(i) - 1 + soma(sinal(j,i) × estado_anterior(j))
)
```

Todos os destinos são independentes dentro de uma rodada. Cada thread escreve bytes exclusivos, enquanto todas leem a mesma fotografia e estado anterior imutável. Nenhuma atualização de um nó da rodada atual alimenta outro nó na mesma rodada. As rodadas, entretanto, têm uma barreira temporal entre si: isso é **paralelismo síncrono físico**, e não a eliminação da dependência temporal ou evidência de computação quântica. O modelo cabe em CPU comum; não requer GPU. Não há inferência lógica automática a partir da intensidade ativada.

Na v27, para até 1 milhão de nós, o bit mais alto do índice de origem guarda a inibição. A representação de cada relação nesse núcleo passou de quatro bytes de índice + um de sinal para quatro bytes combinados. Para IDs contíguos, o mapa de 8 bytes por ID torna-se um intervalo implícito. IDs esparsos continuam válidos, com tabela explícita. SQLite conserva o grafo persistente; nenhuma alegação é promovida automaticamente.

## 5. Benchmark v26 × v27

Linux x86-64, Python 3.12.16 com `-S`, GCC 14.2 OpenMP, dados sintéticos determinísticos, quatro arestas por destino. Cada motor nativo: mediana de sete amostras, quatro rodadas por amostra, após aquecimento; Python: uma amostra de quatro rodadas. Verificação bit a bit das saídas em cada comparação. Os dados a seguir são de processos separados; o desempenho pode variar com a carga, topologia, CPU e memória. Não são medidas do notebook i5 do usuário.

| Escala | Indicador | v26 | v27 |
|---|---|---:|---:|
| 100 mil nós / 400 mil arestas | Dados úteis (MB decimais) | 3,225 | 2,025 |
| | Pico RSS (MiB) | 23,05 | 21,75 |
| | Construção CSR (s) | 0,745 | 0,433 |
| | C, 1 thread (ms/rodada) | 0,823 | 0,885 |
| | C, 4 threads (ms/rodada) | 0,377 | 0,356 |
| 1 milhão de nós / 4 milhões de arestas | Dados úteis (MB decimais) | 32,250 | 20,250 |
| | Estado empacotado (bytes) | 250.000 | 250.000 |
| | Pico RSS (MiB) | 50,61 | 38,95 |
| | Construção CSR (s) | 8,109 | 4,250 |
| | Python (ms/rodada) | 993,295 | 1.104,044 |
| | C, 1 thread (ms/rodada) | 7,947 | 8,790 |
| | C, 2 threads (ms/rodada) | 4,062 | 4,766 |
| | C, 4 threads (ms/rodada) | 3,153 | 3,528 |
| | Aceleração 4 threads / 1 thread nativa | 2,52× | 2,49× |
| | Aceleração 4 threads / referência Python | 315× | 313× |
| | Arquivo SQLite (bytes) | 376.770.560 | 376.770.560 |

Na maior escala, a v27 reduziu os dados úteis em **37,2%**, o pico RSS observado em **23,0%** e a construção da fotografia em **47,6%**. Em contrapartida, a rodada nativa de quatro threads ficou cerca de **11,9% mais lenta** que a v26 nesse ensaio. A compactação troca algum processamento por economia de memória; não alegamos que seja superior em toda configuração. Com 100 mil nós, ocorreu pequena melhora de tempo com quatro threads. O resultado final em 1M tem SHA-256 idêntico nos dois motores (`36a47eca754ad252f7555a1f09279f72c0a3ad51ca221113168c1065967152a8`).

Os números de dados úteis não são consumo total: incluem arrays de grafo e um estado; a execução lê um estado e cria outro, com memória de Python, SQLite, alocador, código e temporários. O RSS mede pico do processo, não energia nem memória física total do sistema. A carga inicial de SQLite levou 5,97 s (v26) ou 6,33 s (v27), separadamente da construção do snapshot. Não há evidência de maior velocidade que um LLM em tarefas equivalentes: os trabalhos medidos são diferentes.

## 6. Comunicação sem geração autorregressiva

A v28 converte uma pergunta controlada em uma tupla (sujeito, relação, objeto, polaridade). Consulta os fatos e, separadamente, as alegações textuais; forma uma mensagem explícita usando seu estado, evidência e origem. O programa não precisa prever sucessivas unidades textuais com uma rede neural. Entretanto, ainda analisa caracteres e palavras com regras; não se deve dizer que elimina toda forma de segmentação ou que alcança a capacidade conversacional de um modelo de linguagem grande.

Exemplo real gravado em `demo280.log`: ao ensinar explicitamente que sabiá é uma ave, a pergunta da mesma relação recebe estado de registro local. Ao observar em um catálogo que sabiá possui penas, a pergunta seguinte retorna estado de somente alegações, com contagem de fontes favoráveis. As mensagens da v28 separam essas categorias e não transformam a observação em certeza. Os nomes das alegações são literais; a resolução de alias para fatos não é automaticamente propagada para as alegações. Regras de transitividade herdadas são convenções lógicas do domínio, não verificação de campo.

## 7. Metas e decisões

| Meta | Situação |
|---|---|
| Estado de ativação compacto e grafo esparso | Implementado/testado em escala sintética; dois bits por estado, não por conhecimento completo |
| Paralelismo físico no motor de ativação | Integrado e testado com equivalência de resultado |
| Aprendizado combinado com abstinência | Implementado para uma ou duas características e alvo explícito |
| Comunicação sem decodificação autorregressiva | Implementada dentro da gramática controlada |
| Menor consumo e latência | Medidos para este motor e esta carga; não para cognição geral |
| Comunicação livre, ambiguidade e ampliação do vocabulário | Pesquisa aberta; exige avaliação independente de língua real |
| Aprendizagem robusta/autônoma em domínio aberto | Pesquisa aberta; necessidade de evidências externas, avaliação e revisão |
| Unificar ativação paralela, indução e linguagem em um processo cognitivo real | Parcial: módulos no mesmo protótipo; consulta lógica/linguística ainda não usa a simulação como mecanismo de raciocínio |
| Funcionamento no Windows 11 / Android e integração ao QUANTUM principal | Não validado; nenhuma alteração no repositório principal, permissões ou guardião |

Decidimos restringir a entrada em vez de arriscar interpretações incorretas, manter dependências externas opcionais, não carregar binários desconhecidos automaticamente, manter v26 quando a velocidade de rodada for mais importante e v27 quando RAM/carregamento forem prioritários. Nenhum desses números demonstra que um bit isolado armazena cognição arbitrária: o conhecimento reside na topologia, rótulos, relações e demais metadados. Não existe conclusão experimental de inteligência geral.

Próximos marcos científicos, sem promessa de solução em número de versões: corpus português independente com avaliação cega; aprendizagem sobre dados com incerteza e vieses; ligação entre propagação e seleção auditável de hipóteses; medição ponta a ponta da comunicação; auditoria de desempenho e segurança em Windows/Android; somente depois considerar integração autorizada ao QUANTUM principal. Não lançamos versões vazias apenas para numerar metas ainda não comprovadas.

## 8. Reprodutibilidade

O ZIP cumulativo contém fonte Python e C, testes, scripts de avaliação, logs, resultados JSON, relatórios históricos e instruções em `LEIA-ME-v28.md`. Não contém binários compilados nem bancos de dados de centenas de MB. Os ensaios de escala recriam o banco sintético localmente; as bibliotecas nativas podem ser compiladas pelo usuário quando houver GCC/OpenMP. Nenhum dado pessoal foi usado nos ensaios.
