# v104 — aprender gramática com recursão (protocolo)

Dentro do lote v103 a v107, autorizado pelo Flavio em 22/12/2026 (ver `ESTADO_ERA_II.json`). Base: `3538710`. A v103 foi negativa: a gramática recusava calada textos mais fundos que o treino.

## Pergunta

Com 120 textos válidos e 60 contraexemplos, a TEIA aprende uma gramática com recursão que aceita textos mais longos e fundos que os do treino e recusa os que quebram a regra?

- **Nula:** acerto abaixo de 85% ou erro calado acima de 5% nas gramáticas retidas.
- **Alternativa:** acerto de pelo menos 85% com erro calado de até 5%.

O analisador que recebe a gramática pronta acerta 100% por definição; é o oráculo. "Empatar" foi traduzido em ficar a até 15 pontos dele.

## Dados

`gramaticas.py` sorteia, por instância, o texto de cada terminal (separadores e um léxico de 6 palavras sem prefixos comuns). Treino: 120 textos de profundidade até 2 (completada com 3 e 4 quando a língua é pequena) e 60 contraexemplos próximos. Teste: 40 válidos com mais terminais que qualquer texto do treino e 40 inválidos próximos deles. Nas gramáticas sem recursão, o teste traz combinações inéditas. O oráculo é um reconhecedor de Earley sobre a gramática verdadeira.

| Desenvolvimento | Retidas |
|---|---|
| `Parenteses`: S → w \| w a S f | `Espelhada`: S → x S x \| y S y \| w |
| `AnBn`: S → w y \| w S y | `Dyck`: S → w \| a S f S |
| `Listas`: listas de palavras e listas | `Bloco`: palavras seguidas de yⁿzⁿ |
| `Expressoes`: soma e produto com parênteses | `Logica`: F → w \| n F \| a F o F f |
| `Envolve`: S → x S y \| w \| w w | `SeEntao`: S → w \| i S e S |
| `Sequencia`: w s w \| w s w s w | `Registro` (vigia, sem recursão): w s w t w |

Controle: textos aleatórios como válidos e como contraexemplos. Sementes finais: `<sha256 de teia1040.py>:<0 a 29>`. As retidas só passaram pela checagem do oráculo. Autoavaliação: a mesma IA escreve dados, candidato e avaliação.

## Linha de base no desenvolvimento (24 instâncias)

Acerto / erro calado / não sei, em %. [Por gramática](linha-de-base.txt).

| v103 (só válidos) | n-gramas de caracteres |
|---|---|
| 70,4 / 7,3 / 22,4 | 68,0 / 32,0 / 0,0 |

## Portões, fixados antes do candidato

**Técnico:** suíte sem regressão nas duas modalidades; respostas iguais com outro `PYTHONHASHSEED`; nenhuma dependência nova; módulos anteriores intactos.

**Científico, todos obrigatórios, nas seis retidas:**
1. Acerto médio de pelo menos 85%.
2. Erro calado médio de até 5%.
3. Utilidade (acertos menos erros calados) acima da v103 e dos n-gramas, com os dois intervalos de 95% acima de zero.
4. Na vigia, no máximo 5 pontos de acerto a menos que a v103.
5. Falsa estrutura no controle em até 10% das 30 instâncias.
6. Representação mediana de até 64 KiB, treino p95 de até 2 s e consulta p95 de até 5 ms.

**Estimativa:** entre 25% e 45%. Aprender gramáticas livres de contexto só com exemplos é um problema difícil em geral; os contraexemplos ajudam, e as retidas incluem estruturas que nenhuma gramática de desenvolvimento tem (`Dyck`, `SeEntao`).
