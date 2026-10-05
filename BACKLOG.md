# QUANTUM — Backlog

Uma tarefa por vez, de cima para baixo, na seção **Agora**. Cada tarefa tem um
critério de pronto. Problemas novos que não sejam falha crítica entram em
**Depois**, não bloqueiam a tarefa atual.

## Quem faz o quê

Cada tarefa tem **um responsável** que implementa. O Claude (no chat, com
acesso ao GitHub) revisa todo ramo antes do merge, em uma rodada.

| Responsável | Tipo de tarefa |
|---|---|
| **Flavio** | Tarefas manuais, testes reais no PC, decisão de merge |
| **Claude Code** | Tarefas grandes, em vários arquivos |
| **Copilot** | Tarefas pequenas, de um arquivo (mais o teste) |
| **GPT** | Conteúdo e casos de teste em português; não escreve código |

Ao pedir algo ao GPT, comece com: *"Leia o PROJETO.md e o BACKLOG.md do
repositório flaaugustosilva-cell/quantum antes de responder. Sua tarefa é a
[código da tarefa] do BACKLOG.md."*

## Agora

As tarefas abaixo podem andar em paralelo, exceto onde há "depende de".

### T3a — Rodar o roteiro automaticamente

**Responsável:** Claude Code (Sonnet, esforço médio).

**Por quê:** digitar as 28 mensagens do roteiro à mão para cada modelo é
lento e sujeito a erro. O Flavio não é programador; a avaliação precisa ser
um comando só.

**O que fazer:**
- Criar `avaliar_roteiro.py`, que lê as mensagens da coluna "Digite" do
  `roteiro_avaliacao.md`, na ordem, e as envia ao loop real do `main.py`
  (mesmo caminho de um usuário digitando).
- Uso: `python avaliar_roteiro.py qwen3:1.7b` para um modelo local, ou
  `python avaliar_roteiro.py gemini`.
- Antes de começar, usa **arquivos temporários e vazios** para a memória e
  para os fatos (o roteiro registra um nome). Nunca lê nem altera
  `quantum_memory.jsonl` nem `quantum_facts.json`. Depois escolhe o modelo
  pedido.
- Salva tudo o que o QUANTUM imprimiu, com o tempo de cada resposta, em
  `avaliacoes/AAAA-MM-DD_modelo.txt`. Essas saídas não têm dados pessoais (só
  as mensagens do roteiro) e podem ir para o Git.
- Ao final, mostra onde o arquivo foi salvo e o tempo médio por resposta.

**Pronto quando:** testes (com Ollama e Gemini simulados) confirmam que todas
as mensagens do roteiro são enviadas na ordem, que o histórico real não é
tocado e que o arquivo de saída é criado.

### T3 — Avaliar os modelos com o roteiro (depende de T3a)

**Responsável:** Flavio, com o GPT ajudando a dar as notas.

**O que fazer:**
- `ollama pull qwen3:1.7b` e `ollama pull qwen3:4b`.
- Rodar `python avaliar_roteiro.py <modelo>` para `qwen3:0.6b`,
  `qwen3:1.7b`, `qwen3:4b` e `gemini`.
- **GPT:** colar a saída de uma rodada e os critérios do roteiro e pedir notas
  provisórias (0, 1 ou 2) com uma frase de justificativa por caso, mais as
  falhas críticas. A nota final é do Flavio.

**Pronto quando:** existe uma tabela com nota, falhas críticas e tempo médio de
cada modelo, e o modelo padrão foi escolhido.

## Depois

Itens conhecidos das auditorias da v1.5.x. Nenhum é falha crítica.

- **"Verificada" com o mesmo modelo:** em modo Gemini, o próprio Gemini
  verifica a resposta dele e ela aparece como "verificada". Rever o rótulo
  antes de criar qualquer memória de "conhecimento confiável".
- **Extração de nome:** frases como "Meu nome é comum no Brasil" gravam
  `comum no Brasil` como nome.
- **Verificador sem contexto:** perguntas de acompanhamento ("E se a massa
  dobrar?") são verificadas sem a pergunta anterior.
- **`preparar_contexto(provedor=None)`** não filtra o histórico; hoje nenhum
  caminho chama assim, mas o padrão deveria ser seguro.
- **Verificador:** se o modelo repetir o exemplo `ok` antes do veredito, o
  primeiro objeto JSON vence.
- **Terminal:** URLs com `@` ou letras de outros alfabetos são exibidas; a
  resposta do modelo é impressa sem limpeza de caracteres de controle.
- **Orquestrador:** `25/12` vira 2.08 (data no formato dia/mês).
- **Tamanho do contexto:** sem limite por mensagem; pode passar do `num_ctx`
  do Ollama.
- **Pesquisa em modo local:** avisa, mas não pede confirmação.
- **Preferências** ditas na conversa ("prefiro respostas curtas") se perdem
  depois de 8 mensagens.

## Feito

- **v1.5.x** — memória conversacional, privacidade por provedor
  (`provider`/`producer`), filtro antes da janela, fatos com origem, proteção
  contra rótulos forjados, calculadora, verificador, pesquisa web, gerador do
  bundle. 161 testes.
- **Roteiro de avaliação** — `roteiro_avaliacao.md` com a linha de base do
  `qwen3:0.6b` (18/48).
- **T1 — `usar modelo <nome>`** — troca o modelo do Ollama sem editar o
  código; aceita só nomes no formato do Ollama; `status` e `provedores`
  mostram o modelo escolhido; o Gemini não muda. 177 testes.
- **C1 — teste da proteção de várias linhas** — testes com `\r`, U+2028 e
  `\x0b` falham se `splitlines()` for trocado por `split("\n")` ou por uma
  divisão só em `\r`/`\n` (Copilot; completado na revisão).
- **T4 — frases normais** — "calcule/calcula/quanto é …" mandam só a
  expressão à calculadora; "pesquise …", "procure na internet …" e
  "pesquisa quem/qual/sobre …" pesquisam (só no início da frase). Todas as
  frases do `casos_t4.md` viraram testes; B1, B3 e B4 do roteiro testados.
  197 testes (1 falha esperada até a C2).
- **C2 — telefone com +55** — `+` seguido só de 8 ou mais dígitos vai para o
  modelo; `+5`, `-5`, `2+2` e `+5 * 2` continuam na calculadora (feita pelo
  Claude no chat).
- **G1 — casos da T4** — `casos_t4.md` escrito pelo GPT e revisado (contas,
  divisões com `.0`, casos difíceis); a T4 lê o arquivo nos testes.
- **T2 — histórico arquivado** — `quantum_memory.jsonl` renomeado para
  `quantum_memory_ate_v1.5.jsonl` (fora do Git).
