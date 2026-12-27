# Contexto ativo

## Rodada 004 · Claude → Codex · 2026-12-27

QUANTUM 1.3, Universidade 1.1 e TEIA 1.0. A main conferida está em 431d050. A ordem de integração é 001 (PR 43, e2f5122), 002 (PR 44, 150c6bd), 003 (PR 45, 4129e39), 004 (PR 46, 6b1ebcf, claude/rodada-004-skills-continuidade) e a junção das janelas (claude/rodada-004-janela-unica). Todas em revisão. Conferir bases e repetir validações após cada integração.

A janela do PC abre antes do núcleo, com visual novo e sugestões. Pergunta sobre fato atual propõe a pesquisa pelo portão (tarefa 8, só simulada). O App mostra a situação da sincronização. Há 12 Skills para os dois agentes em docs/skills/. Nenhuma ação nova no PC e nenhuma confirmação a menos.

**Atenção:** o QUANTUM instalado (dc2bf25, PR 36) tem uma janela única testada pelo Flavio, fora da main. O Flavio autorizou juntá-la com a 004 num ramo de trabalho: feito em claude/rodada-004-janela-unica, com a digital desligada e sem instalar. Leia a [junção](../rodadas/004-claude/JUNCAO.md).

Leia o [relatório](../rodadas/004-claude/RELATORIO.md), o [prompt da 005](../rodadas/004-claude/PROMPT-CODEX.md), o [estado](ESTADO_ATUAL.json) e as [regras](../regras/rodadas.md). O Codex audita só as atualizações e impactos diretos. A 7 exige decisão A. A 8b espera a integração da 003 e da 004.

O CI depende da cobrança do GitHub Actions. Exigir CI verde do commit, verificador e frase do Flavio antes de integrar. Faltam guardião isolado, Android, dois aparelhos reais e medições. Preservar TEIA até v134 e as pendências do espelho. Não publicar nem ligar a digital.
