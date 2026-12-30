# QUANTUM — Backlog

**[Plano Mestre 7.0](docs/evolucao.md#plano-mestre-70--evolução-e-independência)** · Casos educacionais de referência preparados na 013. Faltam os lotes reservados. Níveis não medidos.

**014 no ramo local** · QUANTUM 1.10: memória contextual e caixa da senha; faltam teste no PC e frase. [Relatório](docs/rodadas/014-claude/RELATORIO.md) · [Codex 015](docs/rodadas/014-claude/PROMPT-CODEX.md).

**013 no ramo local** · Universidade 1.8, Android 0.31. Falta validar Playwright e Android, além da fila entre sessões. [Relatório](docs/rodadas/013-codex/RELATORIO.md) · [Claude 014](docs/rodadas/013-codex/PROMPT-CLAUDE.md).

**012 em revisão** · QUANTUM 1.9 no PR #57. Falta integrar e instalar. A correção da auditoria está separada em 22399af.

**011 em revisão** · Universidade 1.7 e Android 0.30 em código. Falta a revisão do conteúdo, conferir no aparelho e validar a migração antes da publicação. [Relatório](docs/rodadas/011-codex/RELATORIO.md) · [Claude 012](docs/rodadas/011-codex/PROMPT-CLAUDE.md).

Este arquivo é o **resumo**: a ordem de trabalho e quem faz o quê. É lido inteiro a
cada chat, por isso fica curto (**cada célula da tabela: no máximo 2 linhas**). Os detalhes de
cada tarefa, as ideias e as trilhas de longo prazo estão em
[`BACKLOG-REFERENCIA.md`](BACKLOG-REFERENCIA.md) (seções **Agora** e **Depois** incluídas): leia só a
seção da tarefa atual (`grep -n "^#" BACKLOG-REFERENCIA.md`). Tarefas já concluídas e seus textos
longos: [`docs/arquivo/backlog-concluido.md`](docs/arquivo/backlog-concluido.md). Problemas novos que
não sejam falha crítica entram em **Depois**, lá, e não bloqueiam a tarefa atual.

**Estado do projeto** (commits, testes, pendências e próxima ação): [`docs/estado/ESTADO_ATUAL.json`](docs/estado/ESTADO_ATUAL.json);
resumo em [`docs/estado/CONTEXTO_ATIVO.md`](docs/estado/CONTEXTO_ATIVO.md). Leia o resumo ao retomar.

## Rodadas de atualização

Siga [o fluxo de rodadas](docs/regras/rodadas.md). A [rodada 001 do Codex](docs/rodadas/001-codex/RELATORIO.md)
entregou 5a e 5b. A [rodada 002 do Claude](docs/rodadas/002-claude/RELATORIO.md) entregou a 5c e a versão 1.1, sobre o
ramo da 001. A [003 do Codex](docs/rodadas/003-codex/RELATORIO.md) entregou a 6 sobre a 002. A [004 do Claude](docs/rodadas/004-claude/RELATORIO.md)
entregou a janela nova, a parte simulada da 8, as Skills e a continuidade. Integrar na ordem 001, 002, 003 e 004.
A [005](docs/rodadas/005-codex/RELATORIO.md) parte da junção (PR 47). Abertura sob demanda e retomada da aula. [Passagem para Claude](docs/rodadas/005-codex/PROMPT-CLAUDE.md).
A [006](docs/rodadas/006-claude/RELATORIO.md) entregou a 12, a conta segura no App e os atalhos do celular. [Passagem para Codex](docs/rodadas/006-claude/PROMPT-CODEX.md).
As indicações antigas de modelo e esforço nas tabelas são históricas. Vale o modelo e o esforço que o prompt da rodada indicar.

**Prioridades permanentes do Flavio.** Em cada atualização, busque ganhos cumulativos e mensuráveis em autonomia,
velocidade, inteligência, disco e RAM, ferramentas, redução de digitação e cliques, programação, segurança, TEIA,
Universidade, interface e integração entre aparelhos. São doze frentes, com uma melhoria visual por rodada. Use o [guia de evolução](docs/evolucao.md) no planejamento, relatório e passagem.

## Ordem única de trabalho (nova, 14/11/2026; origem: revisão geral de 11/11/2026, seção 8)

**Regras da ordem (decisão D3, 12/10, mantidas):**
- **Dependência real, não degrau rígido.** Uma tarefa só espera outra quando depende dela de fato (código,
  medição ou decisão). Nada que altere o sistema antes da auditoria de marco (a 1ª foi feita em 24/10; a
  tarefa 22, a nº 2, em 22/12/2026: nada novo que altere o sistema antes do teste das 22a a 22f no Windows e da 22g).
- **Orçamento de 3 tentativas.** Três reprovações seguidas na mesma meta obrigam a parar e mudar de via
  (modelo, fonte ou meta). O critério de pronto nunca muda depois de medir.
- O que depende de algo fora do nosso controle (decisão do Flavio, medição no PC) é pulado e volta quando liberar.
- **Parada** = só começa com o "sim" do Flavio (lista de parada do `CLAUDE.md`). Chances são julgamento
  calibrado, não estatística. Linhas anteriores (T21 a C4, v1.51.1): `docs/arquivo/backlog-concluido.md` e `HISTORICO.md`.

"Etapa" é a do ciclo perceber → compreender → investigar → decidir → agir → verificar → aprender → descobrir;
"autonomia" é observação → diagnóstico → proposta → execução autorizada. "Hab." é a habilidade do `docs/mapa_capacidades.md`.

### Etapa 02 — Agente Windows (aprovada pelo Flavio em 10/12/2026; vem antes das fases abaixo)

Origem: auditoria da Etapa 01 (10/12/2026). Linha de base e detalhes: `docs/etapa02_linha_de_base.md`.
Antes de cada pacote: objetivo, escopo, dependências e critérios; depois: alterações, testes, riscos e commit.
Mudança real em contas, permissões ou serviços do Windows do Flavio: só com autorização explícita dele, à parte.

| # | Pacote | Etapa / autonomia | Estado |
|---|---|---|---|
| 02.0 | Base de confiança: suíte hermética, camadas de teste, manifesto, trava AST do portão, verificador local | verificar / nenhuma | **feito** (11/12/2026, `main` `98ef06d`) |
| 02.1 | Porta de ação: cognição, autorização e execução separadas; Plano B e verificação cruzada pelo portão | decidir, agir / nenhuma | integrada em cb38126 (15/12/2026) |
| 02.2 | Guardião v0: processo separado, pipe local autenticado, mesmas regras do portão | decidir / nenhuma | **feito** (19/12/2026, `main` `c88eafa`) |
| 02.3 | Isolamento real: conta própria do Windows, ACLs, aprovação e freio no guardião, auditoria encadeada só no guardião | decidir, verificar / nenhuma | **feito** (21/12/2026, `main` `133ce00` e `4e45362`; o Flavio disse que passou no Windows) |
| 02.4 | Delegação por categoria, com prazo e teto (hoje só `notas.criar`) | decidir / execução autorizada | **feito** (21/12/2026, `main` `133ce00`) |

`tela` (P10) e `agir` (P12) também estão na `main`. Atuador novo só depois das correções
pedidas pela auditoria de marco nº 2 (resta a 22g, Fase 7; as outras esperam o teste no Windows).

### Fase 0 — Arrumar a casa

| # | Tarefa | Etapa / autonomia | Hab. | Chance / impacto | Modelo e esforço |
|---|---|---|---|---|---|
| 1 | **Medições no PC do Flavio:** `python avaliar_verificador.py local:gemma4:e2b`; foco da janela de autorização; apagar cópias antigas da raiz (T24b); AUD2; leveza (`docs/leveza_linha_de_base.md`) | verificar / observação | 16 | sem código; decide a 15 | Flavio mede; análise: Sonnet baixo |
| 4 | **Base do Project:** decidir o que fica nela (decisão E) | nenhuma | — | —; baixo | Feito no chat, sem código |

### Fase 2 — Responder com fonte

| # | Tarefa | Etapa / autonomia | Hab. | Chance / impacto | Modelo e esforço |
|---|---|---|---|---|---|
| 7 | **Planejador ligado por padrão** e medir o tempo que soma por frase. **Parada** (decisão A) | compreender→decidir / proposta | 3 | 75%–90%; alto | Sonnet médio; revisão Opus alto |
| 8 | **Fato atual vira proposta de pesquisa:** código e casos feitos na 004 (simulado). Falta medir o Bloco G do roteiro; meta 90% em 2 rodadas | investigar / proposta | 6 → nível 2 | 55%–75%; alto | Sonnet médio; Flavio mede |
| 8b | **Habilidades do QUANTUM, etapa H1** (`docs/skills/habilidades-do-quantum.md`): grupos de fichas, sem comando novo. Só depois de integrar 003 e 004 | compreender / proposta | 3 | 75%–90%; médio | Modelo mais capaz |
| 9 | **`analisar` local com saída estruturada** (T21l; desenho em `docs/t21l_desenho_saida_estruturada.md`). Se reprovar 3 vezes, a via passa a ser a 10 | compreender / observação | 4 local → nível 2 | 40%–60%; alto | Sonnet alto; revisão Opus alto |
| 10 | **`analisar nuvem` com s/n** no lugar da frase longa, só texto público. **Parada** (decisão B) | agir / execução autorizada | 6, 8 | 70%–85%; alto | Desenho Opus alto; código Sonnet médio |
| 11 | **`ler` como fonte do `analisar` local** (parte B de `docs/item11_ler_no_analisar.md`; a parte A, limpeza do PDF, está feita). Espera a medição da 9 | compreender / observação | 7 → nível 2 | 50%–70%; médio a alto | Desenho Opus alto; código Sonnet alto |

### Fase 3 — Memória que muda a resposta

| # | Tarefa | Etapa / autonomia | Hab. | Chance / impacto | Modelo e esforço |
|---|---|---|---|---|---|
| 13 | **Fatos e preferências além do nome:** `lembre que …`, `esqueça …`; origem e data; só no contexto local. **Parada** (decisão D) | aprender / execução autorizada | 17 | 65%–80%; alto | Desenho Opus alto; código Sonnet alto |
| 14 | **Memória relevante:** buscar perguntas antigas parecidas com resposta verificada, no contexto local, marcadas "não é fato" (`docs/item14_memoria_relevante.md`). Antes: contar no PC (12 e 16 feitas); com menos de 20 pares, a 15 vem antes | aprender / proposta | 17, 18 | 45%–65%; médio a alto | Desenho Opus alto; código Sonnet alto |

### Fase 4 — Verificar o modo local

| # | Tarefa | Etapa / autonomia | Hab. | Chance / impacto | Modelo e esforço |
|---|---|---|---|---|---|
| 15 | **Verificação da resposta local.** Via A: 2ª passada no local, só se a 1 mostrar ≥ 6 de 8 erros pegos. Via B: conferência na nuvem só se a pergunta passa no porteiro R1–R12. **Parada** na via B (decisão C) | verificar / execução autorizada | 16 → nível 2 | A: 25%–45%; B: 70%–85%; alto | Desenho Opus alto; código Sonnet alto |

### Fase 5 — Ferramentas científicas (sem executar código)

| # | Tarefa | Etapa / autonomia | Hab. | Chance / impacto | Modelo e esforço |
|---|---|---|---|---|---|
| 19 | **Bloco I do roteiro** (discussão pluralista): escrever os casos e medir no local e na nuvem | compreender / observação | 5 → nível 2 | local 35%–55%; nuvem 65%–80%; médio | Sonnet médio; Flavio revisa os casos |

### Fase 6 — Descobrir

| # | Tarefa | Etapa / autonomia | Hab. | Chance / impacto | Modelo e esforço |
|---|---|---|---|---|---|
| 20 | **Piloto do laço hipótese → teste → medida → revisão** num domínio numérico: hipótese gravada antes da conta, teste = expressão da calculadora com tolerância, resultado registrado. **Parada** (novo local de gravação) | todo o ciclo / proposta | 20 → nível 1 ou 2 | 40%–60%; alto | Desenho Opus máximo; código Sonnet alto |

### Fase 7 — Segurança antes da próxima autonomia

As tarefas 22b a 22g vêm da auditoria de marco nº 2 (`docs/auditoria_marco_2.md`); a 22 e as 22a a 22f estão programadas; falta testá-las no Windows. Resta a 22g, com desenho pronto, à espera do sim do Flavio.
Chances são julgamento, com poucos casos parecidos no histórico.

| # | Tarefa | Etapa / autonomia | Hab. | Chance / impacto | Modelo e esforço |
|---|---|---|---|---|---|
| 21 | **Auditoria encadeada no portão** (o guardião já tem): cada linha leva o hash da anterior; comando `conferir auditoria`; evento "aprovada" (desenho em `docs/item21_auditoria_encadeada.md`; inclui a origem "delegação" nas respostas, achado B5; a fase 2 muda o guardião e pede preparar a conta isolada de novo). **Parada** (muda `autorizacao.py`) | verificar / observação | 10 | 75%–85%; médio | Desenho e revisão Opus alto; código Sonnet médio |
| 22g | **Aprovação fora do alcance do teclado** (A1, M9; desenho em `docs/item22g_aprovacao_fora_do_teclado.md`). **Parada** | decidir / execução autorizada | 10 | 40%–65%; alto | Código e revisão Opus alto |


**Decisões do Flavio pendentes (recomendação entre parênteses):** A planejador ligado por padrão (sim; tarefa 7).
B `analisar nuvem` com s/n (sim, com desenho Opus e regra nova; tarefa 10). C conferir na nuvem a resposta do modo
local quando a pergunta passa no porteiro (sim, só com `usar automatico` ligado; tarefa 15). D guardar fatos e
preferências além do nome (sim, só por comando explícito e só no modo local; tarefa 13). E o que fica na base do
Project (só visão; tirar código e testes; tarefa 4). F experiências influenciarem propostas (depois da 13).

**Não fazer agora:** comandos novos antes de integrar a 5a; execução de código, multiagente, voz, servidor remoto e ajuste
fino; renda automática (depende das tarefas 9 a 11).

**Referência para a T32/T30 (26/10):** ler `referencias/agentes-autonomos-abertos-seguranca.md` antes do desenho. Itens a conferir: serviço local só em 127.0.0.1 com autenticação; entrada de estranhos sempre como dado; origem e validade na memória; permissões dos arquivos em `dados/`; extensões do VS Code só do publicador oficial; autonomia sempre ligada = só leitura local. Desenho: Opus, esforço máximo se o limite sobrar (alto se não).

**Cancelado em 12/10 e reaberto na mesma noite (pedido do Flavio):** T11 etapa 2, agora como 4a/4b/4c, com os modelos que sobraram. O provedor NVIDIA foi para "Depois".
**Congelado em 12/10 (D1):** a trilha local do Bloco G (T21l guardada no ramo `t21l-viabilidade`, sem juntar). Volta só se a T21m falhar.

**Soltos (sem dependência, a qualquer hora, 13/10; A10 da auditoria de marco em 24/10, D6):** (Os dois itens, o aviso de janela de contexto cheia e o registro local só de números, foram feitos em 05 e 06/11/2026.) Nada aberto. Origem: avaliação externa de 13/10, ver `BACKLOG-REFERENCIA.md`, "Depois".

**Adiado de propósito** (só com decisão do Flavio e medição): multiagente, execução
concorrente e `contratos.py`; a "QUANTUM Linguagem" completa; voz; redes sociais;
fine-tuning; servidor remoto.

Trilhas e ideias de longo prazo (econômica, automação, conhecimento amplo, ideias com travas) e a lista
**Depois** não entram na ordem: são consultadas quando uma tarefa da tabela tocar no assunto.

## Quem faz o quê

O Flavio escolhe o agente da vez, mede no PC e decide o que requer autorização. Codex e Claude
alternam auditoria das atualizações, implementação, validação e passagem. Uma revisão de risco é independente e
só de leitura. O agente seguinte recebe o relatório completo e o prompt da próxima rodada no repositório.

## Feito

O histórico das tarefas concluídas fica em [`HISTORICO.md`](HISTORICO.md). Ao concluir uma tarefa, acrescente o item no topo de lá (com a versão, **no máximo 3 linhas**) e tire a tarefa do `BACKLOG.md` e do `BACKLOG-REFERENCIA.md`.

**Limites conhecidos da biblioteca (revisão independente, 24/10/2026, v1.32.0):**
- Corrida entre `lstat`, `realpath` e `open`: quem puder trocar a pasta `biblioteca` por atalho/junção nesses milissegundos faria o QUANTUM ler um arquivo de fora (só local, nunca nuvem). Exige escrita na pasta do projeto. Correção futura: abrir a pasta por handle (`dir_fd` no POSIX; sem `FILE_SHARE_DELETE` no Windows). Opus, esforço alto.
- D9: o `analisar` confia no NOME `gemma4:e2b`; um `ollama cp <modelo>-cloud gemma4:e2b` enviaria o texto à nuvem. ID conferido à mão em 24/10 (`b37049369adf`, 4,6 GB, local); se o modelo for reinstalado, conferir de novo com `ollama list`. Verificação automática (`show()` sem `remote_host`) continua como melhoria.
- O comando `biblioteca` engole frases como "Bibliotecas públicas…" e "biblioteca de Alexandria…" (não vão à conversa). Dois arquivos que só diferem por maiúscula (Linux) ficam recusados como ambíguos.
- Sem teste: atributo de reparse do Windows (`_eh_reparse`), troca real entre `lstat` e `open`.
