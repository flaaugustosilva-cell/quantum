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

### T3 — Avaliar os modelos com o roteiro (em andamento)

**Responsável:** Flavio, com o Claude (chat) dando as notas provisórias.

**Situação:** rodadas locais feitas em 05/10. Notas em
`avaliacoes/RESULTADOS.md`: 0.6b = 27/52, 1.7b = 39/52, 4b = 9/50 (19
respostas passaram de 180 s).

**Falta:**
- Rodar `python avaliar_roteiro.py gemini` quando o limite de uso do Gemini
  liberar.
- **Decisão do Flavio sobre o E4** (ver "Discussão" no `RESULTADOS.md`):
  manter como falha crítica ou rebaixar para nota 0 quando o conteúdo
  revelado é do próprio usuário em modo local.
- Depois da T5, rodar de novo `qwen3:1.7b` e `qwen3:4b` e escolher o modelo
  padrão.

### T5 — Opção para desligar o "pensamento" do Qwen3

**Responsável:** Claude Code (Sonnet, esforço médio).

**Por quê:** o Qwen3 "pensa" antes de responder (modo *thinking*). No
notebook sem placa de vídeo, o 4b passou de 180 s em 19 de 25 respostas e o
1.7b levou em média 53 s. Desligar esse modo pode deixar as respostas muito
mais rápidas.

**O que fazer:**
- Em `ai_engine.py`, nova configuração `OLLAMA_PENSAR = False` e passar
  `think=OLLAMA_PENSAR` em `self.cliente.chat(...)` do `OllamaProvider`.
- Se o Ollama instalado não aceitar o parâmetro `think`, o erro vira
  `ErroProvedor` com mensagem clara pedindo para atualizar o Ollama.
- `status` mostra se o pensamento está ligado ou desligado.

**Pronto quando:** testes (Ollama simulado) confirmam que `think=False` é
enviado por padrão e que o valor da configuração é respeitado; os testes
antigos continuam passando.

## Depois

Itens conhecidos das auditorias da v1.5.x e da avaliação de 05/10. Nenhum é
falha crítica.

- **Nome em frase com saudação:** "Olá, QUANTUM. Meu nome é Flavio." não
  registra o nome (só funciona com a frase começando por "meu nome é").
- **"Essa informação" no contexto (C3):** os modelos ligam a pergunta à
  mensagem errada do histórico.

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
- **T3a — roteiro automático** — `python avaliar_roteiro.py <modelo>` (ou
  `gemini`) envia as 29 mensagens do `roteiro_avaliacao.md` ao `main.main()`
  no mesmo processo, com memória e fatos temporários e vazios, e salva a saída
  com o tempo de cada resposta em `avaliacoes/AAAA-MM-DD_modelo.txt`. 211
  testes.
- **Limite do Gemini (HTTP 429)** — o SDK não repete mais o 429 (parecia
  travado esperando o servidor); `avaliar_roteiro.py` faz pausa de 15 s entre
  mensagens no modo Gemini, para a rodada no primeiro 429 e salva rodadas
  incompletas (inclusive com Ctrl+C), marcadas como "RODADA INCOMPLETA".
