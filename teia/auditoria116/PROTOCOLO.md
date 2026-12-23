# v116 — aprender sozinha com pedidos escritos por pessoas, em computador fraco (protocolo)

Pedidos do Flavio em 23/12/2026: "Agilize o processo de aprendizagem autônomo e comece a treinar ela para
se aproximar da linguagem natural humana" (06:24 UTC) e "Construa uma estrutura que seja potente com hardware
fraco. Faça pesquisa, testes, estude e experimente" (06:26 UTC). Só em `teia/`. Base: `7fbb5dc` e o resultado
da v115.

## Pergunta

Uma estrutura sem tokens, em Python puro, que ajusta a própria receita, entende pedidos escritos por
pessoas bem melhor que a TEIA atual, cabendo num computador fraco?

- **Nula:** não supera as outras estruturas leves, ou não cabe no orçamento.
- **Alternativa:** supera, com "não sei" honesto e dentro do orçamento.

## Dados

MASSIVE 1.1, português de Portugal, CC BY 4.0 (`textos_publicos/LEIA-ME.md`): 11.514 pedidos de treino,
2.033 de validação e 2.974 de teste, divisões oficiais, 60 intenções. **É a primeira prova da Era II que não
foi escrita por quem fez o modelo.** O teste oficial só é lido por `avaliar.py`. Declarado: antes, vi uma
frase do teste (a primeira do arquivo) e a contagem das intenções somando as três divisões; 199 frases do
teste também existem no treino oficial, por isso o acerto nas inéditas é relatado à parte.

## Estruturas comparadas (validação, mesmo treino, `estruturas.py`)

| Estrutura | Acerto | Treino | Resposta |
|---|---|---|---|
| Pesos com folga (candidata) | 83,3% | 4 a 16 s | 0,15 ms |
| Rede pequena, estilo fastText | 81,9% | 13 s | 0,08 ms |
| Bayes complementar | 77,1% | 0,5 s | 0,74 ms |
| Frases vizinhas | 76,8% | 0,5 s | 4,26 ms |
| Hiperdimensional, 8.192 bits | 67,7% | 1,8 s | 0,14 ms |
| TEIA atual (v111 e v114) | 45,8% | 0,3 s | 0,47 ms |

Referência publicada, não medida aqui: XLM-R Base, com cerca de 270 milhões de parâmetros, 86,7% no teste
pt-PT (FitzGerald e outros, 2022, tabela 8, <https://arxiv.org/abs/2204.08582>). Leituras que orientaram a escolha: fastText
(<https://arxiv.org/abs/1607.01759>) e HyperEmbed (<https://arxiv.org/abs/2003.01821>).

## Candidato e ciclo

`teia1160.py`, com a receita que o ciclo autônomo escolheu (`ciclo.json`): 34 treinos em 88 s, em 4 núcleos,
sem intervenção. Ela ficou com palavras e começos de palavra de 5 letras. A primeira versão do ciclo mudava uma coisa
por vez; a segunda também testa pares de mudanças. As duas chegaram à mesma receita. Limite de certeza
aprendido na validação para 5% de erro entre as respostas.

## Portões, fixados antes de abrir o teste

1. Limite inferior de 95% do acerto de pelo menos 80%.
2. Diferença para cada outra estrutura com limite inferior acima de zero; para a rede pequena, acima de
   −1 ponto (ela é a única próxima na validação).
3. "Não sei" honesto: até 7% de erro entre as respostas dadas, respondendo pelo menos 65% dos pedidos.
4. Controle com intenções embaralhadas: até 15% de acerto.
5. Computador fraco: resposta até 5 ms (p95), arquivo até 4 MB, memória do modelo até 128 MB, treino até 5 min.
6. Modelo salvo e reaberto responde igual.
Técnico: suíte sem regressão nas duas modalidades, respostas iguais com outro `PYTHONHASHSEED`, nada muda
nas versões anteriores, sem dependência nova, `eval`, `exec` nem rede; a TEIA não importa o QUANTUM.

Intervalos por bootstrap das frases, 2.000 repetições. O teste é aberto uma vez. As versões v117 a v121
que usarem o MASSIVE precisam declarar que ele já foi visto uma vez.

## Chance estimada (julgamento, não teste)

Entre 65% e 85%: a validação é do mesmo tipo que o teste. O maior risco é o portão 2, contra a rede pequena.
