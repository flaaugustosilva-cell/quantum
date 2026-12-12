# Unificação QUANTUM + Universidade Pessoal — auditoria e proposta (12/12/2026)

Somente documentação. Nada foi juntado, apagado, migrado ou publicado. Nenhuma permissão mudou.

Estado de referência:
- `main` do QUANTUM: `a368455`.
- 02.1: `09472b2`, parada, aguardando validação.
- Ramo do Codex: `universidade-android` = `335425d` (base `a368455`).
- App público: `main` = `6c8e672`. PR 12: cabeça `7f0a7fa`, ainda não juntado no `main` público.

Ciclo e autonomia: esta proposta afeta **perceber** (contexto da aula), **compreender/agir** (respostas do botão Q) e **aprender** (memória pedagógica). O nível de autonomia continua sendo **0–1** (consultiva/propositiva). O botão Q não executa ação nenhuma no PC.

---

## 1. Diagnóstico da unificação

### O que o Codex fez (commit `335425d`, 87 arquivos, +15.970 linhas)

| Parte | O que é | Avaliação |
|---|---|---|
| `universidade/` | Cópia do app público em `6113692` (antes do botão Q público e do PR 12). A pasta `dados/` virou `conteudo/`. Os geradores com subprocesso (`build.py`, `build_caderno.py`) ficaram de fora. | Boa ideia renomear: o QUANTUM proíbe ler qualquer pasta `dados/`. Mas a cópia **já nasceu desatualizada** (ver 2). |
| `universidade/assistente.html` + `portatil.py` | Um botão Q próprio, embutido numa página única `QUANTUM-Estudos.html`, para abrir no Chrome do Android. | Funciona (testado por você). Porém é **um segundo botão Q**, diferente do `app/consulta.js` publicado em `6c8e672`. |
| `.devcontainer/` + `celular.sh` + `CELULAR.md` | Codespaces com Ollama e Gemma 3 1B, sem chaves e sem nuvem. | Viável para programar. Fraco como "IA do celular" (ver 1.4). |
| `auditoria_codigo.py` + teste T20b | A auditoria passa a ler `universidade/` (.py/.md/.ps1). Também bloqueia `universidade/notas` e `node_modules`. | Correto, mas é **arquivo que governa o sistema**: o hash foi trocado no manifesto sem a sua frase e sem revisão independente. |
| `percepcao.py` | Trata o `RuntimeError("GetExtendedTcpTable failed")` do Windows restrito. | Correção real e bem delimitada (outro erro continua subindo). |
| `tests/test_universidade_android.py` | 3 testes. | OK. |

### Verificações que rodei

| Verificação | Resultado |
|---|---|
| Suíte Python no ramo `335425d` | **3.103 testes, OK** (23 pulados). `testes_minimos` continua 3.100. |
| Testes de unidade do app (`node --test`), em `universidade/` | **29/29 passam**. |
| Testes de navegador (Playwright), em `universidade/` | **21/21 passam**. |
| Reprodutibilidade: `fonte/build_app.py` gera o mesmo `index.html`? | **Não.** O `index.html` guardado está defasado das fontes (hashes `?v=` e um comentário diferentes). O CI antigo do app recusaria isso. |
| Junção simulada com a 02.1 (`09472b2` + `335425d`) | Só **1 conflito**: `manifesto_governanca.json` (hashes e `testes_minimos`). É mecânico. |
| Algo do QUANTUM no repositório público? | **Não.** Busca por "quantum", "codespaces" e "github.dev" em `6c8e672`: nada. |
| Diferença `universidade/` × público `6113692` | Só o renome `dados/`→`conteudo/` e pequenos textos. Faltam `app/consulta.js` (6c8e672) e `app/backup.js` (PR 12). Sobra `assistente.html`. |

### Compatibilidade

- **Com a 02.1:** compatível. O ramo não toca em `porta_acao.py`, `main.py` nem `envios_reserva.py`. A junção exige só refazer os hashes do manifesto.
- **Com o PR 12 (backup e restauração):** ainda não está na cópia privada. O PR 12 muda `nucleo.js`, `migracoes.js` e `universidade.js` nos mesmos lugares que a cópia renomeou. Trazer depois dá conflito de caminho (`dados/`→`conteudo/`), mas não de lógica.
- **Windows:** a mudança do `percepcao.py` ajuda. O resto (pasta `universidade/` com HTML/JS) não roda no Windows pelo QUANTUM. A validação no Windows continua sendo o verificador `.ps1`, com a sua frase.
- **Android:** o app publicado (PWA, `6c8e672`) já tem o botão Q e funciona offline pelo service worker. A página portátil é um **segundo lugar** onde o progresso fica gravado (ver problema P3).

### 1.4 Codespaces: viabilidade e custos

- A conta gratuita inclui 120 horas-núcleo e 15 GB-mês por mês ([GitHub Docs](https://docs.github.com/en/billing/concepts/product-billing/github-codespaces)).
  - A menor máquina tem 2 núcleos, então isso dá **cerca de 60 horas reais por mês**.
  - Sem cartão cadastrado, o uso é bloqueado quando a cota acaba. Não há cobrança surpresa.
- Para **programar pelo celular**, é viável. O `github.dev` (só editar) nem gasta cota.
- Como **IA do botão Q**, é ruim:
  - liga em minutos, não em segundos;
  - roda um modelo de 1B em CPU de 2 núcleos (lento e fraco em português, como o `qwen3:0.6b` já mostrou);
  - não conversa com o botão Q;
  - gasta cota.
- **Privacidade:** com `python main.py` no Codespace, memória, fatos e auditoria do QUANTUM passam a ficar num disco do GitHub, não no seu PC. Isso fere a regra "dados sensíveis não saem da máquina". Recomendo usar o Codespace só para programar, nunca com dados pessoais.

---

## 2. Problemas encontrados

| # | Gravidade | Problema | Correção proposta |
|---|---|---|---|
| P1 | Alta | **Duas cópias da Universidade já divergem.** A pública tem botão Q (`consulta.js`) e PR 12 (backup). A privada tem `assistente.html` e o renome `conteudo/`. Sem regra de fonte única, isso piora a cada mudança. | Fonte única com espelho e depois corte (seção 3.10). |
| P2 | Alta | **Arquivo que governa o sistema mudou sem o processo.** `auditoria_codigo.py` e o hash no manifesto mudaram sem frase, sem revisão independente e sem verificador. O Codex não tem `AGENTS.md` (o arquivo de regras que ele lê), então não viu o `CLAUDE.md`. | Criar `AGENTS.md` apontando para as mesmas regras (arquivo governado). Revisar e revalidar essa mudança no pacote U1. |
| P3 | Média | **Dois lugares de progresso no celular.** A página `QUANTUM-Estudos.html` (arquivo aberto no Chrome) e o app publicado guardam o progresso em armazenamentos separados. O próprio `CELULAR.md` avisa disso. Risco de perder ou sobrepor estudos. | No celular, usar só o app publicado (já offline e com botão Q). A página portátil fica como emergência, com aviso, ou sai. |
| P4 | Média | `index.html` versionado não bate com o que as fontes geram. | Regenerar no U1 e pôr o teste de reprodutibilidade no CI privado. |
| P5 | Média | Os testes do app não rodam em lugar nenhum no repositório privado. O `universidade/.github/workflows` é ignorado, porque o GitHub só lê `.github/` da raiz. | CI privado (seção 6). |
| P6 | Média | `assistente.html` tem links para o repositório privado (`github.dev/.../quantum`, `CELULAR.md`). Não expõe código, mas revela nome e estrutura se essa página for publicada ou enviada. | Botão Q único (`consulta.js`), sem links privados. Teste de vazamento antes de publicar. |
| P7 | Baixa | `.devcontainer` usa `ollama/ollama:latest` sem versão fixa (cadeia de suprimento). A variável `OLLAMA_NO_CLOUD` não foi conferida na documentação do Ollama. | Fixar a imagem por digest e conferir a variável antes de adotar. |
| P8 | Baixa | `testes_minimos` não subiu (3.100 → deveria ir a 3.103). O HISTORICO tem um item sem número de versão. | Ajustar no U1. |
| P9 | Info | A regra antiga "nunca modificar o repositório da Universidade a partir do QUANTUM" foi substituída pela sua decisão de unificar. Continua valendo: **nada privado no público**. | Registrado na memória do projeto. |

---

## 3. Arquitetura recomendada

```
                 ┌──────────────── PC (Windows) ────────────────┐
                 │ NÚCLEO COGNITIVO (Python, inalterado)         │
                 │ compreensão · memória pessoal (dados/) ·      │
                 │ planejamento · verificação · aprendizagem     │
                 │ portão + porta de ação (02.1) + guardião (02.2)│
                 └───────────▲───────────────────────────────────┘
                             │ contrato quantum-up (futuro, 04.x)
┌──────────── Celular / navegador ────────────┐      ┌──── Nuvem (opcional) ────┐
│ MÓDULO UNIVERSIDADE (PWA estática)           │      │ PONTE PRIVADA (proxy)     │
│  · conteúdo + IDs permanentes Mxx.Uyy        │ HTTPS│ guarda a chave em segredo │
│  · módulo IDIOMAS (pronúncia, escrita, Libras)│─────►│ token por aparelho        │
│  · memória pedagógica (up_* + backup PR 12)  │      │ limite de uso, sem log    │
│  · BOTÃO Q: um só componente, motores trocáveis│     │ de conteúdo → Groq (ZDR)  │
│    1) busca local (já existe)                │      └───────────────────────────┘
│    2) IA na nuvem pela ponte (Q1)            │
│    3) modelo no próprio aparelho (Q2)        │
│    4) QUANTUM do PC (04.x)                   │
└──────────────────────────────────────────────┘
```

**3.1 Núcleo cognitivo.** Fica como está, no PC. A unificação não muda nenhum arquivo do núcleo, exceto a correção do `percepcao.py`.

**3.2 Módulo Universidade.** Pasta `universidade/` no repositório privado. App web estático, sem dependências em execução. IDs `Mxx.Uyy` permanentes e migrações testadas.

**3.3 Módulo de idiomas.** Hoje já está dentro da Universidade (`idiomas-base.html`, `pronuncia.js`, `escrita.js`, `libras.js`). Fica como submódulo `universidade/app/idiomas/` com conteúdo próprio. Ganha pasta separada só quando crescer. O botão Q recebe nele um "modo idiomas" (corrigir frase, explicar gramática).

**3.4 Memória.** Duas memórias que **não se misturam sozinhas**:
- **Pessoal**: QUANTUM, `dados/` no PC. Nunca sai.
- **Pedagógica**: no aparelho (`up_*`, com o backup do PR 12).

A passagem da pedagógica para o PC só acontece por exportação feita por você (arquivo de backup / contrato quantum-up). A memória do botão Q (histórico da conversa) começa **só na sessão**. Guardá-la é uma decisão futura sua.

**3.5 Assistente flutuante.** Um único componente (`app/consulta.js`, o público, que já usa shadow DOM e tem testes). O `assistente.html` é aposentado. Interface interna única:
- `responder({texto, aula, trechoSelecionado, historico}) → {resposta, motor, enviado}`.
- Cada motor declara se usa rede e o que envia.

**3.6 Comunicação multimodal (futuro).**
- Voz: começa pela Web Speech API do próprio navegador.
- Áudio para texto: depois, pelo Whisper da Groq, com consentimento.
- Imagens e documentos: depois da Q1, com limite de tamanho e prévia do que sai.

**3.7 Integração entre dispositivos.** O celular nunca executa ação no PC. O PC só recebe pedidos pelo contrato quantum-up, e o portão/guardião decidem. A parada imediata continua independente de qualquer troca.

**3.8 Autorizações.**
- O app nunca aprova ação do QUANTUM.
- Envio à nuvem: consentimento por conversa, com a tela mostrando exatamente o que sai (pergunta + trecho da aula).
- As respostas e o progresso do estudante só saem quando você marca.
- A ponte aceita só tokens de aparelhos seus, revogáveis, com teto diário.

**3.9 Offline.** Funciona sem internet:
- o service worker (já existe);
- a busca local (já existe);
- depois, o motor 3 (modelo no aparelho).

Sem rede, o botão Q diz que está no modo local. Nunca finge.

**3.10 Fonte única e publicação segura**, em duas fases para não quebrar nada:
- **Fase espelho (agora → U1):** o público continua sendo a fonte do app. Um script do QUANTUM importa um commit fixo do público para `universidade/`, aplicando o renome `dados/`→`conteudo/`. Ninguém edita `universidade/` à mão. Divergência = teste falhando.
- **Fase corte (U2, com sua autorização):** o privado vira a fonte. Um job do GitHub Actions no privado:
  1. monta o pacote público a partir de uma **lista permitida** de caminhos;
  2. roda os testes do app;
  3. roda um **teste de vazamento**: nenhum `.py` do núcleo, nenhuma menção ao repositório privado, padrões de chave/token/e-mail, tamanho máximo;
  4. abre um PR no repositório público.

  O público vira só "saída de build". Isso exige uma **chave de implantação** com escrita só no público, o que é uma mudança de permissão e **decisão sua**.

**3.11 Atualizações automáticas e reversíveis.**
- Cada publicação recebe uma tag (`up-AAAA.MM.DD-n`). Reverter = republicar a tag anterior.
- O service worker já é "rede primeiro".
- Mudança de esquema só com backup automático antes (o PR 12 dá a base).

---

## 4. Cronograma unificado

Duas trilhas paralelas, porque o celular não depende do guardião: ele nunca age no PC.

| Ordem | Pacote | Trilha | Depende de | Quem decide | Chance |
|---|---|---|---|---|---|
| 0 | Esta auditoria | — | — | — | feito |
| 1 | **Validar e juntar a 02.1** (`09472b2`) | PC | — | você (frase + "pode juntar") | — |
| 2 | **U1 — Unificação segura (espelho)** | Celular | 1 | aprovar o pacote | 70–85% |
| 3 | **Q1 — IA generativa no botão Q pela ponte privada** | Celular | 2 + decisões Q1 | você cria as contas | 60–80% |
| 4 | 02.2 — guardião (pacotes 02.2-0 a 02.2f; D9 pendente) | PC | 1 | já aprovado (D1–D8) | 50–70% |
| 5 | U2 — corte da fonte única + publicação automática | Celular | 2, 3 | você (chave de implantação) | 65–80% |
| 6 | 04.2 / 04.5 no celular: documentos e voz pelo botão Q | Celular | 3 | consentimento de envio | 50–70% |
| 7 | Q2 — modelo no próprio aparelho (offline) | Celular | 3 | — | 30–50% |
| 8 | 02.3 / 02.4 (isolamento real, categorias) | PC | 4 | Windows: você | — |
| 9 | 04.0 / 04.1 no PC: botão Q conversando com o QUANTUM local (extensão + native messaging) | Ambas | 4, 5 | Windows: você | 50–70% |
| 10 | 03 multidispositivo, 04.6 memória pedagógica sincronizada, 05–07 | — | — | — | — |

As estimativas são julgamento calibrado, não estatística. O histórico tem poucos casos parecidos (o app web tem 3 PRs; a ponte de nuvem não tem precedente no projeto), por isso as faixas são largas. Nada do trabalho do guardião foi descartado: ele continua sendo o caminho para qualquer ação no PC.

---

## 5. Melhor solução de IA generativa no Android

Critérios: qualidade em português, custo, privacidade, sem chave no app público, independência do notebook.

| Opção | Qualidade PT | Custo | Privacidade | Offline | Problemas |
|---|---|---|---|---|---|
| A. **Ponte privada (Cloudflare Workers, grátis) → Groq** (`gpt-oss-120b` / `qwen3.8-27b`) | **Boa** | R$ 0 dentro do limite gratuito (Groq ~1.000 pedidos/dia e 200 mil tokens/dia por modelo; Workers grátis) | A pergunta e o trecho vão à Groq, que já está com Retenção Zero ativada por você | Não | Duas contas novas (uma é a Groq, que você já tem); novo destino de rede |
| B. Chave da Groq colada no próprio celular (sem ponte) | Boa | R$ 0 | **Ruim**: o `localStorage` de `flaaugustosilva-cell.github.io` é compartilhado por todos os seus sites do GitHub Pages; a chave não tem escopo nem teto | Não | Rejeitada |
| C. Modelo no navegador (WebLLM / MediaPipe, Gemma 3 1B ~529 MB) | Fraca | R$ 0 | **Ótima** (nada sai) | **Sim** | Download grande; precisa de WebGPU; o 1B erra ciência e português |
| D. Gemini Nano no Chrome (Prompt API) | Média | R$ 0 | Ótima | Sim | **Não existe no Chrome para Android** ([Chrome Docs](https://developer.chrome.com/docs/ai/prompt-api)) |
| E. Codespaces + Ollama | Fraca | Cota (~60 h/mês) | Dados no GitHub | Não | Lento para abrir, não integra ao botão |
| F. Workers AI da Cloudflare (sem Groq) | Média | 10 mil "neurons"/dia grátis ([Cloudflare](https://developers.cloudflare.com/workers-ai/platform/pricing/)) | Fica na Cloudflare | Não | Bom **plano B** da ponte, se a Groq falhar |

**Recomendação: A agora (Q1), com F como plano B automático e C como modo offline depois (Q2).**

Como funciona a Q1:
- O botão Q ganha o motor "IA". Na primeira vez, você cola no celular um **token de aparelho**: não é a chave da Groq, é uma senha curta da ponte, revogável.
- Cada conversa mostra o que vai sair. O padrão envia só a pergunta, o trecho selecionado e a aula atual (conteúdo público). Suas respostas e seu progresso só vão se você marcar.
- A ponte, um código pequeno no repositório **privado** (`ponte/`):
  - guarda a chave da Groq como segredo;
  - aceita só os modelos da lista;
  - tem teto diário;
  - responde só ao domínio do app;
  - não grava o conteúdo das conversas.
- Ela dá continuidade da conversa (histórico da sessão no aparelho), explicações adaptadas (o prompt recebe o nível declarado e a aula) e interpretação de texto selecionado. Funciona sem o notebook.
- Depois: áudio (Whisper na Groq) e imagens/documentos (04.2–04.5), cada um com a mesma regra de prévia e consentimento.

O que **você** precisa fazer na Q1 (não posso fazer por você): criar a conta gratuita da Cloudflare e gerar uma chave nova da Groq só para a ponte. Eu escrevo o código, os testes e o passo a passo, e você cola a chave no painel da Cloudflare. Ela nunca passa pelo chat nem pelo repositório.

---

## 6. Estratégia para automatizar o desenvolvimento

1. **CI no repositório privado** (GitHub Actions, dentro da cota gratuita de minutos). Em cada envio roda:
   - a suíte Python hermética;
   - os testes do app (node + Playwright);
   - a reprodutibilidade do `index.html`;
   - o teste de vazamento.

   Você deixa de ser o único jeito de saber se algo quebrou.
2. **Regras iguais para todos os agentes.** Criar `AGENTS.md` (lido pelo Codex), apontando para o `CLAUDE.md`/`PROJETO.md`, e registrá-lo no manifesto. Regra nova: **um agente por ramo**. Ramo de outro agente só se revisa.
3. **Pacotes agrupados.** Cada pacote junta tarefas da mesma área e termina com:
   - um relatório curto;
   - no máximo **um cartão de decisão**, só com itens da lista de parada (custo, permissão, serviço novo, arquivo que governa o sistema, dados).
4. **O que continua só com você:** a frase dos arquivos que governam o sistema; mudanças no Windows; criar contas e colar chaves; publicar no repositório público (até você dar autorização permanente para publicações que passem em todos os testes); validação no celular (roteiro de 3 minutos por pacote).
5. **Correções de rotina** (teste quebrado por texto, `index.html` defasado, hash de manifesto de arquivo não governado): o agente corrige e junta sozinho, pela autorização permanente de 25/10, quando a suíte e o CI passam.

---

## 7. Próximo pacote de implementação: **U1 — Unificação segura (espelho)**

Objetivo: uma só Universidade dentro do QUANTUM, igual à pública, testada, sem nada privado vazando e sem mudar o que você usa no celular.

Escopo (ramo novo a partir do `main` **depois** da 02.1; o `universidade-android` fica preservado):
1. Trazer o trabalho do Codex (`335425d`), resolvendo o manifesto.
2. Script `ferramentas/espelhar_universidade.py` (sem subprocesso). Ele importa um commit fixo do público, aplica o renome `dados/`→`conteudo/` e grava a origem em `universidade/ORIGEM.txt`.
3. Atualizar o espelho até o `main` público (`6c8e672`, botão Q). Ao PR 12, só quando você o juntar lá.
4. Botão Q único: `consulta.js`. Aposentar `assistente.html` e retirar os links privados. A página portátil passa a avisar que o progresso fica separado, ou sai (P3).
5. Regenerar o `index.html` (P4) e ajustar `testes_minimos` (P8).
6. `AGENTS.md` + revisão independente do `auditoria_codigo.py` (P2).
7. CI privado + teste de vazamento (P5/P6).
8. Fixar a imagem do `.devcontainer` (P7).

Fora do escopo: IA generativa, publicar no público, juntar PR 12, Windows.

Critérios de pronto:
- suíte Python, testes do app e reprodutibilidade passando;
- teste de vazamento passando;
- revisão independente sem achado alto;
- verificador com a sua frase.

Chance: 70–85%. Base: os 50 testes do app e os 3.103 do QUANTUM já passam no ramo do Codex, e o trabalho é quase todo mecânico. Poucos casos parecidos no histórico, por isso a faixa é larga. O risco principal é o conflito de caminhos ao trazer o PR 12.

Em paralelo, sem código: desenho curto da **Q1** (ponte, token, prévia do envio, limites) para você aprovar junto.
