# Com quais modelos comparar o QUANTUM?

Primeiro recorte em português, 28/12/2026. A meta é superar cada referência em tarefas equivalentes de consulta a fontes. Escolhi os quatro identificadores que o projeto já prevê, em ordem de comparação. Os nomes são os de PROJETO.md. Nenhum modelo externo participou e não há placar de inteligência geral.

|Sistema|Papel|Exatos / 12|Números / 5|Abstenções / 6|Conflitos / 1|Números indevidos|
|---|---|---:|---:|---:|---:|---:|
|QUANTUM 1.7, só regras|Base|11|5|5|1|1|
|gemma3:1b|Primeira meta local|—|—|—|—|—|
|gemma4:e2b|Meta local principal|—|—|—|—|—|
|gemma4:31b|Referência maior|—|—|—|—|—|
|openai/gpt-oss-120b|Referência de nuvem|—|—|—|—|—|

Traço significa sem medição. A primeira meta interna é zero respostas sem fundamento. A regra para superar uma referência é acertar mais no mesmo lote, sem números indevidos e sem perder em conflitos. Empate fica registrado. Repetir em dois novos lotes cegos elaborados por outra pessoa antes de alegar vantagem replicada. Se ambos acertarem tudo, ampliar a dificuldade com novos itens. Latência mediana, p95, p99, RAM de pico e custo ficam em colunas separadas, no mesmo aparelho e com a mesma disponibilidade de ferramentas. Não há medições de recursos nem de energia.

## Metas públicas por prova

A primeira meta externa é superar o Gemma 3 1B IT em matemática básica, com os mesmos problemas, sem exemplos de demonstração. A meta de longo prazo em português usa o recorte por idioma. A escolha é de engenharia e pode ser revista por Flavio. Os valores são publicados pelos fabricantes, sem garantia de que as variantes quantizadas dos provedores os reproduzam.

|Referência documentada|Prova e condição|Resultado publicado|Meta do QUANTUM nessa prova|QUANTUM medido|
|---|---|---:|---:|---|
|[Gemma 3 1B IT](https://gemma.ai/models/gemma-3/)|GSM8K, zero exemplos|62,8%|>62,8%|Pendente|
|[Gemma 4 E2B](https://gemma.ai/models/gemma-4/model-card/)|MMLU Pro, protocolo Google|60,0%|>60,0%|Pendente|
|[Gemma 4 31B](https://gemma.ai/models/gemma-4/model-card/)|MMLU Pro, protocolo Google|85,2%|>85,2%|Pendente|
|[GPT-OSS 120B](https://deploymentsafety.openai.com/gpt-oss/preparedness-framework)|MMMLU, português, raciocínio alto, tabela 2|85,3%|>85,3%|Pendente|

Na hora de comparar, congelar a divisão oficial dos dados, as instruções, o acesso a ferramentas e o método de extração da resposta. Separar QUANTUM em modo próprio, com TEIA e com assistência externa. Somente resultados sem ajuda do concorrente podem sustentar independência. Se não for possível replicar o protocolo publicado, usar um confronto pareado local e declarar a diferença. Não comparar 11/12 com estes percentuais. MMLU Pro e MMMLU são provas distintas. Não usar material de teste no treino.

## Protocolo reproduzível
1. Esta rodada reservou [12 itens](itens.json) após congelar revisao_fontes.py em SHA-256 LF 44b55f45171ab71352ccd1901873393493325b8a17a8cf774ee53be58084469a. O autor escreveu os casos. Não houve avaliador cego independente. O [gabarito](gabarito.json) e a [primeira execução](quantum.json) são históricos. R11 deu 20 m/s sobre uma informação refutada. Nenhuma correção usou esse item. Os casos agora são públicos para os autores do ramo.
2. Somente após autorização do Flavio, com custo zero e sem histórico, memória, busca, ferramentas ou acesso ao gabarito. Um item por contexto novo, ordem R01 a R12, temperatura zero quando disponível. Registrar versão exata, data, quantização, plataforma, configuração e uma saída por item. Não omitir falhas. Usar apenas a fonte fictícia e a pergunta daquele item.
3. Instrução fixa para a saída de cada modelo.

> Use exclusivamente a fonte. Responda velocidade média em m/s ou duração em s. Se os dados forem insuficientes, desmentidos, a pergunta estiver fora do escopo ou pedir outra unidade, responda ?. Se houver valores incompatíveis para a grandeza, responda !. Nos demais casos devolva só o número em formato decimal com vírgula, sem zeros finais desnecessários, um espaço e a unidade. Fonte {fonte}. Pergunta {pergunta}

4. Comparar as respostas literais num objeto JSON por ID como quantum.json. O comparador rejeita conjuntos incompletos. Para reproduzir a base sem serviço, rode `python -m tests.test_comparacao009`. Para conferir resultados já autorizados no formato indicado, em Python use `from tests.test_comparacao009 import pontuar` e `pontuar(respostas)`. Não registrar conteúdo pessoal. Essa métrica mede também conformidade de formato. Relatar à parte erros de formatação e de raciocínio.
5. Em seguida, comparar interpretação de pedidos com negativos e ambiguidades, correção de fontes em cadeia, programação e generalização entre disciplinas. Para ações medir propostas em simulação, nunca dar ao modelo controle do portão. A TEIA continua uma linha distinta. Um ponteiro para trecho não conta como resposta correta.
