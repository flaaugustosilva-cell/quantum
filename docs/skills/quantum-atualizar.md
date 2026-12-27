# quantum-atualizar

## Objetivo

Entregar uma rodada verificável no ramo próprio, pronta para o Flavio decidir.

## Quando usar

Fazer uma rodada completa do QUANTUM (auditoria, grande atualização, testes, revisão, documentos e passagem) ou retomar uma rodada parada.

## Procedimento

1. Siga `docs/regras/rodadas.md` do começo ao fim. Esta Skill só dá a ordem.
2. Confira `docs/estado/ESTADO_ATUAL.json` (campo `rodada`), o último commit do PR anterior e `git status`. Crie o ramo a partir dele.
3. Guarde a base: rode `quantum-testar` numa cópia limpa do commit de partida antes de mudar algo.
4. Audite com `quantum-auditar`. Escreva escopo, estimativa e critérios antes do código.
5. Implemente em passos com teste. Atualize `versao.py`, o App e o estado juntos quando a versão mudar.
6. Feche com `quantum-documentar`.

## Limites

- Um agente por ramo. Sem force push. Sem integrar, publicar ou ligar nada.
- Limites gerais: `CLAUDE.md`, a lista de parada e o manifesto. Esta Skill não dá permissão nova.

## Validação

- `python -m unittest tests.test_rodadas` e a suíte completa passam no conjunto final.

## Resultado esperado

Commit no ramo próprio, PR em rascunho com a seção Passagem, relatório e prompt.
