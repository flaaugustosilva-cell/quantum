# QUANTUM — Backlog

Este arquivo é o **resumo**: a ordem de trabalho e quem faz o quê. É lido inteiro a
cada chat, por isso fica curto (**cada célula da tabela: no máximo 2 linhas**). Os detalhes de
cada tarefa, as ideias e as trilhas de longo prazo estão em
[`BACKLOG-REFERENCIA.md`](BACKLOG-REFERENCIA.md) (seções **Agora** e **Depois** incluídas): leia só a
seção da tarefa atual (`grep -n "^#" BACKLOG-REFERENCIA.md`). Tarefas já concluídas e seus textos
longos: [`docs/arquivo/backlog-concluido.md`](docs/arquivo/backlog-concluido.md). Problemas novos que
não sejam falha crítica entram em **Depois**, lá, e não bloqueiam a tarefa atual.

## Ordem única de trabalho (nova, 14/11/2026; origem: revisão geral de 11/11/2026, seção 8)

**Regras da ordem (decisão D3, 12/10, mantidas):**
- **Dependência real, não degrau rígido.** Uma tarefa só espera outra quando depende dela de fato (código,
  medição ou decisão). Nada que altere o sistema antes da auditoria de marco (a 1ª foi feita em 24/10; a
  tarefa 22 é a nº 2, antes de qualquer ferramenta nova que altere o sistema).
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
| 02.1 | Fatiar o caminho de ação do `main.py` (a 5b abaixo) | decidir, agir / nenhuma | aberto |
| 02.2 | Guardião v0: processo separado, pipe local autenticado, mesmas regras do portão | decidir / nenhuma | D1–D8 aprovadas (11/12); proposta revisada em `docs/etapa02_2_proposta_guardiao.md` (pacotes 02.2-0 a 02.2f; D9 pendente); começa só depois da 02.1 juntada |
| 02.3 | Isolamento real: conta própria do Windows, ACLs, aprovação e freio no guardião, auditoria encadeada (a 21) | decidir, verificar / nenhuma | aberto; **Parada** |

Atuadores novos (02.4 e 02.5) só depois da 02.3 validada.

### Etapa 04 — Universidade Pessoal e assistente pedagógico (ampliação do Flavio, 11/12/2026; só planejamento)

Plano, impactos, contrato `quantum-up` (proposta) e requisitos para a Universidade Pessoal:
`docs/plano_etapa04_universidade_pessoal.md`. Diretriz permanente de simplicidade no mesmo doc (vai para o
`PROJETO.md` em ramo governado). Nada da etapa 04 é implementado antes da 02.3 e da revisão do Flavio.
Alternativas de integração e contrato `quantum-up` v1 revisado (aprovado como conceito): `docs/integracao_up_alternativas.md`.

| # | Pacote | Depende de |
|---|---|---|
| 04.0 | Integração com a Universidade Pessoal (contrato versionado; v0 por arquivo) | 02.1; 02.4 |
| 04.1 | Ícone flutuante e conversa contextual | 04.0; 02.3; desenho novo de servidor local (lista de parada c) |
| 04.2 | Leitura de documentos e artigos | 04.0 |
| 04.3 | Compreensão de imagens e gráficos | medição de modelo local com visão |
| 04.4 | Compreensão de vídeos e áudios | 04.3; 04.5 |
| 04.5 | Interação por voz | medição de fala local leve |
| 04.6 | Memória pedagógica personalizada | 04.0; 02.4 |
| 04.7 | Assistente flutuante no sistema operacional | T32; 02.3; 03 |

### Fase 0 — Arrumar a casa

| # | Tarefa | Etapa / autonomia | Hab. | Chance / impacto | Modelo e esforço |
|---|---|---|---|---|---|
| 1 | **Medições no PC do Flavio:** `python avaliar_verificador.py local:gemma4:e2b`; foco da janela de autorização; apagar cópias antigas da raiz (T24b); AUD2 | verificar / observação | 16 | sem código; decide a 15 | Flavio mede; análise: Sonnet baixo |
| 2 | ~~**Corrigir a C2** (erro 6.1)~~ **feita em 14/11/2026 (v1.51.2, ramo `c2-corrigir-sugestao-nuvem`)** | decidir→verificar / observação | 18 | — | — |
| 3 | ~~**Enxugar a leitura obrigatória**~~ **feita em 15/11/2026 (v1.51.2, sem mudança de código; ramo `enxugar-projeto-md`)** | nenhuma | — | — | — |
| 4 | **Base do Project:** decidir o que fica nela (decisão E) | nenhuma | — | —; baixo | Feito no chat, sem código |

### Fase 1 — Núcleo modular (não muda o que o QUANTUM faz)

| # | Tarefa | Etapa / autonomia | Hab. | Chance / impacto | Modelo e esforço |
|---|---|---|---|---|---|
| 5a | **Tabela de comandos, fatia 1:** comandos simples (`status`, `ajuda`, `fatos`, `sistema`…) saem dos `if` para uma lista | todas / sem mudança | — | 70%–85%; alto, indireto | Sonnet alto; revisão Opus alto |
| 5b | **Fatia 2:** os comandos que passam pelo portão | todas / sem mudança | 10 | 60%–80%; alto, indireto | Sonnet alto; revisão Opus alto |
| 5c | **Fatia 3:** o caminho do modelo (rota, plano B, verificação) vai para módulo próprio | todas / sem mudança | — | 55%–75%; alto, indireto | Sonnet alto; revisão Opus alto |
| 6 | **Ficha única de ferramenta:** um só lugar com nome, risco, comando, ajuda e entrada do planejador; teste de hash prova que o prompt medido não mudou | decidir / sem mudança | 3, 10 | 55%–75%; alto, indireto | Sonnet alto; revisão Opus alto |

### Fase 2 — Responder com fonte

| # | Tarefa | Etapa / autonomia | Hab. | Chance / impacto | Modelo e esforço |
|---|---|---|---|---|---|
| 7 | **Planejador ligado por padrão** e medir o tempo que soma por frase. **Parada** (decisão A) | compreender→decidir / proposta | 3 | 75%–90%; alto | Sonnet médio; revisão Opus alto |
| 8 | **Fato atual vira proposta de pesquisa:** caso novo no roteiro; meta 90% em 2 rodadas | investigar / proposta | 6 → nível 2 | 55%–75%; alto | Sonnet médio; Flavio mede |
| 9 | **`analisar` local com saída estruturada** (T21l; desenho em `docs/t21l_desenho_saida_estruturada.md`). Se reprovar 3 vezes, a via passa a ser a 10 | compreender / observação | 4 local → nível 2 | 40%–60%; alto | Sonnet alto; revisão Opus alto |
| 10 | **`analisar nuvem` com s/n** no lugar da frase longa, só texto público. **Parada** (decisão B) | agir / execução autorizada | 6, 8 | 70%–85%; alto | Desenho Opus alto; código Sonnet médio |
| 11 | **`ler` e `biblioteca` como fonte do `analisar`** (T21 fase 2), com limpeza do texto de PDF | compreender / observação | 7 → nível 2 | 50%–70%; médio a alto | Desenho Opus alto; código Sonnet alto |

### Fase 3 — Memória que muda a resposta

| # | Tarefa | Etapa / autonomia | Hab. | Chance / impacto | Modelo e esforço |
|---|---|---|---|---|---|
| 12 | **Limite de tamanho por mensagem no contexto**, com aviso ao cortar | compreender / observação | 17 | 85%–95%; baixo a médio | Sonnet médio |
| 13 | **Fatos e preferências além do nome:** `lembre que …`, `esqueça …`; origem e data; só no contexto local. **Parada** (decisão D) | aprender / execução autorizada | 17 | 65%–80%; alto | Desenho Opus alto; código Sonnet alto |
| 14 | **Memória relevante:** buscar perguntas antigas parecidas com resposta verificada, no contexto local, marcadas "não é fato" | aprender / proposta | 17, 18 | 45%–65%; médio a alto | Desenho Opus alto; código Sonnet alto |

### Fase 4 — Verificar o modo local

| # | Tarefa | Etapa / autonomia | Hab. | Chance / impacto | Modelo e esforço |
|---|---|---|---|---|---|
| 15 | **Verificação da resposta local.** Via A: 2ª passada no local, só se a 1 mostrar ≥ 6 de 8 erros pegos. Via B: conferência na nuvem só se a pergunta passa no porteiro R1–R12. **Parada** na via B (decisão C) | verificar / execução autorizada | 16 → nível 2 | A: 25%–45%; B: 70%–85%; alto | Desenho Opus alto; código Sonnet alto |
| 16 | **Prompt com papéis** ("system" separado da conversa), medido no roteiro em 2 rodadas | compreender / observação | 3, 6 | 35%–55% de ganhar ≥ 2 pontos; médio | Sonnet médio; revisão Opus, 1 rodada |

### Fase 5 — Ferramentas científicas (sem executar código)

| # | Tarefa | Etapa / autonomia | Hab. | Chance / impacto | Modelo e esforço |
|---|---|---|---|---|---|
| 17 | **Calculadora científica:** raiz, log, seno, cosseno, constantes físicas com fonte, pela mesma lista fechada de hoje | agir (só cálculo) / observação | 22; base da 20 | 80%–90%; médio a alto | Sonnet médio |
| 18 | **Buscar na biblioteca por assunto** (índice local por palavras, sem dependência nova) | perceber→investigar / observação | 7 | 60%–75%; médio a alto | Desenho Opus alto; código Sonnet alto |
| 19 | **Bloco I do roteiro** (discussão pluralista): escrever os casos e medir no local e na nuvem | compreender / observação | 5 → nível 2 | local 35%–55%; nuvem 65%–80%; médio | Sonnet médio; Flavio revisa os casos |

### Fase 6 — Descobrir

| # | Tarefa | Etapa / autonomia | Hab. | Chance / impacto | Modelo e esforço |
|---|---|---|---|---|---|
| 20 | **Piloto do laço hipótese → teste → medida → revisão** num domínio numérico: hipótese gravada antes da conta, teste = expressão da calculadora com tolerância, resultado registrado. **Parada** (novo local de gravação) | todo o ciclo / proposta | 20 → nível 1 ou 2 | 40%–60%; alto | Desenho Opus máximo; código Sonnet alto |

### Fase 7 — Segurança antes da próxima autonomia

| # | Tarefa | Etapa / autonomia | Hab. | Chance / impacto | Modelo e esforço |
|---|---|---|---|---|---|
| 21 | **Auditoria encadeada:** cada linha leva o hash da anterior; comando `conferir auditoria`; evento "aprovada". **Parada** (muda `autorizacao.py`) | verificar / observação | 10 | 75%–85%; médio | Desenho e revisão Opus alto; código Sonnet médio |
| 22 | **Auditoria de marco nº 2**, antes de qualquer ferramenta nova que altere o sistema (ex.: reiniciar o serviço de áudio) | verificar / proposta | 10 a 15, 21 | —; alto | Opus alto |

**Sequência sugerida:** `1 → 2 → 3 → 5a → 17 → 5b → 7 → 8 → 5c → 13` (uma tarefa de núcleo, depois uma de capacidade).

**Decisões do Flavio pendentes (recomendação entre parênteses):** A planejador ligado por padrão (sim; tarefa 7).
B `analisar nuvem` com s/n (sim, com desenho Opus e regra nova; tarefa 10). C conferir na nuvem a resposta do modo
local quando a pergunta passa no porteiro (sim, só com `usar automatico` ligado; tarefa 15). D guardar fatos e
preferências além do nome (sim, só por comando explícito e só no modo local; tarefa 13). E o que fica na base do
Project (só visão; tirar código e testes; tarefa 4). F experiências influenciarem propostas (depois da 13).

**Não fazer agora:** comandos novos antes da 5a; execução de código, multiagente, voz, servidor remoto e ajuste
fino; renda automática (depende das tarefas 9 a 11 e 18).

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

Desde 09/10/2026 o Copilot está aposentado e o Flavio decide o merge. **Desde 13/10/2026 o Gemini
programa em teste** (`GEMINI.md`, `docs/teste_gemini.md`); o Claude Code revisa as tarefas de risco, só
leitura. Onde o texto antigo diz "Copilot" ou "Claude Code", leia o agente que programa; "Sonnet" e "Opus"
nos campos de modelo valem como nível: o Gemini usa o mais forte do plano nas tarefas de risco e o rápido
nas simples, e "Opus alto" para revisão fica com o Claude.

| Responsável | Tipo de tarefa |
|---|---|
| **Flavio** | Medições reais no PC, "pode juntar" |
| **Claude Code** | Planejar, implementar, testar, revisar, documentar e fazer o Git |
| **GPT** | Opcional: conteúdo e casos de teste em português; não escreve código |

| Modelo e esforço | Para quê |
|---|---|
| **Sonnet, médio** (padrão) | Implementar e testar a maioria das tarefas; analisar medições |
| **Sonnet, baixo** | Documentação, scripts simples, ajustes mecânicos |
| **Sonnet, alto** | Mudança grande em vários módulos |
| **Opus, alto, uma rodada** | Só desenho de segurança e privacidade (portão, T11, T20, T23) e auditoria de marco |

**Onde economizar:** ver "Economia do limite" no `PROJETO.md`.

Ao pedir algo ao GPT, comece com: *"Leia o PROJETO.md e o BACKLOG.md do
repositório flaaugustosilva-cell/quantum antes de responder. Sua tarefa é a
[código da tarefa] do BACKLOG.md (detalhes em BACKLOG-REFERENCIA.md)."*

## Feito

O histórico das tarefas concluídas fica em [`HISTORICO.md`](HISTORICO.md). Ao concluir uma tarefa, acrescente o item no topo de lá (com a versão, **no máximo 3 linhas**) e tire a tarefa do `BACKLOG.md` e do `BACKLOG-REFERENCIA.md`.

**Limites conhecidos da biblioteca (revisão independente, 24/10/2026, v1.32.0):**
- Corrida entre `lstat`, `realpath` e `open`: quem puder trocar a pasta `biblioteca` por atalho/junção nesses milissegundos faria o QUANTUM ler um arquivo de fora (só local, nunca nuvem). Exige escrita na pasta do projeto. Correção futura: abrir a pasta por handle (`dir_fd` no POSIX; sem `FILE_SHARE_DELETE` no Windows). Opus, esforço alto.
- D9: o `analisar` confia no NOME `gemma4:e2b`; um `ollama cp <modelo>-cloud gemma4:e2b` enviaria o texto à nuvem. ID conferido à mão em 24/10 (`b37049369adf`, 4,6 GB, local); se o modelo for reinstalado, conferir de novo com `ollama list`. Verificação automática (`show()` sem `remote_host`) continua como melhoria.
- O comando `biblioteca` engole frases como "Bibliotecas públicas…" e "biblioteca de Alexandria…" (não vão à conversa). Dois arquivos que só diferem por maiúscula (Linux) ficam recusados como ambíguos.
- Sem teste: atributo de reparse do Windows (`_eh_reparse`), troca real entre `lstat` e `open`.
