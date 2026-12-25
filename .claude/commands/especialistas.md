---
description: Roda uma rodada dos especialistas (avaliar, corrigir e melhorar o QUANTUM e a Universidade)
---

Faça UMA rodada de revisão com os especialistas de `.claude/agents/especialista-*.md`. Pedido do Flavio em 23/12/2026.
Argumento opcional: número da rodada (1 a 4) ou nome de um especialista. Sem argumento, faça a rodada seguinte à última do registro.

| Rodada | QUANTUM | Universidade e ponte |
|---|---|---|
| 1 | `especialista-privacidade-etica` | `especialista-pedagogia` |
| 2 | `especialista-ia-dados` | `especialista-avaliacao` |
| 3 | `especialista-engenharia` | `especialista-conteudo` |
| 4 | `especialista-organizacao` e `especialista-produto` | `especialista-interface` |

a) **Estado.** Leia o registro (`/mnt/project-files/especialistas/REGISTRO.md` na nuvem; se não existir, comece pela rodada 1 e crie-o ali; no PC, sem essa pasta, só responda no chat) e `docs/estado/CONTEXTO_ATIVO.md`. Veja o que mudou desde a
última vez de cada especialista da rodada. Se nada mudou na área dele, não o chame: anote "sem mudança" e siga. Isso poupa o limite do plano.

b) **Alvo.** Revise a versão mais nova de cada parte, mesmo que ainda não esteja na `main`, e diga qual commit foi lido. Use cópias separadas (`git worktree`).

c) **Chamada.** Chame cada especialista uma vez, em paralelo, com: pasta e commit, o que mudou, os achados ainda abertos da área e os documentos
de referência. Se o tipo de agente não estiver disponível, chame o `revisor-independente` (também só `Read, Grep, Glob`) e mande-o seguir o arquivo do especialista; se nem ele existir, não rode e avise. Nunca use agente com mais ferramentas. Cole a lista de arquivos do alvo.
O subagente não vê a conversa.

d) **Conferência.** Abra a linha citada em cada achado crítico, alto ou médio antes de aceitar. Descarte o que não se confirmar e diga quantos foram descartados.
As fontes que o especialista de conteúdo pedir vão para o registro, para conferir quando o Flavio pedir: a rodada não usa rede além do GitHub.

e) **Correção.** Corrija sozinho só o que for pequeno, reversível, com teste e fora do `manifesto_governanca.json`, num ramo próprio
`claude/especialistas-<data>`, com um só PR por rodada. Se o PR da rodada anterior ainda estiver aberto, continue nele. Nunca faça commit no ramo de outra
conversa nem num ramo congelado: entregue o achado a ela. No máximo 3 correções por rodada. A suíte passa antes do envio.
Correção que toque privacidade, portão, memória ou envio passa uma vez pelo `revisor-independente`. A rodada **nunca junta na `main` e nunca publica**, mesmo com a autorização permanente.

f) **Só o Flavio decide:** arquivo governado, conteúdo oficial das aulas, publicação, versão nova da TEIA, apagar qualquer coisa e tudo na lista de parada do `CLAUDE.md`.

g) **Registro.** Atualize o registro: data, rodada, commits lidos, achados (número, gravidade, estado) e o que foi corrigido. Feche os que já se resolveram.

h) **Resposta ao Flavio.** Português simples, até 120 palavras: o que foi corrigido, o achado mais importante e, no máximo, uma decisão para ele.
Se nada relevante apareceu, uma linha basta.
