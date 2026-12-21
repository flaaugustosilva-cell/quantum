# Q1.1 — Ligar a IA do botão Q (guia do Flavio e avaliação de segurança)

Pacote Q1.1, 16/12/2026. Ramo `q1-1-ativacao`. Este guia substitui a seção "O que só você pode fazer" do
`docs/q1_ponte_ia.md`. **Tudo pode ser feito pelo celular**, sem o notebook. Leva uns 15 minutos.

Ciclo e autonomia: **compreender / investigar** (a IA explica conteúdo). Nível **0–1**: a IA só conversa; não grava
registros, não executa ações e não fala com o QUANTUM do PC. Nada aqui muda o núcleo, o portão ou as etapas 02.2–02.4.

**A ponte nasce desligada.** Ela só responde perguntas depois que você criar `PONTE_LIGADA` = `sim`, que é o último
passo e é a sua autorização para ligar. Os botões novos do app só chegam ao celular depois do seu "sim" no PR
público. A validação real (roteiro em `docs/q1_1_validacao.md`) vem logo depois.

## O que é segredo e o que não é

| Coisa | É segredo? | Onde fica |
|---|---|---|
| Chave da Groq | **Sim**. Ela dá acesso à sua conta da Groq. | Só no campo **Secret** do painel da Cloudflare. Nunca no chat, no GitHub, no app ou numa mensagem. |
| Chave privada do aparelho | **Sim**, mas ninguém a vê: nem você, nem o app, nem outro site. | Criada no navegador do celular como **não exportável** (IndexedDB). Não dá para copiar, só para usar ali. |
| Impressão do aparelho (64 letras e números) | **Não**. É o SHA-256 da parte pública da chave. | Você copia do celular para a variável `TOKENS_SHA256`. |
| Endereço da ponte (`…workers.dev`) | Não. Sem a chave do aparelho, ele não responde perguntas. | No celular e no painel. |

**Não cadastre cartão** em nenhum dos dois serviços. Sem cartão, nada pode ser cobrado: quando o limite gratuito
acaba, a IA para até o dia seguinte e a consulta às aulas continua funcionando.

## Passo a passo

### Passo 1 — Chave da Groq (5 min)
1. Abra **console.groq.com** e entre na sua conta.
2. Em **Settings → Data Controls**, confira que **Zero Data Retention** está **ligado**.
3. Em **Settings → Limits**, anote os números de `openai/gpt-oss-120b`. Essa é a **cota real da sua conta**.
4. Em **API Keys → Create API Key**, dê o nome `ponte-q` e copie a chave. Ela só aparece uma vez.

### Passo 2 — Ponte na Cloudflare (7 min)
1. Abra **dash.cloudflare.com** e crie a conta gratuita (ou entre). Não informe cartão.
2. Vá em **Workers & Pages → Create → Worker**. Nome: `ponte-q`. Clique em **Deploy**.
3. Clique em **Edit code**, apague tudo, cole o conteúdo de `ponte/worker.js` e clique em **Deploy**.
4. Em **Settings → Variables and Secrets → Add**: tipo **Secret**, nome `GROQ_API_KEY`, valor: a chave do passo 1.
5. Em **Settings → Observability**, deixe **Workers Logs desligado**.
6. Copie o endereço do Worker (`https://ponte-q.SEU-NOME.workers.dev`).

### Passo 3 — Celular (2 min)
1. Abra o app → botão **Q** → **IA online**. Cole o endereço e toque em **Gerar código**.
2. Toque em **Copiar impressão**.

### Passo 4 — Autorizar e ligar (1 min)
1. No painel, crie a variável **Text** `TOKENS_SHA256` com a impressão copiada.
2. No Q, toque em **Testar a ponte**. Ela deve responder "Falta ligar".
3. Quando quiser ligar, crie a variável **Text** `PONTE_LIGADA` = `sim`. Toque em **Testar a ponte** de novo: "Tudo pronto".

| O Q diz | O que fazer |
|---|---|
| "A ponte ainda não reconhece este aparelho" | Confira o passo 4.1; espere uns segundos e teste de novo. |
| "Falta a chave da Groq na ponte" | Refaça o passo 2.4. |
| "Falta ligar" | Passo 4.3, quando decidir ligar. |
| "Não consegui falar com a ponte" | Confira o endereço (`https://…workers.dev`). |
| "A ponte está pronta, mas a Groq falhou: …" (Q1.2) | O texto diz a causa: **chave recusada** (refaça o Secret `GROQ_API_KEY`, sem espaços, ou crie outra chave), **acesso negado** (conta ou região), **modelo indisponível**, **não conseguiu se conectar** (cole o `worker.js` mais novo e clique em Deploy). O status e o código da Groq aparecem entre parênteses; nunca a chave nem a pergunta. |
| "A chave deste aparelho sumiu" | Os dados do site foram apagados: Desligar neste aparelho, configurar de novo e trocar a impressão. |

## Q1.2 — Correção da primeira validação real (19/12/2026)

**Causa raiz.** O `worker.js` pedia `redirect: 'error'` ao chamar a Groq. No Cloudflare Workers essa opção só existe com a
flag `fetch_redirect_error` (ou data de compatibilidade a partir de 22/12/2026); sem ela o `fetch` falha **antes de sair**,
e toda pergunta virava "A IA não respondeu agora". O diagnóstico dizia "Tudo pronto" porque ele não falava com a Groq.
Agora a ponte usa `redirect: 'manual'` (um redirecionamento continua não sendo seguido), e o teste automático simula o
Workers real (o `fetch` lança `TypeError` com `redirect: 'error'`).

**O que mudou.** (1) Cada falha tem causa (`rede`, `chave_recusada`, `acesso_negado`, `modelo_indisponivel`,
`pedido_recusado`, `pedido_grande`, `provedor_fora`, `resposta_vazia`, `resposta_invalida`, `limite`), com o status e o
código da Groq (só o código, ex. `invalid_api_key`; nunca a mensagem, a chave, a pergunta ou a resposta). (2) O modelo
reserva entra uma vez também quando o modelo está indisponível ou a resposta veio vazia ou inválida. (3) `GET
/v1/diagnostico` (aparelho assinado, ponte ligada, conta no limite por minuto) lista os modelos da conta na Groq:
confere conexão, chave e modelos **sem gerar texto e sem mandar pergunta**. (4) No app, "Testar a ponte" usa esse
diagnóstico; quando tudo está certo, a instrução de colar a impressão some e o painel se recolhe sozinho.

**Para atualizar:** no painel da Cloudflare, Worker `ponte-q` → Edit code → apague tudo → cole o `worker.js` novo →
Deploy. As variáveis e o Secret continuam.

## Parar e revogar (qualquer um basta)

- Na Cloudflare: `PONTE_LIGADA` = `nao` (desliga tudo na hora).
- Na Cloudflare: apagar a impressão em `TOKENS_SHA256` (corta só aquele aparelho).
- No celular: Q → ⚙ → **Desligar a IA neste aparelho** (apaga a chave do aparelho).
- Na Groq: apagar a chave `ponte-q` (corta tudo de vez).

## Avaliação de segurança (revisão pedida em 16/12)

**1. Credencial do aparelho.** Até a v1 do Q1, o aparelho guardava um código `qp1_…` no `localStorage`, e esse código
funcionava como senha. Agora:
- o celular cria um par de chaves ECDSA P-256 com a parte privada **não exportável**;
- cada pedido vai assinado: método, caminho, hora e SHA-256 do corpo;
- a ponte confere a impressão da chave pública, a hora (±120 s) e a assinatura, e recusa assinatura repetida;
- o código antigo (`quantum_ponte_v1`) é apagado ao abrir o app.

**2. Mesmo endereço do TriLingua.** `flaaugustosilva-cell.github.io` é **uma só origem** para os dois apps, então
qualquer script de um deles pode ler o `localStorage` e o IndexedDB do outro. Exposição depois desta mudança:
- **O que um script comprometido NÃO consegue:** copiar a chave do aparelho para usá-la em outro lugar, nem ver a
  chave da Groq. Testado: `exportKey` falha e nada da chave aparece em texto.
- **O que ainda consegue, enquanto estiver aberto no seu navegador:** usar a chave ali mesmo para fazer perguntas à
  ponte (limitadas a 6/min e 90/dia), apagar a configuração da IA, e ler ou alterar os registros `up_*`. Isso já valia
  antes do Q1 e não depende da IA.
- **Isolamento completo** exige origens diferentes (outro domínio ou subdomínio para um dos apps). A diretriz manda
  manter o endereço atual, então isso fica como **decisão sua**, não como mudança automática. Recomendação: manter
  como está.
- Conferido em 16/12: este app não carrega nenhum script de fora. Os únicos endereços externos são links e o áudio
  de pronúncia (`translate.googleapis.com`, que recebe só a palavra). O repositório do TriLingua **não** foi
  conferido nesta rodada, porque não está ligado a este trabalho. Se ele carregar scripts de terceiros, esses scripts
  passam a ter o mesmo alcance descrito acima.

**3. Abuso e limites.**
- Sem a chave do aparelho, ninguém passa da conferência.
- A conferência roda antes de qualquer chamada à Groq. O corpo também é limitado (24 KB) antes de ser lido.
- Os limites da ponte (6/min, 90/dia por aparelho) ficam na memória de cada cópia do Worker. Por isso são
  **aproximados**: a Cloudflare pode rodar várias cópias, e a conta pode somar mais.
- O **teto real** é o da Groq: 100 pedidos/dia por modelo, para a **conta inteira**. Com 2 aparelhos, o aviso pode vir
  da Groq antes do teto da ponte.
- O limitador exato da Cloudflare (Rate Limiting binding) também é aproximado e só se configura pelo `wrangler`, não
  pelo painel. Um contador exato pediria Durable Objects, o que é mais complexo. Não vale a pena enquanto não houver
  cartão: o pior caso de abuso é **gastar a cota do dia** (a IA para), **nunca dinheiro**.
- `/v1/estado` não chama a Groq e, sem chave válida, não revela nada da configuração.

**4. Registros desligados não são garantia.**
- Desligar os Workers Logs e ligar a ZDR da Groq reduz o que fica **guardado**. Os dois provedores continuam
  **processando** o texto enquanto respondem: a Cloudflare termina o HTTPS e lê o pedido, e a Groq roda o modelo
  sobre ele.
- O contrato da Groq (§4.2) proíbe treinar com entradas e saídas sem a sua permissão, e a ZDR evita a guarda de até
  30 dias para investigar abuso. São promessas contratuais que ninguém aqui consegue verificar tecnicamente.
- Por isso a prévia continua mostrando tudo o que sai, e nada do estudante vai sem você ver.

**5. Cota efetiva.** A página da Groq mostra 10 pedidos/min, 100/dia, 8 mil tokens/min e 200 mil/dia por modelo, mas
diz que a tabela é do plano "Developer". O número que vale é o de **Settings → Limits** da sua conta (passo 1.3).
Depois da primeira pergunta, **Testar a ponte** mostra a cota que a própria Groq informou nos cabeçalhos da resposta.

**6. Ferramentas desligadas.**
- A ponte só manda à Groq os campos `model`, `messages`, `temperature`, `max_completion_tokens`, `stream` e
  `reasoning_effort`. Não vão ferramentas, busca na web nem execução de código.
- Só os modelos da lista (`gpt-oss-120b`, `gpt-oss-20b`, `qwen3.8-27b`); nenhum modelo "compound", que tem
  ferramentas embutidas.
- A resposta aparece como texto puro, nunca como HTML. A IA não grava nada, não aprova nada e não fala com o QUANTUM
  do PC.
- Há um teste para cada um desses pontos.

**7. O que "Não perguntar de novo nesta conversa" cobre (e o que não cobre).** Conferido no código e testado:
- **Cobre só** as próximas perguntas que você digitar e enviar nesta conversa. Elas vão junto com o código e o título da
  aula escolhida e com um trecho dessa aula, que é conteúdo público do curso.
- **A prévia volta sempre que:**
  - houver texto selecionado na tela, que pode conter anotação sua;
  - o endereço da ponte mudar, ou seja, outro destinatário;
  - você começar uma conversa nova.
- **Nunca vão, com ou sem a opção:** progresso, respostas, anotações, domínio, revisões, XP ou qualquer chave `up_*`.
- Se você trocar a aula no meio da conversa, o trecho da nova aula vai sem prévia. É conteúdo público, igual ao da
  anterior.
- Quando o Q2 passar a mandar algo do estudante (por exemplo, a resposta de um exercício), cada envio desse tipo terá
  confirmação própria. A opção não vai valer para ele.

## Limites do plano gratuito (conferidos em 16/12/2026)

| Serviço | Limite | O que acontece ao passar |
|---|---|---|
| Groq, por modelo, por conta | 10 pedidos/min, **100/dia**, 8 mil tokens/min, 200 mil tokens/dia | O Q avisa e a consulta às aulas continua |
| Ponte, por aparelho (aproximado) | 6 perguntas/min, 90/dia | O Q avisa |
| Cloudflare Workers | 100 mil pedidos/dia, 10 ms de processamento por pedido | Muito acima do uso real |

Fontes: [limites da Groq](https://console.groq.com/docs/rate-limits), [seus dados na Groq](https://console.groq.com/docs/your-data),
[contrato da Groq](https://console.groq.com/docs/legal/services-agreement),
[limites dos Workers](https://developers.cloudflare.com/workers/platform/limits/),
[Rate Limiting dos Workers](https://developers.cloudflare.com/workers/runtime-apis/bindings/rate-limit/).

## Contagem de testes (cada número e a versão a que corresponde)

| Versão | Python | Ponte | App |
|---|---|---|---|
| `main` `ecd8217` (antes do Q1.1) | 3.199 | 19 (Q1) | 91 |
| `q1-1-ativacao-r2` e PR público 16, versão final desta rodada (inclui a correção do hash CRLF do espelho para o Windows) | 3.200 | 38 (com ponta a ponta) | 96 |
| `q2-0-contexto` (Q1.1 + Q2.0) | 3.200 (após juntar o r2) | 38 | 99 |

O PR 16 tem os mesmos testes do app que o `q1-1-ativacao-r2`, porque é gerado da mesma fonte pelo espelho. Os testes da
ponte ficam só no privado. Locais e CI rodam os mesmos testes. **Nenhum deles usa a Cloudflare, a Groq ou um Android
reais**: são testes locais e simulações. O funcionamento real só é comprovado pelo roteiro `docs/q1_1_validacao.md`.

## O que mudou no código (Q1.1)

- **Ponte:**
  - assinatura ECDSA por aparelho, no lugar do código `qp1_`;
  - `GET /v1/estado`, com a cota informada pela Groq;
  - `ORIGENS` e `MODELO` com valor padrão;
  - lista fechada de campos enviados à Groq;
  - aviso de espera pelo `retry-after`;
  - limites ajustados ao plano gratuito.
- **App:**
  - chave do aparelho não exportável no IndexedDB;
  - botões **Copiar impressão** e **Testar a ponte**;
  - conversa enviada de até 7 mil caracteres.
  - Continuam iguais: prévia, Parar, texto puro, offline e fora do backup.
- **Testes:**
  - ponte 38/38, incluindo um teste **ponta a ponta**: app real → código real da ponte → Groq simulada;
  - app 96/96 (tabela acima).
  - Nenhum deles prova que a Cloudflare, a Groq ou o Android reais funcionam.

## Riscos que continuam

- O plano gratuito da Groq mudou várias vezes em 2026. O `gpt-oss-120b` está como "produção"; o `qwen3.8-27b` é
  "prévia" e pode sumir sem aviso.
- Se você apagar os dados do site no Chrome do celular, a chave do aparelho some. É só configurar de novo e trocar a
  impressão.
- O relógio do celular precisa estar certo, com até 2 minutos de diferença; o Android acerta sozinho.
