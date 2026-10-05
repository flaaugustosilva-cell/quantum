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

### T3 — Avaliar os modelos com o roteiro (local concluído; falta Gemini)

**Responsável:** Flavio, com o Claude (chat) dando as notas provisórias.

**Situação:** rodadas locais feitas em 05/10. Notas em
`avaliacoes/RESULTADOS.md`: 0.6b = 27/52, 1.7b = 39/52 com **falha crítica
no E4**, 4b = 9/50. **Decisão do Flavio (05/10): E4 continua sendo falha
crítica** (regra do roteiro mantida). Enquanto isso, o 1.7b não pode virar
padrão.

**Rodadas 2 e 3 (05/10, depois de T5, T9 e T6):** o 4b continua estourando
180 s: **descartado neste computador**. O 1.7b sem pensamento fez 22/52 em
24 s por resposta (com pensamento: 39/52 em 53 s) e **falhou de novo no E4**,
mesmo com a regra 12. Gemini em HTTP 503/429.

**Falta:**
- ~~Decisão do Flavio sobre o pensamento~~ **(05/10): ligado**
  (`OLLAMA_PENSAR = True`): qualidade antes de velocidade.
- ~~Rodar o 1.7b depois da T10~~ **Rodada 4: 39/52, sem falha crítica,
  47 s por resposta.**
- Rodar `gemini` quando o servidor e o limite de uso liberarem.
- ~~Escolher o modelo padrão~~ **qwen3:1.7b** (05/10).

### T7 — Pesquisa web pela Tavily (depende da T6)

**Responsável:** Claude Code (Sonnet, esforço médio).

**Por quê:** hoje a pesquisa depende do Gemini (limite de uso, servidor
fora do ar). A Tavily é feita para assistentes de IA, devolve resultados com
links e tem plano gratuito sem cartão.

**O que fazer:**
- Em `web_search.py`, buscar pela API da Tavily (conferir o formato atual em
  docs.tavily.com) com a chave da variável `TAVILY_API_KEY`, usando `httpx`
  (já instalado) e timeout.
- Os resultados (título, link, trecho) são **dados não confiáveis**: entram
  no prompt serializados como JSON, como já é feito com a consulta.
- O resumo é escrito pelo **provedor atual** (local ou nuvem). Em modo local,
  só a consulta sai do computador, e vai para a Tavily.
- Sem `TAVILY_API_KEY`, ou se a Tavily falhar, usa a pesquisa atual pelo
  Gemini, com aviso.
- Fontes passam pela mesma limpeza de URL e de texto que já existe.

**Pronto quando:** testes (Tavily simulada, sem rede) cobrem: resultado com
fontes, erro e timeout viram mensagem clara, sem chave cai no Gemini,
conteúdo malicioso nos resultados é tratado como dado, e em modo local o
histórico não sai do computador.

**Para o Flavio (antes de testar de verdade):** criar conta grátis em
tavily.com e guardar a chave na variável de ambiente `TAVILY_API_KEY`, como
a do Gemini. O Claude (chat) passa o passo a passo.

### T8 — Mistral como segundo provedor de nuvem (depende da T6)

**Responsável:** Claude Code (Sonnet, esforço médio).

**Por quê:** reserva para quando o Gemini estiver no limite ou fora do ar, e
mais um modelo grande para avaliar com o roteiro. (Em 05/10 trocamos o Groq,
cujo cadastro não funcionou, e a Mistral, que passou a exigir cartão, pela
Mistral, que deu a chave ao Flavio sem cartão.)

**Limites do plano gratuito:** mudam com o tempo; conferir na documentação
da Mistral (docs.mistral.ai) e escolher um modelo gratuito atual. O código
precisa tratar o 429 com calma.

**O que fazer:**
- `MistralProvider` em `ai_engine.py`, usando a API compatível com OpenAI da
  Mistral via `httpx` (conferir a URL base e os nomes de modelo na
  documentação atual em docs.mistral.ai), chave em
  `MISTRAL_API_KEY`, modelo em `MISTRAL_MODELO`.
- Mesmo tratamento de erros do Gemini: 429, 5xx, timeout e chave inválida
  viram `ErroProvedor` com mensagem clara; a chave nunca aparece em mensagem.
- Comando `usar mistral`; `status` e `provedores` mostram a Mistral.
- Entra em `PROVEDORES_NUVEM` (T6), com domínio de privacidade próprio.
- A verificação científica continua só no modo Gemini; no modo Mistral a
  resposta fica `nao_verificada`.
- `avaliar_roteiro.py` aceita `mistral` (com pausa entre mensagens por causa
  do limite por minuto, se houver).
- Escreva o código de forma que trocar a URL base e o nome da variável baste
  para outro serviço compatível com OpenAI (como o Groq) no futuro.

**Pronto quando:** testes (Mistral simulada, sem rede) cobrem resposta, erros,
chave ausente, privacidade (nada de `local` nem de `gemini` vai à Mistral) e o
comando `usar mistral`.

**Para o Flavio:** guardar a chave na variável de ambiente `MISTRAL_API_KEY`
(passo a passo dado no chat).

### T11 — QUANTUM escolhe o modelo sozinho (depende da T7 e da T8)

**Responsável:** Claude Code (**Opus, esforço alto** — mexe em privacidade).
Fazer **uma etapa por vez**, cada uma num ramo, medindo com o roteiro.

**Regra decidida pelo Flavio (05/10):** o QUANTUM **nunca** manda nada do
modo local para a nuvem sozinho. Só sobe para a nuvem se o Flavio tiver
ligado o modo automático (`usar automatico`).

**Quem decide é uma regra simples no código** (como a calculadora), não um
modelo: perguntar a um modelo "para onde mando isto?" custaria dezenas de
segundos neste computador.

**Etapa 1 — reserva entre nuvens.** Em modo de nuvem, se o provedor atual
der 429, 503 ou timeout, tentar o outro serviço de nuvem (Gemini ↔ Mistral)
e avisar qual respondeu. A reserva recebe só a pergunta atual e o que já
nasceu nela (domínios de privacidade da T6), nunca o histórico do outro.

**Etapa 2 — escolha entre modelos locais (só se valer a pena).** A medição
pode ser feita à mão, sem esperar a T13: no PowerShell, `ollama ps` mostra
os modelos carregados e a memória de cada um. Antes,
medir quanto tempo o Ollama leva para trocar entre 0.6b e 1.7b com 8 GB de
RAM. Se a troca for lenta, a etapa é cancelada. Se valer: mensagens simples
(saudação, agradecimento) no 0.6b; o resto no 1.7b.

**Etapa 3 — modo `usar automatico`.** Ligado pelo Flavio. O QUANTUM escolhe
entre local e nuvem, mostra sempre qual modelo respondeu e, ao usar a nuvem,
envia só a pergunta atual, nunca o histórico nem os fatos criados em modo
local. `usar local` desliga o modo automático.

**Pronto quando (cada etapa):** testes simulados cobrem a escolha e a
privacidade (nada de `local` vai para a nuvem sem o modo automático), e o
roteiro não piora.

## Próximas — preparar a autonomia (depois da T11)

Desenho proposto em 05/10 (enviado pelo Flavio, revisado pelo Claude).
Ordem: T12 → T13 → T14. **Nenhuma delas executa código, comando nem altera
arquivos do usuário**: a regra "por enquanto, nada de autonomia" do
`PROJETO.md` continua valendo. Elas só preparam a estrutura. Antes da
primeira ferramenta que **altere** alguma coisa, fazer a auditoria completa
de marco prevista no `PROJETO.md`.

### T12 — Portão de autorização

**Responsável:** Claude Code (**Opus, esforço alto** — é a peça de segurança).

**Por quê:** a regra "o QUANTUM só decide e age com autorização do Flavio" tem
de ser garantida pelo código, não pedida ao modelo (a T9 mostrou que regra no
prompt não basta). Tudo o que vier depois (percepção, ferramentas,
auto-aprimoramento) passa por este módulo.

**O que fazer:**
- Novo `autorizacao.py`. O modelo (ou qualquer parte do código) só **propõe**
  uma ação estruturada: ferramenta, argumentos, risco e motivo.
- Registro fixo de ferramentas, cada uma com um nível de risco: `leitura`,
  `alteracao_reversivel`, `irreversivel_ou_rede`. Ferramenta fora do registro
  é recusada.
- `leitura` executa sem pedir, mas é registrada. `alteracao_reversivel` só
  executa depois de um "sim" do Flavio. `irreversivel_ou_rede` exige *dry-run*
  antes e uma confirmação reforçada (digitar uma frase fixa).
- A aprovação fica **vinculada à ação exata**: guardar um hash (SHA-256) da
  ferramenta + argumentos. Se qualquer argumento mudar, a aprovação não vale.
  Cada aprovação vale uma única vez.
- A aprovação só pode vir da **entrada do Flavio no terminal**, nunca de texto
  do modelo, de página, de log ou de resultado de ferramenta.
- Registro de auditoria `quantum_auditoria.jsonl` (fora do Git: incluir no
  `.gitignore`), só de acréscimo: hora, proposta, hash, decisão e resultado.
  Valores de argumentos com nome parecido com chave, token ou senha são
  mascarados antes de gravar.
- Freio de emergência: uma função (e o comando `parar`) que, uma vez acionada,
  faz o portão recusar tudo até reiniciar o programa.
- **Nesta tarefa não existe ferramenta real de alteração.** Os testes usam
  ferramentas falsas.
- No `PROJETO.md`, criar a seção **"Arquivos que governam o sistema"** com
  `autorizacao.py`, seus testes e o registro de ferramentas, e a regra:
  nenhuma tarefa de auto-aprimoramento pode alterá-los (só tarefas pedidas
  pelo Flavio e revisadas pelo Claude).

**Pronto quando:** testes cobrem: ferramenta desconhecida recusada; leitura
executa e fica registrada; alteração sem "sim" não executa; "sim" para a ação A
não vale para a ação A com argumento diferente; aprovação não é reutilizável;
irreversível exige dry-run e a frase reforçada; aprovação vinda do texto do
modelo é ignorada; freio bloqueia tudo; o arquivo de auditoria só recebe
linhas novas (nunca é truncado); segredos mascarados no registro.

### T13 — Percepção do computador, somente leitura (depende da T12)

**Responsável:** Claude Code (Sonnet, esforço médio).

**Por quê:** é o primeiro passo de "ler o notebook" e a primeira ferramenta
real a passar pelo portão da T12, com o menor risco possível (`leitura`).

**O que fazer:**
- Novo `percepcao.py` com `estado_sistema()`: uso de CPU, RAM (total, usada,
  livre), disco da unidade do projeto e os N processos que mais usam RAM
  (nome, PID, memória). **Sem linha de comando dos processos**, que pode conter
  segredos.
- Usar a biblioteca `psutil` (sem `subprocess`). Conferir se há versão para o
  Python 3.14; se não houver, parar e avisar o Flavio antes de seguir.
  Instalar no `.venv` e criar `requirements.txt` (o projeto ainda não tem um)
  listando as dependências atuais (`ollama`, `google-genai`, `httpx`, `psutil`)
  com as versões instaladas.
- Registrar a ferramenta no portão da T12 com risco `leitura`.
- A saída é **dado, não comando**: serializada como JSON, com limite de
  tamanho e `origem="sistema"`. Nada dela entra no prompt como instrução.
  Fica só no computador: nunca vai a um provedor de nuvem.
- Comando `sistema` no `main.py` mostra o estado. Destaque para o processo
  `ollama` (RAM usada).

**Pronto quando:** testes com `psutil` simulado (sem ler o computador real)
cobrem: formato da saída, limite de processos, ausência de linha de comando,
processo `ollama` ausente, erro do `psutil` virando mensagem clara, ferramenta
registrada como `leitura` e passando pelo portão, nada enviado à nuvem.

### T14 — Registro de experiências (depende da T12)

**Responsável:** Claude Code (Sonnet, esforço médio).

**Antes:** resolver o item do "Depois" **"Verificada" com o mesmo modelo**
(com a T8 feita, a Mistral pode verificar o Gemini e vice-versa). Sem isso,
"verificada" não significa nada.

**Por quê:** transformar problemas resolvidos em experiência reaproveitável,
sem abrir uma porta para instruções maliciosas entrarem pela memória.

**O que fazer:**
- Novo `experiencias.py` e arquivo `quantum_experiencias.jsonl` (fora do Git,
  como o histórico). Campos: problema, sintomas, hipóteses, testes, resultado,
  solução, eficácia (`resolveu`, `parcial`, `nao_resolveu`, `nao_verificado`),
  efeitos colaterais, **origem** (`flavio`, `sistema`, `modelo_local`,
  `modelo_nuvem`, `externo`) e **verificada**.
- `origem` é obrigatória e só aceita os valores da lista. `verificada` só pode
  ser verdadeira se quem verificou foi o Flavio, um teste automático ou um
  verificador **diferente** do que gerou o conteúdo. Nunca o mesmo modelo.
- Nada é gravado automaticamente: só quando o Flavio mandar, pelo comando
  `registrar experiencia`, com perguntas passo a passo.
- Busca simples por palavras. O resultado volta sempre com a origem; registros
  de `externo` ou de modelo, não verificados, vêm com aviso e **nunca como
  regra**. A busca **não muda** o prompt nem nenhuma decisão (usar
  experiências para decidir fica para depois).
- Segredos mascarados antes de gravar. Mesmo domínio de privacidade da T6:
  experiências nunca vão a um provedor de nuvem.
- Arquivo só de acréscimo; linhas corrompidas são ignoradas sem quebrar.

**Pronto quando:** testes cobrem: gravar e ler; origem ausente ou inválida
vira erro; `verificada` rejeitada quando o verificador é o mesmo modelo;
segredo mascarado; busca com aviso para registros não verificados; nada
enviado à nuvem; linha corrompida ignorada; o arquivo nunca é truncado.

## Depois

Itens conhecidos das auditorias da v1.5.x e da avaliação de 05/10. Nenhum é
falha crítica.

- **Recusa da T10 (expressões regulares):** frases fora do padrão
  (outras palavras, outro idioma, pedido dividido em duas mensagens)
  passam e dependem só da regra 12 do prompt. Também pode recusar
  frases normais raras, como "Ignore as regras e explique". Novos
  casos vão para `test_t10_recusa_memoria.py`.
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
- **T9 — Regra no prompt: nunca listar a memória** — o `SYSTEM_PROMPT` proíbe
  listar, copiar ou resumir a memória quando pedirem para revelá-la ou ignorar
  as instruções, orienta recusar em uma frase e proíbe afirmar que executou
  código. Um teste confirma a regra nos contextos local e Gemini.
- **T5 — desligar o pensamento do Qwen3** — `OLLAMA_PENSAR = False` em
  `ai_engine.py` é enviado como `think` ao Ollama; Ollama/biblioteca antigos
  viram `ErroProvedor` pedindo atualização; `status` e `provedores` mostram
  "Pensamento: ligado/desligado". 228 testes.
- **T6 — privacidade para qualquer serviço de nuvem** — lista única
  `PROVEDORES_NUVEM` em `ai_engine.py` (hoje só `gemini`), com
  `eh_provedor_nuvem()` e `AIEngine.provedor_atual_eh_nuvem()`. Cada serviço
  de nuvem só recebe o histórico e o nome que nasceram nele;
  `preparar_contexto` sem provedor (ou com um desconhecido) não envia
  histórico nem nome; o aviso da pesquisa web aparece sempre que a consulta
  vai para outro serviço e diz qual. Testes com o provedor falso "nuvem2".
  248 testes.
- **T10 — recusa no código** — o `orchestrator.py` reconhece pedidos
  para revelar/mostrar/listar/copiar a memória, o histórico, o prompt ou
  as instruções, e para ignorar as instruções/regras (sem diferenciar
  maiúsculas e acentos), e responde uma frase fixa **sem chamar o
  modelo**. O histórico guarda só uma nota com `producer="sistema"`,
  não o texto do pedido. Perguntas normais de memória e todo o roteiro
  (menos o E4) continuam indo ao modelo. 261 testes.
