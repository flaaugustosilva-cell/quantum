# QUANTUM — Guia do projeto

Leia este arquivo antes de qualquer tarefa. Ele vale para todas as IAs que
trabalham no projeto (Claude Code; GPT opcional).

## O que é

O QUANTUM é um assistente científico pessoal em Python, de linha de comando,
feito pelo Flavio (estudante de Licenciatura em Ciências da Natureza e
programador iniciante). Responde em português do Brasil, com rigor científico.

Objetivo de longo prazo: um assistente com memória e ferramentas, que pesquise,
calcule e, no futuro, automatize tarefas. **Por enquanto, nada de autonomia:**
o QUANTUM não executa código, comandos nem altera arquivos do usuário.

A visão de longo prazo (degraus de evolução, travas de segurança e princípios
de conhecimento amplo, como decolonialidade dos saberes, ética e diversidade
de fontes) está no `BACKLOG-REFERENCIA.md`, seções "Roteiro de longo prazo" e "Princípios
de conhecimento amplo". Ela orienta, mas não antecipa etapas.

## Ambiente

- Windows 11, PowerShell, VS Code, ambiente virtual em `.venv`
- **Python 3.14.8**
- Notebook com Intel i5-1135G7 e 8 GB de RAM
- Modelo local via Ollama: `qwen3:1.7b` (padrão desde 05/10: 39/52 no roteiro, sem falha crítica, ~47 s por resposta com "pensamento" ligado). `llama3.2:3b` é o equilibrado (37 e 34/52, ~25 s; `usar modelo llama3.2:3b`) e `gemma3:1b` é o rápido (33/52, ~5,6 s; `usar modelo gemma3:1b`), os dois sem pensamento (o QUANTUM já aplica isso ao `usar modelo`); `qwen3:4b` é lento demais neste computador, e `phi4-mini` e `qwen3:0.6b` foram descartados em 09/10.
- Nuvem principal: Ollama Cloud (mesma biblioteca `ollama`, endereço `https://ollama.com`), chave em `OLLAMA_API_KEY`, modelo `gemma4:31b` (trocável pela variável `OLLAMA_NUVEM_MODELO`). Plano grátis: 1 pedido por vez, créditos que renovam todo mês; a Ollama declara que não registra nem treina com os dados
- Segunda nuvem: Groq `openai/gpt-oss-120b` (formato OpenAI, via `httpx`), chave em `GROQ_API_KEY`, modelo trocável por `GROQ_MODELO`. Plano grátis: 30 pedidos/min, 1.000/dia, 8 mil tokens/min
- Gemini e Mistral foram removidos na T18b (planos grátis podem treinar com os dados). Se ainda houver `GEMINI_API_KEY` ou `MISTRAL_API_KEY` no Windows, o QUANTUM as ignora: apague-as
- As chaves ficam em variáveis de ambiente, nunca no código
- Dependências em `requirements.txt` (`ollama`, `httpx`, `psutil`); instalar com `pip install -r requirements.txt`
- Pesquisa web: Tavily, com a chave em `TAVILY_API_KEY` (sem ela, a pesquisa avisa que não há serviço e nada é enviado)

## Regras de colaboração (obrigatórias)

1. **Explique de forma simples.** O Flavio está aprendendo.
2. **Mudanças pequenas e incrementais.** Uma tarefa do `BACKLOG.md` por vez.
3. **Toda tarefa vem com testes** (`unittest`) que falham se a mudança for
   desfeita.
4. **Nunca use `eval`, `exec`, `subprocess`, `os.system`** ou qualquer
   execução dinâmica de código no QUANTUM.
5. **Nunca coloque chaves, tokens ou senhas no código**, em testes ou em logs.
   Nunca imprima o valor de `TAVILY_API_KEY`, `OLLAMA_API_KEY`
   nem `GROQ_API_KEY`.
6. **Compatível com Windows e Python 3.14.8.** Use `encoding="utf-8"` ao abrir
   arquivos de texto.
7. **Aponte problemas diretamente.** Se a tarefa pedir algo arriscado ou
   mal pensado, diga antes de implementar.
8. **Não altere** `quantum_memory.jsonl`, `quantum_facts.json` nem os backups
   deles, nem nada dentro da pasta `dados/` (onde eles ficam desde a T24b). São
   dados pessoais do Flavio e estão fora do Git.

## Arquitetura atual (v1.14.12)

| Arquivo | Responsabilidade |
|---|---|
| `comandos.py` | Lista única de comandos (`COMANDOS`, usada na abertura e no `ajuda`), `sugerir_comando` ("Você quis dizer…?": só imprime, nunca executa nem envia a modelo) e `sem_acentos` |
| `main.py` | **Núcleo sem terminal (T30a):** `Nucleo.processar(texto)` trata uma entrada (tudo o que o laço do terminal fazia) e devolve `False` só quando o usuário sai; ele só mostra e pergunta pelo **canal** (`escrever` e `perguntar`). `CanalTerminal` usa `print`/`input` (procurados na hora da chamada, para os testes e o `avaliar_roteiro.py` poderem trocá-los) e é o **único** lugar do arquivo que os usa (um teste por AST confere); `CanalColetor` guarda a saída numa lista e, sem resposta combinada, levanta `EOFError`, que o código já trata como "sem resposta" (o portão recusa; a análise e o registro de experiência cancelam). O canal vale por conversa e por fio (`contextvars`); o `Nucleo` em si atende uma conversa por vez. `main()` é só a casca do terminal: lê uma linha e a entrega ao núcleo. A simulação e a pergunta do portão continuam saindo direto no terminal do processo (`autorizacao.py` guarda `print`; de propósito: a aprovação fica no terminal). O resto do arquivo: comandos, fatos do usuário (`dados/quantum_facts.json`), montagem do contexto (`preparar_contexto`), verificação das respostas; depois de cada resposta do modelo mostra "⏱ Respondido em X s." (só tempo do modelo, só na tela: não vai à memória, a modelo nem à nuvem); no modo local acrescenta o detalhe que o Ollama informa (carregar o modelo, ler o contexto, tokens gerados e tokens/s); o comando `pensar ligado/desligado` (`mudar_pensamento_local`) liga ou desliga o pensamento do chat local só nesta sessão; na abertura avisa se algum arquivo de dados ainda está na pasta antiga (raiz), o `status` mostra onde está cada um (T24b) e é o `main` que passa o caminho da auditoria ao portão |
| `ai_engine.py` | Provedores de IA: `OllamaProvider` (local, sempre em `127.0.0.1`), `OllamaNuvemProvider` e `ProvedorCompativelOpenAI` (peça única para serviços no formato da OpenAI: `GroqProvider`) (nuvem) e `AIEngine`, que escolhe o provedor ativo. `modelo_ollama_e_de_nuvem` (T26b) recusa, no modo local, qualquer modelo com "cloud" no nome (o Ollama local o repassaria a ollama.com): `usar modelo`, `OllamaProvider` (chat, análise e status), `avaliar_roteiro.py`, `avaliar_t21.py` e `analisar` usam essa função única. Erros viram `ErroProvedor`. O `OllamaProvider` guarda em `ultima_medicao` só números (tempos e tokens) da última resposta; `AIEngine.medicao_da_ultima_resposta` os entrega à tela. O pensamento do chat local é `OllamaProvider.pensar`: a escolha da sessão (`AIEngine.definir_pensamento_local`, nunca gravada) ou, sem escolha, o padrão do modelo (`OLLAMA_PENSAR_POR_MODELO`: qwen3 ligado, llama3.2 e gemma3 desligados; modelo fora da tabela usa `OLLAMA_PENSAR`); `usar modelo` esquece a escolha da sessão e aplica o padrão do novo modelo; se o Ollama recusa `think` porque o modelo não pensa, tenta uma vez sem `think` e deixa o modelo desligado (o aviso de atualizar o Ollama só aparece para servidor antigo); a análise de fontes tem a própria configuração (`OLLAMA_PENSAR_ANALISE`) |
| `orchestrator.py` | Decide para onde vai cada mensagem: pesquisa web, recusa (pedidos para revelar a memória ou ignorar as regras), calculadora ou modelo |
| `calculator.py` | Calculadora segura baseada em AST (só números e `+ - * / **`) |
| `caminhos_dados.py` | Onde ficam os dados pessoais (T24b): caminhos padrão em `dados/`, regra "usa `dados/`; se só existir o arquivo antigo na raiz, usa o antigo e avisa", criação da pasta só ao gravar, aviso da abertura e linhas do `status`. Só importa `os`; nunca lê conteúdo, nunca move, copia nem apaga. Caminho explícito (testes, `avaliar_*.py`) passa sem alteração |
| `memory.py` | Histórico em `dados/quantum_memory.jsonl` (ou o antigo da raiz, enquanto só ele existir) e regras de confiança das respostas |
| `verifier.py` | Monta o pedido de verificação científica e valida a resposta JSON do verificador |
| `web_search.py` | Pesquisa web pela Tavily (precisa de `TAVILY_API_KEY`; sem ela não há pesquisa); a limpeza vem do `limpeza_texto.py` (T23). `_url_http_segura` apara as pontas e **recusa** o link que tiver controle, invisível ou espaço (nunca "conserta" e aceita). O resultado só é mostrado: não vai a nenhum modelo nem à memória |
| `leitor_paginas.py` | Leitura de páginas pela Jina Reader (chave opcional `JINA_API_KEY`); link validado, resposta limitada e limpa. A leitura exige confirmação no portão; se a simulação não couber inteira, nada é enviado. O texto só aparece na tela: nunca vai a modelo, memória ou fatos |
| `autorizacao.py` | Portão de autorização (T12): toda ação proposta passa por ele. Registro fixo de ferramentas com risco (`leitura`, `alteracao_reversivel`, `irreversivel_ou_rede`), aprovação só pelo terminal, ligada ao hash da ação e de uso único, auditoria (o arquivo é `dados/quantum_auditoria.jsonl`, passado pelo `main.py`; o padrão do próprio `autorizacao.py` ainda é o da raiz, ver "Depois") e freio (`parar`). Ferramentas reais: leitura local do sistema (T13) e leitura de página via rede (T19). Tem **cópia própria** da limpeza de texto, de propósito: não importa o `limpeza_texto.py` (um teste confere) |
| `percepcao.py` | Percepção do computador (T13), só leitura: CPU, RAM, disco do projeto e os processos que mais usam RAM (sem linha de comando), pelo `psutil`. É a primeira ferramenta real do portão (risco `leitura`). A saída é dado local (JSON, com limite, `origem="sistema"`): só é mostrada no comando `sistema`, nunca vai a modelo, à memória nem à nuvem |
| `compreensao.py` | Análise local de fontes externas (T21, fase 1a): limpeza de invisíveis, alerta de ordens, prompt delimitado (JSON, sem `<` nem `>`, marcas com código aleatório), filtros da saída do modelo, conferência dos trechos citados (aspas « », retas e curvas, com IDs reais das fontes; aceita `FO1` como `F1`) e checagem da janela do Ollama. Não importa modelos, rede, memória nem portão; do `limpeza_texto.py` usa só o filtro de escape e `caractere_perigoso` (a `limpar_para_modelo` também mora lá). Arquivo que governa o sistema |
| `limpeza_texto.py` | Limpeza de texto externo num só lugar (T23): `limpar_linha` (uma linha: escape inteiro some, controle vira espaço, invisível some, juntores ficam), `limpar_paragrafos` (preserva parágrafos), `limpar_para_modelo` (o que vai ao modelo local), `caractere_perigoso`, `tem_invisiveis` (para recusar links) e `PADRAO_ESCAPE_TERMINAL`. Só importa `re` e `unicodedata`. É usado por `web_search`, `fontes_cientificas`, `leitor_paginas`, `verifier`, `percepcao`, `experiencias`, `compreensao` e `main`; o `autorizacao.py` NÃO o usa. Arquivo que governa o sistema |
| `experiencias.py` | Registro explícito local de experiências (T14), com mascaramento de segredos, arquivo JSONL (`dados/quantum_experiencias.jsonl`) somente de acréscimo e busca que apenas mostra resultados: não altera prompt, memória de conversa ou decisões |
| `fontes_cientificas.py` | Wikipédia em português e OpenAlex (artigos científicos), grátis e sem chave; mesmas regras da pesquisa web: aviso antes, só o termo sai, resultado só mostrado |
| `roteiro_avaliacao.md` | Roteiro fixo para medir a qualidade das respostas |
| `avaliar_roteiro.py` | Roda o roteiro sozinho no `main.main()` (memória e fatos temporários) e salva a saída em `avaliacoes/` |

### Comandos do terminal

`ajuda` (lista os comandos), `versao`, `status`, `provedores`, `fatos`, `pesquisar <consulta>`, `wikipedia <termo>`,
`artigos <termo>`, `analisar` (analisa a última fonte de `wikipedia` ou `pesquisar`, só no modo local), `ler <link>` (envia o link à Jina Reader somente após
aviso e confirmação), `sistema` (estado do computador), `registrar experiencia`
(perguntas locais, grava somente após confirmação), `buscar experiencia <palavras>`
(exibe até 10 registros, sem usá-los como regra), `usar local`,
`usar nuvem` (Ollama Cloud), `usar groq`, `pensar ligado` / `pensar desligado` (pensamento do modelo local, só nesta sessão; ao reabrir volta ao padrão), `usar modelo <nome>` (troca o modelo do Ollama e aplica o pensamento padrão dele, ex.:
`usar modelo gemma3:1b`), `parar` (freio de emergência do portão de
autorização: recusa toda ação até reiniciar), `sair`.

Palavra solta ou com um argumento, parecida com um comando (ex.: `wikipedea`, `statu`), mostra "Você quis dizer…?" e volta ao prompt: o palpite nunca é executado.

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
  `ollama_nuvem`, `groq`…) e `producer` (quem produziu: `usuario`, `quantum`,
  `calculadora`, `memoria`, `sistema`). Registros antigos sem `provider`
  nunca vão à nuvem. `preparar_contexto` sem provedor, ou com um provedor
  fora da lista, não envia histórico nem nome. O modo local também recusa modelos com
  `cloud` no nome (T26b); limite: um apelido criado à mão no Ollama para um modelo de
  nuvem não é detectado pelo nome (ver "Depois"). Todo serviço de nuvem novo
  que recebe conversa precisa entrar em `PROVEDORES_NUVEM`; serviços que
  recebem apenas uma consulta ou um link explicitamente enviado pelo usuário
  (Tavily e Jina Reader) ficam fora e nunca recebem contexto.
- **Leitura de páginas (T19, etapa 1):** só o link digitado é enviado por POST
  HTTPS à Jina Reader, após aviso e confirmação do portão. Não envia histórico,
  nome, fatos nem chaves de outros serviços. `JINA_API_KEY` é opcional e nunca
  aparece na tela (a simulação do portão a mascara). A resposta externa,
  limitada e limpa, só é exibida; não vai ao modelo, à memória nem aos fatos.
  Redirecionamentos não são seguidos.
- **Análise de fontes (T21, fase 1a):** o comando `analisar` manda ao modelo
  **local** (nunca à nuvem, nunca a modelo com `cloud` no nome) só instruções
  fixas, a última fonte de `wikipedia`/`pesquisar` e a pergunta: sem histórico,
  nome, fatos nem memória. O texto externo entra como dado (JSON, sem `<` nem
  `>`); a saída nunca vai ao portão nem é gravada, e passa por filtros antes
  de aparecer (frase do portão, afirmação de execução, links novos, comandos,
  pensamento do modelo). Fonte com ordens para a IA pede `sim` antes de ir ao
  modelo. Fonte acima de 4.000 caracteres ou 6.000 bytes é cortada; resposta
  cortada ou com a janela cheia não é mostrada.
- **Verificação cruzada (T18a):** a resposta do Ollama Cloud é conferida pelo
  Groq e a do Groq pelo Ollama Cloud (`VERIFICADOR_DE` em `ai_engine.py`);
  nunca por ela mesma. Só a pergunta atual e a resposta vão ao verificador:
  nada de histórico; se o nome ou um fato do usuário aparecer na pergunta ou
  na resposta, a verificação é pulada. Um aviso aparece uma vez por sessão (por
  modo) antes do primeiro envio; `verificar desligado` / `verificar ligado`.
  Modo local: `nao_verificada`, nada é enviado. Registros antigos com
  `provider` `gemini` ou `mistral` (serviços removidos) continuam no arquivo,
  mas nunca vão a nenhum serviço.
- **Plano B entre nuvens (T11, etapa 1):** em modo de nuvem, se o serviço
  atual falhar por motivo temporário (HTTP 402, 429, 5xx ou demora), só a
  pergunta atual vai ao outro serviço de nuvem (`RESERVA_DE` em
  `ai_engine.py`), com o contexto montado para ele (`preparar_contexto` com
  `provedor=` a reserva): nunca o histórico nem o nome de outro domínio.
  A troca vale só para aquela resposta; o modo não muda. Nunca há plano B
  no modo local, com `verificar desligado` ou se a pergunta tiver o nome ou
  um fato do usuário. Um aviso aparece uma vez por sessão, antes da
  primeira troca, e a linha "↪ Plano B" a cada envio. Pergunta e resposta
  são gravadas com o `provider` de quem respondeu e ficam `nao_verificada`
  (o verificador seria o serviço que acabou de falhar). Se a reserva também
  falhar, nada é gravado e não há nova tentativa. O `avaliar_roteiro.py`
  desliga o plano B (`PLANO_B_LIGADO`).
- **Confiança:** só `verificacao == "ok"` conta como verificada. O campo antigo
  `verified` é ignorado.
- **Contexto:** conteúdo com várias linhas é delimitado com `  │` para não
  forjar rótulos como "Sistema:" ou "QUANTUM (verificada):".
- **Pesquisa web:** avisa antes de enviar a consulta sempre que ela vai para
  um serviço diferente do provedor atual, dizendo qual.
- **Experiências (T14):** `dados/quantum_experiencias.jsonl` fica fora do Git e só
  recebe linhas pelo comando explícito `registrar experiencia`, após
  confirmação do Flavio. As respostas do registro não vão à memória de
  conversa nem a modelos. Segredos são mascarados antes de gravar; busca só
  exibe resultados, sempre com origem e com aviso para registros externos/de
  modelo não verificados. Experiências nunca vão a provedores de nuvem nem
  afetam prompt ou decisões.
- **Pasta de dados (T24b):** memória, fatos, auditoria e experiências ficam em
  `dados/` (fora do Git). Se só existir o arquivo antigo na raiz, o QUANTUM o
  usa e avisa na abertura: nunca abre "vazio". O código **nunca move, copia nem
  apaga** esses arquivos; só o Flavio copia (com backup), confere com `status` e
  `fatos`, e decide quando remover as cópias antigas. A pasta é criada vazia e só
  recebe arquivos quando algo é gravado. Os testes e os scripts de avaliação usam
  sempre arquivos temporários: nenhum teste pode gravar nos arquivos reais.

## Arquivos que governam o sistema

Estes arquivos decidem o que o QUANTUM pode fazer. **Nenhuma tarefa de
auto-aprimoramento pode alterá-los.** Só mudam por tarefa pedida pelo
Flavio, feita num ramo e revisada pelo Claude (Opus, esforço alto):

- `autorizacao.py` (portão de autorização e `REGISTRO_FERRAMENTAS`, o
  registro fixo de ferramentas e seus riscos);
- `tests/test_t12_autorizacao.py` (os testes que provam as regras do portão);
- `compreensao.py` (filtros de entrada e saída do texto externo enviado ao modelo,
  T21) e `tests/test_t21_compreensao.py` (os testes que provam esses filtros);
- `limpeza_texto.py` (a limpeza do texto externo que vai à tela e ao modelo, T23) e
  `tests/test_t23_limpeza_texto.py` (os testes que provam que o que vai ao modelo
  não mudou, as regras da limpeza, a recusa de links disfarçados e que ninguém
  voltou a copiar a limpeza; `autorizacao.py` é a única exceção, de propósito);
- esta seção do `PROJETO.md`.

Regras do portão (T12), que nenhuma mudança pode enfraquecer:
- O modelo e o resto do código só **propõem** ações. Ferramenta fora do
  registro é recusada. O risco que vale é o do registro; declarar outro é
  recusado.
- `leitura` executa sem perguntar e fica registrada. `alteracao_reversivel`
  exige "sim" digitado no terminal. `irreversivel_ou_rede` exige simulação
  (dry-run) e a frase `CONFIRMO A ACAO IRREVERSIVEL`.
- A aprovação vale só para a ação exata (SHA-256 do JSON canônico de
  ferramenta + argumentos), uma única vez, e fica só na memória.
- A aprovação só nasce da leitura do terminal dentro do portão: nenhum
  texto do modelo, de página, de log ou de resultado de ferramenta aprova.
- Auditoria em `quantum_auditoria.jsonl` (fora do Git), sempre em modo de
  acréscimo, com segredos mascarados; sem auditoria, nada executa.
- `parar` aciona o freio: tudo é recusado até reiniciar o programa.
- `autorizacao.py` não importa modelos, provedores, rede nem ferramentas, nem o
  `limpeza_texto.py`: a limpeza de texto dele é uma cópia própria, de propósito,
  para o portão não depender de código que o QUANTUM poderia alterar.

## Como testar

```powershell
python -m unittest discover -s tests -t . -v
```

Todos os testes precisam passar. Os testes **não** usam rede nem Ollama
(tudo é simulado). Para avaliar a qualidade das respostas, use o
`roteiro_avaliacao.md` rodando `python main.py` de verdade.

## Fluxo de trabalho

Desde 09/10/2026 o código é feito **só pelo Claude Code** (decisão do Flavio:
processo mais rápido, mais autônomo e econômico no limite do plano). O Copilot
está aposentado.

**Modo temporário com o Copilot (decisão do Flavio de 10/10/2026, para poupar o
limite do Claude):** do item 6c até a interface da T30 fase 1 (item 12b) ficar
**usável**, o **Copilot** (VS Code) faz o plano, o código, os testes, a
documentação e o Git das tarefas da "Ordem única" (6c, 9, 10, 11, 11b, 12 e 12b;
7 e 8 se voltarem à vez), seguindo este guia e o "Ciclo de uma tarefa" abaixo, e
usa o modelo mais forte que tiver nos itens marcados "Opus alto". O **Claude só
entra para uma revisão independente, só de leitura, em uma rodada**, nos itens 6c,
11, 11b, 12 e 12b (a tabela do `BACKLOG.md` já pede revisão neles) e em qualquer
tarefa que mexa em arquivo que governa o sistema, em privacidade ou em texto
externo indo ao modelo; nesse período ele não programa. O Flavio roda os testes no
PC e diz "pode juntar". Quando o Flavio disser que a interface está usável, volta
a valer "só o Claude Code programa" e este parágrafo é removido.

| Quem | Papel |
|---|---|
| **Flavio** | Escolhe a tarefa, roda as medições reais no PC (roteiros, Ollama) e decide o merge dizendo "pode juntar" |
| **Claude Code** | Planeja, implementa, testa, revisa, documenta e faz o Git por ele (ramo, commit, push, merge depois do "pode juntar") |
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
   suíte e envia o `main`.

Tarefa **só de documentação** (nenhum `.py` nem `.ps1`) vai direto no `main`,
com o diff mostrado ao Flavio antes do `git push` ("pode publicar").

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
  descartados" (`ollama rm <modelo>`), e só eles. Nunca apagar `qwen3:1.7b`
  (padrão), `llama3.2:3b` (equilibrado) nem `gemma3:1b` (rápido): se aparecerem na lista por engano,
  parar e avisar o Flavio.

Se qualquer comando da classe A falhar ou apagar algo inesperado, **parar e
explicar ao Flavio antes de continuar.**

**Scripts de apoio (pasta `ferramentas/`, fora do código do QUANTUM; o QUANTUM não os chama).**
Rodar com `powershell -ExecutionPolicy Bypass -File .\ferramentas\<script>.ps1` (vale só
para aquela execução). `limpar-ramos.ps1` faz a classe A (A1 a A5); só apaga no GitHub o
ramo cujo SHA seja igual ao que foi juntado. `testar-ramo.ps1 <ramo>` faz fetch, entra no
ramo, roda os testes e mostra a versão; não faz push, não apaga e **não faz `git pull`**:
rode `git pull origin <ramo>` antes se o ramo local puder estar atrasado.

#### Classe B — detectar, mostrar e esperar o "sim" do Flavio

- **B1.** Modelos do Ollama que não estão na lista "Modelos descartados" e
  não são o padrão nem o rápido. Se o Flavio disser sim, acrescentar o modelo
  à lista "Modelos descartados", num ramo próprio.
- **B2.** Arquivo, script ou teste que nada mais usa: propor a remoção num
  ramo próprio, como qualquer tarefa.
- **B3.** Restos da T18b (`GEMINI_API_KEY`, `MISTRAL_API_KEY` e o pacote
  `google-genai`): verificar sem imprimir valor e perguntar antes de
  desinstalar.

#### Nunca, em nenhuma classe

`quantum_memory*`, `quantum_facts*`, seus backups, tudo dentro de `dados/` e `avaliacoes/`.

#### Modelos descartados

**Só esta lista** autoriza o `ollama rm` automático (A5):

- `qwen3:4b` (lento demais neste computador)
- `phi4-mini:latest` (09/10: 34/52 em ~21 s, empata com o `llama3.2:3b`, ocupa mais e mostra o aviso enganoso com `pensar ligado`)
- `qwen3:0.6b` (09/10: 27/52 em ~17 s; o `gemma3:1b` faz 33/52 em ~5,6 s)

### Para não voltar ao loop de correções

- **Uma sessão do Claude Code por vez na pasta do projeto.** Termine e faça o
  commit de uma tarefa antes de começar outra, e rode `git pull` no `main`
  antes de uma tarefa nova.

- **No máximo uma rodada de revisão por tarefa.** O que não for falha crítica
  vai para a seção **Depois** do `BACKLOG-REFERENCIA.md`, não para uma nova rodada.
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
