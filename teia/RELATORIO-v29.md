# QUANTUM Teia v29.0

Integração inicial: uma pergunta controlada é avaliada pelo mecanismo simbólico da v28 e seus conceitos conhecidos são usados como sementes no motor compacto da v27. A propagação retorna até oito associações por padrão; elas são explicitamente rotuladas como exploratórias e não alteram o valor lógico nem escrevem fatos. O motor C/OpenMP pode ser selecionado explicitamente; o padrão é Python.

## Validação

Compilação Linux: `gcc -O3 -shared -fPIC -fopenmp paralelo270.c -o /tmp/libteia29.so`.
`TEIA29_LIB=/tmp/libteia29.so python -m unittest discover -q`: 165 testes executados, 163 aprovados, 2 pulados, zero falhas. Quatro novos testes cobrem associação, separação de verdade, equivalência nativa com quatro threads e limites.

## Limitações

A ativação apenas contextualiza a resposta; não seleciona provas nem altera a dedução simbólica. A teia é reconstruída por consulta e a seleção percorre todos os conceitos; não foi medida a latência ou RAM integrada em grande escala. As consultas simbólica e associativa usam snapshots separados; não há garantia de consistência perante escritores concorrentes. Linguagem controlada, dados sintéticos, Linux; Windows/Android e versões 30–35 não validados. O projeto principal não foi alterado. A biblioteca nativa não é distribuída como binário; deve ser compilada localmente.
