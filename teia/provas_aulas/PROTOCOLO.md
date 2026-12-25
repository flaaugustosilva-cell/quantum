# A TEIA faz as atividades do Módulo 1 (medição, sem versão nova)

Escrito em 25/12/2026, antes de rodar. Pedido do Flavio: "Coloque a teia para testar".
Leitura seguida: a TEIA como está responde às atividades das aulas. Nada é treinado nem ajustado.

- **Quem responde:** v123 congelada (`auditoria123/modelo.gz`, sha256 `14e35504…`), a única versão feita para
  questões de aula. A v121, indicada para o QUANTUM, só lê pedidos. A v122 aparece ao lado, só para comparar.
- **Aulas:** `universidade/conteudo/percursos/M01.U02.js` a `U08.js` no commit `78c5413`. A U01 aparece à parte,
  porque a v123 treinou com questões e exercícios dela. A v123 também escolheu um número do modelo usando
  textos antigos das unidades 2 e 3: a soma principal é U02 a U08, e a de U04 a U08 confere essa ressalva.
- **O que ela lê antes:** o texto da aula, sem dicas, explicações nem respostas. Nas duas perguntas de sondagem,
  nada. Uma segunda coluna mostra o resultado sem ler a aula.
- **Tipos:** escolha entre 3, classificar (3 rótulos) e escolha entre 2. Respostas escritas, experiências,
  revisões e as `prova-NAO-ABRIR` ficam de fora. Nada foi aberto dessas provas.
- **Comparações:** acaso, alternativa mais longa, mais curta, a que mais repete palavras da aula e a que evita
  palavras absolutas (`só`, `sempre`, `nunca`, `todo`, `nenhum`, `qualquer`, `apenas`, `jamais`, `tudo`, `nada`,
  `impossível`, `certeza`). Empate: a primeira.
- **Quando dizer que ela aproveitou a aula:** nas U02 a U08 juntas, acertar mais que o acaso (binomial exata por
  simulação de cada questão, p < 0,05) **e** mais que a melhor dessas regras (sinal pareado unilateral, p < 0,05).
  Faltando um, o resultado é "não demonstrado". Mesmo cumprindo os dois, não é domínio.
- **Qualidade das perguntas:** unidade em que uma regra cega passa de 60% nas questões de 3 é anotada como fácil
  de adivinhar. As questões que a TEIA erra dizendo saber são lidas uma a uma, para ver se o texto é ambíguo.
  Essa leitura é opinião do Claude.
- Uma execução, com PYTHONHASHSEED 1 e 2, que devem dar igual.
