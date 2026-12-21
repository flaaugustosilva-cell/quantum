# Auditoria de marco (item 11) e desenho do portão v2

Data: 24/10/2026. Estado auditado: `main` em `25010df`, v1.32.0, suíte com 1969 testes OK (2 pulados).
Quem auditou: Claude Code (Opus, esforço alto, uma rodada, só leitura do código). Nada do código foi
alterado nesta tarefa. Nada em `dados/` nem em `biblioteca/` foi lido ou listado.

**Para que serve.** É a auditoria pedida antes da primeira ferramenta que altera algo no computador (T29).
Responde a três perguntas: (1) o que existe hoje está como o `PROJETO.md` diz? (2) o portão está pronto
para uma ferramenta `alteracao_reversivel`? (3) como devem ser o nível "leitura externa" e os campos
verificar/reverter (pedido da avaliação externa de 13/10)?

**Veredito curto.** Nenhuma falha crítica. Um achado alto de privacidade, latente (A1: proxy do Windows),
e quatro médios que **bloqueiam a T29** (A2 a A5). Proposta: duas tarefas antes da T29, **11a** (A1, pequena)
e **11b** (portão v2: §5, §6 e A2 a A6). A T28 (só proposta, sem alterar nada) não depende delas.

## 1. Como foi feito

- Leitura inteira do `autorizacao.py` e dos trechos do `main.py` que montam o portão, as confirmações de
  nível 2 (s/n) e as gravações; `grep` de rede, de gravação em disco e de execução dinâmica em todos os `.py`.
- Registro real montado com os mesmos módulos do `Nucleo` (sem abrir o programa), para ver nome e risco.
- Suíte completa com um espião de `socket.connect` (que recusa toda conexão e anota o teste e o endereço).
- A própria ferramenta `auditar codigo` (R1, R2, R3) rodada sobre o projeto.
- Visibilidade do repositório pela API do GitHub sem login (resposta 404 = privado).
- A releitura da T19 (`ler`) pedida em `docs/arquivo/backlog-concluido.md`.

## 2. O que está certo (conferido, não só lido na documentação)

- **Portão:** três níveis; risco do registro vale; aprovação por SHA-256 da ação exata, uso único, só na
  memória e só pela leitura do terminal; auditoria gravada antes de executar (sem auditoria nada executa);
  freio. O arquivo só mudou uma vez desde a T12 (caminho da auditoria, T20b). Importa só biblioteca padrão.
- **Registro real (8 ferramentas):** `estado_sistema`, `auditar_codigo`, `listar_biblioteca`, `ler_biblioteca`
  (leitura); `ler_pagina`, `analisar_nuvem`, `ligar_modo_automatico`, `sintetizar_nuvem`
  (`irreversivel_ou_rede`, todas com simulação). **Nenhuma `alteracao_reversivel`:** esse caminho do portão
  só foi exercitado com ferramentas falsas dos testes.
- **Execução dinâmica e chaves:** `auditar codigo` leu 170 arquivos (109 `.py`): R1 = 0, R2 = 0, R3 = 0.
- **Git:** nenhum arquivo pessoal rastreado; `.gitignore` cobre `dados/`, `quantum_*`, `.env*`, `biblioteca/`;
  repositório privado.
- **Testes e rede:** a suíte não sai do computador. O único endereço tentado foi `127.0.0.1:11434` (ver A9).
- **T19 relida:** o texto do `ler` continua só na tela; o `analisar` recusa fonte do tipo `ler`
  (`main.py:1417`); a Jina só recebe o link, depois da frase do portão.
- **Ollama local:** endereço fixo `127.0.0.1:11434` em todos os clientes locais (não depende de `OLLAMA_HOST`).

## 3. Achados

Gravidade: **alta** = pode quebrar uma regra que não pode quebrar; **média** = precisa ser resolvido antes
da T29; **baixa** = registrar e fazer quando der. "Onde" aponta o trecho; nada foi corrigido.

| # | Gravidade | Achado | Onde | O que fazer | Tarefa |
|---|---|---|---|---|---|
| A1 | **alta** (latente) | Todos os clientes de rede usam `httpx` com `trust_env` ligado (padrão), **inclusive o do Ollama local**. Com `HTTP_PROXY`/`ALL_PROXY` definido, ou um proxy configurado nas Configurações do Windows (o `httpx` lê o registro), o chat do **modo local** (mensagem, histórico, nome, fatos) iria ao servidor do proxy. Conferido: com `HTTP_PROXY` de teste, o transporte do `OllamaProvider` para `127.0.0.1` passa pelo proxy. Hoje este PC não tem proxy (nada vazou). | `ai_engine.py:289-291` e os demais `ollama.Client`/`httpx.*` | `trust_env=False` em todo cliente (Ollama local e nuvem, Groq, Tavily, Wikipédia, OpenAlex, NVD, Jina) e um teste que define `HTTP_PROXY` e confere que nenhum transporte usa proxy. Efeito colateral: `SSL_CERT_FILE` e `.netrc` também deixam de valer (bom). | **11a** |
| A2 | média | Na aprovação de `alteracao_reversivel` não há simulação, e cada argumento aparece cortado em 300 caracteres e numa linha só (quebras de linha e invisíveis viram espaço). Para a T29, o Flavio diria "sim" a um arquivo sem ver o conteúdo que será gravado, e um caractere invisível gravado não apareceria na tela. | `autorizacao.py:248-274` | Ver §6, regras V1 e V2: simulação obrigatória, mostrada inteira com as quebras de linha, ou a ação é recusada; argumento com caractere de controle ou invisível (fora `\n` e `\t`) é recusado. | 11b |
| A3 | média | Ctrl+C durante `executar`: `KeyboardInterrupt` não é `Exception`, a auditoria fica com "proposta" sem "resultado" (já em "Depois", T20b item 7). Numa alteração, pode ficar um arquivo pela metade sem registro. | `autorizacao.py:306-313` | Gravar `"resultado": "interrompida"` e repassar a interrupção (§6, V6). | 11b |
| A4 | média | O registro real é montado no `main.py` juntando dicionários: um nome repetido troca a ferramenta anterior **sem aviso**, e nenhum teste fixa o conjunto (nome → risco → tem simulação). Uma mudança no `main.py` poderia rebaixar o risco de uma ferramenta sem nenhum teste falhar. | `main.py:1336-1355` | Montar com uma função que recusa nome repetido e um teste golden das 8 ferramentas (nome, risco, simulação, e depois os campos novos). | 11b |
| A5 | média | `dados/` é relativo à **pasta de onde se roda** o programa (`PASTA_DADOS = "dados"`), enquanto `biblioteca/` e a auditoria do código usam a pasta do programa (`__file__`). Rodar `python C:\...\main.py` de outra pasta abre memória e fatos vazios e grava a auditoria do portão em outro lugar: contradiz "nunca abre vazio". A T32 (iniciar com o Windows) cairia nisso, e a pasta restrita da T29 não pode ter o mesmo defeito. | `caminhos_dados.py:23` | Ancorar `dados/` na pasta do programa; teste que muda a pasta atual e confere o caminho. A mudança não move nada: quem roda da pasta do projeto não vê diferença. | 11b |
| A6 | média | As leituras externas (`pesquisar`, `wikipedia`, `artigos`, `cve`) são aprovadas por um s/n **fora do portão**, no `main.py` (arquivo que não governa): sem hash da ação e **sem linha na auditoria**. A regra D9-b funciona (testada), mas depende de um trecho que qualquer tarefa pode mexer. | `main.py:2402-2433` | O nível `leitura_externa` no portão (§5). | 11b |
| A7 | baixa | Há quatro gravações em disco fora do portão: memória (acréscimo a cada conversa), fatos (sobrescreve com `.bak`, "meu nome é…"), experiências (acréscimo depois do "sim") e `dados/tavily_ultima.json` (sobrescreve). São dados do próprio QUANTUM, aceitos desde T6, T14 e T24b, mas não estão nomeados como exceção, e nada impede um módulo novo de gravar em disco sem o portão. | `main.py:298-310`, `memory.py:134`, `experiencias.py:183`, `web_search.py:210` | Nomear as quatro no `PROJETO.md` e criar a regra **R4** na auditoria do código: abrir para escrita, apagar, mover ou criar pasta só nos módulos de uma lista fechada (os quatro de hoje, o portão e, depois, a ferramenta da T29). | 11b |
| A8 | baixa (documentação) | A decisão D5 do item 10 (aprovada) diz que `biblioteca.py` e seu teste **passam a governar o sistema**, mas eles não estavam na lista do `PROJETO.md` nem marcados na `ARQUITETURA.md`. | `PROJETO.md`, "Arquivos que governam o sistema" | **Corrigido nesta tarefa** (só documentação). | 11 |
| A9 | baixa | 136 testes de 9 módulos falavam com o Ollama local ao abrir o `Nucleo` (`engine.status()` chama `cliente_status.list()`). Nada saía do computador, mas contradizia "os testes não usam Ollama" e o resultado podia variar com o Ollama aberto ou fechado. Achado da T20b (item 8), agora localizado. | `main.py:1359` → `ai_engine.py:351` | **Feito em 26/10/2026**, ramo `a9-tests-sem-ollama`: helper `tests.abrir_nucleo` simula o status; `tests.sentinela_rede` bloqueia e conta `socket.connect`, com asserção no teste final. | solto, feito |
| A10 | baixa | A suíte dá 5 erros se a saída não for UTF-8 (por exemplo, redirecionada para arquivo no PowerShell 5.1): alguns testes imprimem direto na tela. Não é defeito do QUANTUM. | testes de `test_i2_*`, `test_item10_*` | Capturar a saída nesses testes. Até lá: `$env:PYTHONIOENCODING="utf-8"` antes de redirecionar. | solto |
| A11 | baixa | `requirements.txt` fixa só as 3 dependências diretas; as indiretas (`httpcore`, `h11`, `certifi`, `anyio`, `idna`, `pydantic`…) não têm versão nem hash. | `requirements.txt` | Entra na T31 (cadeia de dependências). | T31 |
| A12 | baixa (processo) | O `deny` do `.claude/settings.json` barra as ferramentas de leitura do agente em `dados/` e `biblioteca/`, mas não um comando de terminal; também não cobre cópias antigas `quantum_*` na raiz. A proteção real continua sendo a regra escrita. | `.claude/settings.json` | Registrar como limite; nada a mudar agora. | — |

**Limites já conhecidos, conferidos de novo e mantidos:** corrida `lstat`/`realpath`/`open` da biblioteca
(a T29 tem o mesmo tipo de risco na pasta restrita: o desenho dela tem de tratar atalho e junção na pasta e
nos pais); D9 (o `analisar` confia no nome `gemma4:e2b`); `_baixar_json` sem limite de bytes; itens da I2c.

## 4. Mapa do que sai do computador

| Serviço | Endereço fixo | Recebe | Consentimento hoje | No portão? | Auditado? |
|---|---|---|---|---|---|
| Ollama local | `http://127.0.0.1:11434` | conversa do modo local | nenhum (é local) | não | não |
| Ollama Cloud | `https://ollama.com` | conversa do domínio `ollama_nuvem` | escolher o modo | não | não |
| Ollama Cloud (`analisar nuvem`, `sintetizar nuvem`) | idem | texto público + pergunta | simulação + frase | **sim** | **sim** |
| Ollama Cloud (subidas do modo automático) | idem | só a pergunta atual | ligar: frase; cada subida: s/n | ligar, sim; subida, não | ligar, sim |
| Groq | `https://api.groq.com/...` | conversa do domínio `groq` | escolher o modo | não | não |
| Verificação cruzada e plano B | Ollama Cloud ↔ Groq | pergunta atual + resposta | aviso uma vez por sessão | não | não |
| Tavily | `https://api.tavily.com/search` | só a consulta | s/n (D9-b) | **não** (A6) | **não** |
| Wikipédia, OpenAlex | `pt.wikipedia.org`, `api.openalex.org` | só o termo | s/n (D9-b) | **não** (A6) | **não** |
| NVD | `services.nvd.nist.gov` | só o código CVE | s/n (D9-b) | **não** (A6) | **não** |
| Jina Reader | `https://r.jina.ai/` | só o link | simulação + frase | **sim** | **sim** |

Todos com endereço no código, sem redirecionamento onde isso importa, e (depois da 11a) sem proxy do sistema.
As linhas de conversa seguem as regras de privacidade (`privacidade.py`, `PROVEDORES_NUVEM`) e **não** entram
no nível novo: elas mandam conversa, não uma consulta digitada.

## 5. Desenho: nível `leitura_externa`

**Definição.** Ação que manda para fora do computador **só um dado curto que o Flavio digitou** (consulta,
termo, código), a **um serviço de endereço fixo fora de `PROVEDORES_NUVEM`**, e traz a resposta só para a tela
(ou para a `ultima_fonte`, como hoje). Nunca histórico, nome, fatos, memória, conteúdo de arquivo nem saída
de modelo. Formaliza no portão o "nível 2" que hoje mora no `main.py`.

**Ordem dos riscos:** `leitura` < `leitura_externa` < `alteracao_reversivel` < `irreversivel_ou_rede`.

**Regras no `autorizacao.py`:**
- **L1.** Constante `RISCO_LEITURA_EXTERNA = "leitura_externa"` em `RISCOS`. Declarar outro risco continua recusado.
- **L2.** A ferramenta declara `destino` (texto fixo, por exemplo `"Tavily"`) e `simular` (o que sai e para
  onde). Sem os dois, o portão recusa ao ser criado (`ValueError`) e também na proposta (defesa dupla).
- **L3.** Os argumentos têm de ser textos (`str`), cada um com `isprintable()` verdadeiro e no máximo 500
  caracteres; senão `recusada_argumentos`, **sem perguntar**. Assim nada precisa ser cortado na tela: o que
  aparece é o que sai. A checagem passa do `main.py` para o portão.
- **L4.** Tela: `🌐 Leitura externa → <destino>`, cada argumento **inteiro**, a simulação, e
  `Executar? (s/n): `. Aceita `s` ou `sim` (sem diferença de maiúscula), como a D9-b de hoje: para o Flavio,
  nada muda no que ele digita.
- **L5.** Freio recusa antes de perguntar; aprovação presa ao hash, de uso único; auditoria com proposta (os
  argumentos são o que saiu, ficam em `dados/`, como já acontece no `analisar nuvem`), decisão e resultado.
- **L6.** `reverter` sempre vazio (o que saiu não volta); `verificar` opcional.

**O que muda fora do portão (11b):**
- Quatro ferramentas novas no registro, uma por serviço: `pesquisar_web` (Tavily), `consultar_wikipedia`,
  `buscar_artigos` (OpenAlex), `consultar_cve` (NVD). Um serviço novo de pesquisa seria outra ferramenta.
- O `_tratar_proposta` (nível 2) deixa de perguntar: só chama `portao.propor(...)`. A A2 e o planejador
  continuam só propondo; o catálogo do planejador não muda.
- **`ler` continua `irreversivel_ou_rede`** (frase de confirmação). Passar para `leitura_externa` seria
  enfraquecer uma regra: só com decisão do Flavio (D2).

**Testes mínimos (11b):** sem `s` nenhum `httpx` é chamado; freio recusa antes da pergunta; caractere
invisível e texto acima de 500 recusados sem perguntar; três eventos na auditoria; hash reutilizado recusado;
risco declarado diferente recusado; registro sem `destino`/`simular` recusado; A2 e planejador passam pelo
`portao.propor` (espião); os testes atuais da D9-b continuam passando sem mudar o que verificam.

## 6. Desenho: campos `verificar` e `reverter`

```python
@dataclass(frozen=True)
class Ferramenta:
    nome: str
    risco: str
    executar: Callable
    simular: Optional[Callable] = None
    destino: str = ""                    # leitura_externa (§5)
    verificar: Optional[Callable] = None  # (args, resultado) -> (ok: bool, texto: str)
    reverter: Optional[Callable] = None   # (recibo) -> texto
```

**O que cada nível exige** (conferido ao criar o portão e de novo na proposta):

| Nível | `simular` | `verificar` | `reverter` |
|---|---|---|---|
| `leitura` | — | — | proibido |
| `leitura_externa` | obrigatório | opcional | proibido |
| `alteracao_reversivel` | **obrigatório** | **obrigatório** | **obrigatório** |
| `irreversivel_ou_rede` | obrigatório (já é) | opcional | proibido (declara que não volta) |

**Regras:**
- **V1. Simulação inteira.** Em `alteracao_reversivel`, a simulação aparece com as quebras de linha (cada
  linha com `  │ `, controles removidos) e **sem corte**: se passar de 2.000 caracteres ou 40 linhas, o
  portão recusa ("não cabe na tela: não executa"), como o `analisar nuvem` já faz. (A2)
- **V2. O que aparece é o que é gravado.** Em `alteracao_reversivel`, argumento de texto com caractere de
  controle ou invisível (categorias `Cc`/`Cf`, fora `\n` e `\t`) é recusado antes de perguntar. (A2)
- **V3. Verificar depois de executar.** O portão chama `verificar(args, resultado)` logo depois de
  `executar` e grava `{"evento": "verificacao", "resultado": "ok" | "falhou"}`. A verificação compara com os
  **argumentos aprovados**, não com o que a ferramenta diz ter feito (na T29: o arquivo existe, é arquivo
  comum, não é atalho, e tamanho e SHA-256 batem com o conteúdo aprovado). Falhou: aviso na tela e a
  reversão é **oferecida**, nunca feita sozinha.
- **V4. Recibo.** O `resultado` de uma alteração traz um `recibo` em JSON simples (na T29: caminho relativo,
  SHA-256, tamanho; nunca o conteúdo). O portão guarda o recibo **na memória**, ligado ao hash da ação, e o
  grava na auditoria.
- **V5. Desfazer é uma ação nova.** `portao.desfazer(hash)` só aceita um recibo que o próprio portão guardou
  nesta sessão; mostra o que será desfeito; pede `sim`; aprovação de uso único; freio recusa; grava
  `{"evento": "reversao", ...}`. O recibo é apagado depois do uso. O comando `desfazer` é só digitado pelo
  Flavio: fica fora da A2 e do planejador. A ferramenta só desfaz se o estado ainda for o do recibo (na T29:
  apaga o arquivo só se o SHA-256 ainda for o gravado; se mudou, recusa e diz por quê).
- **V6. Interrupção.** Ctrl+C em `executar`, `verificar` ou `reverter`: o portão grava
  `"resultado": "interrompida"` e repassa a interrupção. (A3)
- **V7. Nada disso enfraquece o que existe:** o "sim" da `alteracao_reversivel` e a frase da
  `irreversivel_ou_rede` continuam iguais; os testes da T12 continuam passando sem mudar o que verificam
  (testes novos entram ao lado).

**Como ficou no código (item 11b1, 25/10/2026, v1.32.2).** `leitura` não aceita `verificar`; `destino`
só existe em `leitura_externa`; `reverter` só em `alteracao_reversivel`. Os campos são conferidos ao
criar o portão (`ValueError`) e de novo na proposta (`recusada_definicao`). Simulação grande demais:
`recusada_simulacao`. Recibo ausente ou inválido: a alteração fica feita, a auditoria diz
`ok_sem_recibo` e a tela avisa que o QUANTUM não consegue desfazê-la. Eventos novos na auditoria:
`verificacao`, `proposta_reversao`, `reversao`. Caracteres tratados como invisíveis em `alteracao_reversivel`:
toda categoria Unicode "C" (controle, formato, uso privado, substituto, não atribuído) e os separadores de
linha e de parágrafo; só a quebra de linha e a tabulação passam. `montar_registro` está em `autorizacao.py`; o `main.py` passa a
usá-lo no 11b2. Depois da revisão independente: `leitura_externa` recusa nome de argumento que pareça segredo (o valor sairia inteiro mas seria mascarado na tela); as funções da ferramenta (`simular`, `executar`, `verificar`, `reverter`) recebem cópias JSON, então nenhuma muda a ação aprovada; o recibo com texto invisível ou chave de segredo é tratado como inválido e o `desfazer` o mostra inteiro.

**Como ficou a ligação (item 11b2, 25/10/2026, v1.33.0).** O `main.py` monta o registro com `montar_registro`
(A4) e acrescenta as 4 ferramentas `leitura_externa` (`pesquisar_web` → Tavily, `consultar_wikipedia` → Wikipédia,
`buscar_artigos` → OpenAlex, `consultar_cve` → NVD; A6): o s/n do `_tratar_proposta` e dos comandos exatos virou o do
portão; o `ler` ficou como estava (D2). O executor de cada consulta só roda por dentro do `executar` da ferramenta
(um teste por AST confere; a única exceção é o aviso de erro de uma pesquisa que não sairia: consulta vazia,
longa demais ou sem chave, que passa pelo orquestrador mas não chega à rede); a auditoria passa a guardar a consulta digitada. Comando `desfazer [código]` só digitado.
`dados/` ancorado na pasta do programa (A5, `caminhos_dados.pasta_raiz`); regra R4 na auditoria do código e as quatro
gravações em disco nomeadas no `PROJETO.md` (A7). Teste golden com as 12 ferramentas reais (A4).

## 7. Decisões (D1–D6 aprovadas pelo Flavio em 24/10/2026, todas como recomendado)

- **D1. Ordem:** fazer a **11a** (A1, proxy) já e a **11b** (portão v2: §5, §6, A2 a A7) antes da T29.
  Recomendado: sim. 11a: Sonnet médio + revisão independente Opus alto (mexe em `ai_engine.py`, que tem
  trecho governado). 11b: código Sonnet alto + revisão independente Opus alto (mexe no `autorizacao.py`).
- **D2. `ler` continua com a frase** (`irreversivel_ou_rede`). Recomendado: sim (mudar seria enfraquecer).
- **D3. Desfazer só na mesma sessão** (recibos na memória). Depois de reiniciar, o Flavio apaga à mão.
  Recomendado: sim: ler recibos da auditoria faria um arquivo de registro decidir o alvo de uma ação.
- **D4. Regra R4** na auditoria do código (gravação em disco só na lista fechada de módulos). Recomendado: sim, na 11b.
- **D5. `dados/` ancorado na pasta do programa** (A5). Recomendado: sim, na 11b.
- **D6. A9 e A10** como tarefa solta (Sonnet médio). Recomendado: sim.

## 8. O que esta tarefa mudou

Só documentação: este arquivo; `biblioteca.py` e `tests/test_item10_biblioteca.py` entram na lista do
`PROJETO.md` (A8, cumpre a D5 do item 10, já aprovada); `ARQUITETURA.md` marca a biblioteca como "Governa o
sistema"; `BACKLOG.md`, `BACKLOG-REFERENCIA.md` e `HISTORICO.md` atualizados. Versão não muda (v1.32.0).
