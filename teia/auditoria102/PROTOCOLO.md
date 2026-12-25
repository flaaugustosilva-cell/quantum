# v102 — dizer "não sei" em vez de errar sem avisar (protocolo)

**Autorizada pelo Flavio em 22/12/2026, às 17:36 UTC: "Sim, autorizo a v102".** Ele respondeu à pergunta que descrevia a v102 como a tentativa de corrigir os erros que a v101 comete sem avisar.

| Item | Limite |
|---|---|
| Escopo | Só a v102, em `teia/`: `teia1020.py`, testes, avaliação e relatório. Biblioteca padrão, sem rede, sem LLM, sem dado pessoal, sem ligação com o QUANTUM ou o App. |
| Ramo | `claude/project-thread-27cddo`, a partir de `52f4bab`. A autorização não cobre `main`, publicação nem v103. |
| Tentativas | Dois candidatos no máximo, como na v101. Publica o relatório, positivo ou negativo, e para. |

## Pergunta

A v101 responde aceito ou recusado. A v102 pode responder também **não sei**. Ela reconhece quando sua hipótese não cobre o que os textos de treino mostram?

- **Nula:** a v102 não corta os erros silenciosos pela metade, ou só faz isso calando também onde a v101 acerta.
- **Alternativa:** corta ao menos pela metade, sem perder utilidade.

## Dados

As dez famílias da v101 já foram vistas e agora servem só para desenvolvimento. `retidas.py` traz oito famílias novas, com o mesmo formato (120 textos válidos de treino, 40 válidos e 40 inválidos inéditos):

| Família retida | O que testa |
|---|---|
| `Rotacao` | Dependência entre trechos que o aprendiz não sabe expressar |
| `MesmoTamanho` | Trechos livres ligados só pelo tamanho |
| `MesmaContagem` | Duas listas com o mesmo número de itens, mais longas no teste |
| `Diferentes` | Proibição que só aparece pela ausência |
| `DuasOpcoes` | Duas partes facultativas coladas |
| `Independentes`, `Registros`, `Etiqueta` | Vigias: a dúvida aqui é, em geral, excesso de cautela |

Controle: `Aleatoria`. **Sementes finais:** `<sha256 de teia1020.py>:<0 a 29>`. As retidas passaram só pela checagem do oráculo; nem a v101 foi medida nelas.

**Limite declarado:** a mesma IA escreve dados e candidato e conhece as definições retidas. É autoavaliação. Nenhum operador pode ser criado para uma família retida, e todos os operadores embutidos serão listados no relatório.

## Medidas

Cada resposta é acerto, erro silencioso ou não sei, sobre todos os textos. **Utilidade** = acertos menos erros silenciosos; "não sei" vale zero. Médias por família e intervalos de 95% por reamostragem pareada das instâncias dentro de cada família, 10.000 repetições.

Comparadores (`comum.py`): v101; v101 só com nota interna de 95% ou mais; v101 só dentro da faixa de tamanho do treino; v101 só quando concorda com n-gramas de caracteres.

## Linha de base nas dez famílias conhecidas (24 instâncias)

Acerto / erro silencioso / não sei, em %. [Por família](linha-de-base.txt).

| v101 | Nota mínima | Faixa de tamanho | Concordância |
|---|---|---|---|
| 88,0 / 11,5 / 0,4 | 77,6 / 6,6 / 15,8 | 74,9 / 6,4 / 18,7 | 61,8 / 1,5 / 36,7 |

Cada regra simples reduz erros, mas cala muito mais do que corrige: nenhuma supera a utilidade da v101.

## Portões, fixados antes do candidato

**Técnico:** suíte sem regressão nas duas modalidades; respostas iguais com outro `PYTHONHASHSEED`; reversibilidade de 100%; nenhuma dependência nova; `teia1010.py` intacto.

**Científico, todos obrigatórios, nas oito retidas:**
1. Erros silenciosos de no máximo metade dos da v101, com o intervalo da diferença abaixo de zero.
2. Utilidade maior que a da v101 e que a do melhor comparador simples, com os dois intervalos acima de zero.
3. Nas três vigias, em média, no máximo 5 pontos de acerto a menos que a v101.
4. Falsa estrutura no controle em no máximo 10% das 30 instâncias.
5. Representação mediana de até 8 KiB, treino p95 de até 1 s e consulta p95 de até 1 ms.

Falhou um portão, o resultado é negativo e o módulo fica opcional. Nenhum limite muda depois da medição.

**Estimativa:** entre 35% e 55% de chance de cumprir tudo. É um julgamento, com um só caso próximo (v101) e histórico misto em abstenção (v66 e v93). `Diferentes` é a mais provável de falhar. Impacto esperado: médio.
