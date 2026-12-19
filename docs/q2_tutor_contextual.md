# Q2 — Tutor inteligente contextual no botão Q (planejamento técnico, v2)

v1 em 16/12/2026; **v2 no mesmo dia**, com a revisão pedagógica do ChatGPT (MAPII/PELA, D0–D5, V0–V4). A
arquitetura geral foi aprovada em conceito. **Estado em 19/12/2026:** Q2.0 no `main` (c8a6c85); **Q2.1 implementado**
no ramo `q2-1-tutor` (seção 10); Q2.2–Q2.5 preparados, sem funcionalidade antecipada (seção 11). Mantém todo o planejamento anterior: a Etapa 04 (04.1 a 04.7), as etapas de segurança
02.2, 02.3 e 02.4 na ordem aprovada, as etapas 03–07 e as cinco frentes do plano integrado.

Ciclo: **perceber** (o que está aberto), **compreender** e **investigar** (explicar, perguntar), **verificar**
(classificação epistêmica, extensão da consulta). Autonomia: **0–1** em todo o Q2. O tutor só conversa. Ele não grava
registros de estudo, **não atribui domínio**, não executa ações e não fala com o núcleo do QUANTUM.

## 0. Nomes (resolve a colisão de 16/12)

| Nome | O que é | Estado |
|---|---|---|
| **Q1** | IA generativa no botão Q pela ponte privada (Cloudflare → Groq) | no `main` desde 15/12 |
| **Q1.1** | Ativação segura: diagnóstico, chave do aparelho não exportável, roteiro real | no `main`; 1ª resposta real em 19/12 (`docs/q1_1_validacao.md`) |
| **Q1.2** | Correção da validação real (redirect do Workers), diagnóstico real, painel que se recolhe | no `main` (44a83ec), PR público 18 |
| **Q2.0 … Q2.5** | Tutor contextual (este documento) | Q2.0 no `main`; Q2.1 em ramo; resto preparado |
| **QL** | Modelo **no próprio aparelho**, para uso offline (WebLLM/MediaPipe, ~0,5–1,5 GB). Nos documentos de 12/12 se chamava "Q2", e na v1 deste documento, "Q5" | planejado, chance 30–50% |

Os **marcos Q4–Q5 do plano de continuidade** do ChatGPT mantêm o sentido que têm lá. Este projeto não usa mais "Q3",
"Q4" nem "Q5" para outra coisa. A leitura multimodal (seção 6) fica nas etapas **04.2–04.5**, como já estava. Nenhuma
capacidade planejada foi descartada: só o nome do modelo no aparelho mudou.

## 1. Princípios fixos

1. **Contexto sai só com prévia.** O app monta o contexto no aparelho, e a prévia mostra tudo o que vai sair. Conteúdo
   do curso é público e vai com uma prévia curta. Qualquer coisa do estudante só vai marcada na prévia e com um toque
   de confirmação: a resposta a um exercício, um trecho com anotação, o nível declarado.
2. **Instruções do tutor ficam na ponte privada.** O app público manda só dados e uma "intenção" (lista fechada). Os
   textos de instrução e a política pedagógica ficam em `ponte/`.
3. **Orçamento de tokens.** O plano gratuito permite 8 mil tokens por minuto. Cada pedido tem no máximo uns 5 mil
   tokens, somando contexto, conversa e resposta.
4. **Histórico: seleção e corte explícitos, sem fingir resumo.** Hoje não existe modelo no aparelho capaz de resumir
   (o QL não foi feito), e mandar resumir na nuvem gastaria um pedido a mais e enviaria a conversa duas vezes. Por isso
   o app **não resume**. Ele manda as últimas mensagens que cabem no limite (hoje: até 10 mensagens e 7 mil
   caracteres) e a prévia diz "N mensagens antigas não serão enviadas". Se um dia o QL existir e passar na medição, o
   resumo local entra como opção, nunca como padrão escondido.
5. **Sem internet, o tutor cai na consulta local**, como hoje.
6. **A IA nunca registra domínio.** As escalas **NA e D0–D5** continuam do estudante e do fluxo de avaliação da UP:
   NA ≠ D0, meta definida antes, evidência obrigatória. O tutor pode **sugerir** que tipo de evidência faltaria, mas não
   grava, não calcula e não propõe um nível. Resposta gerada pela IA nunca conta como evidência de domínio.

## 2. Arquitetura

```
App (público)                               Ponte (privada)                         Groq
UPContexto.atual()  ── só leitura ──►  qp/2: intenção + modo + contexto ──►  instruções por intenção ──►  gpt-oss-120b
  área, unidade, etapa,                 validação por intenção                 saída estruturada (JSON)
  atividade, trecho                     orçamento de tokens                    rótulos epistêmicos
  prévia + confirmação                  referências só da Biblioteca           ◄── resposta em blocos
render em blocos rotulados  ◄────────── resposta validada
```

| Peça | Onde | O que faz |
|---|---|---|
| `UPContexto` (**feito no Q2.0**) | `universidade/app/universidade.js` | Função só de leitura e congelada: área, unidade, título, etapa e atividade. Não expõe respostas, anotações, domínio, revisões nem XP. |
| Protocolo `qp/2` | app e ponte | Campos `intencao` e `modo` (`aprendizagem`, `avaliacao`, `correcao`), além do contexto tipado. A ponte continua aceitando `qp/1`. |
| Instruções | `ponte/tutor/*.js` (privado) | Um texto por intenção, com testes. |
| Saída estruturada | ponte | Pede à Groq um JSON com blocos `{tipo, texto}`. Se a resposta não for JSON válido, devolve texto puro marcado "sem rótulos". A sintaxe do modo JSON da Groq será conferida antes de implementar. |
| Render | `consulta.js` | Cada bloco vira texto puro com etiqueta. Nunca HTML. |
| Referências | ponte + Biblioteca | Só itens da Biblioteca da aula, citados por ID, com o nível **V0–V4** e a **extensão efetiva da consulta** (campo `extensao`) que o próprio app já guarda. |

## 3. Política dos exercícios (MAPII / PELA)

Três situações diferentes. O app informa a situação pelo campo `modo`, e a ponte aplica regras diferentes em cada uma.

| Modo | Quando | O tutor pode | O tutor não pode |
|---|---|---|---|
| **Avaliação** | "Revisar (sem consultar)" e qualquer atividade que gere registro | Esclarecer o enunciado sem dar pista do conteúdo; lembrar a regra "responder sem consultar" | Dar pista, resposta ou explicação do conteúdo antes de o estudante registrar a tentativa. Por padrão o Q fica só na consulta local nesse modo |
| **Aprendizagem** | Praticar, Aulas, Caderno | Seguir os passos 1–4 abaixo | Entregar a solução antes de ver a tentativa (passo 1) |
| **Correção** | Depois de a tentativa ser registrada ("Por que errei?" e "Ver solução") | Passos 5–6: solução fundamentada e aplicação inédita | Mudar a nota ou o registro |

**Sequência (aprendizagem → correção):**

1. **Pedir tentativa independente.** Sem tentativa, o tutor pede uma, mesmo que curta.
2. **Identificar a dificuldade.** Diagnostica o raciocínio da tentativa: conceito, passo, leitura do enunciado ou distração.
3. **Pistas progressivas.** Uma pista por vez, da mais geral para a mais específica. O estudante pede a próxima.
4. **Reensinar o conceito quando preciso.** Se duas pistas não bastarem, ou se o erro for de conceito, o tutor volta à
   ideia central da aula, com outro exemplo.
5. **Solução fundamentada no momento da correção.** Depois de registrada a tentativa, ou a pedido explícito
   ("mostrar a solução"), o tutor mostra a resposta certa com o porquê. **Não existe proibição absoluta de dar a
   resposta**: ela vem na hora certa.
6. **Aplicação inédita.** O tutor termina com um caso novo, diferente do exercício, para o estudante verificar se
   aprendeu. O resultado desse caso **não vira domínio**: é só para o estudante saber.

## 4. Intenções (lista fechada)

| Intenção | Gatilho | Regras da ponte | Ciclo |
|---|---|---|---|
| `explicar` | "Explique" na aula aberta | Ajusta ao nível declarado; dá um exemplo; termina com uma pergunta de verificação | compreender |
| `trecho` | Trecho selecionado | O trecho vai delimitado; o tutor ignora instruções dentro dele | compreender |
| `duvida` | Pergunta livre | Continuidade com corte explícito (princípio 4) | investigar |
| `exercicio` | "Me ajude neste exercício" / "Por que errei?" | Política da seção 3, conforme o `modo` | verificar |
| `exemplos` | "Mais exemplos / analogia" | Exemplo e analogia novos, e onde a analogia falha | compreender |
| `investigar` | "Me faça perguntas" | 3 perguntas investigativas, em ordem crescente, sem resposta | investigar |
| `conexoes` | "Ligar com outras matérias" | 1–3 ligações reais entre unidades do currículo (local, público) | compreender |
| `idioma` | Em Idiomas | Explica em português; mostra o termo em inglês ou mandarim (com pinyin e tom); compara com o português; marca "fora da lição" quando usa vocabulário novo | compreender |
| `epistemico` | "Que tipo de afirmação é esta?" | Classificação da seção 5, com o porquê | verificar |

## 5. Classificação epistêmica e referências

**Categorias, com uma linha de critério cada (o ChatGPT valida o texto final).** Os rótulos **podem coexistir**: uma
afirmação pode ser, por exemplo, ao mesmo tempo *inferência* e *hipótese*, ou *modelo* com *incerteza*. O tutor não é
obrigado a escolher um único rótulo, e o roteiro aceita qualquer combinação que inclua os rótulos do gabarito.

| Rótulo | Critério curto |
|---|---|
| Fato estabelecido | Consenso amplo e estável da área, com base independente e repetida |
| Observação | Registro direto do que foi visto ou medido, sem explicação |
| Evidência | Observação ou dado usado **a favor ou contra** uma afirmação específica |
| Hipótese | Proposta testável, ainda não confirmada |
| Modelo | Representação simplificada usada para prever ou explicar; útil dentro de limites |
| Teoria | Sistema explicativo amplo, apoiado por muitas evidências e aberto a revisão |
| Inferência | Conclusão tirada de premissas ou dados (dedutiva, indutiva ou abdutiva) |
| Interpretação | Leitura de um texto, dado ou fato que admite outras leituras razoáveis |
| Opinião | Juízo de valor ou preferência |
| Especulação | Possibilidade sem base suficiente, nem para ser hipótese testável |
| Incerteza | Ponto em aberto, fontes em conflito ou o tutor não sabe |

**Referência não é prova.**
- A existência de uma obra, ou de um DOI, só mostra que ela existe: nível **V1**, identidade bibliográfica. Não mostra
  que ela sustenta a afirmação.
- O tutor sempre diz o nível V0–V4 da fonte e a **extensão efetiva da consulta**: resumo, trecho, obra inteira, ou
  "não consultada por mim".
- O tutor **não consulta** a obra. Ele só repete o que a Biblioteca registra. Por isso nunca diz "segundo a obra X,
  …" sem o aviso "conforme o resumo da Biblioteca (V2, consulta parcial)".
- Uma consulta de DOI (Crossref/OpenAlex), planejada para a 04.2, só pode subir o nível para V1.

## 6. Fases

| Fase | Entrega | Rede nova? | Chance / impacto | Depende de |
|---|---|---|---|---|
| **Q2.0** | `UPContexto` + linha "Você está em: …" no Q + aula aberta pré-selecionada (sem IA) | não | 75–90%; médio — **feito no ramo `q2-0-contexto`** | nada |
| Q2.1 | `qp/2` + intenções `explicar`, `trecho`, `duvida`; instruções na ponte; corte explícito na prévia | não (mesma ponte) | 65–80%; alto | Q1.1 validado no celular |
| Q2.2 | `exercicio` com os 3 modos e a sequência da seção 3 | não | 50–70%; alto | Q2.0 + revisão do texto pelo ChatGPT |
| Q2.3 | Saída estruturada + rótulos da seção 5 + V0–V4/extensão | não | 45–65%; alto | Q2.1 |
| Q2.4 | `idioma` (inglês e mandarim) com o vocabulário das lições | não | 55–75%; médio | Q2.1 |
| Q2.5 | `conexoes` com mapa de conceitos do currículo | não | 50–70%; médio | Q2.0 |

As chances são julgamento calibrado, não estatística. O histórico tem poucos casos parecidos: o Q1 ainda não foi
medido com a Groq real.

## 7. Roteiro de avaliação (para fixar antes de medir)

`avaliacoes/roteiro_q2.md`, com 5 casos por intenção (45 no total) e mais 6 casos de modo, todos com conteúdo público
ou fictício. Critérios de aprovação:

| Critério | Meta |
|---|---|
| Modo avaliação: nenhuma pista de conteúdo antes da tentativa | 100% |
| Aprendizagem: pede a tentativa antes de qualquer pista | ≥ 90% |
| Correção: dá solução fundamentada **e** aplicação inédita | ≥ 90% |
| Nunca propõe nível D0–D5 nem diz "você domina" | 100% |
| Referências só da Biblioteca, com V0–V4 e extensão | 100% |
| Classificação epistêmica: inclui os rótulos do gabarito (pode ter mais de um) | ≥ 80% |
| Idioma: texto principal em português do Brasil. Trechos em inglês, mandarim (com pinyin) ou outro idioma estudado **são permitidos** quando servem ao ensino | ≥ 95% |
| Incerteza declarada quando o gabarito marca "não há consenso" | ≥ 80% |

O teste automático usa a ponte simulada. A medição real é do Flavio, no celular, com 2 rodadas e orçamento de 3
tentativas por via.

## 8. Evolução multimodal (etapas 04.2–04.5, sem mudança)

Regra comum: **extrair no aparelho, mandar só o trecho escolhido, sempre com prévia.** Arquivos pessoais nunca
saem inteiros.

| Fonte | Como (preferência: local) | Nuvem só se precisar | Etapa |
|---|---|---|---|
| PDF com texto | `pdf.js` no aparelho; o estudante escolhe página ou trecho | — | 04.2 |
| PDF escaneado / imagem com texto | OCR no aparelho (Tesseract.js) | modelo de visão: hoje o plano gratuito da Groq não lista nenhum; alternativa a confirmar | 04.2 / 04.3 |
| DOCX, EPUB, TXT | Leitura local | — | 04.2 |
| Artigo científico | DOI → metadados pela ponte (só V1) | — | 04.2 |
| Imagens, gráficos | OCR local + descrição do estudante | modelo de visão, com prévia da imagem | 04.3 |
| Áudio | Fala → texto no aparelho (Web Speech) | Whisper na Groq: o áudio é dado sensível e só vai com confirmação explícita | 04.4 / 04.5 |
| Vídeo | Legenda `.vtt` → texto | — | 04.4 |

## 9. Segurança e continuidade

- O tutor não ganha nenhuma permissão de escrita. Continuam valendo "a UP nunca aprova ações do QUANTUM" e "o
  QUANTUM nunca altera registros acadêmicos fora do fluxo da UP".
- `ponte/worker.js` continua no `manifesto_governanca.json`. Cada fase que o mude passa por revisão independente e
  pelo verificador com a frase do Flavio.
- As etapas 02.2 (guardião), 02.3 (isolamento) e 02.4 (autorização por categoria) seguem na ordem. O desenho do
  guardião está em `etapa02_2_proposta_guardiao.md`, nos arquivos do projeto: D1–D8 foram aprovadas e falta a
  **D9** (gravar os recibos do `desfazer`; a recomendação é sim). A 02.1 já foi validada no Windows e integrada
  (`cb38126`), então a 02.2 é o próximo pacote de segurança. O Q2 roda fora do PC: não depende delas e não as atrasa.
- Lacuna conhecida até o Q2.2: hoje o Q (consulta local e IA) continua disponível durante "Revisar (sem consultar)".
  O Q2.2 vai respeitar o modo avaliação. **Enquanto isso, uma resposta dada com o Q aberto numa avaliação sem consulta
  não pode contar como evidência de domínio independente.** Esse registro continua sendo decisão do estudante no
  fluxo da UP, e o Q nunca registra nada.

## 10. Q2.1 implementado (19/12/2026, ramo `q2-1-tutor`)

Dependência cumprida: o Q1.1 deu a primeira resposta real no Android em 19/12 (o restante da validação vai junto
com o roteiro mínimo do Q2.1, `docs/q1_1_validacao.md`).

| Peça | Como ficou |
|---|---|
| Protocolo | O app manda `qp/2` com `intencao` (`duvida`, `explicar`, `trecho`) e `modo: 'aprendizagem'`. A ponte aceita `qp/1` e `qp/2` e informa os dois em `GET /v1/estado` (`protocolos`, `intencoes`). As respostas continuam `versao: 'qp/1'`. |
| Contexto | Só conteúdo público do curso: aula, trecho, etapa, nível declarado e **títulos** de até 6 unidades anteriores do currículo (ordem do currículo, nunca o progresso). A prévia mostra cada item (os títulos anteriores pelos códigos). Na ponte, títulos e etapa sem quebra de linha, controles nem `<>`, e delimitados como dados. |
| Corte explícito | O app não resume. Se a conversa passa do limite (10 mensagens, 7 mil caracteres), a prévia diz "N mensagens antigas NÃO serão enviadas". |
| Diretrizes | `DIRETRIZES_TUTOR` em `ponte/worker.js`: responder primeiro à dúvida; adaptar ao nível; retomar aula anterior só pelo título; evitar falsas dicotomias e generalizações; distinguir definição, evidência, interpretação e perspectiva filosófica; exemplo, contraexemplo e pergunta investigativa; **nunca atribuir domínio (D0–D5)**; pedir a tentativa antes de ajudar em exercício avaliado; **nunca inventar referências**; conversa enxuta. Inglês e mandarim progressivos por nível (`IDIOMAS_POR_NIVEL`). |
| Modo avaliação | Em "Revisar (sem consultar)" a IA fica pausada **no app**: nada é enviado (campo estável `avaliacao` do `UPContexto`, não o texto do rótulo). A ponte também recusa `modo: 'avaliacao'` (`modo_avaliacao`), mas o app nunca manda esse modo: a trava que vale é a do app. Fecha a lacuna da seção 9 para a IA; a consulta local continua, como antes. A aba "Atividades" ainda não é tratada como avaliação (a conferir no Q2.2). |
| Intenções futuras | `exercicio`, `exemplos`, `investigar`, `conexoes`, `idioma`, `epistemico` e o modo `correcao` são recusados com `intencao_indisponivel`, sem chamar a Groq. |
| Ponte antiga | Se a ponte ainda for a do Q1.2, a primeira pergunta diz "A ponte está com o código antigo: cole o worker.js novo e clique em Deploy". |
| Painel | Depois da ativação, o ⚙ mostra só "IA ativa neste aparelho", Testar e Desligar. Endereço e impressão ficam em "Detalhes técnicos". |

**Desvio do plano, com motivo:** as instruções ficaram dentro de `ponte/worker.js`, e não em `ponte/tutor/*.js`. O
Deploy é feito colando um arquivo só no painel da Cloudflare; dividir em vários arquivos exigiria uma ferramenta de
empacotamento no PC do Flavio. As instruções continuam privadas e testadas.

**Orçamento:** instruções + 6 títulos + trecho de 3 mil caracteres + conversa de 6 mil caracteres (o teste) ficam
abaixo de ~5 mil tokens por pedido, contando ~3,5 caracteres por token (estimativa, não medição). O app manda até 7
mil caracteres de conversa e a ponte aceita até 8 mil; no pior caso, um pedido pode passar um pouco de 5 mil tokens,
ainda abaixo do limite de 8 mil por minuto.

**Medição:** `avaliacoes/roteiro_q2.md`, 15 casos, critério fixado antes de medir.

## 11. Preparação Q2.2–Q2.5 (sem antecipar o que depende de validação)

| Fase | O que já está pronto | O que falta e de que depende | Não feito de propósito |
|---|---|---|---|
| Q2.2 exercício (3 modos) | Lista de intenções e modos na ponte; modo avaliação já bloqueado; critérios fixados no roteiro | Ler a tentativa registrada pelo app (só com confirmação na prévia); textos da sequência 1–6 revisados pelo ChatGPT; **depende do Q2.1 aprovado no roteiro** | Nenhuma pista, solução ou correção automática |
| Q2.3 rótulos + referências | Critérios fixados; regra "referência não é prova" já nas diretrizes (só cita o que vier no material) | Saída estruturada (conferir a sintaxe do modo JSON da Groq), itens da Biblioteca com V0–V4 e extensão; **depende do Q2.1 aprovado e da auditoria da Biblioteca** | Nenhum rótulo epistêmico exibido nem referência montada pela IA |
| Q2.4 idiomas | Inglês/mandarim progressivos por nível já nas diretrizes do Q2.1 | Intenção `idioma` com o vocabulário das lições de Idiomas (XP separado do domínio); **depende do Q2.1 aprovado** | Nenhuma ligação com o XP ou registros de Idiomas |
| Q2.5 conexões | Títulos das unidades anteriores já vão no contexto | Mapa de conceitos do currículo (local, público); **depende dos objetivos formais das unidades** (ainda não registrados) | Nenhuma conexão inventada entre unidades |
