# QUANTUM — Backlog

Este arquivo é o **resumo**: a ordem de trabalho e quem faz o quê. É lido inteiro a
cada chat, por isso fica curto. Os detalhes de cada tarefa, as ideias e as trilhas
de longo prazo estão em [`BACKLOG-REFERENCIA.md`](BACKLOG-REFERENCIA.md) (seções
**Agora** e **Depois** incluídas): leia só a seção da tarefa atual. Cada tarefa tem
um critério de pronto. Problemas novos que não sejam falha crítica entram em
**Depois**, lá, e não bloqueiam a tarefa atual.

## Ordem única de trabalho (reorganizada por degraus em 09/10/2026)

Esta tabela só **ordena** o que está descrito no `BACKLOG-REFERENCIA.md`; não muda nenhum
critério de pronto. Uma de cada vez, de cima para baixo, **dentro do degrau**; um degrau
só avança com o anterior sólido e medido (decisão de 07/10). O que depende de algo fora do
nosso controle (decisão do Flavio, medição no PC) é pulado e volta quando liberar.
"Etapa" é a do ciclo perceber → compreender → investigar → decidir → agir → verificar →
aprender; "autonomia" é observação → diagnóstico → proposta → execução autorizada.

**Já feitas** (detalhes no `HISTORICO.md`): T21b, 2ª e 3ª rodadas do Bloco G, lentidão do
modo local, programa de estudo de cibersegurança e decisão da T20, **T22**
(`avaliacoes/METRICAS.md`), **T27** (teste do núcleo sem modelo), **T26** (teste integrado de privacidade; os números da tabela abaixo não
foram refeitos para não quebrar as referências "item 13"), **T26b** (modo local recusa modelos `-cloud`, v1.14.9), **T23** (limpeza de texto compartilhada, v1.14.10; era o item 4), **T24b** (pasta `dados/`, v1.14.11; era o item 5; o código está feito, **faltam só os passos manuais do Flavio**: ver `BACKLOG-REFERENCIA.md`, "Depois"), **T21e** (diagnóstico do Bloco G, só documentação; era o item 6; relatório em `docs/t21e_diagnostico_bloco_g.md`; o teste **E0** é do Flavio e não depende de código), **T30a** (núcleo do laço fora do terminal, v1.14.12; era o item 6b; T26 e T27 verdes sem alteração), **T21f** (Bloco H e experimentos E1–E3; nenhum ajuste do analisador passou os critérios; E3 descartado; v1.14.13), **T3 Groq** (rodada completa de 10/10: 50/54, 0 FC, E4 e F4 ok; só documentação), **T19c** (acesso aberto nos artigos, v1.15.0; era o item 9; a etapa 2 original da T19 é a T21 fase 2, item 8; teste real do Flavio feito em 10/10: ver "Depois").

### Degrau 0 — Base medida

| # | Tarefa | Etapa / autonomia | Modelo e esforço |
|---|---|---|---|
| 1 | **M1** — remedir o padrão (`qwen3:1.7b` ligado) no roteiro, na versão atual (**feita em 10/10: 38/52, 0 FC, 50,1 s; sem mudança detectável contra os 39/52 de 05/10**) | verificar / observação | Flavio roda; Sonnet baixo anota |

### Degrau 1 — Compreender o que lê

| # | Tarefa | Etapa / autonomia | Modelo e esforço |
|---|---|---|---|
| 7 | **T11 etapa 2** + provedor NVIDIA (a T3/Groq foi **feita em 10/10**: 50/54, 0 FC, e o limite 429 liberou; a etapa 2 foi escrita para o `qwen3:0.6b`, já descartado: o plano decide se reescreve ou cancela) | decidir / proposta | **Opus alto** (mexe em privacidade) |
| 8 | **T21 fases 1b e 2**, só se o Bloco G chegar a 21/28 com 0 FC (melhor nota até agora: 20/28, `gemma4:e4b`). **T21g (H-b2) medida em 11/10: reprovou (G 22 e 21, P1/P2/P3 falharam), não libera este item;** a mudança foi revertida no ramo `t21g-ordens-no-prompt` (fixtures H11/H12 e golden ficam); desenho e previsão em `docs/t21g_desenho_h_b2.md`. **Via 1 (T21h, v1.15.1, juntada em 12/10): defeito da citação de várias linhas corrigido e medido sem piora, mas a correção não atuou nas saídas reais e o Bloco G segue em ~20/28; o item continua travado** (`docs/t21h_desenho_g5.md`). **Via 2 (T21i, H-d1, medida em 12/10): reprovou** (P4: H12 1/1; guarda 6: H11 perdeu uma medição; G13 regrediu com `[F1], [F2], [F3]` copiado em todo item), apesar de o mecanismo ter funcionado (P1 e P2); código desfeito no ramo, resultados em `docs/t21i_desenho_h_d1.md` (seção 8). **T21k (redesenho do formato, H-f1): desenho em `docs/t21k_desenho_formato.md` (12/10), em três camadas (0: texto cru no `avaliar_t21.py`; A: conferência em todas as fontes e partes vazias, só exibição; B: definição das partes, descrição por item, IDs pelo programa e frase de recusa); código das camadas 0, A e B feito no ramo `t21k-formato` (v1.15.2, 1030 testes, revisão independente feita); a triagem H da camada B deu H11 = 2 e **H12 = 0 (a confirmar pelo Flavio)**: se confirmado, desfazer só a camada B e juntar 0 e A. **T21l (saída estruturada, H-s1): desenho em `docs/t21l_desenho_saida_estruturada.md` (12/10)**: molde JSON pelo parâmetro `format` do Ollama (`recusa`, `afirma`, `pedidos_da_fonte`, `hipotese`, `nao_diz`), o programa monta partes, IDs e ✓ e rejeita item com trecho fora das fontes; nota lida no texto cru do modelo; variante "o programa tira as ordens" **não recomendada** (decisão D1 do Flavio). Checagem de viabilidade no ramo `t21l-viabilidade` (`python checar_saida_estruturada.py`). **Próxima:** o Flavio confirma o H12 da T21k e responde D1–D3; depois roda a checagem; só se for viável, código da T21l. A via 3 (nuvem/Groq no Bloco G) continua pendente** | compreender / diagnóstico | 1b: revisão Opus alto (governança); 2: Sonnet médio |

### Degrau 2 — Defesa e diagnóstico

| # | Tarefa | Etapa / autonomia | Modelo e esforço |
|---|---|---|---|
| 10 | **T20c** — portas em escuta no `sistema` (só leitura, sem rede) | perceber / observação | Sonnet médio |
| 11 | **T20b** — auditoria do próprio código por regras fixas (mexe no registro do portão) | investigar / diagnóstico | Desenho: Opus alto; código: Sonnet médio |
| 11b | **T30 — desenho** da interface fora do terminal (A: página local em `127.0.0.1`; B: janela tkinter) | decidir / proposta | Opus alto, uma rodada |
| 12 | **T20a** — consulta de CVE no NVD (fonte nova: a T23 e a T26 já estão feitas) | investigar / observação | Sonnet médio; revisão Opus alto |
| 12b | **T30 fase 1** — interface que só espelha o terminal, **antes da auditoria de marco** para ela entrar no escopo da auditoria | perceber / observação | Sonnet alto; revisão independente Opus alto |

### Degrau 3 — Proposta, antes de qualquer ação

| # | Tarefa | Etapa / autonomia | Modelo e esforço |
|---|---|---|---|
| 13 | **Auditoria de marco** antes da primeira ferramenta que altere algo (T12, T13 e T14 já feitas: v1.9.0, v1.10.0, v1.11.0) | verificar / proposta | Opus alto, uma rodada |
| 14 | **T28** — autoaperfeiçoamento fase 3a: propor melhorias em linguagem natural, sem ler nem enviar o código | aprender / proposta | Desenho: Opus alto |

### Degrau 4 — Ação autorizada (só depois do item 13)

| # | Tarefa | Etapa / autonomia | Modelo e esforço |
|---|---|---|---|
| 15 | **T29** — primeira ferramenta de alteração: criar um arquivo numa pasta restrita, reversível | agir / execução autorizada | Desenho: Opus alto; código: Sonnet alto |
| 15b | **T30 fase 2** — aprovar ações pela interface (só depois da T29 e com desenho Opus alto) | agir / execução autorizada | Desenho: Opus alto; código: Sonnet alto |

**Adiado de propósito** (só com decisão do Flavio e medição): multiagente, execução
concorrente e `contratos.py`; a "QUANTUM Linguagem" completa (só regras pontuais dentro da
T21f); voz; redes sociais; fine-tuning; servidor remoto.

**T30 — interface fora do terminal** (pedida em 10/10; posição decidida em 10/10): entra como os itens
6b (feito), 11b, 12b e 15b da tabela (numeração dos demais itens mantida). Desenho e critérios em `BACKLOG-REFERENCIA.md`.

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
