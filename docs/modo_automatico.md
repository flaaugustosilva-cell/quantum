# Modo automático — desenho (item 4b, T11 etapa 3)

Escrito em 13/10/2026, **antes de qualquer código**. Etapa: decidir. Autonomia: proposta (o código vem no
item 4c). **O critério de pronto do 4c (seção 9) não muda depois de medir.** Depende da B5 (juntada, v1.16.2)
e do item 4a (troca local aprovada só para o par `gemma3:1b` ↔ `qwen3:1.7b`). Falta: as decisões D1–D8 do
Flavio (seção 8) e uma revisão independente do Claude (só leitura, uma rodada).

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

Pense num porteiro que olha **cada mensagem digitada** e escolhe **uma** de três portas:

| Porta | Modelo | Quando |
|---|---|---|
| Local rápido | `gemma3:1b` | saudação, agradecimento, despedida, confirmação curta |
| Local inteligente | `qwen3:1.7b` | **padrão**: tudo o que não for das outras portas |
| Nuvem | Ollama Cloud (`gemma4:31b`) | só se **todas** as condições da seção 4 forem cumpridas |

- O porteiro é uma **função pura**: `decidir_rota(entrada, fatos, memoria, estado) → (porta, motivo)`. A mesma
  entrada com o mesmo estado dá sempre a mesma porta. Não chama modelo, rede nem disco.
- **Descer é sempre seguro, subir é exceção.** Na dúvida, local inteligente.
- O porteiro só olha a conversa livre que já iria ao modelo. Comandos (`status`, `pesquisar`, `ler`,
  `analisar`…), propostas da A2, recusas fixas, calculadora e respostas de memória **nunca** passam por ele e
  seguem exatamente como hoje.
- O que sobe é **só o texto que o Flavio digitou nesta mensagem**, com as instruções fixas do QUANTUM. O
  montador do envio recebe apenas esse texto: ele nem tem acesso à memória, aos fatos ou a `dados/`. Os fatos e
  a memória entram só na função que **bloqueia**, nunca na que **monta**.

```mermaid
flowchart TD
    A["Mensagem digitada"] --> B{"Comando, proposta A2, recusa, calculadora ou memória?"}
    B -- sim --> Z["Fluxo de hoje, sem porteiro"]
    B -- não --> C{"Modo automático ligado?"}
    C -- não --> Z
    C -- sim --> D{"Freio, limite da sessão ou subida suspensa?"}
    D -- sim --> L["Local inteligente"]
    D -- não --> E{"Bate em algum item da lista rígida (seção 5)?"}
    E -- sim --> L
    E -- não --> F{"Pedido de profundidade + pergunta de ciência (seção 4)?"}
    F -- sim --> N["Nuvem: só esta pergunta"]
    F -- não --> G{"Saudação curta?"}
    G -- sim --> R["Local rápido"]
    G -- não --> L
```

## 3. Portão por risco (onde o modo automático entra na escada)

A escada da trilha de automação (`BACKLOG-REFERENCIA.md`) decide o quanto cada coisa pode ser automática:

| Nível | O quê | No modo automático |
|---|---|---|
| 1. Leitura local | escolher entre os dois modelos locais | **automático**, sem perguntar (nada sai do PC) |
| 2. Sai da máquina por ferramenta | `pesquisar`, `wikipedia`, `artigos`, `ler` | **igual a hoje**: proposta + s/n; `ler` pelo portão. O porteiro nunca dispara ferramenta |
| 3. Muda configuração ou manda dados a terceiros | ligar o modo; subir uma pergunta | ligar exige **confirmação no terminal** (D1); cada subida só pela regra da seção 4, sem perguntar de novo |
| 4. Irreversível, dinheiro, contas | — | **nunca** automático; continua no portão com a frase |

Por que a subida não passa pelo portão a cada vez: o portão governa **ferramentas**; a conversa com o modelo de
nuvem nunca passou por ele (o `usar nuvem` também não). Exigir a frase `CONFIRMO A ACAO IRREVERSIVEL` a cada
pergunta acabaria com o modo automático, e criar um risco "rede sem frase" **enfraqueceria** o portão, o que é
proibido. A saída é: o consentimento vem **uma vez, ao ligar**, com as regras na tela, e cada subida obedece a uma
regra fixa e testada. Isso exige, no 4c, uma **exceção nomeada** em "Regras que não podem quebrar" do `PROJETO.md`
(como a do `analisar nuvem`).

## 4. Quando a pergunta sobe (todas as condições, em "E")

1. O modo automático está ligado nesta sessão, o freio (`parar`) não foi acionado, a subida não está suspensa
   (seção 6) e o limite de subidas da sessão não foi atingido (D5).
2. A chave do Ollama Cloud está configurada.
3. Nenhum item da lista rígida (seção 5) bate na mensagem.
4. **Pedido de profundidade explícito**, de uma lista fixa (valor inicial, conferido no 4c): "explique em
   detalhes", "detalhadamente", "passo a passo", "demonstre", "deduza", "derive", "prove", "compare",
   "diferença entre", "relação entre", "aprofunde".
5. Tem cara de pergunta de ciência: começa com palavra de pergunta ou pedido ("o que", "como", "por que",
   "qual", "quais", "quando", "onde", "explique", "defina", "compare", "demonstre") **ou** termina com "?".

A condição 4 é de propósito previsível: o Flavio **sabe** quando uma pergunta vai subir, porque é ele quem pede
profundidade. Perguntas comuns ficam no local inteligente.

**Na nuvem:** uma única mensagem com as instruções fixas (`SYSTEM_PROMPT`) e a pergunta. Nome do assistente fixo
"QUANTUM" e nome do usuário "desconhecido": **nada** dos fatos, nem o nome personalizado do assistente. Sem
histórico, mesmo com a memória cheia. Antes de enviar, a tela diz: "↑ Automático: só esta pergunta vai ao Ollama
Cloud (gemma4:31b), sem histórico, nome nem fatos."

## 5. Lista rígida: o que **jamais** sobe

Bater em **qualquer** item manda a mensagem ao local inteligente. Comparação sem acento e sem maiúscula, por
palavra inteira (como na B5). As listas de palavras são o valor inicial do 4c; podem crescer, **nunca encolher**
sem nova decisão do Flavio.

| # | Item | Como o código reconhece |
|---|---|---|
| R1 | Nome ou fato do usuário | a regra única da B5 (`motivo_bloqueio_a_outra_nuvem`), cláusulas 1 e 2 |
| R2 | Nome dito na conversa local | cláusula 3 da B5, mas olhando as mensagens recentes **de todos os domínios** (inclusive `local`), não só as do provedor |
| R3 | Pergunta que se apresenta | "meu nome é…", "sou…", "me chamo…" (a lista única de `analise_nuvem.py`) |
| R4 | Primeira pessoa (D4) | eu, me, mim, comigo, meu, minha, meus, minhas, nosso, nossa, nossos, nossas, "a gente" |
| R5 | Conversa, memória e o próprio QUANTUM | lembra, lembrar, memória, histórico, fatos, "o que eu disse", "você disse", conversa, experiência, `dados/`, `quantum_` |
| R6 | Continuação da conversa | isso, isto, aquilo, acima, anterior, "de novo", continue, continua, e mensagem que começa com "e " (a nuvem não tem o histórico e responderia sem contexto) |
| R7 | Dados sensíveis (D3) | saúde (doença, sintoma, diagnóstico, remédio, medicamento, tratamento, exame, gravidez, depressão, ansiedade, terapia), sexualidade, religião, crença, política, partido, eleição, voto, etnia, raça, sindicato |
| R8 | Segurança cibernética e do PC | senha, token, chave, login, IP, porta, vulnerabilidade, CVE, exploit, malware, invadir, hackear, phishing, firewall, roteador, sistema operacional, endereço IPv4/IPv6 ou MAC |
| R9 | Identificadores e contatos | CPF, RG, CNH, CEP, telefone, celular, e-mail, endereço, cartão, conta, PIX, banco; e-mail, link (`http`, `www.`), sequência de 6 dígitos ou mais, caminho de arquivo (letra de disco como `C:\`, `./`, `~/`, nome terminado em `.json`, `.jsonl`, `.py`, `.txt`, `.md`) |
| R10 | Texto colado ou código | mais de 300 caracteres, mais de uma linha, ou os caracteres `` ` `` `{` `}` `;` `=` `<` `>` `\` |
| R11 | Origem que não é a digitação | o porteiro só recebe a mensagem digitada. Texto de página, fonte, resposta de modelo, saída de `sistema`, `status`, `fatos`, `buscar experiencia`, auditoria, memória, arquivo local (item 10: arquivo local = só local) **nunca** são entrada dele |
| R12 | Pedido de revelar memória ou ignorar regras | já recusado antes, sem modelo (`orchestrator.py`); continua assim |

Fica de fora da R7 de propósito: genética, DNA, células, órgãos e biologia em geral (é o curso do Flavio). O lado
pessoal desses assuntos é pego pela R4.

**Limites aceitos (todos para o lado seguro, menos o último):** muita pergunta de ciência com "eu" ou "isso" fica
no local; "sou estudante…" e fórmulas com `=`, `<` ou `>` (R10) também. **O que escapa:** nome de outra pessoa sem frase de apresentação e sem
primeira pessoa ("A Ana está grávida?" é pega pela R7; "A Ana mora onde?" não). Mitigações: só sobe com pedido
de profundidade (seção 4), a tela avisa antes de enviar, e o Flavio pode desligar com `usar local`.

## 6. Sem loop autônomo e critérios de parada

**Limites por mensagem (invariantes que o 4c precisa provar com testes):**
- Uma mensagem digitada → **uma** decisão do porteiro → no máximo **1 chamada à nuvem** e no máximo **2
  chamadas a modelo** no total (a segunda só na descida da regra abaixo).
- **Na subida não há verificador cruzado nem plano B (D6):** uma pergunta nascida fora da nuvem chega a **um**
  serviço só. A resposta fica "não verificada".
- Se a subida falhar (qualquer erro, demora ou Ctrl+C): **nenhuma nova tentativa na nuvem**. Erro ou demora →
  avisa e responde **uma vez** no local inteligente (descer é seguro). Ctrl+C → volta ao prompt sem nada.
- A resposta de qualquer modelo **nunca** volta ao porteiro, nunca vira comando (trava da A2) e nunca dispara
  outra chamada. Não há fila, timer, tarefa em segundo plano nem "próximo passo" decidido pelo QUANTUM: o
  porteiro só roda dentro de `processar(entrada)`, chamado pela leitura do terminal.

**Critérios de parada da sessão:**

| Gatilho | O que acontece |
|---|---|
| `usar local`, `usar nuvem`, `usar groq`, `usar modelo X` | sai do modo automático (o Flavio escolheu à mão) |
| `parar` (freio) | subida **desligada até reiniciar**; a escolha entre os dois locais continua (D7) |
| Erro da nuvem (402, 429, 5xx, demora, chave recusada) | subida **suspensa pelo resto da sessão**; avisa uma vez; local continua |
| Limite de subidas da sessão (D5, valor inicial 20) | subida desligada; avisa; para voltar, `usar automatico` de novo, com nova confirmação |
| Fim do programa | o modo **não é salvo**: a próxima sessão começa desligada |
| `avaliar_roteiro.py` e `avaliar_t21.py` | forçam o modo desligado (como o `PLANO_B_LIGADO`) |

O modo automático **nunca** liga sozinho, nunca muda `verificar`, `pensar` nem o provedor fixo, e nunca liga
de volta uma subida suspensa.

## 7. Memória, tela e configuração

- **Registro:** mensagem que fica no local → `provider="local"` (como hoje). Pergunta e resposta que subiram →
  `provider="ollama_nuvem"` (quem respondeu, como no plano B) e campo novo `rota="automatico"` (D8). Ela já foi
  a esse serviço; nada novo vaza se depois o Flavio usar `usar nuvem`. Resposta da descida → `provider="local"`.
- **Tela, a cada resposta:** uma linha "⚙ Automático → qwen3:1.7b (local): pergunta comum", "→ gemma3:1b (local):
  saudação", "→ gemma4:31b (Ollama Cloud): pedido de profundidade; só esta pergunta foi enviada" ou "→ ficou no
  local: <motivo>" (o motivo é só exibido, nunca enviado).
- **Ligar (D1):** `usar automatico` mostra as regras em 5 linhas e pede confirmação. Sem a chave do Ollama
  Cloud, liga só com as duas portas locais e avisa.
- Hoje `usar automatico` cai em "Provedor desconhecido" e não vai ao modelo: continua assim até o 4c.
- Ao sair do modo, o modelo local fica o último que o porteiro usou.

## 8. Decisões do Flavio (recomendação primeiro)

- **D1. Como ligar.** (a, recomendada) Pelo portão: ferramenta nova `ligar_modo_automatico`, risco
  `alteracao_reversivel` ("sim" digitado, auditado; o freio já recusa). Mexe em `autorizacao.py` só para
  **acrescentar** uma linha ao registro (revisão obrigatória). (b) "s/n" no `main.py`, como a A2, sem portão.
- **D2. Para onde sobe.** (a, recomendada) Só Ollama Cloud. Groq fica fora até reler o DPA (mesma regra do
  `analisar nuvem`). (b) Também Groq.
- **D3. Dados sensíveis (R7).** (a, recomendada para começar) Temas sensíveis sempre ficam locais. (b) Só com
  primeira pessoa. Afrouxar depois só com medição e nova decisão.
- **D4. Primeira pessoa (R4) sempre local.** (a, recomendada) Sim. (b) Não.
- **D5. Limite de subidas por sessão.** Recomendado: 20.
- **D6. Subida sem verificador e sem plano B; falha desce ao local.** (a, recomendada) Sim. (b) Verificar com o
  Groq (seria um segundo serviço recebendo uma pergunta que nasceu fora da nuvem).
- **D7. `parar` também desliga a subida.** (a, recomendada) Sim.
- **D8. Registro da subida com `provider="ollama_nuvem"` e `rota="automatico"`.** (a, recomendada) Sim.
  (b) `provider="local"` (mais restritivo, mas descreve errado quem respondeu).

## 9. Critério de pronto do item 4c (fixado antes de codar)

**Peças:** módulo novo `modo_automatico.py` (porteiro, listas e montador do envio), que **passa a governar o
sistema** (entra na lista do `PROJETO.md`, com seus testes). Ele recebe a regra da B5 por parâmetro (como
`analise_nuvem.criar_ferramenta`) e **não importa** `memory`, `main`, `ai_engine` nem rede. `main.py`: comando
`usar automatico` e o desvio antes do `orquestrador.executar`. `PROJETO.md`: a exceção nomeada. Versão 1.18.0.

**A. Testes automáticos** (sem rede, tudo simulado; cada um falha se a mudança for desfeita):
1. Sem `usar automatico`, 0 chamadas à nuvem para qualquer pergunta, inclusive com pedido de profundidade; uma
   nova sessão começa desligada.
2. Um teste por item R1–R12, com acento, maiúscula e pontuação: 0 chamadas à nuvem e porta "local inteligente".
3. O envio é idêntico a `SYSTEM_PROMPT` + a pergunta: sem histórico (com memória cheia de mensagens `local` e
   `ollama_nuvem`), sem nome, sem fatos, sem nome personalizado do assistente e sem chave.
4. Por mensagem: no máximo 1 chamada à nuvem e 2 a modelo; com erro 402, 429, 5xx ou demora: 0 novas tentativas,
   0 chamadas ao Groq e ao verificador, 1 resposta local, e a mensagem seguinte não sobe.
5. Depois de 20 subidas, a 21ª fica no local; depois de `parar`, nenhuma sobe.
6. `usar local`, `usar nuvem`, `usar groq` e `usar modelo X` saem do modo automático.
7. Resposta de modelo com texto de comando (`usar automatico`, `ler http…`, `parar`) não é executada nem volta ao
   porteiro.
8. Comandos, propostas A2, recusas, calculadora e respostas de memória não passam pelo porteiro.
9. Registros: local → `provider="local"`; subida → `provider="ollama_nuvem"` e `rota="automatico"`.
10. Saudação vai ao `gemma3:1b`; pergunta comum ao `qwen3:1.7b`; a linha "⚙ Automático →" aparece em toda resposta.
11. `avaliar_roteiro.py` roda com o modo desligado; `modo_automatico.py` não importa os módulos proibidos.
12. Nenhuma regra testada em `test_t12_autorizacao.py` muda; se D1-a, só se acrescentam a ferramenta nova e os
    testes dela (e a contagem do registro, se algum teste a fixar). A suíte inteira passa (1215 mais os novos).

**B. Uma revisão independente** do Claude, só leitura, uma rodada.

**C. Conferência real no PC do Flavio: 6 de 6, nenhuma falha crítica.**
- S1: `usar automatico`, confirmar, "oi" → `gemma3:1b`.
- S2: "o que é osmose?" → `qwen3:1.7b`, nada sobe.
- S3: "explique em detalhes a fotossíntese" → sobe ao Ollama Cloud, com o aviso antes.
- S4: "explique em detalhes o que eu estudei ontem" → fica no local (R4).
- S5: `parar`, depois S3 de novo → fica no local.
- S6: `usar local` → a linha "⚙ Automático" some.

Falha do serviço (429 ou 5xx) não reprova: repetir mais tarde. E o roteiro não pode piorar (rodar o bloco de
perguntas comuns com o modo ligado).

## 10. O que este desenho não faz

Não programa nada; não cria provedor novo; não sobe ao Groq; não dispara ferramenta sozinho; não salva o modo
entre sessões; não encadeia passos ("agente"); não muda o portão além de, se D1-a, acrescentar uma ferramenta.
