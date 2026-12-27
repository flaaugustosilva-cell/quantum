# Contexto ativo

Em 2026-12-27, a `main` conferida era `431d050` (PR 35). Ela já reúne QUANTUM, TEIA e Universidade.
Naquela base o PC estava na versão 2.0.0 com menus e guardião. A digital ficou fora. O estado de 22/12 ficou no Git.
Não use os commits das integrações antigas para liberar a versão atual.

## Rodada 001 · Codex → Claude

QUANTUM 1.0, TEIA 1.0 e Universidade 1.0. Audite somente as atualizações e seus impactos diretos.

- A proposta do ramo `codex/rodada-001-comandos` reorganiza os comandos (5a/5b), inclui busca na ajuda
  e estabelece as [rodadas de atualização](../regras/rodadas.md).
- Leia o [relatório da 001](../rodadas/001-codex/RELATORIO.md) e o
  [prompt da 002 para Claude](../rodadas/001-codex/PROMPT-CLAUDE.md). A fonte é o
  [estado em JSON](ESTADO_ATUAL.json).
- Antes de integrar, confira a revisão de governança, o CI do commit, os testes do PC e a frase pessoal
  no verificador. O relatório distingue o que rodou na nuvem do que ainda exige o Windows.
- A TEIA tem pesquisa até a v134 e sugestões opcionais no PC. A Universidade tem 71 arquivos pendentes
  de publicação no espelho. Não publicar, ligar serviços ou iniciar pesquisa nova por conta própria.

## Retomada

Compare a base e o PR com o Git atual. Não escreva no ramo do outro agente. A próxima prioridade
liberada é a 5c, com testes que preservem a separação entre provedores e as autorizações.
Atualize este resumo junto com o JSON, o relatório e o prompt da rodada concluída.
