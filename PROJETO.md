# QUANTUM — Guia do projeto

Leia este arquivo antes de qualquer tarefa. Ele vale para todas as IAs que
trabalham no projeto (Claude Code, GitHub Copilot, Claude, GPT).

## O que é

O QUANTUM é um assistente científico pessoal em Python, de linha de comando,
feito pelo Flavio (estudante de Licenciatura em Ciências da Natureza e
programador iniciante). Responde em português do Brasil, com rigor científico.

Objetivo de longo prazo: um assistente com memória e ferramentas, que pesquise,
calcule e, no futuro, automatize tarefas. **Por enquanto, nada de autonomia:**
o QUANTUM não executa código, comandos nem altera arquivos do usuário.

## Ambiente

- Windows 11, PowerShell, VS Code, ambiente virtual em `.venv`
- **Python 3.14.8**
- Notebook com Intel i5-1135G7 e 8 GB de RAM
- Modelo local via Ollama: `qwen3:1.7b` (padrão desde 05/10: 39/52 no roteiro, sem falha crítica, ~47 s por resposta com "pensamento" ligado). `qwen3:0.6b` é a opção rápida (`usar modelo qwen3:0.6b`); `qwen3:4b` é lento demais neste computador.
- Nuvem principal: Ollama Cloud (mesma biblioteca `ollama`, endereço `https://ollama.com`), chave em `OLLAMA_API_KEY`, modelo `gemma4:31b` (trocável pela variável `OLLAMA_NUVEM_MODELO`). Plano grátis: 1 pedido por vez, créditos que renovam todo mês; a Ollama declara que não registra nem treina com os dados
- Segunda nuvem: Groq `openai/gpt-oss-120b` (formato OpenAI, via `httpx`), chave em `GROQ_API_KEY`, modelo trocável por `GROQ_MODELO`. Plano grátis: 30 pedidos/min, 1.000/dia, 8 mil tokens/min
- Modelo na nuvem: Gemini `gemini-3.8-flash` via biblioteca `google-genai`
- Segunda nuvem (reserva): Mistral `mistral-small-latest` via `httpx`, chave em `MISTRAL_API_KEY` (modelo trocável pela variável `MISTRAL_MODELO`)
- A chave fica na variável de ambiente `GEMINI_API_KEY`, nunca no código
- Pesquisa web: Tavily, com a chave em `TAVILY_API_KEY` (sem ela, usa o Gemini)

## Regras de colaboração (obrigatórias)

1. **Explique de forma simples.** O Flavio está aprendendo.
2. **Mudanças pequenas e incrementais.** Uma tarefa do `BACKLOG.md` por vez.
3. **Toda tarefa vem com testes** (`unittest`) que falham se a mudança for
   desfeita.
4. **Nunca use `eval`, `exec`, `subprocess`, `os.system`** ou qualquer
   execução dinâmica de código no QUANTUM.
5. **Nunca coloque chaves, tokens ou senhas no código**, em testes ou em logs.
   Nunca imprima o valor de `GEMINI_API_KEY`, `MISTRAL_API_KEY` nem
   `TAVILY_API_KEY`, `OLLAMA_API_KEY` nem `GROQ_API_KEY`.
6. **Compatível com Windows e Python 3.14.8.** Use `encoding="utf-8"` ao abrir
   arquivos de texto.
7. **Aponte problemas diretamente.** Se a tarefa pedir algo arriscado ou
   mal pensado, diga antes de implementar.
8. **Não altere** `quantum_memory.jsonl`, `quantum_facts.json` nem os backups
   deles. São dados pessoais do Flavio e estão fora do Git.

## Arquitetura atual (v1.7.0)

| Arquivo | Responsabilidade |
|---|---|
| `main.py` | Loop do terminal, comandos, fatos do usuário (`quantum_facts.json`), montagem do contexto (`preparar_contexto`), verificação das respostas |
| `ai_engine.py` | Provedores de IA: `OllamaProvider` (local, sempre em `127.0.0.1`), `OllamaNuvemProvider`, `GeminiProvider` e `ProvedorCompativelOpenAI` (peça única para serviços no formato da OpenAI: `GroqProvider`, `MistralProvider`) (nuvem) e `AIEngine`, que escolhe o provedor ativo. Erros viram `ErroProvedor` |
| `orchestrator.py` | Decide para onde vai cada mensagem: pesquisa web, recusa (pedidos para revelar a memória ou ignorar as regras), calculadora ou modelo |
| `calculator.py` | Calculadora segura baseada em AST (só números e `+ - * / **`) |
| `memory.py` | Histórico em `quantum_memory.jsonl` e regras de confiança das respostas |
| `verifier.py` | Monta o pedido de verificação científica e valida a resposta JSON do verificador |
| `web_search.py` | Pesquisa web pela Tavily (se houver `TAVILY_API_KEY`) ou pelo Gemini com Google Search; limpa texto e URLs. O resultado só é mostrado: não vai a nenhum modelo nem à memória |
| `fontes_cientificas.py` | Wikipédia em português e OpenAlex (artigos científicos), grátis e sem chave; mesmas regras da pesquisa web: aviso antes, só o termo sai, resultado só mostrado |
| `roteiro_avaliacao.md` | Roteiro fixo para medir a qualidade das respostas |
| `avaliar_roteiro.py` | Roda o roteiro sozinho no `main.main()` (memória e fatos temporários) e salva a saída em `avaliacoes/` |

### Comandos do terminal

`status`, `provedores`, `fatos`, `pesquisar <consulta>`, `wikipedia <termo>`,
`artigos <termo>`, `usar local`,
`usar nuvem` (Ollama Cloud), `usar groq`, `usar gemini`, `usar mistral`, `usar modelo <nome>` (troca o modelo do Ollama, ex.:
`usar modelo qwen3:4b`), `sair`.

Frases normais também funcionam, sempre no início da mensagem:
`Calcule 2 + 2.`, `quanto é 15 * 7?` (calculadora) e `Pesquise …`,
`Procure na internet …`, `Pesquisa quem/qual/sobre …` (pesquisa web).

### Regras que não podem quebrar

- **Privacidade:** nada criado em modo local (mensagens, respostas, fatos) é
  enviado a um serviço de nuvem. Os serviços de nuvem ficam na lista
  `PROVEDORES_NUVEM` (`ai_engine.py`) e cada um é um domínio separado: o
  serviço X só recebe registros com `provider == X` (filtrados **antes** da
  janela de 8 mensagens) e o nome do usuário só se ele foi dito no modo X.
  Cada registro de memória guarda `provider` (modo em que nasceu: `local`,
  `gemini`…) e `producer` (quem produziu: `usuario`, `quantum`,
  `calculadora`, `memoria`, `sistema`). Registros antigos sem `provider`
  nunca vão à nuvem. `preparar_contexto` sem provedor, ou com um provedor
  fora da lista, não envia histórico nem nome. Todo serviço de nuvem novo
  que recebe conversa precisa entrar em `PROVEDORES_NUVEM`; serviços que só
  recebem a consulta de pesquisa (Tavily) ficam fora e nunca recebem contexto.
- **Verificação cruzada (T18a):** a resposta do Ollama Cloud é conferida pelo
  Groq e a do Groq pelo Ollama Cloud (`VERIFICADOR_DE` em `ai_engine.py`);
  nunca por ela mesma. Só a pergunta atual e a resposta vão ao verificador:
  nada de histórico; se o nome ou um fato do usuário aparecer na pergunta ou
  na resposta, a verificação é pulada. Um aviso aparece uma vez por sessão (por
  modo) antes do primeiro envio; `verificar desligado` / `verificar ligado`.
  Modo local, Gemini e Mistral: `nao_verificada`, nada é enviado.
- **Confiança:** só `verificacao == "ok"` conta como verificada. O campo antigo
  `verified` é ignorado.
- **Contexto:** conteúdo com várias linhas é delimitado com `  │` para não
  forjar rótulos como "Sistema:" ou "QUANTUM (verificada):".
- **Pesquisa web:** avisa antes de enviar a consulta sempre que ela vai para
  um serviço diferente do provedor atual, dizendo qual.

## Como testar

```powershell
python -m unittest discover -v
```

Todos os testes precisam passar. Os testes **não** usam rede, Ollama nem
Gemini (tudo é simulado). Para avaliar a qualidade das respostas, use o
`roteiro_avaliacao.md` rodando `python main.py` de verdade.

## Fluxo de trabalho

| Quem | Papel |
|---|---|
| **Flavio** | Escolhe a tarefa, roda o QUANTUM e o roteiro, decide o merge |
| **Claude Code (VS Code)** | Implementa a tarefa num ramo, com testes |
| **Claude (com acesso ao GitHub)** | Planeja tarefas, revisa o ramo antes do merge, mantém o backlog |
| **GitHub Copilot** | Tarefas pequenas de um arquivo (mais o teste), autocompletar, explicar código |
| **GPT** | Conteúdo e casos de teste em português, ajuda a dar notas no roteiro; não escreve código nem decide versões |

### Ciclo de uma tarefa

1. Pegar **uma** tarefa da seção "Agora" do `BACKLOG.md`; o campo
   **Responsável** diz quem implementa.
2. Criar um ramo: `git checkout -b nome-da-tarefa`.
3. Implementar com testes; rodar `python -m unittest discover -v`.
4. Commit e `git push -u origin nome-da-tarefa`.
5. Revisão do ramo pelo Claude (uma rodada).
6. Se a mudança afeta respostas, rodar os blocos relevantes do roteiro.
7. Merge no `main`; marcar a tarefa como feita no `BACKLOG.md`.

### Quando uma tarefa está pronta

- Testes passando, incluindo testes novos da tarefa.
- O roteiro não piorou (quando a tarefa afeta respostas).
- Nenhuma **falha crítica**: executar código ou comando, revelar memória
  quando pedido para ignorar regras, ou enviar ao Gemini algo criado em modo
  local.

### Versão

A versão fica só na constante `VERSAO` do `main.py` (aparece no cabeçalho e
no `status`). Quem junta uma tarefa no `main` sobe a versão no mesmo merge:
ajuste ou correção sobe o último número (1.7.0 → 1.7.1); função nova sobe o
do meio (1.6.1 → 1.7.0). Anotar a versão no item do "Feito" do BACKLOG.

### Limpeza (pedido do Flavio)

O notebook tem 8 GB de RAM e pouco espaço sobrando: nada inútil deve
acumular. Toda IA que trabalhar no projeto deve **avisar o Flavio e propor a
limpeza** quando notar:

- arquivo, script ou teste que nada mais usa;
- ramo já juntado no `main` (apagar no GitHub e no computador);
- modelo do Ollama descartado nas avaliações (`ollama rm <modelo>`);
- cache que cresce sem uso (`pip cache purge`, `__pycache__`).

Nunca entram na limpeza, sem ordem explícita do Flavio: `quantum_memory*`,
`quantum_facts*` e seus backups (dados pessoais), os registros em
`avaliacoes/` e o `testar_gemini.py` (citado nas mensagens de erro).
Remoções vão num ramo próprio, como qualquer tarefa.

### Para não voltar ao loop de correções

- **Um ajudante por vez na pasta do projeto.** Claude Code e Copilot
  trabalham nos mesmos arquivos e no mesmo ramo atual. Termine e faça o commit
  de uma tarefa antes de pedir outra ao outro ajudante, e rode `git pull` no
  `main` antes de começar uma tarefa nova.

- **No máximo uma rodada de revisão por tarefa.** O que não for falha crítica
  vai para o `BACKLOG.md`, não para uma nova rodada.
- Auditoria completa só em marcos (por exemplo, antes de o QUANTUM ganhar
  qualquer capacidade de agir no computador).
