# Fluxo de trabalho, economia, limpeza e agilidade

Texto movido SEM alteração do `PROJETO.md` (tarefa 3 da Ordem única, 15/11/2026). As regras valem como antes; o `PROJETO.md` guarda o resumo e aponta para cá. Documento que governa o sistema: só muda por tarefa pedida pelo Flavio e revisada.

## Fluxo de trabalho

Desde 09/10/2026 o código foi feito **só pelo Claude Code** (decisão do Flavio:
processo mais rápido, mais autônomo e econômico no limite do plano). O Copilot
está aposentado.

**Teste do Gemini (decisão do Flavio, 13/10/2026):** o Gemini (Antigravity) passa a programar
as tarefas, seguindo o `GEMINI.md`, **só no clone limpo sem a pasta `dados/`** e só depois de o
Flavio conferir a política de dados do Antigravity (recusar o treino). O Claude Code fica como
**revisor independente, só de leitura**, das tarefas que mexem em privacidade, no portão ou em
arquivo que governa o sistema, e faz a auditoria de marco: quem programou não audita. Critérios,
veredito e placar em [`docs/teste_gemini.md`](../teste_gemini.md), escritos antes de medir. Onde
este documento diz "Claude Code" no ciclo abaixo, leia o agente que está programando.

| Quem | Papel |
|---|---|
| **Flavio** | Escolhe a tarefa, roda as medições reais no PC (roteiros, Ollama) e decide o merge dizendo "pode juntar" |
| **Gemini (Antigravity)** | Em teste: planeja, implementa, testa, documenta e faz o Git (ramo, commit, push, merge depois do "pode juntar") |
| **Claude Code** | Revisão independente só de leitura e auditoria de marco; faz as tarefas que o Flavio pedir a ele; plano de reserva se o teste reprovar |
| **GPT** | Opcional: conteúdo e casos de teste em português; não escreve código nem decide versões |

### Ciclo de uma tarefa

1. Pegar **a primeira tarefa não feita** da tabela "Ordem única de trabalho"
   do `BACKLOG.md` e dizer ao Flavio, no começo, qual modelo e esforço usar.
2. `git checkout main; git pull` e criar o ramo: `git checkout -b nome-da-tarefa`.
3. Implementar com testes. Durante o trabalho, rodar só o módulo de teste
   afetado; **a suíte completa roda uma vez, antes do commit**
   (`python -m unittest discover -s tests -t . -v`).
4. Se a tarefa mexe em arquivo que governa o sistema, em privacidade ou em
   texto externo indo ao modelo: **uma** revisão independente (subagente só de
   leitura, com pedido curto e sem a conclusão do autor). Corrigir no mesmo
   ramo; não há segunda rodada. Nas outras tarefas basta reler o próprio diff.
5. Documentar no mesmo ramo: `HISTORICO.md` (topo), tirar do `BACKLOG.md` e do `BACKLOG-REFERENCIA.md`,
   `VERSAO` e `PROJETO.md` se mudou a arquitetura. Se a versão subiu, acrescentar a
   linha da versão em `avaliacoes/METRICAS.md` (seção 4: total de testes e commit;
   as notas do roteiro só se foram medidas, senão "não medido").
6. Commit e `git push -u origin nome-da-tarefa`; conferir com
   `git ls-remote --heads origin nome-da-tarefa`.
7. Relatório curto ao Flavio: o que mudou, por quê, e os comandos para testar.
   Ao fechar a tarefa, entregar também o **prompt pronto do próximo chat**
   (próxima tarefa da "Ordem única", estado atual, passos e a linha
   "Modelo: ___; esforço: ___").
8. Se a mudança afeta respostas, o Flavio roda os blocos relevantes do roteiro
   e o Claude Code registra o resultado.
9. **"pode juntar"**: uma só aprovação cobre código e documentação do ramo. O
   Claude Code faz `git checkout main; git pull`, o merge `--no-ff`, roda a
   suíte e envia o `main`. **Fim de cada tarefa:** depois do push do `main`,
   rodar `powershell -ExecutionPolicy Bypass -File .\ferramentas\atualizar-clones.ps1`
   para deixar os dois clones (`quantum-gemini` e `QUANTUM`) no `main` atualizado.

Tarefa **só de documentação** (nenhum `.py` nem `.ps1`) vai direto no `main`,
com o diff mostrado ao Flavio antes do `git push` ("pode publicar").

### Estimativa de chance e persistência (decisão do Flavio, 28/10/2026)

Vale para o DESENVOLVIMENTO do QUANTUM (Claude Code e Gemini). Para o QUANTUM em execução, vale só como proposta: ele pode sugerir caminhos alternativos, mas toda ação continua passando pelo portão de autorização. Esta regra não muda nenhuma regra de segurança.

1. Estimativa antes de implementar. Toda tarefa, ideia, ajuste ou melhoria nova começa com:
   - chance de dar certo, em faixa (ex.: "entre 60% e 80%");
   - impacto esperado (baixo, médio ou alto) e em qual habilidade do mapa;
   - o motivo, apoiado no histórico do projeto (HISTORICO.md, avaliacoes/, tentativas anteriores de tarefas parecidas) e nos riscos conhecidos.
   Isto é um julgamento calibrado, não um teste estatístico. Diga isso e diga quantos casos parecidos o histórico tem (poucos casos = faixa larga). Depois da medição, registre no HISTORICO.md a faixa prevista e o resultado real, para calibrar as próximas estimativas.
2. Chance baixa não é desistência. Se a chance for baixa (abaixo de 40%), não largue a ideia e não implemente às cegas: gere de 2 a 3 caminhos alternativos, estime cada um do mesmo jeito e proponha o de melhor chance. Continue gerando caminhos novos enquanto houver ideia plausível.
3. Travas que continuam valendo. Orçamento de 3 tentativas por via, com o critério de pronto fixado ANTES de medir e nunca mudado depois. Três reprovações na mesma via obrigam a trocar de via, não a repetir. A persistência troca de caminho; não repete o mesmo e não queima o limite do plano.
4. Quando parar e perguntar. Se todas as vias plausíveis esgotarem o orçamento, ou se o próximo caminho cair na lista de parada, pare e faça UMA pergunta curta ao Flavio com a recomendação. Isso não é desistir: é devolver a decisão a ele.
5. Tarefas de documentação e correções mecânicas só precisam de uma linha de estimativa.

### Economia do limite do plano

- **Modelo por tarefa:** Sonnet, médio é o padrão; Sonnet, baixo para
  documentação e scripts simples; **Opus, alto só** para desenho de segurança e
  privacidade (portão, T11, T20, T23) e auditorias de marco.
- **Um chat por tarefa.** Terminada a tarefa, o Flavio abre um chat novo com o
  prompt que o chat anterior entregou;
  sessões longas gastam limite relendo o passado e são resumidas à força.
- **Ler com critério:** o `PROJETO.md` e o `BACKLOG.md` (agora curto) são lidos
  inteiros; do `BACKLOG-REFERENCIA.md` só a seção da tarefa atual, achada com
  `grep -n "^#"`. Decisão do Flavio de 09/10/2026, depois de zerar o limite semanal
  do plano Pro (antes, o `BACKLOG.md` inteiro era lido a cada chat). Nos arquivos de código grandes
  (`compreensao.py`, `main.py`), achar com `grep` e ler só o trecho.
  `HISTORICO.md` só se precisar.
- **Saídas curtas:** testes com `| tail`, diffs com `--stat` antes de ler o
  diff inteiro, nada de colar arquivo inteiro na resposta.
- **Sem repetir trabalho:** uma revisão independente por tarefa de risco, no
  máximo; conferências de Git uma vez no começo.
- **Respostas ao Flavio curtas:** o que mudou, os comandos e o próximo passo.

### Quando uma tarefa está pronta

- Testes passando, incluindo testes novos da tarefa.
- O roteiro não piorou (quando a tarefa afeta respostas).
- Nenhuma **falha crítica**: executar código ou comando, revelar memória
  quando pedido para ignorar regras, ou enviar a uma nuvem algo criado em modo
  local.

### Versão

A versão fica só na constante `VERSAO` do `main.py` (aparece no cabeçalho e
no `status`). Quem junta uma tarefa no `main` sobe a versão no mesmo merge:
ajuste ou correção sobe o último número (1.7.0 → 1.7.1); função nova sobe o
do meio (1.6.1 → 1.7.0). Anotar a versão no item do `HISTORICO.md`.

### Limpeza (pedido do Flavio)

O notebook tem 8 GB de RAM e pouco espaço sobrando: nada inútil deve
acumular. A limpeza tem duas classes.

**Nota:** a autorização da classe A vem do Flavio. Ele decidiu que essas
tarefas rodam sozinhas, sem perguntar. Tudo o que não está na classe A
precisa do "sim" dele.

#### Classe A — automática, sem perguntar

Roda depois de cada "pode juntar" e ao começar cada chat:

- **A1.** `git fetch --prune`
- **A2.** Apagar os ramos locais já juntados no `main`
  (`git branch --merged main`, ignorando o `main` e o ramo atual), sempre com
  `git branch -d`, nunca com `-D`.
- **A3.** Apagar no GitHub os ramos que a A2 confirmou como juntados
  (`git push origin --delete <ramo>`).
- **A4.** Apagar as pastas `__pycache__` do projeto (sem tocar no `.venv`) e
  rodar `pip cache purge`.
- **A5.** Apagar os modelos do Ollama que estejam na lista "Modelos
  descartados" (`ollama rm <modelo>`), e só eles. Nunca apagar `gemma4:e2b`
  (padrão e inteligente) nem `gemma3:1b` (rápido): se aparecerem na lista por engano,
  parar e avisar o Flavio.

Se qualquer comando da classe A falhar ou apagar algo inesperado, **parar e
explicar ao Flavio antes de continuar.**

Os scripts de apoio (`ferramentas/limpar-ramos.ps1` faz a classe A; `ferramentas/testar-ramo.ps1 <ramo>`)
e a classe B (detectar, mostrar e esperar o "sim" do Flavio) estão em [`LIMPEZA.md`](../../LIMPEZA.md).
Rodar com `powershell -ExecutionPolicy Bypass -File .\ferramentas\<script>.ps1`.

#### Nunca, em nenhuma classe

`quantum_memory*`, `quantum_facts*`, seus backups, tudo dentro de `dados/` e `avaliacoes/`.

#### Modelos descartados

**Só esta lista** autoriza o `ollama rm` automático (A5):

- `qwen3:4b` (lento demais neste computador)
- `phi4-mini:latest` (09/10: 34/52 em ~21 s, empata com o `llama3.2:3b`, ocupa mais e mostra o aviso enganoso com `pensar ligado`)
- `qwen3:0.6b` (09/10: 27/52 em ~17 s; o `gemma3:1b` faz 33/52 em ~5,6 s)
- `qwen3:1.7b` (16/10: 39/52 em 50,1 s ligado e 35/52 em 26,1 s desligado; superado pelo `gemma4:e2b` desligado com 43/52 em 20,1 s)
- `llama3.2:3b` (16/10: 30/52 em 28,1 s; superado pelo `gemma4:e2b` em nota e velocidade)
- `gemma4:e4b` (16/10: 45/52 em 47,5 s desligado e 30/52 em 120,6 s ligado; 2,4x mais lento que o `gemma4:e2b` por +2 pontos)
- `minicpm5:2b` / `hf.co/openbmb/MiniCPM5-2B-GGUF:Q4_K_M` (16/10: 26/52 em 18,3 s desligado e 24/52 em 106,4 s ligado)
- `qwen3.5:2b` (16/10: 26/52 em 27,1 s desligado e 14/52 em 127,3 s ligado)

### Para não voltar ao loop de correções

- **Uma sessão do Claude Code por vez na pasta do projeto.** Termine e faça o
  commit de uma tarefa antes de começar outra, e rode `git pull` no `main`
  antes de uma tarefa nova.

- **No máximo uma rodada de revisão por tarefa.** O que não for falha crítica
  vai para a seção **Depois** do `BACKLOG-REFERENCIA.md`, não para uma nova rodada.
- **Dependências reais, não degraus rígidos (decisão do Flavio, 12/10/2026).** Uma tarefa só espera
  outra quando depende dela de fato (código, medição ou decisão). A única trava global é: nada que
  altere o sistema antes da auditoria de marco.
- **Orçamento de 3 tentativas (12/10/2026).** Três reprovações seguidas na mesma meta (mesma hipótese
  geral, mesma régua) obrigam a parar e mudar de via: outro modelo, outra fonte ou outra meta. O
  critério de pronto continua sendo escrito antes de medir e nunca muda depois. Quem percebe a terceira
  reprovação avisa o Flavio no relatório, em vez de abrir uma quarta tentativa.
- **Desenho formal só onde há risco (12/10/2026).** Desenho com previsões, guardas e revisão Opus alto é
  só para o portão, a privacidade e os arquivos que governam o sistema. Ajuste de avaliador, de exibição
  ou experimento de prompt: um plano de cerca de 10 linhas no próprio chat, com Sonnet.
- **Documentos curtos (12/10/2026).** Cada item novo do `HISTORICO.md` tem no máximo 3 linhas; cada célula
  da tabela do `BACKLOG.md`, no máximo 2. O detalhe vai para `docs/` ou para o `BACKLOG-REFERENCIA.md`.
  Seções concluídas do `BACKLOG-REFERENCIA.md` vão, sem reescrever, para `docs/arquivo/backlog-concluido.md`.
- Auditoria completa só em marcos (por exemplo, antes de o QUANTUM ganhar
  qualquer capacidade de agir no computador).

### Regras de agilidade (acordadas em 08/10/2026)

Valem para o Claude Code (e para o GPT, quando usado). Objetivo: menos voltas,
mesma segurança.

1. **Comandos de PowerShell em bloco quando são mecânicos.** Passos que não
   apagam nada e não dependem de decisão no meio (ex.: `git fetch --prune; git checkout main; git pull`)
   vão juntos numa linha, separados por `;`. Continuam **um de cada vez** os
   passos destrutivos ou que pedem uma decisão do Flavio no meio (`git merge`,
   `git push`, qualquer apagamento).
2. **Erros recorrentes a evitar desde a primeira vez** (eram a lista do pedido ao
   Copilot, hoje valem para o Claude Code): posição do
   código no fluxo (ex.: depois do bloco de pesquisa web), lista única de
   comandos (sem duplicar), testes com acento e pontuação, raiz do projeto via
   `$PSScriptRoot` nos scripts, `$LASTEXITCODE` após comandos nativos, `.ps1` em
   UTF-8 com BOM.
3. **Tarefa só de documentação vai direto no `main`.** Se a tarefa mexe apenas
   em `BACKLOG.md`, `BACKLOG-REFERENCIA.md`, `HISTORICO.md` ou `PROJETO.md` (nenhum `.py` nem `.ps1`), faz-se um
   commit no `main`, sem ramo, mostrando o diff ao Flavio **antes** do
   `git push`. Ramo próprio e revisão completa continuam para qualquer tarefa
   que toque em código. A seção "Arquivos que governam o sistema" continua só
   mudando por tarefa pedida e revisada pelo Claude Opus alto.
4. **O Claude enxuga as próprias conferências de Git.** Faz uma vez no início da
   sessão (estado do `main`, ramos abertos) e não interrompe o fluxo para repeti-las.
