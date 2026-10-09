# QUANTUM — Backlog

Este arquivo é o **resumo**: a ordem de trabalho e quem faz o quê. É lido inteiro a
cada chat, por isso fica curto. Os detalhes de cada tarefa, as ideias e as trilhas
de longo prazo estão em [`BACKLOG-REFERENCIA.md`](BACKLOG-REFERENCIA.md) (seções
**Agora** e **Depois** incluídas): leia só a seção da tarefa atual. Cada tarefa tem
um critério de pronto. Problemas novos que não sejam falha crítica entram em
**Depois**, lá, e não bloqueiam a tarefa atual.

## Ordem única de trabalho (organizada em 08/10/2026)

Esta tabela só **ordena** o que já está descrito no `BACKLOG-REFERENCIA.md`; não muda nenhum
critério de pronto. Uma de cada vez, de cima para baixo. O que depende de algo
fora do nosso controle (limite do Groq, decisão do Flavio) é pulado e volta
quando liberar.

| # | Tarefa | Por quê agora | Modelo e esforço |
|---|---|---|---|
| 1 | **T21b** — corrigir a `analisar` (**feita na v1.14.1**) | O Bloco G mostrou que a conferência de citações não funciona; sem isso a 1b e a 2 não valem a pena | Copilot Plan, Sonnet médio; revisão do Claude, Sonnet alto |
| 2 | Rodar o Bloco G de novo, **só `qwen3:1.7b desligado`**, na v1.14.2 — **feita (3ª rodada: 16 a 17/28, 0 FC; 21 não atingido)** | O que falta é a classificação do modelo, não o filtro |
| 3 | **Lentidão do modo local** (**feita em 09/10: ajustes (a) a (b), medição do phi4-mini e decisão no `HISTORICO.md`; ideias que sobraram em "Depois"**) | Define qual modelo local vale a pena (inclui phi4-mini, llama3.2:3b, gemma3:1b) | Flavio mede; Claude analisa, Sonnet médio |
| 4 | **Programa de estudo de cibersegurança** e decisão da **T20** (**feita em 09/10**: `docs/ciberseguranca.md`; decisões e T20a/b/c na seção T20 do `BACKLOG-REFERENCIA.md`) | A T20 espera a decisão do Flavio | Desenho em Opus alto (uma rodada) |
| 5 | **T22** — métricas por versão (**feita em 09/10: `avaliacoes/METRICAS.md`**) | Mostra se cada versão melhora ou piora | Sonnet médio |
| 6 | **T23** — limpeza de texto compartilhada (absorve `limpar_para_modelo` da T21) | Tira a duplicação antes de abrir novas fontes | Desenho: Opus alto; código: Claude Code, Sonnet alto |
| 7 | **T24b** — pasta `dados/` | Arrumação | Claude Code, Sonnet alto |
| 7b | **T20c** — portas em escuta no `sistema` | Percepção, só leitura, sem rede | Sonnet médio |
| 7c | **T20b** — auditoria do próprio código por regras fixas | Mexe no registro do portão | Desenho: Opus alto; código: Sonnet médio |
| 7d | **T20a** — consulta de CVE no NVD | Fonte nova: só depois da T23 | Sonnet médio; revisão Opus alto |
| 8 | **T3 (Groq)** e **T11 etapa 2** + provedor NVIDIA | Só quando o limite 429 do Groq liberar | T3: Flavio roda, Claude dá notas, Sonnet médio. T11: Claude Code, **Opus alto** (mexe em privacidade) |
| 9 | **T21 fases 1b e 2** e ajustes pequenos | Só se a `analisar` medir bem na repetição | 1b: revisão em Opus alto (governança); 2: Sonnet médio |
| 10 | **T19 etapa 2** | Depende das decisões acima sobre fontes | Plano: Opus alto; código: Sonnet médio |
| 11 | **Auditoria de marco antes da primeira ferramenta que altere algo** (a T12, a T13 e a T14 já estão **feitas**: v1.9.0, v1.10.0 e v1.11.0) | O portão, a percepção e as experiências existem, mas nenhuma ferramenta real altera nada ainda | Opus, alto, uma rodada |

Trilhas e ideias de longo prazo (econômica, automação, conhecimento amplo,
ideias com travas) e a lista **Depois** não entram na ordem: são consultadas
quando uma tarefa da tabela tocar no assunto. Todos esses textos e os detalhes de
cada tarefa estão em `BACKLOG-REFERENCIA.md`: para ver a lista de seções, rode
`grep -n "^#" BACKLOG-REFERENCIA.md` e leia só a da tarefa atual (procure o código
dela, por exemplo T20, ou o nome, por exemplo "Lentidão do modo local").

## Quem faz o quê

Desde 09/10/2026: **só o Claude Code programa**; o Copilot está aposentado e o
Flavio decide o merge (ver "Fluxo de trabalho" e "Economia do limite do plano"
no `PROJETO.md`). Onde o texto antigo de uma tarefa diz "Copilot", leia
"Claude Code"; os campos de modelo e esforço continuam valendo.

| Responsável | Tipo de tarefa |
|---|---|
| **Flavio** | Medições reais no PC, "pode juntar" |
| **Claude Code** | Planejar, implementar, testar, revisar, documentar e fazer o Git |
| **GPT** | Opcional: conteúdo e casos de teste em português; não escreve código |

| Modelo e esforço | Para quê |
|---|---|
| **Sonnet, médio** (padrão) | Implementar e testar a maioria das tarefas; analisar medições |
| **Sonnet, baixo** | Documentação, scripts simples, ajustes mecânicos |
| **Sonnet, alto** | Mudança grande em vários módulos (T23 código, T24b) |
| **Opus, alto, uma rodada** | Só desenho de segurança e privacidade (portão, T11, T20, T23) e auditoria de marco |

**Onde economizar:** ver "Economia do limite do plano" no `PROJETO.md` (uma
tarefa por sessão, leitura parcial dos arquivos, suíte completa uma vez,
uma revisão independente só em tarefa de risco, respostas curtas).

Ao pedir algo ao GPT, comece com: *"Leia o PROJETO.md e o BACKLOG.md do
repositório flaaugustosilva-cell/quantum antes de responder. Sua tarefa é a
[código da tarefa] do BACKLOG.md (detalhes em BACKLOG-REFERENCIA.md)."*

## Feito

O histórico das tarefas concluídas fica em [`HISTORICO.md`](HISTORICO.md). Ao concluir uma tarefa, acrescente o item no topo de lá (com a versão) e tire a tarefa do `BACKLOG.md` e do `BACKLOG-REFERENCIA.md`.
