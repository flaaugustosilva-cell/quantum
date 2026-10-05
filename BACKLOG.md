# QUANTUM — Backlog

Uma tarefa por vez, de cima para baixo, na seção **Agora**. Cada tarefa tem um
critério de pronto. Problemas novos que não sejam falha crítica entram em
**Depois**, não bloqueiam a tarefa atual.

## Agora

### T1 — Escolher o modelo local sem editar o código

**Por quê:** para comparar `qwen3:0.6b`, `qwen3:1.7b` e `qwen3:4b` com o
roteiro, hoje é preciso editar `OllamaProvider.modelo` em `ai_engine.py`.

**O que fazer:**
- Novo comando no terminal: `usar modelo <nome>` (ex.: `usar modelo qwen3:4b`).
- Troca o modelo do provedor local e mostra a confirmação, igual a `usar local`.
- Aceita só nomes no formato do Ollama: letras minúsculas, números, `.`, `-`,
  `_` e `:` (ex.: `qwen3:4b`). Qualquer outra coisa é recusada com mensagem
  clara.
- `status` e `provedores` mostram o modelo escolhido.
- Não muda nada no Gemini nem nas regras de privacidade.
- Adicionar o comando à linha "Comandos:" do `main.py`.

**Pronto quando:**
- Testes cobrem: nome válido troca o modelo; nome inválido é recusado e o
  modelo anterior continua; o Gemini não é afetado; a próxima pergunta usa o
  modelo novo.
- `python -m unittest discover -v` passa.

### T2 — Arquivar o histórico antigo (tarefa manual do Flavio)

**Por quê:** respostas antigas e erradas do `quantum_memory.jsonl` estão sendo
copiadas pelo modelo.

**O que fazer (PowerShell, na pasta do projeto):**
```powershell
Rename-Item quantum_memory.jsonl quantum_memory_ate_v1.5.jsonl
```
O QUANTUM cria um histórico novo na próxima execução. O arquivo antigo fica
guardado e fora do Git.

**Pronto quando:** o QUANTUM inicia mostrando "Histórico JSONL carregado: 0
registros".

### T3 — Avaliar os modelos com o roteiro (depende de T1 e T2)

**O que fazer:**
- `ollama pull qwen3:1.7b` e `ollama pull qwen3:4b`.
- Rodar o `roteiro_avaliacao.md` com `qwen3:0.6b`, `qwen3:1.7b`, `qwen3:4b` e
  Gemini, com histórico limpo antes de cada rodada.
- Salvar cada saída em `avaliacoes/AAAA-MM-DD_modelo.txt` e preencher a folha
  de resultados.

**Pronto quando:** existe uma tabela com nota, falhas críticas e tempo médio de
cada modelo, e o modelo padrão foi escolhido.

### T4 — "Calcule …" e "Pesquise …" em frases normais

**Por quê:** no teste de 04/10, `Calcule 137 * 48 + 925.` foi para o modelo
e `Pesquise quem é o presidente…` não pesquisou.

**O que fazer:**
- No `orchestrator.py`, reconhecer frases que começam com "calcule",
  "calcula", "quanto é" seguidas de uma expressão, e mandar só a expressão
  para a calculadora (ignorando ponto final e "?").
- Reconhecer "pesquise", "pesquisa", "procure na internet" como pedido de
  pesquisa web, mantendo o aviso em modo local.
- Datas, telefones e códigos continuam **não** sendo calculados.

**Pronto quando:** casos B1, B3 e B4 do roteiro passam; testes cobrem frases
com e sem ponto final, maiúsculas e minúsculas, e confirmam que
"Calcule 25/12/2024" não é calculado.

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
- **Orquestrador:** `+5511999998888` é calculado; `25/12` vira 2.08.
- **Tamanho do contexto:** sem limite por mensagem; pode passar do `num_ctx`
  do Ollama.
- **Teste faltando:** trocar `splitlines()` por `split("\n")` no contexto não é
  detectado pelos testes.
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
