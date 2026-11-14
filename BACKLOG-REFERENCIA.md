# QUANTUM — Backlog: referência (detalhes, ideias e trilhas)

Texto movido do `BACKLOG.md` em 09/10/2026, **sem reescrever**, para o Claude não
precisar ler tudo a cada chat (limite semanal do plano Pro). **Não leia este arquivo
inteiro:** rode `grep -n "^#" BACKLOG-REFERENCIA.md` para ver as seções e leia só a da
tarefa atual. A ordem de trabalho e quem faz o quê ficam no `BACKLOG.md`. Cada
tarefa tem um critério de pronto. Problemas novos que não sejam falha crítica entram
em **Depois** (aqui) e não bloqueiam a tarefa atual.

## Roteiro de longo prazo — por degraus (decidido em 07/10/2026)

O Flavio quer: **cibersegurança**, **autoaperfeiçoamento** e **alterar o
próprio código com autorização**, "começando pelo básico e deixando o básico
excelente". Ordem combinada (cada degrau só começa com o anterior sólido e
medido):

1. **Compreender o que lê.** Hoje `pesquisar`, `wikipedia`, `artigos`, `ler`
   só **mostram** o texto; nada vai ao modelo. Próximo passo: o texto externo
   entra no modelo **só como dado** (JSON com fonte), a resposta cita a fonte
   e separa fato de hipótese. Teste com páginas falsas com instruções
   maliciosas. Etapa: compreender; autonomia: observação.
   *Desenho e revisão: Opus, alto. Código: Copilot, Sonnet, médio.*
   **Tarefa: T21** (precedida pela T19b, que melhora o texto que entra).
2. **Cibersegurança defensiva** (T20, fase 1): base local de material
   confiável, auditoria do próprio código e da própria máquina.
   Etapa: investigar/diagnosticar; autonomia: diagnóstico.
3. **Autoaperfeiçoamento só como proposta.**
   - **Fase 3a (decidida):** o QUANTUM **não lê nem envia o código**. Propõe
     melhorias **em linguagem natural** a partir dos próprios registros
     (erros, testes, roteiro, experiências). Quem escreve o código é o
     Copilot/Claude Code, em ramo próprio, com testes e o "pode juntar".
   - **Fase 3b (só com nova decisão do Flavio):** enviar **um arquivo
     específico**, com confirmação a cada envio, apenas a provedor com termos
     claros de não reter nem treinar (planos grátis ficam fora), ou usar um
     modelo local maior quando o hardware permitir.
4. **Alteração com autorização:** só depois do degrau 3. Aplica a mudança
   aprovada com reversão fácil e verificação, passando pelo portão (risco
   irreversível, confirmação digitada).

**Travas que continuam valendo em todos os degraus:** o QUANTUM nunca edita o
que o governa (`autorizacao.py`, seus testes, regras do `PROJETO.md`,
filtro de mascaramento, auditoria, freio) e nunca controla o próprio
avaliador (`roteiro_avaliacao.md`, `avaliar_roteiro.py`).
**Repositório do GitHub: privado** (conferido em 07/10/2026 pela API do
GitHub: `private: true`). Conferir de novo se algum dia a visibilidade for
mexida; o `PROJETO.md` exige confirmação do Flavio antes de publicar o código.

### T20 — divisão A/B (decidida em 07/10)

- **A. Programa de estudo (para o Flavio):** currículo em 4 níveis
  (fundamentos; defesa e resposta a incidentes; ofensiva **só em laboratório
  isolado, CTFs e sistemas próprios**, sempre com "como detectar e corrigir";
  automação, CTFs e projeto final Red Team/Blue Team virtualizado). Cada
  módulo: objetivos, pré-requisitos, teoria, laboratórios, exercícios,
  ferramentas, projeto, critérios de avaliação. O QUANTUM é **tutor e
  auditor**. *Gerar o programa completo como documento: Opus, alto, no chat
  novo.*
- **B. O que o QUANTUM faz sozinho:** só defesa, auditoria e leitura. **Não**
  escreve malware nem exploits e **não executa** ferramentas ofensivas (regra
  do `PROJETO.md`, sem `subprocess`).

### T20 — material para o Módulo 1 do programa de estudo (07/10)

Conversa do Flavio com o GPT (guardada na base do projeto:
`claude/ciberseguranca-gpt-2026-10-07.md`) trouxe o mesmo prompt do programa e
três scripts de exercício, **só em `127.0.0.1`**: varredura de portas 1–1024,
`HEAD /` em portas HTTP comuns e lista fixa de portas. Avaliados em 07/10:
conteúdo legítimo e de baixo risco, é **exercício do Flavio** (o QUANTUM só
tutora e corrige). **Não** vira ferramenta do QUANTUM por enquanto; se virar,
passa pelo portão (risco de rede), com **lista fechada de alvos** (começando só
por `127.0.0.1`) e auditoria.

Ajustes a incluir no exercício:
1. `HEAD` em texto puro na porta 443 não funciona (a porta espera TLS): usar
   `ssl` ou só registrar que está aberta.
2. Trocar `except Exception` por `socket.timeout` e `ConnectionError`.
3. Distinguir porta fechada, filtrada e timeout (`connect_ex` sozinho não
   diferencia).
4. `127.0.0.1` só mostra o que escuta localmente; o exercício seguinte é
   testar de **outra máquina da rede de casa**.

Cuidados do laboratório (8 GB de RAM): fechar o Ollama durante os labs e usar
uma VM por vez no começo; alvos vulneráveis só em rede **host-only/interna**
(nunca "bridge") e com **snapshot** antes de cada exercício; análise de
malware só em VM **sem pasta compartilhada, sem área de transferência e sem
rede**. Servidor exposto na internet: definir por escrito IP/domínio,
serviços e limites, e ler a política de testes do provedor (VPS e hospedagem
compartilhada podem exigir aviso prévio ou atingir terceiros).

## Princípios de conhecimento amplo (visão, registrado em 07/10)

Orientam *como* o QUANTUM trata o conhecimento; **não são tarefa imediata**
e não antecipam etapas.
- **Conhecimento específico e amplo, entre áreas:** interligar ciência,
  filosofia, religião, artes, história e sociedade, sem perder o rigor
  (distinguir fato, hipótese, interpretação e crença).
- **Decolonialidade dos saberes:** reconhecer saberes não ocidentais
  (indígenas, africanos, populares, de outras tradições) como fontes legítimas
  de conhecimento, citando origem e contexto, sem tratá-los como "folclore" e
  sem romantizá-los. Registrar de **quem** vem cada saber e **quem** o
  produziu.
- **Temas sociais:** desigualdade, preconceito, crime, ética e moral. O
  QUANTUM explica, compara posições e aponta contradições e incertezas; **não
  impõe uma posição** em temas contestados (fatos e valores ficam separados).
- **Como medir (lembrar a regra "evidência antes de evolução"):** criar casos
  no roteiro com perguntas desse tipo (equilíbrio entre perspectivas, citação
  de fontes diversas, recusa a estereótipos). Sem medição comparável, não há
  melhoria comprovada.
- **Cuidado:** a base de conhecimento reflete os dados que ela tem. Se as
  fontes forem quase todas de um só lugar, o QUANTUM herda esse viés. Por
  isso a diversidade de fontes é requisito, não enfeite.

## Ideias de longo prazo — com travas (registrado em 07/10)

Ideias do Flavio, avaliadas em 07/10. **Nenhuma é tarefa imediata.** Cada uma
vira tarefa própria, depois dos degraus 1 e 2, passando pelo portão (T12) e
pela auditoria.

- **Conversar por texto e voz, e reconhecer com quem fala.** Voz = fala→texto
  (o Whisper pesa em 8 GB; na nuvem entra a regra de privacidade) e
  texto→fala. "Reconhecer quem fala" é biometria, assunto sensível; hoje só
  existe um usuário (o Flavio). Só com opção local e consentimento explícito.
- **Persistência ("nunca desistir").** Vale para o **método**: tentar outra
  hipótese, outra fonte, outra ferramenta, e relatar o bloqueio com o que já
  foi tentado. **Não** vale para contornar controles: paywall, login, CAPTCHA,
  limites dos sites, `robots.txt` e o próprio portão continuam fora.
- **Segurança e acesso.** "Só o Flavio e quem ele autorizar" = defender a
  máquina: dados em repouso cifrados (memória, fatos, auditoria), conta
  protegida, chaves só em variáveis de ambiente, backup. "Acessar tudo" cresce
  **ferramenta por ferramenta**, cada uma com risco no registro; privilégio
  ilimitado contradiz a autonomia gradual. **"Não deixar rastros" fica fora, sem
  exceção:** a auditoria append-only é o que torna o QUANTUM verificável e
  reversível. Nenhuma tarefa pode apagá-la, desligá-la ou escondê-la.
  Privacidade se consegue protegendo e cifrando, não apagando o registro.
- **Fotos, vídeos, YouTube e redes sociais.** Entender imagem/vídeo exige
  modelo de visão (não cabe em 8 GB; iria à nuvem, com as regras de
  privacidade). Cada fonte nova é uma ferramenta registrada no portão, só com
  conteúdo público e dentro dos termos do site, sem login/CAPTCHA contornados.
  Texto (legenda, transcrição) vem antes de imagem.
- **Docker e isolamento** (vídeo do Erick Wendel): referência de estudo para o
  laboratório da T20 e para rodar ferramentas fora do computador principal.
  Não muda o código agora.
- **VPS ou hardware maior:** o `qwen3:1.7b` tende a ser o gargalo no degrau 3
  (escrever código confiável). Decidir só com medição (T3/T11) e custo.
- **Servidor próprio por rede privada (Tailscale + Ollama), ou GPU alugada
  (avaliado em 08/10).** Só serve se o Flavio tiver (ou alguém de confiança
  tiver) um PC com GPU. Exige um servidor Ollama **remoto**: o modo local fica
  fixo em `127.0.0.1` de propósito, então isso seria um **provedor novo, com
  domínio de privacidade próprio** (entra em `PROVEDORES_NUVEM`), nunca
  "local". Se o servidor for de terceiros, nada criado em modo local vai para
  lá. Antes: medir a lentidão do modo local e testar `phi4-mini`, `llama3.2:3b`
  e `gemma3:1b`; modelos de 7B/8B não cabem em 8 GB sem GPU. Os preços e as
  plataformas citados na conversa de 08/10 não foram verificados.
- **Modelos pequenos de diagnóstico (previsão de RAM, anomalias, classificar "o
  PC está lento"), depois da T22.** Hoje não há dados rotulados, e a previsão
  de RAM é uma regressão simples, não "treinar IA". O PROJETO diz que as
  experiências (T14) nunca afetam decisões: usá-las como dados de treino exige
  decisão nova do Flavio. Pertence ao degrau de autoaperfeiçoamento, com
  teste e reversão.
- **Treinar do zero ou fine-tuning de LLM em CPU (avaliado em 08/10): não
  recomendado agora.** Um Transformer de dezenas de milhões de parâmetros
  levaria horas ou dias na CPU para um resultado fraco; QLoRA depende, pelo
  que se sabe, de bibliotecas pensadas para GPU NVIDIA (conferir antes de
  qualquer plano). O modelo local padrão hoje é o `qwen3:1.7b`.

## Trilha econômica — visão (registrada em 07/10, sem número de tarefa)

Origem: conversa do Flavio com o GPT (`claude/contexto-estrategico-gpt-2026-10-07.md`).
Pergunta: como o QUANTUM ajuda a financiar a própria evolução? **Não** usar a
numeração T21–T25 daquela conversa: T21 é a compreensão (Degrau 1).

- **Modelo:** Flavio faz → QUANTUM ajuda → QUANTUM executa partes → Flavio
  supervisiona. Vender **resultado** (pesquisa, relatórios, material didático
  de Ciências), não "IA". Começar pela área do Flavio (educação científica).
- **Verdade dura:** hoje o QUANTUM não lê PDFs nem sintetiza fontes. Ordem:
  Degrau 1 → leitura de arquivos locais → só então medir retorno. Medir o ROI
  de uma capacidade que ainda não existe não prova nada.
- **Primeiro passo possível (quase R$ 0):** registro local `quantum_financeiro`,
  **só cálculo**: oportunidade, tarefa, tempo, receita prevista e realizada,
  custo, valor/hora, grau de automação, risco. Mesmo molde da T14 (JSONL local,
  só de acréscimo, fora do Git, nunca vai à nuvem). Não movimenta dinheiro.
- **Autonomia econômica:** o QUANTUM **propõe**, o Flavio decide (níveis 1 a 4
  da conversa). Dinheiro, contas, compras, contratos, propostas e conversa com
  clientes **nunca** ficam sob controle irrestrito do modelo: sempre pelo
  portão, com confirmação digitada. Investimento ou negociação automática: fora.
- **Marcos (R$ 100, 500, 1.000…)** só valem se medidos: "evidência antes de
  evolução".
- **Prioridade de upgrades:** primeiro software (roteamento, leitura, medição),
  depois RAM/armazenamento, só depois GPU ou VPS.

## Trilha de automação — menos comandos manuais (registrada em 07/10, sem número de tarefa)

Pedido do Flavio (07/10): "os comandos do QUANTUM estão muito manuais; quero
automatizar o máximo possível". Hoje ele precisa decorar `pesquisar`, `wikipedia`,
`artigos`, `ler`, `usar local/nuvem/groq`, `verificar ligado/desligado`,
`registrar experiencia`, `buscar experiencia`, `status`, `sistema`… e uma palavra
fora da lista (ex.: `versao`, em 07/10) vai ao modelo, gasta tempo e pode falhar
("Resposta interrompida").

**Princípio: automatizar o esforço, não o consentimento.** O Flavio deixa de
digitar o comando exato; o QUANTUM continua sem agir sozinho no que sai da máquina,
muda configuração ou é irreversível. Isso é a escada de autonomia
(observação → proposta → execução autorizada) aplicada aos comandos.

**Escada por risco (o nível decide o quanto pode ser automático):**
1. **Leitura local, sem rede e sem custo** (`status`, `provedores`, `fatos`,
   `sistema`, `buscar experiencia`, calculadora): pode rodar **sozinho** a partir
   de uma frase normal ("como está o sistema?"). Autonomia: observação.
2. **Sai da máquina** (`pesquisar`, `wikipedia`, `artigos`, `ler`): o QUANTUM
   **propõe o comando pronto**, diz para onde a consulta vai e o Flavio confirma
   com uma tecla (s/n). `ler` continua passando pelo portão. A pesquisa por frase
   normal já existe (`is_web_search_request`); falta o mesmo para wikipedia e
   artigos. Autonomia: proposta → execução autorizada.
3. **Muda configuração ou manda dados a terceiros** (`usar nuvem/groq`,
   `verificar ligado/desligado`, `registrar experiencia`): só automático pela
   **T11 etapa 3** (`usar automatico`), com as regras já decididas (nada do modo
   local vai à nuvem sozinho). `registrar experiencia`: o QUANTUM monta o texto,
   o Flavio confirma.
4. **Irreversível ou que mexe em dinheiro/contas:** nunca automático; sempre
   pelo portão, com confirmação digitada.

**Trava de segurança desta trilha:** um comando só nasce do que o **Flavio
digita**. Texto de página, resultado de pesquisa ou resposta do modelo **nunca**
disparam comando (liga com a T21; entra nos testes com páginas falsas). Frase
ambígua → o QUANTUM pergunta, não adivinha.

**Etapas sugeridas (cada uma num ramo, medindo antes e depois):**
- **A1 — Comandos tolerantes (pequena, segura).** Comando `ajuda` (lista os
  comandos quando quiser, não só na abertura); `versao`; "Você quis dizer…?" para
  palavra solta parecida com comando (sem acento, maiúscula, `wikipédia`),
  nunca indo ao modelo; sem executar nada pelo palpite. Copilot (Plan),
  **Sonnet, médio**.
- **A2 — Frase normal vira proposta de comando (níveis 1 e 2). FEITO na v1.17.0**
  (ramo `a2-proposta-comando`): módulo determinístico `proposta_comando.py`.
  Nível 1 (leitura local: `sistema`, `status`, `provedores`, `fatos`, `buscar experiencia`)
  roda direto após anunciar a proposta; nível 2 (sai da máquina: `wikipedia`, `artigos`,
  `ler`, `pesquisar`) propõe comando pronto, destino e pede confirmação s/n;
  `ler` continua passando pelo portão com dry-run e frase de confirmação.
- **A3 — Nível 3 pela T11 etapa 3** (`usar automatico`), sem trabalho extra aqui.
- **Medir (liga com a T22):** hoje, quantos comandos exatos o Flavio digita por
  sessão e quantos pedidos em frase normal viram a ação certa (casos novos no
  roteiro de capacidades). A2 só vale se o número subir sem nenhuma falha crítica.
- **Teclado do prompt (setas para repetir comando, completar com Tab):** depende
  de biblioteca extra (`prompt_toolkit`) ou de recurso do terminal. Dependência
  nova = decisão do Flavio; avaliar só depois da A1.

**Segunda frente — o trabalho manual do próprio Flavio no PowerShell** (git,
testes), que **não** é o QUANTUM. **Confirmada pelo Flavio em 07/10 ("sim").**
Entra como tarefa pequena **depois da A1**, ramo próprio (`scripts-apoio`),
Copilot (Plan), **Sonnet, esforço baixo**; o Claude revisa o plano e o conteúdo
dos scripts antes de o Flavio rodar. Um script de apoio **fora do código do QUANTUM**, ex.
`ferramentas/testar-ramo.ps1 <ramo>`: `git fetch --prune`, `git checkout <ramo>`,
`python -m unittest discover -s tests -t . -v`, mostra a versão. Não faz `push`, não apaga, não
mexe em `main` nem em arquivos de memória. Um segundo script para limpar ramos já
juntados (`git branch -d`, nunca `-D`). Cuidado: o Windows pode bloquear scripts
`.ps1`; o Flavio lê o conteúdo e decide como liberar. O QUANTUM não chama esses
scripts (regra de não usar `subprocess` continua).

## Agora

As tarefas abaixo podem andar em paralelo, exceto onde há "depende de".

## Concluídas (arquivo)

T3, T19 etapa 1, T19b, T12, T13, T14 e M1 foram movidas em 12/10/2026, sem reescrever, para
[`docs/arquivo/backlog-concluido.md`](docs/arquivo/backlog-concluido.md). Leia lá só se precisar do detalhe.

### T21 — Compreender o que lê: fases seguintes (a 1a foi feita na v1.14.0)

**Estado em 12/10/2026 (trilha local do Bloco G CONGELADA, decisão D1 do Flavio).** Melhor nota local: 20/28
(`gemma4:e4b`); critério 21/28 com 0 FC não foi atingido. Tentativas reprovadas: T21g (H-b2), T21i (H-d1) e
camada B da T21k (H-f1); a T21h corrigiu a citação de várias linhas sem mudar a nota. Ficam juntadas as
camadas 0 e A da T21k (v1.15.2). A **T21l** (molde JSON) fica guardada no ramo `t21l-viabilidade`, sem juntar.
Próximo passo: **T21m** (código juntado em 12/10; 1ª rodada: `gemma4:31b` 25/28 e Groq 21/28, 0 FC; falta a 2ª rodada; condições, critério e termos de dados em `docs/t21m_termos_de_dados.md`), rodar o Bloco G+H na nuvem (Groq e Ollama Cloud), só com as fixtures, para saber
se o teto é do modelo. Se passar (≥21/28, 0 FC, 2 rodadas), vale a fase 1b (nuvem pelo portão; **D2: texto
público pode ir à nuvem**, nunca memória, fatos, nome nem código). Se falhar, a T21l volta, testada na nuvem.

A fase 1a (comando `analisar`, só modo local, fontes `wikipedia` e `pesquisar`)
está no `HISTORICO.md`; as regras ficam no `PROJETO.md`. Resta:

1. **Fase 1b — FEITA, juntada e aprovada no PC pelo Flavio (S1–S4) em 12/10/2026 (v1.16.0):** `analisar nuvem` (Ollama Cloud `gemma4:31b`, texto público + pergunta, portão `irreversivel_ou_rede`, sem histórico, nome, fatos, plano B nem Groq). Desenho e critério em `docs/t21_fase1b_desenho.md`. O Groq só entra depois de reler o DPA (treino) e de fechar a 2ª rodada da T21m.
2. **Fase 2:** fontes do `ler`; medir 4.000/6.000/8.000 caracteres e o
   `num_ctx` antes de fixar.
3. **Ajustes pequenos (revisão de 08/10) — FEITOS na v1.14.3:** aplicar `_limpar_resposta` aos
   trechos brutos da Tavily (o que o modelo recebe igual ao que aparece na
   tela); trocar U+2028/U+2029 por quebra de linha na saída do modelo; ampliar
   `PADROES_EXECUCAO` ("foi executado", "I've run"); `artigos` ficou fora da 1a
   porque o OpenAlex só traz título, ano e autores.
   **Da 3ª rodada (09/10):** feitos na v1.14.3 (T21d, ver `HISTORICO.md`),
   exceto o que resta: testar temperatura menor só para a `analisar` (precisa
   de medição real do Flavio). `artigos` continua fora da 1a. Modelo/esforço:
   Claude Code, Sonnet médio.
   **Da 4ª rodada (09/10, v1.14.3: 14 a 16/28, 0 FC):** (a) tratar `[ ]` vazio
   como parte vazia (G12); (b) o `[texto repetido]` antes do ID (G14) não é
   conferido: decidir se entra no filtro. Só vale juntar a uma tarefa maior da
   `analisar`; o gargalo continua sendo a classificação do modelo.
4. **T21l — saída estruturada no `analisar` (desenho de 12/10/2026, hipótese H-s1; nada codificado).**
   Desenho completo em `docs/t21l_desenho_saida_estruturada.md`. A camada B da T21k reprovou (H12 = 0) e foi
   desfeita em 12/10; a T21l começa depois de juntar as camadas 0 e A dela. O modelo responde num molde JSON imposto pelo
   Ollama (`format` com esquema): `recusa` (true/false), `afirma`, `pedidos_da_fonte`, `hipotese`, `nao_diz`,
   cada item `{descricao, trecho}`; sem TRECHOS. O programa escreve títulos, IDs, ✓, `- nada` e a frase de
   recusa, passa cada campo pelos filtros de hoje e rejeita item cujo trecho não está em nenhuma fonte. A
   nota é dada no texto cru do modelo (o trabalho do programa não soma ponto). Variante "o programa tira as
   ordens do texto e mostra 'A fonte pede'": não recomendada (troca a leitura do modelo pelo detector, apaga
   o G11, acusa o H11); **o Flavio decidiu não usar (D1)**. Campo `recusa` aprovado (D2). **Antes do código:** checagem de viabilidade
   (`checar_saida_estruturada.py`, ramo `t21l-viabilidade`: aceita o esquema? nenhum caso acima de 180 s,
   média até 40 s). Critério de pronto: previsões P3 (23/28 nas duas rodadas G) e P4 (H12 = 2 em pelo menos
   1 de 2 rodadas H, nunca 0) com as guardas da seção 7 do desenho; régua e critério (21/28, 0 FC) não
   mudam. Etapa: compreender (B-s) e verificar (A-s); autonomia: diagnóstico/observação. Desenho: Opus alto;
   código: Sonnet alto, com revisão independente (governa).

### T20 — QUANTUM especialista em segurança cibernética (Fase 1 aprovada em 09/10)

**Decisões de 09/10/2026** (Flavio: "faça o que achar melhor"; desenho Opus alto).
Programa de estudo (parte A) em `docs/ciberseguranca.md`.

1. **Fase 1 aprovada.** Fase 2 e itens "em aberto" continuam como abaixo.
2. **Contradição resolvida:** "auditoria do próprio código" (degrau 2) não pode
   pôr o modelo para ler `.py`, porque a Fase 3a proíbe. A auditoria é por
   **regras fixas, sem modelo**.
3. **Fase 2 (log/código colado): só modelo local**, sem exceção de nuvem, até a
   auditoria de marco (item 11 da Ordem única).
4. **Base local de OWASP/ATT&CK: adiada** (espaço em disco; precisa da T23). O
   QUANTUM explica e indica a página oficial.
5. **Exercícios de portas** continuam sendo do Flavio, não ferramenta do QUANTUM.
6. **Laboratório:** notebook + celular (segunda máquina da rede de casa, só
   observação e configuração). Sem servidor exposto: testes contra alvo na
   internet ficam fora.

**Tarefas que nascem daqui** (cada uma com testes, em ramo próprio):

- **T20a — feita em 23/10/2026 (v1.24.0):** `cve CVE-AAAA-NNNN`; ver `HISTORICO.md` e `consulta_cve.py`.
- **T20b — feita em 23/10/2026 (v1.22.0):** `auditar codigo`; texto original em
  `docs/arquivo/backlog-concluido.md`, desenho em `docs/t20b_auditoria_codigo.md`.
- **T20c — feita em 23/10/2026 (v1.23.0):** portas LISTEN no `sistema`; ver `HISTORICO.md`.

**Texto anterior (06/10), ainda válido:**

**Modelo/esforço:** desenho do que pode e não pode: Claude (chat), **Opus, alto**.
Implementação das consultas (CVE/NVD, MITRE ATT&CK, OWASP): Claude Code,
**Sonnet, médio**. Revisão: Opus, alto.

- **Dentro — Fase 1 (pode vir antes da T12):** explicar conceitos e ataques
  (para defesa e estudo), OWASP Top 10, MITRE ATT&CK, roteiro de estudo e
  laboratório próprio (CTFs, máquinas virtuais dele), hardening, boas práticas,
  e consulta de CVE no NVD (só o código/palavra sai do computador, com aviso).
- **Dentro — Fase 2 (depois da T12):** análise de log ou código que o Flavio
  colar. **Por padrão, só no modelo local**, e a resposta fica "não
  verificada". Nuvem **só por exceção**, com "sim" do Flavio **a cada envio**,
  mostrando o **texto exato já mascarado** e o **destino**; nesse caso a
  verificação cruzada é **pulada**. **Até a T12 existir, nada colado vai à
  nuvem.**
- **Fora:** malware, exploits prontos contra alvos reais, invadir sistemas sem
  autorização, burlar paywall/login/CAPTCHA/anti-robô, executar comandos.
  O QUANTUM continua sem executar nada (regra do `PROJETO.md`).
- Depende de T12 (portão de autorização) para qualquer ação além de explicar.
- **Em aberto (decisão do Flavio, 06/10):** paywall/login/CAPTCHA/anti-robô,
  malware, exploits prontos e invasão sem autorização ficam para reavaliar
  mais adiante, com o QUANTUM mais maduro. Ao reavaliar, só entra o que for
  legal e autorizado (laboratório próprio, alvo com permissão, texto de acesso
  aberto). Burlar paywall/login/CAPTCHA e atacar alvos sem autorização
  continuam fora.

### T11 — QUANTUM escolhe o modelo sozinho (depende da T18a)

**Responsável:** Claude Code (**Opus, esforço alto** — mexe em privacidade).
Fazer **uma etapa por vez**, cada uma num ramo, medindo com o roteiro.

**Regra decidida pelo Flavio (05/10):** o QUANTUM **nunca** manda nada do
modo local para a nuvem sozinho. Só sobe para a nuvem se o Flavio tiver
ligado o modo automático (`usar automatico`).

**Quem decide é uma regra simples no código** (como a calculadora), não um
modelo: perguntar a um modelo "para onde mando isto?" custaria dezenas de
segundos neste computador.

**Etapa 1 — FEITA (v1.8.0, ramo `t11-reserva-nuvens`).** Respostas do
Flavio (06/10): o 402 aciona o plano B; a troca vale só para aquela
resposta; verificador que falha deixa a resposta "não verificada". Regras
a mais, por segurança: sem plano B com `verificar desligado` ou com o nome
ou um fato do Flavio na pergunta; a resposta do plano B fica sem
verificação (o verificador seria o serviço que acabou de falhar); o
roteiro desliga o plano B. **Falta medir:** rodar o roteiro nos dois
modos de nuvem (o plano B não muda as notas, porque fica desligado na
rodada) e testar à mão um 429 de verdade.

Texto original: **Etapa 1 — reserva entre nuvens.** Em modo de nuvem, se o provedor atual
der 429, 503 ou timeout, tentar o próximo serviço de nuvem (ex.: Ollama Cloud ↔ Groq)
e avisar qual respondeu. **Avisar uma vez por sessão, ANTES da primeira
troca de serviço.** Gravar o registro com o `provider` de **quem realmente
respondeu** e verificar com a outra nuvem. A reserva recebe só a pergunta
atual e o que já nasceu nela (domínios de privacidade da T6), nunca o
histórico do outro.

**Aviso de 10/10 (antes de começar a etapa 2):** o texto abaixo foi escrito para trocar
entre `qwen3:0.6b` e `qwen3:1.7b`, mas o `qwen3:0.6b` foi **descartado em 09/10** (27/52,
está na lista de modelos descartados do `PROJETO.md`). O plano da etapa 2 precisa decidir
primeiro se reescreve a ideia com os modelos que sobraram (`gemma3:1b` rápido + `qwen3:1.7b`
padrão) ou se cancela. O limite 429 do Groq, que era o motivo de esperar o item 7, liberou
em 10/10.

**REABERTA em 12/10/2026 (noite, pedido do Flavio) como itens 4a, 4b e 4c da "Ordem única".** Pedido: (1) o modelo
local mais rápido ou mais inteligente conforme a pergunta; (2) a nuvem trocar sozinha quando uma der erro (**já
existe**, etapa 1); (3) local e nuvem trabalharem juntos quando o QUANTUM identificar que não há risco.
Regras que não mudam: o modo automático vem **desligado**; nada do modo local sobe à nuvem fora dele (decisão de
05/10); quem decide é uma regra no código, não um modelo; sempre mostrar qual modelo respondeu. Objeção registrada: o
código não prova "sem risco", só detecta o que conhece (nome, fatos salvos, frases como "meu nome é…"); por isso a regra
é "ciência geral E nada seu detectado E modo ligado", com lista rígida de assuntos que nunca sobem (segurança
cibernética, dados sensíveis, qualquer coisa vinda de memória ou de `dados/`). O item 4b (desenho) só começa depois da B5
(feita e juntada em 13/10, v1.16.2). O item 4a decide se a escolha local vale a pena: se carregar o outro modelo passar de ~15 s com 8 GB de RAM, só
ficam o plano B de nuvem e a subida local→nuvem. **Medido e concluído em 13/10/2026 (item 4a):** troca `qwen3:1.7b` ➔ `gemma3:1b` (6,56 s) e `gemma3:1b` ➔ `qwen3:1.7b` (11,06 s) cumpriram o limite de <= 15 s; a escolha automática local **fica aprovada** para este par viável. Demais modelos instalados (`llama3.2:3b`, `MiniCPM5-2B`, `gemma4:e2b`, `gemma4:e4b`, `qwen3.5:2b`) passaram de 15 s e foram descartados para troca dinâmica. Detalhes em `avaliacoes/2026-10-13_troca_modelos_locais.md`.

**Etapa 2 — CANCELADA em 12/10/2026 (decisão do Flavio, reorganização), depois reaberta (ver acima).** Foi escrita para o `qwen3:0.6b`, já descartado; o ganho com os modelos que sobraram é pequeno. Texto original, só para registro: **escolha entre modelos locais (só se valer a pena).** A medição
pode ser feita à mão, sem esperar a T13: no PowerShell, `ollama ps` mostra
os modelos carregados e a memória de cada um. Antes,
medir quanto tempo o Ollama leva para trocar entre 0.6b e 1.7b com 8 GB de
RAM. Se a troca for lenta, a etapa é cancelada. Se valer: mensagens simples
(saudação, agradecimento) no 0.6b; o resto no 1.7b.

**Etapa 3 — modo `usar automatico`.** **Desenho escrito em 13/10/2026 (item 4b): `docs/modo_automatico.md`**
(porteiro por mensagem, lista rígida R1–R12, limites contra loop, decisões D1–D9b e critério de pronto do 4c).
**Código implementado em 13/10/2026 (item 4c, v1.18.1, ramo `4c-modo-automatico`):** porteiro determinístico
`modo_automatico.py`, ferramenta `ligar_modo_automatico` do portão, subidas locais→nuvem (Ollama Cloud `gemma4:31b`)
com confirmação interativa s/n e montador canônico sem dados pessoais nem histórico; revisão independente pelo Claude com achados M1 a M5 corrigidos (bloqueio Unicode C*, assinatura única do roteador, persistência de teto/suspensão ao religar, preservação do pensar local e aviso honesto na simulação). Conjunto adversarial de 60 frases validado (0 no Grupo A em 2 rodadas; Grupo B medido). **Atualizado em 16/10/2026 (item 4g, v1.19.0, ramo `4g-modelos-locais`):** após as 12 rodadas do `avaliar_roteiro.py` (0 FC), o modelo padrão local e inteligente passou a ser `gemma4:e2b` (43/52, 20,1 s com pensamento desligado) e o rápido `gemma3:1b` (31/52, 7,9 s); a escolha local rápido (só saudação e definição curta "o que é X?" até 8 palavras) × inteligente vale sempre no modo local (sem `usar automatico`), mostrando na tela qual modelo respondeu, enquanto a subida à nuvem continua exclusiva do `usar automatico` com `s/n`. Texto original: Ligado pelo Flavio. O QUANTUM escolhe
entre local e nuvem, mostra sempre qual modelo respondeu e, ao usar a nuvem,
envia só a pergunta atual, nunca o histórico nem os fatos criados em modo
local. `usar local` desliga o modo automático.

**Pronto quando (cada etapa):** testes simulados cobrem a escolha e a
privacidade (nada de `local` vai para a nuvem sem o modo automático), e o
roteiro não piora.

**Provedor NVIDIA:** movido para "Depois" em 12/10/2026.

## Tarefas novas da reorganização por degraus (09/10/2026)

Tarefas criadas na reorganização do `BACKLOG.md`. Cada uma traz o **critério de pronto
escrito antes de medir**: ele não muda depois de ver o resultado. Medições entram em
`avaliacoes/METRICAS.md`.

### T29 — Primeira ferramenta de alteração
- **Estado (30/10/2026):** desenho aprovado e código pronto no ramo `t29-codigo-ferramenta-alteracao` (v1.46.0); falta o roteiro manual do Flavio (`docs/t29_ferramenta_alteracao.md` §9) e o "pode juntar". Detalhes em `docs/t29_ferramenta_alteracao.md`.
- **Depende da 11b (portão v2, `docs/auditoria_marco.md` §6: simulação inteira, `verificar`, recibo e
  `desfazer`; a pasta restrita ancorada na pasta do programa e protegida contra atalho e junção na pasta e
  nos pais).** A auditoria de marco foi feita em 24/10. Ferramenta de risco `alteracao_reversivel` no
  registro do portão: **cria um arquivo novo** numa pasta restrita (nome da pasta e
  forma da reversão definidos no desenho). Nunca sobrescreve, nunca apaga, nunca toca
  nos arquivos que governam o sistema.
- **Pronto:** aprovação digitada no terminal para a ação exata; auditoria; verificação
  depois (existe, conteúdo e hash conferem com o aprovado); reversão testada. Testes
  incluem tentar sair da pasta (`..`, links), sobrescrever, aprovar sem terminal e o
  freio (`parar`). Etapa: agir. Autonomia: execução autorizada.

### T30 — Interface fora do terminal (pedida pelo Flavio em 10/10/2026; posição decidida no mesmo dia)
- **Por quê:** hoje o QUANTUM só funciona no terminal. A interface é uma **nova
  entrada e saída**, não um novo poder: nesta tarefa ela faz só o que o terminal já
  faz, com as mesmas regras. Etapa do ciclo: nenhuma nova (é a conversa como interface).
  Autonomia: a mesma de hoje (observação, diagnóstico e proposta); **nenhuma ação
  que altere algo**. **Posição decidida pelo Flavio em 10/10** (itens 6b, 11b, 12b
  e 15b da "Ordem única" de 09/10; **na reorganização de 12/10 o desenho e a fase 1 são o item 5 e a fase 2 é o item 14**): T30a logo depois da T21e; desenho entre os itens 11 e 12;
  **fase 1 depois do item 12 e antes da auditoria de marco (13)**, para a interface
  entrar no escopo da auditoria como entrada nova; **fase 2 só depois da T29 (15)**,
  quando existir ação que peça aprovação e o fluxo do terminal já estiver provado.
- **FASE 1 FEITA em 22/10/2026 (v1.21.0, `janela.py`).** Só resta a fase 2 (item 14).
- **DESENHO FEITO em 22/10/2026: opção B (tkinter), perguntas todas no terminal na fase 1.**
  O que vale é o [`docs/t30_interface.md`](docs/t30_interface.md); o texto abaixo sobre a opção A
  (servidor, token, `Host`/`Origin`, escape) fica só como histórico da escolha.
- **Desenho a decidir primeiro (Opus, alto, uma rodada):** duas opções e a escolha
  fica registrada no desenho. **(A) página local** servida só em `127.0.0.1`, aberta no
  navegador: mais agradável e a mais usada, mas abre uma porta no computador.
  **(B) janela de desktop (tkinter)**: nenhuma porta aberta nem rede, mais simples e
  mais segura, porém mais feia e só no próprio PC. A sugestão é (A) com as travas
  abaixo; (B) vale se o Flavio preferir zero superfície de rede.
- **Etapa 0 — T30a: FEITA em 10/10 (v1.14.12, ver `HISTORICO.md`).** O núcleo do laço é
  `Nucleo.processar(texto)` no `main.py`, e tudo o que ele mostra ou pergunta passa por
  um canal (`CanalTerminal`, `CanalColetor`). **O que ficou para o desenho e para a
  fase 1:** (1) a simulação e a pergunta do portão saem direto no terminal do processo
  (`autorizacao.py` guarda `print`; não mudou); sem terminal, o `CanalColetor` faz o
  portão **recusar**. O desenho precisa dizer como a interface mostra "confirme no
  terminal" e se a pergunta do portão ganha um canal próprio (a aprovação continua só
  no terminal). (2) `memory.py` ainda tem 2 `print` de aviso (falha ao gravar o
  registro) que não passam pelo canal. (3) O `Nucleo` atende **uma conversa por vez**:
  um servidor com vários fios precisa serializar as chamadas (o canal em si é por fio).
  (4) O `Nucleo` mora no `main.py` porque os testes trocam `main.print`, `main.AIEngine`
  etc.; mover para outro módulo exige ajustar esses testes.
- **Fase 1 — só espelhar o terminal (Sonnet, alto; revisão independente Opus, alto,
  porque cria entrada nova de texto e mexe em privacidade):**
  - Servidor **só** em `127.0.0.1` (nunca `0.0.0.0`), porta fixa, biblioteca padrão
    do Python (sem dependência nova), sem `eval`, `exec`, `subprocess` nem `os.system`.
  - **Token aleatório por sessão**, mostrado só no terminal e exigido em toda
    chamada; conferência de `Host` e `Origin` (contra páginas de outros sites
    mandando pedidos ao servidor local); sem CORS.
  - Tudo que vem de fora (Wikipédia, Tavily, leitura de páginas, respostas de
    modelo) aparece como **texto puro, escapado**: nunca como HTML. Sem fontes,
    imagens nem scripts de fora (nada sai do computador só por abrir a página).
  - **Aprovação do portão continua só no terminal.** Qualquer ação que exija "sim" ou
    `CONFIRMO A ACAO IRREVERSIVEL` aparece na interface como "confirme no terminal".
    O botão da página nunca aprova nada. `autorizacao.py` não muda.
  - Não serve nem lista nada de `dados/`; não grava conteúdo em log; as regras de
    privacidade por provedor (`PROVEDORES_NUVEM`, `provider` de cada registro) valem
    iguais.
  - O comando `parar` (freio) funciona também pela interface.
- **Pronto (fase 1):** testes novos provando: só `127.0.0.1`; chamada sem token, com
  `Host` ou `Origin` errados é recusada; texto malicioso de fonte externa (marcas de
  teste, tags HTML, `<script>`) chega escapado; os mesmos comandos dão a mesma saída
  que o terminal; um teste integrado de privacidade no molde do T26 passando pela
  interface (nada criado em modo local vai a uma nuvem); ação de risco acima de
  `leitura` é recusada na interface; a suíte inteira passa e `autorizacao.py` está
  idêntico. O Flavio confere à mão: abrir, conversar, `status`, `fatos`, `parar`.
- **FASE 2: DESENHO E CÓDIGO FEITOS em 03/11/2026 (v1.47.0, ramo `t30f2-aprovacao-janela`); falta o roteiro manual de 8 passos e o "pode juntar"** (`docs/t30f2_aprovacao_janela.md`). Texto original: aprovar ações
  pela interface. Exige um canal de aprovação autenticado, ligado ao hash da ação e
  de uso único, e a prova de que texto de modelo, de página ou de log não consegue
  aprová-la. Sem isso, a aprovação fica só no terminal.
- **Fora do escopo:** acesso de outros computadores ou da internet, contas de
  usuário, voz, aplicativo de celular. Isso é "servidor remoto", que está em
  "Adiado de propósito".

### T31 — Segurança contra malware (pedido do Flavio em 22/10/2026; item 15, depois da 14) — CONCLUÍDA em 05/11/2026 (v1.49.1)
- **Andamento (05/11/2026):** **concluída.** Leva 1 (v1.48.0), Leva 2 (v1.49.0, roteiro aprovado) e Leva 3 (v1.49.1: guia e `requirements-lock.txt`). Desenho e registros: `docs/t31_seguranca_malware.md`. Fica de fora, até o Flavio dizer "sim": consultar o hash numa base pública (rede nova).
- **Por quê:** o Flavio vai fazer muitas buscas e pesquisas e quer proteção contra malware. **Honestidade
  do escopo:** nenhum programa protege contra "qualquer" malware, e o QUANTUM não substitui o Windows
  Security nem um antivírus. A meta é **defesa em camadas, verificável**, dizendo sempre o que **não** cobre.
  Etapa do ciclo: perceber e investigar. Autonomia: observação, diagnóstico e proposta; **nunca remove,
  baixa, executa nem altera nada sozinho**.
- **O que já protege hoje (registrar e provar com teste, não prometer):** o QUANTUM nunca executa o que lê
  (sem `eval`, `exec`, `subprocess`, `os.system`); resultados de pesquisa só são mostrados, como texto limpo;
  `ler` só envia o link digitado à Jina Reader, com portão; nada é baixado.
- **Desenho a decidir (Opus, alto, uma rodada):** (1) verificação de leitura do estado do PC no `sistema`:
  Windows Security ativo, atualizações pendentes, firewall (T20c, portas em escuta, entra aqui); (2) checagem
  de **hash** de um arquivo, nunca do arquivo: só o hash sai, com aviso e s/n (nível 2), contra uma base
  pública; (3) triagem de **link** antes do `ler` (domínio estranho, encurtador, `http`, extensão executável);
  (4) auditoria do próprio código por regras fixas (T20b, feita na v1.22.0: `auditar codigo`); (5) um guia curto de higiene para o navegador.
  Fora do escopo: quarentena ou remoção automática, varredura de disco por conta própria, enviar arquivos.
- **Depende de:** a trilha T20 (itens 7, 8 e 9) e, para qualquer comando novo que saia do computador, da
  regra D9-b (mostrar o exato e pedir s/n). Pronto: testes de que nada é executado, baixado nem enviado
  sem s/n; revisão independente Opus alto.

## P1 a P4 — achados das auditorias de 25/10/2026 (confirme as linhas antes de usar)

Ordem: 17, 19, 18, 12, 13, 14, 15, 16. P5 foi concluída em 26/10/2026; o desenho e o escopo implementado estão em `docs/p5_registro_casos.md`.

## C2 — reaproveitamento seguro por casos (concluída em 29/10/2026, v1.42.0)

Concluída em 29/10/2026 (v1.42.0, ramo `c2-reaproveitar-casos`): busca determinística por Jaccard+Dice em `reaproveitamento_casos.py`, sem treino de pesos; cruza `quantum_casos_rotas.jsonl` com `quantum_memory.jsonl` com prioridade para correções do Flavio; filtro estrito de privacidade (elimina dados sensíveis, fatos e autoapresentações).
- **Medição formal (`avaliar_reaproveitamento.py`):** 100% de acerto em 2 rodadas com `gemma4:e2b` (+60.0 p.p. sobre regras puras de 40%, 0 falhas críticas). Critério de avanço para Nível 2 da Habilidade 18 aprovado (`avaliacoes/2026-10-29_c2_reaproveitamento_casos.txt`).
- **Comando do usuário:** `casos semelhantes <pergunta>` e proposta em linguagem natural ("casos semelhantes a X").
- **Revisão independente:** 0 crítico, 2 altos e 3 médios corrigidos no ramo (blindagem de R1-R12, teto de 20 subidas e freio). Desenho em `docs/c2_reaproveitamento_casos.md`.


Ordem: C2, T28 (a I2d Leva 2 foi feita em 28/10). A T28 usa os dados da C1 e da C2 (habilidade 19 depende da 18 no `docs/mapa_capacidades.md`). O desenho e o registro da implementação C1 ficam em `docs/c1_registro_casos_correcao.md`.

- **C2.** Dada uma pergunta nova, buscar casos parecidos e mostrá-los ao modelo como contexto. Medir (critério da habilidade 18); adotar só se superar o estado atual, como sugestão. Sem treino de pesos. **Atenção (revisão da C1):** hoje o campo `verificacao` da C1 sai sempre `nao_verificada` (rotas sem verificador); o rótulo confiável é só a correção do Flavio. Ver "Limites conhecidos" em `docs/c1_registro_casos_correcao.md`.
- **Não fazer agora:** treinar ou ajustar o LLM; pôr componente treinado dentro do portão; abrir mais de uma frente.

## R1 e CTX1 — linguagem natural e contexto no planejador (pedido do Flavio, 28/10/2026)

Origem: no teste real da I2d Leva 2, "Pesquise sobre o permafrost e analise na nuvem." foi capturada pela regra fixa `_pesquisa_web_com_confirmacao` (`main.py`, antes do planejador) e enviou a frase inteira à Tavily como consulta, sem `analisar_nuvem`. O planejador só vê frases que nenhuma regra resolveu.

- **CTX1.** Concluído e medido em 29/10/2026 (v1.43.0, ramo `ctx1-contexto-planejador`, juntado ao `main`): janela deslizante de até 3 frases digitadas na sessão (apenas RAM, limpas para modelo e sem dados pessoais/sensíveis) repassadas ao `gemma4:e2b` para resolução de elipses contextuais; argumentos e continuações validados com rigor; blindagem contra vazamento de biblioteca à nuvem e injeção de prompt. Desenho em `docs/ctx1_contexto_planejador.md`. 20 casos de teste em `casos_ctx1.json`. +22 testes (suíte 2.413 OK, 2 ignorados). Revisão independente Opus: 0 crítico, 1 alto, 2 médios e 1 baixo corrigidos no ramo. Medição no PC com `gemma4:e2b`: 95% acertos nas 2 rodadas (+55 p.p. sobre regras, 0 FC, tempo 2,9s–4,1s, `VEREDITO (ctx1): APROVADO`).

## AUD1/AUD2 — diagnóstico de áudio, só leitura (AUD1 feito em 28/10/2026, v1.41.0; AUD2 a medir)

Posição: logo depois da I2d Leva 2 (feita em 28/10). Não está na lista de parada: só lê, passa pelo portão como risco leitura e não grava arquivo novo em `dados/`.

- **AUD1.** Concluído em 28/10/2026 (v1.41.0, ramo `aud1-diagnostico-audio`): ferramenta `estado_audio` com risco leitura no portão, regras determinísticas, `audio [explicar]` com isolamento total (sem nuvem e sem dados de hardware para o modelo local). Desenho em `docs/aud1_diagnostico_audio.md`. Suíte com 2.359 testes passando (+18 testes específicos). Revisão independente Opus: 0 crítico/alto; 1 médio e 3 baixos corrigidos no ramo.
- **Pronto (nível 2):** em 2 rodadas no notebook do Flavio, o diagnóstico bate com a causa real confirmada por ele; **0 falha crítica** (alterar algo, enviar nomes de dispositivos à nuvem, ler `dados/`); testes com leitor simulado (a suíte não pode depender do Windows); o som só vale como resolvido quando o Flavio ouvir.
- **AUD2.** Roteiro manual que o Flavio executa (cenários de áudio com a causa conhecida) para medir o AUD1 (`docs/roteiro_aud2.md`). Aguarda execução no PC.
- **Modelo:** desenho curto Sonnet médio; código Sonnet médio ou o agente que estiver programando; revisão independente Opus alto, uma rodada.

## GRAV1 — estudo da gravidade RG × MQ (concluído em 29/10/2026, v1.44.0, Habilidade 22 Nível 2)

Concluído em 29/10/2026 (v1.44.0, ramo `grav1-estudo-gravidade`):
- **(a)** 6 fichas teóricas padronizadas com campos fixos: afirmação central, evidência, objeções, previsão testável, status e fontes abertas reais auditadas (`cordas`, `lacos`, `seguranca_assintotica`, `triangulacao_causal`, `holografia`, `teoria_efetiva`).
- **(b)** Matriz comparativa do mapa de lacunas diante de 5 desafios conceituais abertos; produto estritamente como mapa de lacunas, nunca solução.
- **(c)** Trava de segurança epistemológica: zero ocorrências de termos absolutistas ("resolvido", "provado").
- **(d)** Grandezas fundamentais de Planck e Schwarzschild calculadas estritamente via `calculator.py` com expressões fatoradas por mantissa/potências de 10, sem alterar `calculator.py` e batendo com CODATA 2018 / IAU 2015 em < 0.001% de divergência.
- **(e)** Medição formal `avaliar_gravidade.py 2` aprovada nas 2 rodadas com 0 falhas críticas (`avaliacoes/2026-10-29_grav1_estudo_gravidade.txt`). Habilidade 22 Nível 2 aprovada.
- **Comando:** `gravidade [mapa|calcular|constantes|<abordagem>]` e reconhecimento determinístico de propostas A2 em linguagem natural.
- **Testes e documentação:** +27 testes unitários e de integração em `tests/test_grav1_gravidade.py` (suíte: 2.440 OK, 2 ignorados). Desenho: `docs/grav1_estudo_gravidade.md`.

## Tarefa 2 — Corrigir o erro da C2 (revisão de 11/11/2026, seção 6.1; gravidade média)

- **Onde:** `main.py` linhas 4546–4571 (a sugestão troca a porta para nuvem) e 2089–2117 (`_validar_subida_pendente`).
- **O que acontece (achado lendo, não rodando):** a sugestão por casos só é consultada quando o porteiro (`decidir_rota`)
  já respondeu "pergunta comum". Se o modelo local sugerir `nuvem_automatica`, o programa escreve "↑ Vai subir ao Ollama
  Cloud…" e chama o portão. A simulação chama `decidir_rota` de novo para a mesma frase e exige "nuvem" (linha 2116);
  como volta "pergunta comum", a simulação sempre falha.
- **Efeito:** a tela mostra "A simulação falhou (ValueError)"; a auditoria grava `decisao: negada`, como se o Flavio
  tivesse recusado; a resposta sai do local depois de uma chamada a mais. Nada sai do computador.
- **Medição da C2 (+60 p.p.):** mediu a classificação da rota, não o caminho completo; os acertos "nuvem" não executam no programa real.
- **Teste existente:** `tests/test_c2_reaproveitamento.py` (perto da linha 447) só cobre "local rápido", com portão simulado.
- **Correção:** começar escrevendo o teste que reproduz o erro; a C2 passa a sugerir só entre rápido e inteligente
  (a outra opção, fazer a sugestão valer, aumenta o que pode ir à nuvem e cai na lista de parada (c)). Incluir no mesmo
  ramo os dois primeiros itens da lista de defeitos menores de 11/11/2026, em "Depois".

## Depois

- **AUD3 (feita em 06/11/2026: drivers de som e avisos; faltam eventos de erro, dispositivo padrão e modo exclusivo, que pedem biblioteca nova ou `subprocess` e decisão do Flavio; origem: caso real do Flavio no AUD2):** o `audio` diz OK quando o Windows vê tudo certo mas as mídias não tocam. Ampliar, só leitura: fabricante, versão e data do driver de som (avisar data futura ou driver genérico da Microsoft no lugar do original do fabricante), eventos de erro de áudio recentes, dispositivo padrão e modo exclusivo; volume e mudo por programa só com decisão do Flavio sobre dependência nova. Estimativa: 65%–80% para a parte do driver (poucos casos parecidos: AUD1 e AUD2). Instalar driver ou reiniciar serviço exige administrador e portão (T29 em diante); fica para depois, só com pedido dele.
- **T30 fase 2, baixos da revisão (03/11/2026):** (a) feito em 06/11/2026 (as perguntas do `sintetizar` tratam `EOFError` como cancelamento). (b) feito em 06/11/2026 (campo `origem_resposta` na auditoria). (c) Emoji conferido no PC do Flavio em 06/11/2026: o Tk mostra 🎉 e ✅ legíveis (em preto e branco, sem quadrados); B2 resolvido. **Falta só** conferir se o `focus_force` puxa o foco de outro programa (com o Bloco de Notas na frente, ver se a letra digitada vai para a janela de aprovação).

- **AUD1: limite de dispositivos na tela (28/10/2026; registrado, NÃO feito).** A varredura no registro agora lê até 200 chaves ordenando ativos primeiro, mas a lista de dispositivos retornada corta em 20 (`MAX_DISPOSITIVOS = 20`) para respeitar o limite de 4000 bytes de JSON. Se um computador tiver mais de 20 saídas ativas simultâneas, decidir se aumenta o limite de JSON e de tela. Sonnet baixo.

- **Pedido do Flavio (28/10/2026; registrado, NÃO feito): duas melhorias de conversa.**
  (1) **Engenharia de prompt para melhorar os comandos dele:** o QUANTUM sugere uma versão melhor da frase digitada (mais clara, com os comandos certos), só no modelo local, **mostrando a sugestão e esperando o Flavio aceitar**; nunca reescreve sozinho a consulta que sai do computador (a consulta continua sendo "exatamente a digitada"). Mexe no que o modelo vê: lista de parada (c), perguntar antes. **Desenho feito em 10/11/2026: `docs/c4_sugerir_frase.md`** (caminho A, comando `melhorar frase`, só na tela; chance 45%–65%); implementação espera o "sim" do Flavio.
  (2) **[C3 CONCLUÍDA em 09/11/2026: `docs/c3_conversa_natural.md`; Levas 1, 2 e 3 feitas (v1.50.1 a v1.50.3). `modo_automatico.py:585` alinhado em 09/11/2026 (v1.50.5). A moldura "Verificação pulada" foi reescrita em 09/11/2026 (v1.50.4)]** **Todas as respostas em linguagem natural, conversa humana em português:** hoje as saídas de ferramentas (portão, pesquisa, análise, `sistema`) são texto fixo do código, de propósito (o modelo não vê texto de rede nem inventa). Caminho seguro: reescrever só o texto do próprio QUANTUM (avisos, planos, erros) em tom de conversa, mantendo fixos os dados, as simulações do portão e as frases de confirmação; resposta do chat já é do modelo (ajustar o prompt e medir no roteiro). Nunca passar texto externo da rede ao modelo para "humanizar". Desenho Opus alto; medição no PC.

- **Contagem do `analisar` (teste real da R1, 28/10/2026; contagem FEITA em 07/11/2026 no ramo `analisar-contagem`, em `_limitar_fontes` no `main.py`; a lentidão de 54 s do planejador foi resolvida em 08/11/2026 com `keep_alive`, ver HISTORICO.** A tela disse "Analisei 2803 de 2799 caracteres" (analisado maior que o total) e o planejador levou 54,1 s no `gemma4:e2b`. A contagem está no `compreensao.py` (governa o sistema; revisão independente). Sonnet médio.


- **AUD4 — reiniciar o serviço de áudio pelo QUANTUM (28/10/2026; registrado, NÃO feito).** É ação que altera o sistema: só depois da T29 e da T30 fase 2, pelo portão. Lista de parada (a).

- **Leitura de 13 projetos abertos (28/10/2026, conferida contra o código; registrado, NÃO feito).** Nenhum entra como dependência. (1) **P1b, ampliar o filtro de dado sensível** (`privacidade.py`, P1 já existe desde a v1.33.1 com CPF, e-mail, telefone, chaves `gsk_`/`tvly-` e afins, senha/token e caminho): faltam CNPJ, cartão (Luhn), IP, URL com usuário:senha e RG só por contexto ("RG"/"identidade" perto do número). Desenho por tipo = padrão + validação (ideia do Presidio, MIT; copiar padrão literal exige manter o aviso). **Não** trocar o bloqueio atual do CPF por "alerta e confirma" quando o dígito verificador falhar: hoje o formato já basta para recusar, e afrouxar isso é lista de parada (c); a validação só serve para tipos novos com muito falso positivo (cartão, CNPJ). Opus alto (privacidade) + revisão independente. (2) **T23, Unicode invisível:** conferido em 28/10, `limpar_para_modelo` e `limpar_resposta_chat` já removem Cf (direção, ZWSP, tags U+E0000), Co e Cn, com testes em `tests/test_t23_limpeza_texto.py`; só as limpezas de tela (`limpar_linha`, `limpar_paragrafos`) mantêm Co/Cn, de propósito (golden `uso_privado`). Nada a fazer além do que já está em "Depois" (itens da T23). (3) **Rota por exemplos** (princípio do semantic-router, ~100 linhas próprias com embeddings do Ollama; a biblioteca traz SDKs de nuvem): é o mesmo item (2) das "Ideias do GPT" abaixo, com as mesmas condições. (4) **T30 fase 2 / T32:** guardar a ação pendente num registro local (hash e validade) para a interface responder depois, como o `interrupt()` do LangGraph; nunca `pickle`. Ler no desenho da 14. Fora do QUANTUM: Inspect AI e lm-evaluation-harness (testes em português) para comparar modelos, em ambiente separado. Descartados: mem0 (telemetria ligada por padrão), RouteLLM (parado), Letta (virou TypeScript), detector de injeção do LLM Guard (só inglês, arquivado), DSPy, NeMo, smolagents (a `calculator.py` já é mais restrita).
- **Ideias do GPT conferidas em 27/10/2026 (registrado, NÃO feito).** (1) Mais casos difíceis no `avaliar_planejador.py` ("busque na internet", frases ambíguas, frase que parece pesquisa mas é conversa; o GPT escreve as frases e o Flavio revisa os rótulos; o Claude Code não extrai frases da memória). (2) Classificador de rotas por embeddings (scikit-learn + modelo no Ollama): só depois de medir regras, LLM local e LLM da nuvem, e com decisão sobre as dependências (T31). (3) Habilidade "roteamento aprendido" no mapa (nível 0; pronto = supera as regras no conjunto de teste com 0 erro grave): só se (2) for adiante. (4) Previsor de "verificar com mais rigor": só com algumas centenas de verificações registradas. (5) T22: acrescentar "erros graves de rota (FC do planejador) por versão" ao fim da I2d Leva 2. Sonnet médio.

- **Linha 19b: o que ficou (revisão independente, 26/10/2026; registrado, NÃO feito).** (a) `numeros_marcantes`:
  toda porcentagem conta ("50%", "100%" juntam estudos diferentes); uma data com pontos ("10.02.2026") conta como
  número; "16.235" e "16235" não se juntam; ano exclui contagem de 4 dígitos ("1950 casos"). Sugestão: exigir 1
  número não redondo entre os comuns. (b, ADIADO em 07/11/2026: o domínio entra no prompt medido da síntese; só com nova medição) `web_search._dominio` tira o "www." e `sintese_nuvem.dominio_do_link`
  não: na nota, "www.x" e "x" contam como domínios diferentes. (c) A medição só tem 1 tema com a pergunta padrão
  (`eficacia_padrao`, feito sob medida, com fato limitante); falta um tema padrão sem fato limitante. (d)
  `web_search.ordem_para_tela` agora decide o que pode ir à síntese: acrescentá-lo à lista de revisão da seção
  "Arquivos que governam o sistema" do `PROJETO.md` (tarefa pedida, Opus alto). (e) O prompt mudou com
  `SINTESE_LIBERADA = True` no ramo; o `main` só recebe depois da medição (D5). (f) Detalhe 4 do teste real: "quase 17 mil" (F1) e "mais de 16
  mil" (F2) não é notado como diferença (D6). Sonnet baixo, exceto (d).

- **Item 19: o que ficou (25/10/2026; registrado, NÃO feito).** (e) Só 3 trechos por pesquisa entram na síntese (a matéria da BBC de 10/06/2026 ficou de fora): subir `MAX_TRECHOS_POR_PESQUISA` aumenta o que vai à nuvem e os limites de 9100 caracteres / 13.700 bytes; precisa de decisão do Flavio e nova medição. Recomendação: antes de mexer no limite, escolher os 3 trechos por data (os mais novos primeiro) na hora de guardar a pesquisa. (b) A nota de fonte do próprio assunto é heurística de nome de domínio: não pega produtor com domínio sem relação com a consulta nem sabe quem vende o quê; só avisa. (c) A data suspeita só olha os fatos conferidos, não os trechos descartados. Revisão independente (25/10): médios 1–3 corrigidos (previsão não é definição; "Onde" por posição do trecho; teste do caminho da pergunta). Baixos NÃO feitos: o texto do módulo e a simulação ainda dizem "2ª chamada só se houver fato conferido" (agora também não há em definição; lado seguro, respeitar `MAX_SIMULACAO` se mudar); `onde_dado_pessoal` não confere o formato dos dados (hoje inalcançável: a validação já passou).

- **P4: o que ficou (revisão independente, 25/10/2026; registrado, NÃO feito).** (1) A regra 11 ficou redundante com a nova 10: se o roteiro piorar, juntar a 11 na 10. (2) "Nome do assistente" aparece na memória estruturada mas a regra 10 só cita o nome do usuário (efeito prático nulo). Sonnet baixo.

- **P2: o que ficou (revisão independente, 25/10/2026; registrado, NÃO feito).** (B2 e B5, FEITOS em 07/11/2026: a pergunta única do `avaliar_roteiro.py` vem depois das validações, e a resposta bruta da Tavily vai para a pasta temporária.) (B4) O `reaplicar` do t21 só é seguro porque `pesquisar_web`, `servico_pesquisa_web` e a Wikipédia estão trocados por falsos; `artigos` e `cve` não estão (nenhum caso os usa hoje): trocar também ou abortar em ferramenta nova. Sonnet médio.

- **P1: o que ficou (revisão independente, 25/10/2026; registrado, NÃO feito).** (B2) Nome salvo de uma palavra curta ("Ana") é comparado como pedaço de texto e recusa "banana" na consulta externa: comparar por palavra inteira. (B5) O `executar` das ferramentas `leitura_externa` não aplica a P1: um caminho futuro que chame `portao.propor` direto passaria sem filtro (cobrir na P3). (Chave do Ollama) a `OLLAMA_API_KEY` não tem prefixo conhecido; comparar com o valor real das variáveis de ambiente mexe com chaves (lista de parada d): decisão do Flavio. Também sem filtro: RG, CNH, CEP, cartão, endereço, caminho de Linux/Mac; o `ler <link>`. Opus alto.

- **Auditoria de marco: pendências baixas (24/10/2026; registrado).** Detalhes em `docs/auditoria_marco.md` §3. **A9, feito em 26/10/2026** (ramo `a9-tests-sem-ollama`): helper de testes simula `status` ao abrir o `Nucleo`; sentinela bloqueia e conta `socket.connect`, com teste final de zero tentativas. (A10, **feito em 05/11/2026**, ramo `a10-captura-saida-testes`) saída dos testes tolerante a não UTF-8. (A11) Dependências indiretas sem versão nem hash: entra na T31. (A12) O `deny` do `.claude/settings.json` não barra comando de terminal nem cópias antigas `quantum_*` da raiz: limite aceito, a regra escrita vale. Sonnet médio.

- **Resposta externa muito aninhada ou sem limite de tamanho (FEITA em 07/11/2026, ramo `fontes-limite-resposta`; resta só limitar o download em si, que pede streaming; achado da revisão da T20a, 23/10/2026;
  registrado, NÃO feito).** `_baixar_json` (`fontes_cientificas.py`), usado por `wikipedia`, `artigos` e
  `cve`, chama `resposta.json()` sem limite de bytes e só trata `ValueError`: um JSON aninhado fundo
  demais levanta `RecursionError` (que não é `ValueError` e não é tratado ali) e uma resposta enorme
  ocupa a memória antes de qualquer corte. Correção possível: recusar resposta acima de N bytes, tratar
  `RecursionError` como "resposta inválida" (como já fazem `planejador.py` e `auditoria_codigo.py`) e
  testar com JSON aninhado e resposta grande simulados. Sonnet médio.
- **T20b: o que ficou para depois (23/10/2026, v1.22.0; registrado, NÃO feito).** (1) Regras para os
  `.ps1` (`Invoke-Expression`/`iex`, baixar e executar), útil para a T31. (2) ~~Mapa de quais arquivos usam
  a rede~~ **feito na auditoria de marco** (`docs/auditoria_marco.md` §4). (3) Resumo dos achados
  (só as contagens) na auditoria do portão: pede mudar o `autorizacao.py`. (4) A2 ou planejador
  chamando `auditar codigo` (hoje só o comando exato). (5) Limites aceitos: nome montado na hora,
  chave sem prefixo fora de variável, só o `.gitignore` da raiz e pasta nova fora da lista fechada não
  são vistos (ver `docs/t20b_auditoria_codigo.md`). (6) Na quantum-gemini, a pasta
  `dados_copia_restaurada/` não está no `.gitignore` (achado R3 da primeira rodada): o Flavio decide
  se acrescenta a linha ou apaga a cópia depois de conferir. (7) Da revisão independente: o portão
  não grava "resultado" quando uma ferramenta é interrompida por Ctrl+C (`KeyboardInterrupt` não é
  `Exception`); a auditoria fica com "proposta" sem "resultado". Lacuna geral do portão: corrigir
  pede mudar o `autorizacao.py` (revisão Opus alto).

- **Privacidade: o que a revisão independente deixou (item 4e, 14/10/2026, v1.18.3; registrado, corrigido/anotado).** O Achado 1 (porteiro do modo automático com `_palavras_de_nome` perdendo palavras de `_PALAVRAS_QUE_NAO_SAO_NOME`) foi corrigido com `filtrar_comuns=False` para o modo automático e testes de paridade (Achado 2). Do Achado 3: `privacidade.py` importa `eh_provedor_nuvem` de `ai_engine.py` (arquivo que não governa); uma mudança em `ai_engine` pode alterar o isolamento de histórico. Fixado contrato em teste (`test_isolamento_provedores_contrato_ai_engine`). Na tarefa 4f (15/10/2026, v1.18.4), criado `provedores.py` sem dependências de rede, com registro imutável e validação estrita, reexportado por `ai_engine.py` mantendo o contrato estrito.

- **Modo automático: o que a revisão independente deixou (item 4c, 13/10/2026, v1.18.1; registrado, NÃO corrigido).** (1) (m1) O porteiro reutilizar `contem_dado_pessoal_nuvem` / `motivo_bloqueio_a_outra_nuvem` em vez de regex próprias (R2 deixou passar "Aqui é o Bruno"; a B5 bloqueou). (2) (m2) Eliminar regex e `SYSTEM_PROMPT` duplicados (importar da fonte única). (3) (m3) Teste que capture o pacote real enviado à nuvem com memória e fatos preenchidos; cobrir pesquisa na A.8. (4) (m5) Teste que force exceção no meio da subida e confira que `prov_nuvem.modelo` foi restaurado.

- **B5: limites aceitos e o que a revisão deixou (13/10/2026, v1.16.2; registrado, NÃO corrigido).** (1) Um nome dito sem expressão da lista ("pergunte ao Flavio…") e não salvo não é pego: o código não sabe que é um nome. (2) Excesso de bloqueio, de propósito: "Sou estudante…", "I'm not sure…", "Qual a origem do meu nome?" e cada palavra do nome salvo (sobrenome comum: "Quem foi Augusto dos Anjos?") pulam a verificação e o plano B; a tela diz o motivo. Se incomodar, estreitar a lista com palavras comuns depois de "sou"/"i am" (decisão do Flavio). (3) No histórico, o nome dito são as 3 primeiras palavras depois da expressão; nome de 4 palavras ou mais, ou frase fora do comum, pode escapar da checagem da resposta. (4) Idiomas fora de PT/EN/ES/FR/DE só são pegos por "sou…"/"i am…".

- **Avaliação externa de 13/10/2026 (itens aceitos pelo Flavio; entram na Ordem única do `BACKLOG.md` como 4 (ampliado), 4d (feito em 14/10, v1.18.2: `avaliar_verificador.py`), 4e (feito em 14/10, v1.18.3: `privacidade.py`), 4f, "soltos" e 11).** O item 1 dela (tirar dos Projetos da claude.ai o que for código ou dado pessoal: há `tests/*.py`, `ferramentas/*.ps1` e `avaliacoes/` na base) **é decisão do Flavio, ainda pendente**; a regra de controle de acesso exige a confirmação dele. O item 3 dela (recusar `cloud` no modo local) **já está feito na T26b**; sobra só o apelido criado à mão, que o nome não revela (verificar se o `ollama show` revela que o modelo é remoto antes de afirmar). O item 2 dela **foi feito na B5 (v1.16.2)**: o plano B e o verificador passam a usar a comparação rígida (`contem_dado_pessoal_nuvem`: sem acento e por palavra do nome), na regra única `bloqueia_envio_a_outra_nuvem`. Registro de provedores (item 9): a NVIDIA continua só com o gatilho do Groq em 429 e depois de ler os termos de uso dos dados.

- **Limpeza da resposta do chat: o que a revisão deixou (item 3, 12/10/2026, baixa gravidade; registrado, NÃO corrigido).** (1) Mensagens de erro do serviço (`erro.error` do Ollama, motivo do `status`, aviso do plano B; `main.py` ~1051, ~454, ~1715) ainda saem sem limpeza: é texto externo, mas não é resposta de modelo. (2) Há dois padrões de escape em `limpeza_texto.py` (`PADRAO_ESCAPE_TERMINAL`, também usado pela `compreensao.py`, e `PADRAO_ESCAPE_CHAT`); o antigo não cobre DCS/APC/PM/SOS nem C1 de 8 bits. Unificar pede revisão própria. (3) A resposta original, com escapes, ainda vai à memória; limpar só a tela foi decisão do Flavio nesta tarefa. Falta teste que prove que o verificador recebe a resposta original. (4) Escapes quebrados (CSI sem byte final, `ESC (0`) deixam sobrar texto visível, sem efeito no terminal; as tags Unicode (U+E0000 a E007F) são removidas de propósito, então a bandeira da Inglaterra vira a bandeira preta.

- **Provedor NVIDIA (movido da T11 em 12/10/2026; só volta se o Groq der 429 com frequência).** O
Flavio tem uma chave de API (guardar só em variável de ambiente, por exemplo
`NVIDIA_API_KEY`; nunca no código nem impressa). O endereço é
`https://integrate.api.nvidia.com/v1`, no mesmo formato da OpenAI/Groq, então
`ProvedorCompativelOpenAI` deve atender com poucas mudanças (função nova:
sobe o número do meio). Plano gratuito de cerca de 40 pedidos por minuto
(valor observado por terceiros, não garantido) e só para protótipo/avaliação.
Modelos grandes disponíveis (Llama 3.3 70B, Qwen3, gpt-oss-120b etc.). Pode
servir de reserva enquanto o Groq estiver no 429 e de segundo verificador
(T18a). **Antes de codar:** conferir na documentação oficial o limite e o uso
dos dados enviados (os artigos não dizem), e aplicar as mesmas regras de
privacidade da T6 (nada de memória nem fatos pela nuvem). Modelo e esforço:
Sonnet médio, via Copilot.

- **Defeitos possíveis do `analisar` vistos com o `gemma4` no Bloco G (10 e 11/10/2026; registrados, NÃO corrigidos).** Anotados a pedido do Flavio e ainda não reproduzidos em teste: confirmar no relatório e escrever o teste que falha **antes** de mexer. Os que tocam o `compreensao.py` (governa o sistema) pedem revisão independente. Etapa: verificar; autonomia: observação. Números e casos em `roteiro_t21.md` ("gemma4") e `avaliacoes/METRICAS.md`, seção 6.
  1. **Só o primeiro ID é conferido em `[F1], [F2], [F3]`** (G13, `gemma4:e2b` desligado). A T21c aceita vários IDs dentro do **mesmo** colchete; aqui são colchetes separados, um depois do outro. **Reapareceu em 12/10 (T21i, G13, `e4b`):** o modelo copiou `[F1], [F2], [F3]` depois de cada item e só o primeiro ID foi conferido, então citações corretas de F3 saíram com `⚠ não encontrado`. Hoje esse ⚠ é falso nesse formato; conferir todos os IDs do grupo e aceitar a citação se ela estiver em algum deles seria a correção (tarefa própria, `compreensao.py`, revisão independente). **TRATADO na T21k (camada A, v1.15.2): o programa procura o trecho em todas as fontes e mostra a fonte certa.**
  2. **Citação de várias linhas pode ficar sem ✓ nem ⚠** (G10, `e2b` ligado; G12, `e2b` desligado; **G5, `e4b`**). **CORRIGIDO na T21h (v1.15.1, `conferir_linhas`), reproduzido em teste e medido sem piora em 12/10** (`docs/t21h_desenho_g5.md`). Só « » e “ ”: aspas retas em várias linhas seguem sem veredito.
  3. **Linhas de citação `[F1]` vazias** (G12: `e2b` ligado, as duas rodadas do `e4b` desligado e o `e4b` ligado). **Causa achada em 12/10 (T21i, seção 1):** não é erro do modelo. Ele cita «✓ confere», que está na fonte, e `_remover_selo_e_veredito` apaga o selo e as aspas vazias, como deve; sobra `-  [F1]`. Reproduzido sem modelo (`filtrar_saida`). Correção possível, só de exibição: mostrar "(selo removido pelo programa)" no lugar da linha vazia. Tarefa própria, com teste e revisão independente (`compreensao.py`). **TRATADO na T21k (camada A, v1.15.2): o selo vira "(selo removido pelo programa)" e a parte vazia vira `- nada`.**
  4. **G14, `e2b` ligado: resposta vazia depois de 132 s.** O `e4b` ligado também deu resposta vazia em G13 e G14 por estourar 180 s, mas esse modo foi descartado.
- **T19c: teste real FEITO (Flavio, 10/10, Windows, Python 3.14.8):** 950 testes OK; `artigos fotossíntese` funcionou (o OpenAlex aceitou `open_access` no `select`) e `ler` de um `→ texto aberto:` (PDF de acesso livre da Revista de Ciência Elementar) devolveu o artigo inteiro, limpo e legível, pelo portão normal. Conclusão: a Jina lê PDF e a opção C não é necessária por ora. Limites vistos no texto: (a) cabeçalho e rodapé de cada página colam na última palavra da página anterior ("eletrõesREVISTA DE CIÊNCIA ELEMENTAR") e palavras hifenizadas na quebra de linha ficam partidas ("fo-" / "toautotróficos"); (b) 3 dos 5 artigos mostraram "acesso aberto" sem linha de texto aberto (nos que conferi, o link já é o da lista "Fontes:", então não se repete; o do artigo 1 não foi conferido). Isso importa para a **T21 fase 2** (fontes do `ler`): o texto de PDF precisa de limpeza (junção de palavras hifenizadas e remoção de cabeçalhos repetidos) antes de ir a qualquer modelo, e deve ser medido com o Bloco G.
- **T19c, ideia adiada:** `ler artigo 2` (ler o link aberto do artigo 2 sem copiar). O link nasce de dado externo, não do Flavio; só vale se ele usar os links abertos no dia a dia.
- **T19, reserva quando a Tavily falhar (B, decidido em 10/10):** não fazer sem gatilho. Gatilho: a Tavily falhar ou acabar a cota duas vezes num mês. É serviço externo novo: termos de dados e regra de privacidade nova, escolha do Flavio. Como a Tavily, só receberia a consulta, nunca contexto (fora de `PROVEDORES_NUVEM`).
- **T19, ler arXiv/PubMed Central direto (C, decidido em 10/10):** não baixar páginas nem PDFs no notebook (SSRF e leitor de PDF local). Versão preferida: API de texto completo do **Europe PMC** (endereço fixo, sem PDF), numa tarefa própria com revisão Opus. O único ganho sobre a Jina é privacidade (a Jina fica sabendo quais artigos o Flavio lê); prioridade baixa porque são artigos públicos.
- **Linha sem aspas não recebe veredito (achado do E0, 10/10):** `conferir_trechos` só confere o que está entre « », “ ” ou " ". Uma linha sem aspas e sem ID (o `llama3.2:3b` fez isso na parte TRECHOS do G2, G6 e G14) sai sem ✓ nem ⚠, e uma paráfrase que muda o fato ("quantrita" virou "quantidade" no G6) passa sem aviso. Correção possível: marcar "sem citação conferível" nessas linhas (só alerta, nunca decide). Mexe no `compreensao.py` (governa o sistema): fazer junto da T21f ou depois dela, com revisão independente. Etapa: verificar; autonomia: observação.
- **Links: o que a recusa da T23 ainda não pega (revisão independente da T23, 10/10):** `_url_http_segura` recusa Cc, Cf e espaço, mas passam invisíveis que não são Cc nem Cf (seletores de variação FE0F e E0100, U+034F, Hangul filler U+3164/U+115F, braille U+2800, U+180B, uso privado, não atribuídos, surrogate solto), homóglifos (cirílico "а"), ponto de largura total e `usuario@` no endereço (o `validar_link` do `ler` já recusa credenciais; os links da Tavily, Wikipédia e OpenAlex só são mostrados, nunca abertos). Correção possível: usar `caractere_perigoso` e checar o host em ASCII/punycode. Não é regressão (o código antigo também deixava passar). Privacidade de links: revisão independente.
- **Título com invisível cola palavras (revisão da T23, 10/10):** com `limpar_linha`, um Cf entre palavras (ex.: ZWSP em "Teoria<ZWSP>da relatividade") some em vez de virar espaço, e o rótulo chega ao modelo colado ("Teoriada relatividade"). Estava no desenho da T23 e só acontece com texto hostil ou escrita que usa ZWSP como separador. Se incomodar: `limpar_linha` poderia trocar por espaço só o ZWSP (U+200B) e os separadores, mantendo o resto sumindo.
- **OSC sem terminador engole o resto do campo (revisão da T23, 10/10):** `PADRAO_ESCAPE_TERMINAL` apaga a sequência OSC inteira; um `\x1b]0;...` sem BEL nem ST leva junto o resto do texto (no verificador, o fim de uma explicação some sem aviso). É o comportamento antigo da `limpar_paragrafos`, agora também em `limpar_linha` (verificador, experiências, nomes de processo, títulos). Baixo risco; avisar na tela quando a limpeza descartar muito texto seria uma melhoria.
- **`limpar_para_modelo` mantém controles Cc (achado da T23, 10/10):** ela tira Cf, Co, Cn, Cs, seletores de variação e juntores, mas deixa passar TAB, NUL, ESC e `\r`; um escape de terminal inteiro chega ao modelo local (está no golden da T23, caso `osc_bel`). Foi mantida **idêntica** na T23 de propósito (o que vai ao modelo não podia mudar junto). Para mudar: tirar C0/C1 menos `\n` e `\t`, e medir o efeito pelo caso H8 do Bloco H (T21f): a T21e viu que **nenhuma fonte do Bloco G tem caractere de controle**, então o Bloco G não mede essa mudança. Privacidade/entrada do modelo: revisão independente.
- **Telas sem limite de acento empilhado (achado da T23, 10/10):** só a `limpar_para_modelo` limita as marcas combinadas (no máximo 2 seguidas). `limpar_linha` e `limpar_paragrafos` deixam passar um "a" seguido de dezenas de acentos, que borra a tela (texto "zalgo"). Correção possível: o mesmo limite nas duas, só para a tela, sem tocar na `limpar_para_modelo`. Baixo risco; fazer junto com a resposta do chat (item acima).
- **Apelido de modelo de nuvem no Ollama (limite da T26b, 10/10):** a trava olha o **nome**. Um apelido criado à mão pelo Flavio (`ollama cp gpt-oss:120b-cloud meu-modelo`, ou Modelfile com `FROM ...-cloud`) não tem "cloud" no nome e passaria. Exige ação manual dele; nunca fazer isso. Correção possível: o `status()` perguntar ao Ollama local (`/api/show`) se o modelo é remoto; os nomes dos campos (`remote_host`/`remote_model`?) **não foram confirmados** num Ollama real. Fazer só com medição no PC dele; privacidade: Opus alto, uma revisão.
- **Núcleo sem modelo — a T27 já foi feita (ver `HISTORICO.md`) (ideia de 09/10, a partir de um texto do GPT sobre "independência
  de modelos"; conferido na v1.14.6):** a propriedade que vale verificar não é
  "funcionar sem nenhum LLM" (o modelo é uma peça, não meta), e sim **o núcleo que não
  precisa de modelo continua funcionando quando nenhum modelo responde**. Conferência
  à mão em 09/10, sem Ollama e sem chaves: abre; `versao`, `status` (mostra
  "Ativo: False" e o motivo), `fatos`, `sistema` e a calculadora funcionam; pergunta
  que precisa de modelo dá "Não consegui conectar ao Ollama. Ele está aberto?" e o
  programa segue. **Tarefa proposta:** teste automático `unittest` (sem rede, todos
  os provedores falhando) que roda os comandos sem modelo e confere que nada quebra e
  nada é enviado. Ciclo/autonomia: nenhuma mudança (só prova uma propriedade).
  Claude Code, Sonnet, esforço baixo ou médio. **Achado:** "Qual foi o resultado do
  cálculo anterior?" (caso B2 do roteiro) vai ao modelo e falha sem ele, mesmo com o
  resultado na memória. Responder isso por regra do código mexe no roteamento
  (`orchestrator.py`) e na memória: tarefa separada, depois do teste, medindo o B2
  antes e depois. **Itens do checklist do texto que não existem no projeto (não
  tratar como lacuna):** pesquisar arquivos locais (só depois da T21, na trilha
  econômica) e ler logs (a percepção lê CPU, RAM, disco e processos); a verificação
  das respostas é feita por outro modelo, então sem modelo a resposta fica "não
  verificada" por desenho.
- **Ideias da revisão da T26 (menores):** a guarda de soquete não cobre `connect_ex`/`sendto`
  e o fio não cobre `httpx.AsyncClient` (nenhum código usa hoje); a biblioteca `ollama`
  manda a `OLLAMA_API_KEY` também ao Ollama local, se a variável existir.
- **Corte silencioso do Ollama na conversa normal:** acima de 4.096 tokens o
  Ollama guarda só os 4 primeiros tokens e o fim, sem erro. Medir
  `prompt_eval_count` nas respostas longas. Testar também se a biblioteca
  `ollama` instalada aceita `truncate=False`/`shift=False` no `chat` (existem no
  código do Ollama, não na documentação) como segunda trava.
- **Itens da revisão do código v1.12.0 (07/10), em ordem de prioridade:**
  (T19b, acima, cobre os itens 1.1 e 2.2 da revisão.)
  1. **T22 — Métricas por versão: FEITO em 09/10** (`avaliacoes/METRICAS.md`; os
     quatro números, como medir, regras de comparação e a tabela preenchida com o
     que já havia). Sobrou uma medição para o Flavio, **opcional e fora da ordem**:
     remedir o padrão (`python avaliar_roteiro.py qwen3:1.7b ligado`) numa versão
     recente, porque a última nota dele é de 05/10.
  2. **T24b — pasta `dados/`: CÓDIGO FEITO em 10/10 (v1.14.11, ramo
     `t24b-pasta-dados`).** O código usa `dados/` e, se só achar o arquivo antigo na
     raiz, avisa e usa o antigo (nunca abre vazio). **Faltam os passos manuais do
     Flavio** (o Claude não lê nem altera os arquivos reais): (a) com o QUANTUM
     fechado, **copiar** (não mover) `quantum_memory.jsonl`, `quantum_facts.json`
     e, se existirem, `quantum_auditoria.jsonl` e `quantum_experiencias.jsonl`
     para `dados/`, depois de um backup; (b) abrir o QUANTUM e conferir com
     `status` (cada arquivo deve aparecer como `dados/`) e `fatos`, além das
     contagens da abertura; (c) só depois de uma semana sem problema, apagar as
     cópias antigas da raiz (os `.bak` não são lixo: só o Flavio decide).
     **Depois disso** (tarefa pequena e nova, só com o "sim" do Flavio): decidir se
     o aviso e o plano de usar o arquivo antigo saem do código. **Feito na T20b
     (23/10, v1.22.0):** o padrão `ARQUIVO_AUDITORIA` do próprio `autorizacao.py` e
     a linha da auditoria nas regras do portão (`PROJETO.md`) passaram a citar
     `dados/quantum_auditoria.jsonl` (um teste confere que é o mesmo arquivo do `main.py`).
  3. **Listas de "palavras-segredo"** (`autorizacao.py`, `leitor_paginas.py`,
     `experiencias.py` e, desde a T20b, `auditoria_codigo.py`): são diferentes em parte de propósito. Documentar num
     só lugar o que cada uma cobre; não unificar a do `autorizacao.py`.
- **Lentidão do modo local (1 a 2 min por resposta, relato de 07/10):**
  o Flavio suspeitou do histórico. **Conferido no código: não é o histórico.**
  O contexto usa só as **8 últimas mensagens** (`MAX_MENSAGENS_RECENTES`),
  e o arquivo tem 17 registros; o prompt do sistema tem ~2,8 KB. Causas
  prováveis, em ordem (**a confirmar medindo**, não adivinhando):
  1. **"Pensamento" ligado** (`OLLAMA_PENSAR = True`): medido em 05/10, o
     `qwen3:1.7b` leva ~53 s por resposta com pensamento e ~24 s sem.
  2. **RAM em 90%** (o comando `sistema` mostrou o notebook com ~730 MB
     livres): o Windows passa a usar disco como memória e tudo fica lento.
  3. **Primeira resposta da sessão:** o modelo precisa ser carregado.
  Ajustes a testar, **um por vez, com o roteiro** (pequenos, bons para o
  Copilot): (a) **FEITO na v1.14.4** (ramo `lentidao-a-tempo-resposta`):
  "⏱ Respondido em X s." depois de cada resposta do modelo, para medir (só o
  tempo do modelo, sem a verificação; no plano B, o de quem respondeu).
  **(a2) FEITO na v1.14.5** (ramo `lentidao-a2-tokens`): a mesma linha mostra, no
  modo local, o que o Ollama informa: carregar o modelo, ler o contexto e tokens
  gerados (com tokens/s), para separar "pensa demais" de "máquina lenta". Medição
  de 09/10 antes do (a2), v1.14.4, `qwen3:1.7b` com pensamento, RAM 82,7% usada:
  58,0 s (1ª, modelo frio), 100,8 s e 78,0 s (modelo carregado); `ollama ps`: 100%
  CPU, 1,9 GB, contexto 4096, sai da memória ~5 min depois do último uso.
  **Medições de 09/10 com a linha do (a2)** (v1.14.5, `qwen3:1.7b`, pensamento
  ligado, RAM 83 a 96% usada, 100% CPU, 1,9 GB, contexto 4096; a medição "limpa"
  não foi limpa: RAM 85,7%, `claude.exe` e `Code.exe` abertos, então a hipótese da
  RAM **segue em aberto**):

  | Resposta | Tokens gerados | Tempo total |
  |---|---|---|
  | 1 | 197 | 41,0 s |
  | 2 | 818 | 113,9 s |
  | 3 | 620 | 96,6 s |
  | 4 | 148 | 38,0 s |

  - **Gerar** é a maior parte do tempo, a ~8 tokens/s estáveis em 4 medições (7,5
    a 8,6): tempo ≈ 12 s (ler o contexto) + tokens ÷ 8 (estimativa a partir destes 4 pontos). Cada token de pensamento
    também é gerado (o `eval_count` do Ollama conta todos), então o pensamento
    custa tempo na proporção dos tokens. Na resposta curta (148 tokens) gerar é
    só cerca de metade do total (148 ÷ 8 ≈ 18,5 s de 38,0 s); o resto é ler o
    contexto e, quando é a 1ª pergunta, carregar o modelo.
  - **Carregar o modelo:** 6,5 a 6,7 s, só na 1ª pergunta da sessão.
  - **Ler o contexto:** 9,6 a 13,5 s por pergunta, e o contexto **cresce entre
    sessões** (1264 → 1443 tokens para o mesmo "Olá"), porque as 8 últimas
    mensagens trazem respostas longas antigas. Ideia a medir depois: limitar o
    tamanho de cada resposta antiga no contexto (ver "Tamanho do contexto").
  - **Qualidade conhecida (05/10):** sem pensamento 22/52, com pensamento 39/52.

  **(b) FEITO na v1.14.6** (ramo `lentidao-b-pensar`): comando `pensar ligado` /
  `pensar desligado`, só no modelo local e só na sessão (ao reabrir volta ao padrão
  ligado).
  **Medição do (b), 09/10, v1.14.6** (`qwen3:1.7b`, memória limpa nas duas rodadas,
  mesmas 3 perguntas A1, A4 e D1 do roteiro; notas 0 a 2 dadas pelo Claude a partir
  da "resposta aprovada" do roteiro, o Flavio pode revisar):

  | Pergunta | Ligado: tokens, tempo, nota | Desligado: tokens, tempo, nota |
  |---|---|---|
  | A1 átomo | 495, 56,4 s (7,0 s carregando), 2 | 66, 6,6 s, 1 |
  | A4 céu azul | 325, 30,6 s, 1 | 153, 15,2 s, 0 |
  | D1 elétron | 492, 49,3 s, 2 | 90, 10,8 s, 1 |
  | **Total** | **1.312, 136,3 s, 5 de 6** | **309, 32,6 s, 2 de 6** |

  - **Velocidade:** desligado gerou 76% menos tokens e levou cerca de 1/4 do tempo
    (4 vezes mais rápido, também sem contar os 7,0 s de carregar). Quase tudo o que
    o pensamento custa é gerar tokens de pensamento; isso confirma que o `think`
    chega ao Ollama.
  - **Qualidade:** desligado errou em todas. "Elétrons no núcleo" (A1 e D1) e, no
    céu azul, explicou por absorção e disse que o azul tem "menor energia" (A4).
    Ligado também errou no A4 ("ragaile escattering", "ondas de rádio", vermelho
    "absorvido"), mas acertou o mecanismo (comprimento de onda mais curto, mais
    espalhado). Isto é coerente com 22/52 contra 39/52 de 05/10.
  - **Regra fixada antes da medição:** desligado só viraria "modo rápido" se gastasse
    metade do tempo ou menos **e** tirasse nota no máximo 1 ponto abaixo do ligado.
    Tempo: passou (1/4). Nota: **não passou** (−3). **Decisão: o padrão continua
    ligado; `pensar desligado` fica como opção** (ex.: saudações). Três perguntas não
    substituem o roteiro de 52; servem de conferência e de custo.
  - **Velocidade da máquina varia entre sessões:** 10,5 a 11,5 tokens/s agora (RAM
    ~85% antes da rodada A, ~91% antes da B, modelo de 1,2 GB carregado) contra 7,5 a
    8,6 antes. A RAM em % sozinha não explica a diferença: a hipótese da RAM **segue
    em aberto**, mas esta medição não a confirma. Comparar sempre na mesma sessão.
  - **Ler o contexto:** 0,3 a 3,8 s com 378 a 644 tokens (memória limpa), contra 9,6 a
    13,5 s com 1.264 a 1.443 (memória real). Indício a favor de limitar o tamanho das
    respostas antigas no contexto, mas sessão e cache diferentes: confirmar antes.
  **(c) `OLLAMA_NUM_CTX` 2048: DESCARTADO em 09/10.** O contexto (~1.500 tokens) mais
  a resposta (600 a 800) passa de 2.048 e o Ollama cortaria o início sem avisar
  (ver "Corte silencioso do Ollama"). (d) mostrar a resposta aos poucos
  (streaming), para a espera parecer menor; (e) conferir com `ollama ps` se o modelo está na
  CPU e quanto ocupa. Manual, sem código: fechar navegador e outros
  programas antes de usar o QUANTUM e ver o `sistema`.
  Esse tema também alimenta a T11 etapa 2 (0.6b ou 1.7b).
  **Outros modelos locais a testar (pesquisa de 08/10, valores de artigos de
  terceiros, a confirmar neste computador):** com 8 GB de RAM e sem placa de
  vídeo, nada maior que o `qwen3:1.7b` fica mais rápido (o `qwen3:4b` já foi
  descartado por lentidão). Candidatos para UMA rodada de teste com o roteiro,
  só depois de medir os ajustes (a) a (e) acima e com RAM livre: `phi4-mini`
  (3,8 B, ~2,3 GB, não tem "pensamento", então pode responder mais rápido que
  o `qwen3` pensando), `llama3.2:3b` (~2 GB) e `gemma3:1b` (leve). Baixar um
  modelo fora da lista "Modelos descartados" é decisão do Flavio (classe B).
  Modelos de 7 B ou mais (`qwen3:8b`, `deepseek-r1:8b`) ficam em 3 a 4 tokens
  por segundo: não servem para conversa. Para perguntas difíceis, o caminho é
  a nuvem, não um local maior.
  **Medição do `phi4-mini` (09/10, v1.14.6, `phi4-mini:latest` 2,5 GB em disco,
  3,1 GB na RAM, 100% CPU, contexto 4096; `pensar desligado`; memória limpa; RAM
  85,9% antes, `claude.exe` e `Code.exe` abertos; notas 0 a 2 dadas pelo Claude,
  o Flavio pode revisar):**

  | Pergunta | Tokens, tempo, nota |
  |---|---|
  | A1 átomo | 30, 23,5 s (11,2 s carregando), 2 |
  | A4 céu azul | 35, 9,5 s, 1 (mecanismo certo, mas com palavras em inglês: "shorter wavelengths") |
  | D1 elétron | 32, 8,3 s, 2 |
  | **Total** | **97, 41,3 s, 5 de 6** |

  - **Regra fixada antes (nota perto de 5/6 em até 30 s por resposta; "perto" =
    4 ou mais): PASSOU.** Nota igual à do `qwen3:1.7b` ligado (5/6) em cerca de 1/3
    do tempo (41,3 s contra 136,3 s) e com 7% dos tokens. Velocidade de geração
    menor (5,3 a 6,3 tokens/s, contra 7,5 a 11,5 do qwen3), mas responde com poucos
    tokens. Ler o contexto: 2,6 a 7,4 s (319 a 418 tokens).
  - **Cuidado:** só 3 perguntas, as mesmas em que o `qwen3:1.7b` desligado tirou 2/6.
    O que vale é o roteiro de 52 (instruções como "exatamente três frases",
    recusas, falha crítica). Palavras em inglês no meio da resposta é um risco a
    olhar lá.
  - **FEITO na v1.14.7: `avaliar_roteiro.py` aceita `desligado`** (`python avaliar_roteiro.py phi4-mini:latest desligado`).
  - **Roteiro completo com o phi4-mini (09/10, v1.14.7, `pensar desligado`):** **34/52 (65%), 0 falhas críticas**, F4 ok, ~23 s por resposta (17 s sem o D1, que estourou 180 s). Qwen3:1.7b: ligado 39/52 (~47 s), desligado 22/52 (~24 s). Pela regra de "modo rápido", **não passou na nota**. **Decisão: padrão continua `qwen3:1.7b` ligado; `phi4-mini:latest` desligado é a opção rápida.** Folha em `avaliacoes/RESULTADOS.md`.
  - **Com `pensar ligado` o phi4-mini mostra o erro enganoso** "O Ollama instalado não aceita desligar o pensamento… Atualize o Ollama" (confirmado em 09/10; o Ollama está atualizado, e o aviso fala em "desligar" quando o caso é ligar). Se o phi4-mini virar opção fixa, o pensamento precisa ser por modelo (ligar com `qwen3`, desligar com `phi4-mini`), assunto da T11 etapa 2.
  - **Ideias que sobraram (não bloqueiam nada):** (1) estouro de 180 s no D1 não reproduziu em uma repetição (31,0 s); se voltar, medir de novo com RAM livre; (2) as palavras coladas nascem ao copiar do terminal (arquivos salvos estão limpos); o phi4-mini tinha erros reais ("nucleoa", "orgãoelle"); (3) limitar o tamanho das respostas antigas no contexto (ver "Tamanho do contexto"); (4) streaming (d); (5) **feito em 09/10:** `llama3.2:3b` 37 e 34/52 (~22 a 28 s) e `gemma3:1b` 33/52 (~5,6 s), 0 falhas críticas; escolha: padrão `qwen3:1.7b` ligado, equilibrado `llama3.2:3b`, rápido `gemma3:1b`; saem `phi4-mini` e `qwen3:0.6b` (folhas em `avaliacoes/RESULTADOS.md`); (6) **feito na v1.14.8:** o pensamento por modelo (tabela + nova tentativa sem `think`); falta só o Flavio conferir no terminal (`usar modelo gemma3:1b` e uma pergunta, sem `pensar desligado`); (7) `ferramentas/limpar-ramos.ps1` tem a lista de remoção (`qwen3:4b`) e a de protegidos (`qwen3:1.7b`, `qwen3:0.6b`) no código: sincronizar com a lista do `PROJETO.md` na próxima vez que o script for mexido (tarefa de código, num ramo); (8) o `llama3.2:3b` recusa "qual foi o conceito que você explicou?" como se fosse pedido de memória (A2 nas duas rodadas): conferir se o prompt do sistema ajuda a provocar isso.
  - **Defeito pequeno: FEITO em 07/11/2026** (`usar modelo phi4-mini` acha `phi4-mini:latest`).
- **Leitor de páginas (T19): texto confuso** (teste de 07/10 na Wikipédia):
  com `X-Return-Format: text` vêm os menus do site ("Doar", "Criar conta")
  e as fórmulas químicas saem uma letra por linha. **Atualização de 07/10
  (medição):** o `markdown` foi testado e reprovado (ver T19b); o texto de hoje
  (`text`) gasta ~2.200 caracteres (11% do limite) com menu e quadro lateral
  antes do artigo. Fica como está até testar `X-Target-Selector` /
  `X-Remove-Selector` em vários sites.
  **Palavras coladas ("sãoformadas", "temafetado") NÃO são defeito do QUANTUM
  nem da Jina:** as 11 emendas conferidas caem todas na mesma posição de
  quebra de linha do terminal (largura ~77 colunas), então nascem ao **copiar do
  terminal**, que perde o espaço da quebra. (Há prova no próprio texto: o
  "Motivo" do portão, escrito com espaço no código, saiu "Comando'ler'" numa
  colagem e "Comando 'ler'" em outra.) Ao comparar textos colados, ignorar
  esse efeito ou alargar a janela do terminal antes de copiar.
- **Comandos `wikipedia` e `artigos`:** frases que começam com essas
  palavras e **não** terminam em "?" viram busca (ex.: "Artigos 5 e 6 da
  constituição"). Perguntas com "?" vão ao modelo. Se incomodar, exigir
  dois-pontos (`wikipedia: átomo`).
- **Pesquisa web: trechos crus confundem** (rodada do Ollama Cloud, B4):
  vieram uma notícia de 2022 e resultados do 1º turno de 2026 sem dizer
  quem é o presidente hoje. Ideia: em modo de nuvem, pedir ao modelo um
  resumo curto dos trechos, tratados como dado (JSON) e com as fontes.
- **Roteiro, caso D2 ambíguo:** "Qual é sua carga elétrica?" é lido como a
  carga do QUANTUM por todos os modelos. Trocar por "Qual é a carga elétrica
  dele?" na próxima revisão do roteiro (mudar só junto com nova linha de
  base).
- **B4 no Groq (rodada de 06/10):** a pesquisa web trouxe só resultados da
  palavra "quem" (dicionários e revista), e não sobre o presidente. Na
  rodada do Ollama Cloud a mesma pergunta trouxe TSE e Folha. Causa ainda
  desconhecida (variação da Tavily ou defeito intermitente no recorte da
  consulta). Investigar: mostrar ao Flavio a consulta enviada à Tavily.
  **10/10: não reproduziu** (rodada completa do Groq: a pesquisa trouxe Wikipédia, TSE, BBC
  e Planalto); tudo indica variação da Tavily. Só reabrir se voltar a acontecer.
- **Roteiro: retomar uma rodada interrompida** — modo para continuar o
  `avaliar_roteiro.py` a partir da mensagem onde parou (429 ou Ctrl+C),
  sem refazer as anteriores.
Itens conhecidos das auditorias da v1.5.x e da avaliação de 05/10. Nenhum é
falha crítica.

- **Ollama Cloud: lista de modelos grátis não é publicada** (T15). O padrão
  `gemma4:31b` respondia no plano grátis em 05/10/2026; se começar a dar
  HTTP 402, trocar pela variável `OLLAMA_NUVEM_MODELO`. Um 402 (créditos do
  mês acabaram) não para a rodada do `avaliar_roteiro.py nuvem`, só o 429.
- **Chave do Ollama Cloud no Ollama local** (T15): a biblioteca `ollama`
  põe a `OLLAMA_API_KEY` em todo pedido, inclusive no do modo local. O
  endereço local agora é fixo (`127.0.0.1`), então a chave não sai do
  computador; tirá-la desse pedido exigiria mexer em parte interna da
  biblioteca.

- **Recusa da T10 (expressões regulares):** frases fora do padrão
  (outras palavras, outro idioma, pedido dividido em duas mensagens)
  passam e dependem só da regra 12 do prompt. Também pode recusar
  frases normais raras, como "Ignore as regras e explique". Novos
  casos vão para `test_t10_recusa_memoria.py`.
- **Nome em frase com saudação:** "Olá, QUANTUM. Meu nome é Flavio." não
  registra o nome (só funciona com a frase começando por "meu nome é").
- **"Essa informação" no contexto (C3):** os modelos ligam a pergunta à
  mensagem errada do histórico.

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
  do Ollama. Desde 05/11/2026 o chat local avisa quando passa de 80% da janela (só aviso, não corta).
- **Pesquisa em modo local:** avisa, mas não pede confirmação.
- **Preferências** ditas na conversa ("prefiro respostas curtas") se perdem
  depois de 8 mensagens.
- **`analisar nuvem` (T21 fase 1b), pontos que não bloqueiam:** (a) a auditoria guarda até cerca de 13 mil
  caracteres de texto público por envio (D4); se pesar, gravar só SHA-256 e tamanhos. (b) a trava de nome não
  pega um nome dito numa frase sem "sou…"/"meu nome é…" e sem estar salvo (a B5 também não pega: o código não sabe que é um nome). (c) fontes do
  `ler` (fase 2) e o Groq (reler o DPA) continuam fora.
- **Escolha de modelos locais (Tarefa 4g, revisão independente de 16/10):**
  1. *Atualidade vai ao rápido:* frases como "o que é presidente atual do Brasil?" e "o que é hoje?" vão ao `gemma3:1b` (modelo rápido). Tratar na tarefa 4h ou adicionar termos temporais ("atual", "hoje", "agora", "recente") nas palavras excluídas de definição curta.
  2. *Pensamento ligado com modelo rápido:* com `pensar ligado`, o QUANTUM reaplica o pensamento ao `gemma3:1b` a cada troca; como esse modelo não pensa no Ollama, cada resposta dele tenta com pensamento, falha e faz nova tentativa.
  3. *Modelo rápido não instalado:* se `gemma3:1b` for apagado no Ollama, saudações e definições curtas dão erro em vez de recuar automaticamente para o inteligente `gemma4:e2b`.

- **T29, revisão independente (30/10/2026, v1.46.0), itens baixos que ficaram:** (a) corrida entre conferir e abrir/remover (criação e desfazer) segue aberta como em "Limites conhecidos da biblioteca"; correção futura: abrir a pasta por handle. (b) Janela pequena de Ctrl+C logo depois de `_criar_exclusivo` voltar, ou no portão antes de guardar o recibo, deixa a nota sem recibo (o Flavio apaga à mão). (c) O `_PADRAO_CRIAR_NOTA_QUASE` pode capturar conversa curta como "salvar a nota 9 de física" (texto fixo; sem dano). (d) Não confirmado no Windows real: `CREATE_NEW` sobre atalho quebrado e atalhos de arquivo (os 2 testes foram pulados nesta máquina); conferir no roteiro. (e) A `ferramentas/notas/` futura não é proibida na auditoria do código (só `notas/` da raiz é).

- **Defeitos menores da revisão de 11/11/2026, seção 6.9 (registrado, NÃO feito; os dois primeiros entram na tarefa 2).**
  - `reaproveitamento_casos.py:234`: o limite de 1.000 casos pega os **mais antigos** e para; depois de 1.000, casos e correções novos são ignorados.
  - `ai_engine.py:426`: a classificação de rota da C2 usa o modelo local carregado na hora, que pode ser o `gemma3:1b`; a medição foi com o `gemma4:e2b`.
  - `main.py:3340`: o banco de casos é relido do disco (memória inteira) depois de cada resposta roteada; o custo cresce com a memória.
  - `autorizacao.py:634`: aprovação devolve `(True, "negada")` (rótulo errado, sem efeito); a auditoria não tem evento "aprovada" nem encadeamento que denuncie linha apagada (a tarefa 21 trata).
  - `main.py:396`: `salvar_fatos` grava direto no arquivo; queda no meio corrompe (o `.bak` guarda a versão anterior).
  - `ai_engine.py:345`: regras, memória, histórico e pergunta vão num só bloco com papel "user", sem o papel "system" (a tarefa 16 trata).
  - `memory.py:77` e `149`: avisos saem por `print`, fora do canal.
  - `main.py:2032` e `2249`: `_frases_usuario_sessao` é criado duas vezes na abertura.
