# Contexto ativo

Em 2026-12-27, a `main` conferida era `431d050` (PR 35), com o PC na versão histórica 2.0.0. Sobre ela há duas
propostas em revisão, uma em cima da outra: a rodada 001 (`codex/rodada-001-comandos`, `e2f5122`, PR 43) e a 002.
Nada disso está na `main`. A 001 entra primeiro.

## Rodada 002 · Claude → Codex

QUANTUM 1.1, TEIA 1.0 e Universidade 1.0. Audite somente as atualizações e seus impactos diretos.

- O ramo `claude/wonderful-franklin-7hm1d4` leva o caminho do modelo para `caminho_modelo.py` (5c), faz o plano B
  respeitar um nome dito há pouco e mostra no `status` o que saiu do computador na última pergunta.
- Leia o [relatório da 002](../rodadas/002-claude/RELATORIO.md) e o
  [prompt da 003 para o Codex](../rodadas/002-claude/PROMPT-CODEX.md). A fonte é o
  [estado em JSON](ESTADO_ATUAL.json). As regras estão nas [rodadas de atualização](../regras/rodadas.md).
- O CI não roda: o GitHub recusa iniciar os trabalhos por pagamento ou limite de gasto da conta. Só o Flavio resolve.
- Antes de integrar: CI verde do commit, teste no PC, verificador e a frase pessoal do Flavio, para cada PR.
- A TEIA tem pesquisa até a v134 e sugestões opcionais no PC. A Universidade tem 71 arquivos pendentes
  de publicação no espelho. Não publicar, ligar serviços ou iniciar pesquisa nova por conta própria.

## Retomada

Compare a base e os PRs com o Git atual. Não escreva no ramo do outro agente. A próxima prioridade liberada é
a 6 (ficha única de ferramenta), sem mudar o prompt medido do planejador. Comando novo só depois de integrar a 5a.
Atualize este resumo junto com o JSON, o relatório e o prompt da rodada concluída.
