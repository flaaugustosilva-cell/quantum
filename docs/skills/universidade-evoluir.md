# universidade-evoluir

## Objetivo

O estudante aprende e retoma com menos atrito, sem perder progresso.

## Quando usar

Melhorar a Universidade Pessoal: aulas, percurso, idiomas, revisão, uso sem internet ou o build do App.

## Procedimento

1. Edite só em `universidade/`. O `index.html` e o `sw.js` são gerados.
2. Preserve os IDs `Mxx.Uyy`, as chaves `up_*` e a gravação única por `UPNucleo`.
3. Rode `python universidade/fonte/build_app.py` e `python ferramentas/espelho_universidade.py pendentes`.
4. Escreva a mudança em `universidade/CHANGELOG.md` e ajuste `VERSAO` em `app/universidade.js`.

## Limites

- Não publique: só o Flavio junta no repositório público. Conteúdo didático novo precisa de fonte e da revisão dele.
- Limites gerais: `CLAUDE.md`, a lista de parada e o manifesto. Esta Skill não dá permissão nova.

## Validação

- Testes do App, build repetido igual e progresso fictício preservado.

## Resultado esperado

App reconstruído, testado e com o histórico escrito.
