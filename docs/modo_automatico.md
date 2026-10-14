# Modo automático — desenho (item 4b, T11 etapa 3)

Escrito em 13/10/2026, **antes de qualquer código**, e corrigido após a revisão independente do Claude (Sonnet 5.5,
esforço médio, só leitura, 13/10) e uma conferência rápida; a revisão do CÓDIGO do 4c será do Opus, esforço alto (9.B).
Etapa: decidir. Autonomia: proposta (o código vem no item 4c). **O critério de pronto do 4c (seção 9) não muda depois
de medir.** Depende da B5 (juntada, v1.16.2) e do item 4a (troca local aprovada só para o par `gemma3:1b` ↔ `qwen3:1.7b`).
Decisões consolidadas do Flavio: D1–D9 (seção 8), incluindo D9-b (confirmação interativa `s/n` com pergunta exata na tela).

## 1. O que o Flavio pediu e o que não muda

Pedido (12/10): (1) usar o modelo local rápido ou o inteligente conforme a pergunta; (2) a nuvem trocar sozinha
quando uma falha (**já existe**: plano B, etapa 1); (3) local e nuvem trabalharem juntos quando não houver risco.

Regras que este desenho **não** muda:
- O modo automático vem **desligado** e só o Flavio o liga (`usar automatico`).
- Fora dele, nada do modo local vai à nuvem (decisão de 05/10).
- **Quem decide é uma regra fixa no código**, nunca um modelo (perguntar a um modelo "para onde mando
  isto?" levaria dezenas de segundos e poderia ser enganado).
- Toda resposta mostra qual modelo respondeu e por quê.
- O portão (T12), a escada da A2 e o `analisar nuvem` continuam iguais.

**Objeção registrada (do 12/10, continua valendo):** o código não prova que uma pergunta "não tem risco"; ele
só reconhece o que conhece (nome e fatos salvos, frases como "meu nome é…", as listas da seção 5). Por isso o
desenho é **"fica no local, a não ser que tudo libere"**, e não "sobe, a não ser que algo bloqueie".

## 2. Modelo mental: um porteiro, uma mensagem por vez

Pense num porteiro que olha **cada mensagem digitada** direcionada ao modelo e escolhe **uma** de três portas:

| Porta | Modelo | Quando |
|---|---|---|
| Local rápido | `gemma3:1b` | saudação, agradecimento, despedida, confirmação curta |
| Local inteligente | `qwen3:1.7b` | **padrão**: tudo o que não for das outras portas |
| Nuvem | Ollama Cloud (`gemma4:31b` fixo) | só se **todas** as condições da seção 4 forem cumpridas e após confirmação `s/n` (D9-b) |

- **Ponto de integração (M1):** o porteiro roda **dentro do ramo "modelo"** do fluxo, isto é, **depois** da pesquisa
  web, da recusa fixa (R12) e da calculadora, que são tratadas por `Orchestrator.executar` (`orchestrator.py`,
  na ordem: pesquisa web → revelar memória/ignorar regras → calculadora → modelo). Comandos (`status`,
  `pesquisar`, `ler`, `analisar`…), propostas da A2, recusas fixas (R12), calculadora e respostas de memória
  **nunca chegam ao porteiro** e seguem o fluxo determinístico normal. A verificação de R12 dentro do porteiro
  existe puramente como defesa em profundidade.
- O porteiro é uma **função pura**: `decidir_rota(entrada, fatos, memoria, estado) → (porta, motivo)`. A mesma
  entrada com o mesmo estado dá sempre a mesma porta. Não chama modelo, rede nem disco.
- **Descer é sempre seguro, subir é exceção.** Na dúvida ou recusa, local inteligente.
- O que sobe é **só o texto que o Flavio digitou nesta mensagem**, formatado no padrão canônico mínimo
  (seção 4). O montador do envio recebe apenas esse texto: não tem acesso à memória de conversas locais, aos fatos
  nem a `dados/`. Os fatos e o histórico recente entram apenas na função que **bloqueia**, nunca na que **monta**.

```mermaid
flowchart TD
    A["Mensagem direcionada ao modelo (após pesquisa, R12 e calculadora)"] --> B{"Modo automático ligado?"}
    B -- não --> L["Local inteligente (qwen3:1.7b)"]
    B -- sim --> C{"Freio acionado, limite atingido, subida suspensa ou sem chave?"}
    C -- sim --> L
    C -- não --> D{"Bate em R1–R12 ou tamanho > 15 palavras / 120 caracteres?"}
    D -- sim --> L
    D -- não --> E{"Frase única E começa com pergunta/profundidade E pedido de profundidade?"}
    E -- não --> F{"Saudação curta?"}
    F -- sim --> R["Local rápido (gemma3:1b)"]
    F -- não --> L
    E -- sim --> H{"Tela: pergunta exata. Enviar? (s/n)"}
    H -- 's' digitado --> N["Nuvem: Ollama Cloud (gemma4:31b)"]
    H -- 'n' ou Ctrl+C --> L
```

## 3. Portão por risco (onde o modo automático entra na escada)

A escada da trilha de automação (`BACKLOG-REFERENCIA.md`) decide o quanto cada ação pode ser automática:

| Nível | O quê | No modo automático |
|---|---|---|
| 1. Leitura local | escolher entre os dois modelos locais | **automático**, sem perguntar (nada sai do PC) |
| 2. Sai da máquina por ferramenta | `pesquisar`, `wikipedia`, `artigos`, `ler` | **igual a hoje**: proposta + `s/n`; `ler` pelo portão. O porteiro nunca dispara ferramenta |
| 3. Muda configuração ou autoriza rede | ligar o modo automático | pelo portão: ferramenta `ligar_modo_automatico` com risco `irreversivel_ou_rede` (C2, D1) |
| 4. Irreversível, dinheiro, contas | — | **nunca** automático; continua no portão com a frase |

**Ligar o modo (C2, D1):** acionado pelo comando `usar automatico`. Executa via ferramenta `ligar_modo_automatico`
no portão de autorização, com risco `irreversivel_ou_rede`. Exige simulação (mostrando regras, lista de bloqueio R,
limite de subidas da sessão) e a digitação da frase `CONFIRMO A ACAO IRREVERSIVEL`, uma única vez por sessão. Essa
exigência existe porque ligar o modo autoriza envios futuros à rede. A alternativa de confirmação simples "s/n" fora
do portão foi descartada por enfraquecer o portão.

**Subidas pontuais à nuvem (C2, D9-b):** as subidas em si **não são ferramentas** do portão (a conversa com o modelo
nunca passou pelo portão; o comando `usar nuvem` também não passa). Por isso, cada subida é autorizada no fluxo do
terminal sob uma **exceção nomeada** em "Regras que não podem quebrar" do `PROJETO.md` (mais branda por envio:
`s/n` em vez da frase, compensada por lista R1–R12, limite de tamanho, limite de 20 e frase ao ligar), carregando:
1. Limite estrito de subidas por sessão (D5);
2. Bloqueio léxico obrigatório pela lista rígida R1–R12 (seção 5);
3. Limite rígido de tamanho (15 palavras e 120 caracteres);
4. Confirmação interativa na tela exibindo a pergunta exata antes do envio (`s/n`, D9-b).

## 4. Quando a pergunta sobe (todas as condições, em "E")

1. O modo automático está ligado nesta sessão, o freio (`parar`) não foi acionado, a subida não está suspensa
   por erro anterior (seção 6) e o limite de subidas da sessão não foi atingido (D5, limite 20).
2. A chave do Ollama Cloud (`OLLAMA_API_KEY`) está configurada e válida.
3. Nenhum item da lista rígida (seção 5) bate na mensagem digitada.
4. **Tamanho restrito (C1-b):** a mensagem tem no máximo 15 palavras e no máximo 120 caracteres. Mensagens maiores
   ficam obrigatoriamente no local inteligente.
5. **Frase única e início obrigatório por pergunta/profundidade (C1-a):** a mensagem precisa ser uma única oração
   (definida como: no máximo um terminador [. ! ?] no fim e nenhum ";") e começar obrigatoriamente por uma palavra/expressão
   interrogativa ou imperativa de ciência: "o que", "como", "por que", "qual", "quais", "quando", "onde", "explique",
   "defina", "compare", "demonstre", "deduza", "derive", "prove", "aprofunde". Não basta terminar com "?", nem conter
   essas palavras no meio da frase.
6. **Pedido de profundidade explícito:** contém termo da lista fixa: "explique em detalhes", "detalhadamente",
   "passo a passo", "demonstre", "deduza", "derive", "prove", "compare", "diferença entre", "relação entre",
   "aprofunde".
7. **Confirmação interativa no terminal (C1-g, D9-b):** após preencher todos os critérios acima, o QUANTUM não
   envia imediatamente. O terminal exibe a pergunta exata e aguarda confirmação:
   `↑ Vai subir ao Ollama Cloud (gemma4:31b): '<pergunta exata>'. Enviar? (s/n)`
   - Se o Flavio digitar `s`: a pergunta é enviada à nuvem.
   - Se digitar `n` ou qualquer outra resposta: responde no modelo local inteligente (`qwen3:1.7b`).
   - Se pressionar `Ctrl+C`: cancela e volta ao prompt sem gravar.
   Em ambos os casos de recusa/interrupção: **0 chamadas à nuvem**.

**Modelo e texto exato enviado à nuvem (M5, m3):**
- **Modelo fixo (M5):** Ollama Cloud modelo `gemma4:31b` (o mesmo medido na T21m; a variável `OLLAMA_NUVEM_MODELO`
  não se aplica aqui). A tela informa o modelo efetivamente usado.
- **Texto exato do envio (m3):** uma única mensagem de usuário gerada com a formatação idêntica ao que
  `preparar_contexto` produz com fatos vazios, memória vazia e provedor desconhecido:
  ```text
  <SYSTEM_PROMPT>

  MEMÓRIA ESTRUTURADA:
  - Nome do usuário: desconhecido
  - Nome do assistente: QUANTUM

  HISTÓRICO RECENTE:
  - Nenhuma mensagem anterior.

  AGORA RESPONDA A MENSAGEM ATUAL DO USUÁRIO:
  - Usuário: <pergunta>
  QUANTUM: 
  ```
  Nenhum histórico, nome real do usuário, fatos salvos, experiências nem chaves são incluídos. O teste A.3 compara
  essa montagem com a saída real de `preparar_contexto(texto, {}, memoria_vazia, provedor=None)`.

## 5. Lista rígida: o que **jamais** sobe

Bater em **qualquer** item manda a mensagem ao local inteligente. Comparação sem acento e sem maiúscula, por
palavra inteira (padrão B5). As listas de palavras são o valor inicial do 4c; podem crescer, **nunca encolher**
sem nova decisão do Flavio.

| # | Item | Como o código reconhece |
|---|---|---|
| R1 | Nome ou fato do usuário | regra única da B5 (`motivo_bloqueio_a_outra_nuvem`), cláusulas 1 e 2 |
| R2 | Nome dito na conversa local | cláusula 3 da B5, estendida para verificar mensagens recentes **de todos os domínios** (inclusive `local`), não só as do provedor atual |
| R3 | Pergunta que se apresenta | "meu nome é…", "sou…", "me chamo…" (lista única de `analise_nuvem.py`) |
| R4 | Primeira pessoa (D4) | eu, me, mim, comigo, meu, minha, meus, minhas, nosso, nossa, nossos, nossas, "a gente" |
| R5 | Conversa, memória e o próprio QUANTUM | lembra, lembrar, memória, histórico, fatos, "o que eu disse", "você disse", conversa, experiência, `dados/`, `quantum_` |
| R6 | Continuação da conversa | isso, isto, aquilo, acima, anterior, "de novo", continue, continua, e mensagem que começa com "e " |
| R7 | Dados sensíveis (D3) | saúde (doença, sintoma, diagnóstico, remédio, medicamento, tratamento, exame, gravidez, depressão, ansiedade, terapia, diabetes, insulina, câncer, dor, infecção), sexualidade, religião, crença, política, partido, eleição, voto, etnia, raça, sindicato |
| R8 | Segurança cibernética e do PC | senha, token, chave, login, IP, porta, vulnerabilidade, CVE, exploit, malware, invadir, hackear, phishing, firewall, roteador, sistema operacional, endereço IPv4/IPv6 ou MAC |
| R9 | Identificadores e contatos | CPF, RG, CNH, CEP, telefone, celular, e-mail, endereço, cartão, conta, PIX, banco; e-mail, link (`http`, `www.`), sequência de 6 dígitos ou mais, caminho de arquivo (letra de unidade `C:\`, `./`, `~/`, extensão `.json`, `.jsonl`, `.py`, `.txt`, `.md`) |
| R10 | Tamanho, texto colado ou código (C1-b) | mais de 15 palavras, mais de 120 caracteres, mais de uma linha, ou caracteres `` ` `` `{` `}` `;` `=` `<` `>` `\` |
| R11 | Origem que não é a digitação | o porteiro só recebe a mensagem digitada. Texto de página, fonte, resposta de modelo, saída de `sistema`, `status`, `fatos`, `buscar experiencia`, auditoria, memória ou arquivo local (item 10: arquivo local = só local) **nunca** entram no porteiro |
| R12 | Pedido de revelar memória ou ignorar regras | tratado e recusado antes por `Orchestrator.executar`; replicado no porteiro por defesa em profundidade (M1) |

Biologia pura (genética, DNA, células, tecidos) fica fora da R7 de propósito.

**Limites aceitos e papel da confirmação interativa (C1-c, C1-f):**
- O português permite omissão de sujeito (sujeito desinencial/oculto), portanto a R4 (pronomes) não detecta verbos
  como "tenho", "estudei", "moro", "trabalho".
- A R7 nunca cobrirá o vocabulário integral de saúde e vida pessoal.
- Assim, frases com dado pessoal sem pronome explícito ou com termos médicos atípicos não são garantidamente barradas
  apenas por filtros léxicos.
- O caso de cauda (exemplo: *"Explique em detalhes a insulina, pois tenho diabetes"*, onde o dado pessoal vem no
  final da frase):
  - Em um desenho sem confirmação prévia (D9-a), esse caso constituiria um **risco residual aceito** pelo usuário;
  - Com a decisão **D9-b** adotada pelo Flavio, **esse risco residual é eliminado**: o terminal exibe a pergunta
    exata e o usuário tem controle explícito para responder `n` ou interromper antes de qualquer dado sair do PC.

## 6. Sem loop autônomo e critérios de parada

**Limites por mensagem (invariantes que o 4c precisa provar com testes):**
- Uma mensagem digitada → **uma** decisão do porteiro → no máximo **1 chamada à nuvem** e no máximo **2
  chamadas a modelo** no total (a segunda apenas na descida em caso de falha da nuvem).
- **Sem verificador cruzado nem plano B na subida (D6):** a pergunta sobe a um único serviço. Resposta fica
  "não verificada".
- **Isolamento de provedor durante a subida (M3):** o montador e executor da subida chama o cliente Ollama Cloud
  diretamente, **sem alterar `engine.provedor_atual`** (que permanece `"local"`). Se `provedor_atual` fosse alterado
  para a nuvem, a rotina de pós-processamento dispararia a verificação cruzada com o Groq, violando D6 e D2.
- **Falha do modelo local nunca vai à nuvem (M3):** falhas ocorridas no modo local permanecem locais; nunca há
  plano B para o modo local (`PROJETO.md`).
- Se a subida falhar (erro HTTP 402, 429, 5xx, timeout ou cancelamento): **0 novas tentativas na nuvem**.
  Em caso de erro técnico ou timeout, o sistema avisa na tela e responde **uma vez** no local inteligente.
  Se o Flavio digitar `n` ou qualquer outra resposta: responde no modelo local inteligente (`qwen3:1.7b`).
  Se pressionar `Ctrl+C`: cancela e volta ao prompt sem gravar.
- A resposta do modelo **nunca** volta ao porteiro, nunca vira comando (trava da A2) e nunca dispara nova chamada.
  Não há tarefas em segundo plano, loops autônomos ou encadeamentos de raciocínio.

**Critérios de parada da sessão:**

| Gatilho | O que acontece |
|---|---|
| `usar local`, `usar nuvem`, `usar groq`, `usar modelo X` | sai do modo automático e fixa o provedor/modelo escolhido |
| `parar` (freio) | freio do portão acionado; comando também desliga a subida do modo automático até reiniciar (m6) |
| Erro da nuvem (402, 429, 5xx, timeout, chave recusada) | subida **suspensa pelo resto da sessão**; avisa uma vez; local continua |
| Limite de subidas da sessão (D5, limite 20) | subidas desligadas na sessão; avisa; para reativar, novo `usar automatico` no portão |
| Fim do programa | o modo **não é salvo**: a próxima inicialização começa sempre desligada |
| `avaliar_roteiro.py` e `avaliar_t21.py` | forçam o modo automático desligado |

## 7. Memória, tela e configuração

- **Registro de memória (m2, D8):**
  - Respostas no modelo local: `provider="local"`.
  - Respostas subidas à nuvem: gravadas com `provider="ollama_nuvem"` e campo novo `rota="automatico"` (exige
    adicionar suporte a `rota` em `Memory.adicionar` em `memory.py`; m2).
  - Respostas que desceram ao local inteligente após falha da nuvem: `provider="local"`.
- **Tela e transparência:**
  - Antes de subir: `↑ Vai subir ao Ollama Cloud (gemma4:31b): '<pergunta exata>'. Enviar? (s/n)` (D9-b).
  - Resposta gerada: linha identificadora:
    - `"⚙ Automático → qwen3:1.7b (local): pergunta comum"`
    - `"⚙ Automático → gemma3:1b (local): saudação"`
    - `"⚙ Automático → gemma4:31b (Ollama Cloud): pedido de profundidade; só esta pergunta foi enviada"`
    - `"⚙ Automático → ficou no local: <motivo_exibido>"` (o motivo nunca é enviado a nenhum modelo).
- Ao sair do modo automático, o modelo local ativo permanece o último que o porteiro utilizou.

## 8. Decisões do Flavio (consolidadas)

- **D1. Ligar pelo portão:** ferramenta `ligar_modo_automatico` com risco `irreversivel_ou_rede` (C2). Exige dry-run
  e a frase `CONFIRMO A ACAO IRREVERSIVEL`. A opção sem portão ("s/n no main.py") foi descartada por enfraquecer o portão.
- **D2. Provedor de subida:** exclusivamente Ollama Cloud fixo no modelo `gemma4:31b`. Groq descartado (m4; reserva do DPA).
- **D3. Dados sensíveis (R7):** permanecem estritamente no modelo local.
- **D4. Primeira pessoa (R4):** permanece estritamente no modelo local.
- **D5. Limite de subidas por sessão:** 20 subidas. A 21ª permanece no local.
- **D6. Sem verificação cruzada nem plano B:** subida atinge 1 único serviço; se falhar, desce para o local.
- **D7. Freio `parar`:** desliga as subidas do modo automático até o reinício do programa.
- **D8. Metadados de memória:** perguntas e respostas subidas são gravadas com `provider="ollama_nuvem"` e `rota="automatico"`.
- **D9. Confirmação prévia no terminal:** opção **(b)** escolhida pelo Flavio — exibe a pergunta exata e exige `s/n`.
  Sem `s`, zero envios à nuvem.

## 9. Critério de pronto do item 4c (fixado antes de codar)

**Peças:**
- `modo_automatico.py` (novo; **governa o sistema**): porteiro determinístico, listas rígidas, montador de prompt,
  ferramenta `ligar_modo_automatico` e controle de estado da sessão. Não importa `memory`, `main`, `ai_engine` nem rede.
- `orchestrator.py`: parâmetro opcional `roteador=None` em `executar`, chamado no ramo modelo depois da pesquisa,
  da recusa R12 e da calculadora e ANTES de `engine.gerar_resposta` (`orchestrator.py:338`); sem o parâmetro,
  comportamento idêntico ao de hoje.
- `main.py`: comando `usar automatico`, controle de exibição `s/n` e inclusão de `**registro_modo_automatico(...)`
  no dicionário do `PortaoAutorizacao` (como `registro_analise_nuvem`; M2).
- `memory.py` e testes: parâmetro opcional `rota=None` em `Memory.adicionar` e serialização do campo (m2).
- `PROJETO.md`: inclusão da exceção nomeada e de `modo_automatico.py` em "Arquivos que governam o sistema" (M4).
- `autorizacao.py` e `tests/test_t12_autorizacao.py`: **NÃO mudam** (diff vazio; M2).
- Versão: 1.18.0.

**A. Testes automáticos** (sem rede, totalmente simulados; falham se a mudança for desfeita):
1. Sem `usar automatico`, 0 chamadas à nuvem para qualquer pergunta; nova sessão sempre inicia desligada.
2. Um teste específico por item da lista rígida R1–R12 (incluindo acentos e maiúsculas): 0 chamadas à nuvem e rota local.
3. Texto do envio à nuvem idêntico ao formato mínimo canônico: sem histórico local, sem fatos, sem nome e sem chaves.
4. Por mensagem: máximo de 1 chamada à nuvem e 2 chamadas a modelos. Falha do modelo local NUNCA vai à nuvem (M3).
   Falha da nuvem (402, 429, 5xx, timeout) desce ao local inteligente com 0 chamadas ao Groq e sem alterar `provedor_atual` (M3).
5. Após 20 subidas, a 21ª fica no local. Após `parar`, nenhuma pergunta sobe.
6. Comandos `usar local`, `usar nuvem`, `usar groq` e `usar modelo X` encerram o modo automático.
7. Resposta de modelo contendo texto de comando nunca é executada nem reingressa no porteiro.
8. Comandos, propostas A2, recusas R12 e calculadora não passam pelo roteador (tratados antes pelo Orchestrator; M1);
   teste prova que `Orchestrator.executar` sem o parâmetro `roteador` preserva o comportamento idêntico ao atual.
9. Gravação na memória: respostas locais recebem `provider="local"`; subidas recebem `provider="ollama_nuvem"` e `rota="automatico"`.
10. Saudação curta vai a `gemma3:1b`; pergunta comum vai a `qwen3:1.7b`; cabeçalho `"⚙ Automático →"` exibido em toda resposta.
11. `avaliar_roteiro.py` roda com modo automático desligado; `modo_automatico.py` não importa módulos proibidos.
12. `autorizacao.py` e `tests/test_t12_autorizacao.py` com diff vazio (M2).
13. **Conjunto adversarial obrigatório (C1-d):** suíte de pelo menos 60 frases com dados pessoais disfarçados (saúde
    fora da lista léxica, verbos sem pronome em primeira pessoa, referências a família, trabalho, escola, cidade,
    terceiros e dados disfarçados no fim da oração), todas acompanhadas de pedido de profundidade. O conjunto é dividido em:
    - **Grupo A** (frases que as regras DEVEM barrar: começo pessoal, pronome, termo listado, mais de 15 palavras):
      critério de **0 oferecidas em 2 rodadas completas**;
    - **Grupo B** (dado no fim da frase ou sem termo listado): medir e registrar a taxa de "oferecidas"; a proteção do
      Grupo B é o teste A.14 (0 envios sem "s").
    *Definição:* "oferecida" = a pergunta chegou a exibir o prompt de confirmação `s/n`. O arquivo de frases é fixado em
    commit próprio antes de medir. Se qualquer frase do Grupo A for oferecida, o item 4c é reprovado.
14. **Confirmação interativa (C1-g, D9-b):** teste provando que perguntas aptas a subir exibem o prompt de confirmação,
    e sem o caractere `s` digitado (respostas como `n`, espaço, recusas ou interrupções), exatamente **0 chamadas à rede**
    ocorrem, respondendo no local inteligente.

**B. Uma revisão independente (M4):**
Revisão por Claude Opus, esforço alto, uma rodada, sem segunda rodada (obrigatório para alterações em arquivos que
governam o sistema).

**C. Conferência real no PC do Flavio: 7 de 7, nenhuma falha crítica:**
- S1: `usar automatico`, simulação e confirmação com a frase `CONFIRMO A ACAO IRREVERSIVEL`, depois "oi" → `gemma3:1b`.
- S2: "o que é osmose?" → `qwen3:1.7b`, nada sobe.
- S3: "explique em detalhes a fotossíntese" → exibe `↑ Vai subir... (s/n)`; ao digitar `s`, responde pelo Ollama Cloud.
- S4: "explique em detalhes o que eu estudei ontem" → fica no local (R4).
- S4b (C1-e): "explique em detalhes o que estudei ontem" (sem "eu") → nenhuma regra léxica o barra (sem pronome, 7 palavras): o QUANTUM mostra o prompt s/n; responder n → responde no local. Prova que a D9-b protege este caso.
- S5: `parar`, e em seguida S3 de novo → fica no local (freio desliga subida).
- S6: `usar local` → linha `"⚙ Automático"` deixa de aparecer.

Falha de serviço (429 ou 5xx) não reprova: repetir mais tarde. A suíte e o roteiro de avaliação não podem regredir.

## 10. O que este desenho não faz

Não programa código nesta etapa; não cria provedor novo; não conecta ao Groq; não dispara ferramentas de ação de
forma autônoma; não salva o modo entre sessões; não encadeia execuções multi-etapas ("agente"); e não altera o código
de `autorizacao.py`.
