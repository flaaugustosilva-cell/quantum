# A1 — Autonomia de desenvolvimento (planejamento, 12/12/2026)

Objetivo: o Flavio estuda, e o desenvolvimento anda com o mínimo de intervenção dele. Pedidos em linguagem natural,
pelo celular, com o notebook desligado. Ele só entra em decisões estratégicas, custos, permissões, riscos relevantes
e validação pessoal.

Isto é **planejamento**. Nada aqui cria comunicação externa automática, conta, chave ou permissão nova. Cada item
marcado "decisão" espera o "sim" do Flavio.

Ciclo e autonomia: afeta o **desenvolvimento** do QUANTUM, não o QUANTUM em execução. O portão, a auditoria e a
lista de parada continuam valendo.

## 1. Onde estamos e o que muda

| Objetivo | Hoje (depois do U1/Q1) | Próximo passo | Precisa do Flavio? |
|---|---|---|---|
| Programar pelo celular | Claude (app / claude.ai/code) e Codex trabalham em ramos; `github.dev` para editar | Nada novo: já funciona | Não |
| Testes remotos | CI privado (`.github/workflows/ci.yml`): suíte Python, app, build, espelho, vazamento, ponte | Ligar o CI juntando o U1 | Juntar o U1 |
| Correção automática de falhas | O agente que abriu o PR acompanha o CI e corrige no mesmo ramo (até 3 tentativas por via, regra do `CLAUDE.md`) | Padronizar em A1.2 | Não |
| Documentação automática | O agente atualiza `HISTORICO.md`/`BACKLOG.md` no mesmo ramo | Teste de CI que exige item no `HISTORICO.md` quando o código muda | Não |
| Revisão independente | Subagente `revisor-independente` (Claude); Codex e Claude revisam o PR um do outro | "Revisão cruzada" na seção Passagem do PR | Não |
| Preparar versões | Manual | Tag `vX.Y.Z` e notas tiradas do `HISTORICO.md` depois de cada merge (agente) | Não |
| Publicação controlada (app público) | Exportar + vazamento + PR manual | U2: o agente abre o PR no público; você junta pelo app do GitHub | **Decisão D-A1** |
| Recuperar versão anterior | Git + backup do app + service worker "rede primeiro" | Roteiro único de reversão (privado, público, aparelho) | Não |
| Relatórios simples | Resposta no fim de cada pacote | Mesmo formato sempre: concluído, testado, depende do notebook, funciona no celular, depende de você, próximo | Não |
| Pedidos em linguagem natural | Chat do projeto → coordenador → thread | Nada novo | Não |
| Juntar arquivo que governa o sistema sem o notebook | Impossível: a frase é digitada no `.ps1` no Windows | Ver seção 3 | **Decisão D-A2** |

## 2. GitHub como ponto central (fim do copiar e colar entre ChatGPT e Claude)

1. **Tarefa = Issue** no repositório privado, com rótulos `agente:claude`, `agente:codex` e `precisa-flavio`. Você
   pode criar pelo app do GitHub ou pedir no chat; o coordenador cria.
2. **Trabalho = ramo + PR em rascunho**, um agente por ramo (`codex/…`, `claude/…`). A descrição do PR tem a
   seção **Passagem**: o que foi feito, testes com números, o que falta e as decisões pendentes.
3. **Revisão = comentário no PR.** O Claude lê o PR do Codex direto no GitHub (e o contrário), sem você copiar nada.
   O ChatGPT/Codex trabalha no mesmo repositório pela integração dele com o GitHub.
4. **Conteúdo pedagógico do GPT** (aulas, perguntas, objetivos) chega como arquivo num PR (`universidade/conteudo/…`),
   não como mensagem copiada. O CI confere IDs e build.
5. **Verdade = CI verde + seção Passagem.** Ninguém declara teste que não rodou.

Limite: um agente só "vê" o trabalho do outro quando alguém pede ("revise o PR 15"). Não há comunicação automática
entre os dois serviços, de propósito (sua regra).

## 3. O único gargalo real: juntar arquivos que governam o sistema pelo celular

A frase "CONFIRMO ARQUIVOS QUE GOVERNAM <commit>" existe para que **nenhum agente** consiga juntar uma mudança de
governança sozinho. Hoje ela só pode ser digitada no notebook. Alternativas:

| Opção | Segurança | Custo | Notas |
|---|---|---|---|
| **A. Manter no notebook** (recomendada agora) | Alta | 0 | Mudanças de governança são raras; o resto anda pelo celular |
| B. Comentário "/pode-juntar …" no PR, executado por um job do CI | **Baixa** | 0 | Os agentes usam a sua conta do GitHub e também podem comentar: não prova que foi você |
| C. GitHub Pro + proteção de ramo com aprovação obrigatória | Média-alta | ~US$ 4/mês | Paga: só com o seu "sim"; os agentes ainda agem pela sua conta, então exige revisão de quem pode aprovar |
| D. Assinatura com chave física/passkey do celular | Alta | 0 | Complexa; estudar na A1.5 |

Recomendação: A agora, D como estudo. B fica rejeitada.

## 4. Pacotes

| Pacote | Conteúdo | Depende de | Chance |
|---|---|---|---|
| A1.1 | Modelos de Issue e de PR (seção Passagem), rótulos, `AGENTS.md` com o fluxo | U1 juntado | 80–90% |
| A1.2 | Correção automática: o agente acompanha o CI do próprio PR e corrige rotina | A1.1 | 70–85% |
| A1.3 | Versões e reversão: tag por merge, notas automáticas, roteiro único de reversão | U1 | 75–90% |
| A1.4 | Publicação controlada do app (U2): exportar, vazamento, PR no público, `importar` depois | D-A1 | 65–80% |
| A1.5 | Estudo: aprovação de governança pelo celular (opção D) | — | 30–50% |

## 5. Decisões do Flavio (agrupadas)

- **D-A1:** como o PR chega ao repositório público. Recomendado: uma sessão do Claude recebe acesso de escrita ao
  público só quando for publicar, e você junta pelo app do GitHub. Nenhuma chave fica guardada. Alternativa: uma
  chave de implantação guardada nos segredos do Actions, que é automática mas fica permanente.
- **D-A2:** manter a frase no notebook (recomendado) ou estudar a opção D.
- Relatório semanal automático no chat do projeto: só se você quiser (é interno, mas é uma rotina nova).
