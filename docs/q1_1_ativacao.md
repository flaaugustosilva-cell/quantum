# Q1.1 — Ligar a IA do botão Q (guia do Flavio)

Pacote Q1.1, 16/12/2026. Ramo `q1-1-ativacao`. Este guia substitui a seção "O que só você pode fazer" do
`docs/q1_ponte_ia.md`. **Tudo pode ser feito pelo celular**, sem o notebook. Leva uns 15 minutos.

Ciclo e autonomia: **compreender / investigar** (a IA explica conteúdo). Nível **0–1**: a IA só conversa; não grava
registros, não executa ações e não fala com o QUANTUM do PC. Nada aqui muda o núcleo, o portão ou as etapas 02.2–02.4.

## Antes de começar: o que é seu e o que nunca passa por ninguém

- A **chave da Groq** é o único segredo. Ela vai só para o painel da Cloudflare, no campo de segredo. Nunca a cole
  no chat, no GitHub, no app ou numa mensagem.
- A **impressão** que o celular mostra (64 letras e números) **não é segredo**: ela só diz à ponte qual aparelho aceitar.
- **Não cadastre cartão** em nenhum dos dois serviços. Sem cartão, nada pode ser cobrado: quando o limite gratuito
  acaba, a IA só para até o dia seguinte e a consulta às aulas continua funcionando.

## Passo 1 — Chave da Groq (5 min)

1. Abra **console.groq.com** e entre na sua conta.
2. Em **Settings → Data Controls**, confira que **Zero Data Retention** está **ligado** (você ligou em 25/10/2026).
3. Em **API Keys → Create API Key**, dê o nome `ponte-q` e copie a chave. Ela só aparece uma vez.
   Não feche a página até terminar o passo 2.

## Passo 2 — Ponte na Cloudflare (7 min)

1. Abra **dash.cloudflare.com** e crie a conta gratuita (ou entre). Não informe cartão.
2. Vá em **Workers & Pages → Create → Worker**. Nome: `ponte-q`. Clique em **Deploy** (com o exemplo "Hello World").
3. Clique em **Edit code**, apague tudo e cole o conteúdo de `ponte/worker.js` (o arquivo inteiro, do repositório
   privado). Clique em **Deploy**.
4. Em **Settings → Variables and Secrets → Add**:
   - Tipo **Secret**, nome `GROQ_API_KEY`, valor: a chave do passo 1. Salve.
   - Tipo **Text**, nome `PONTE_LIGADA`, valor: `sim`. Salve.
   (O endereço do app e o modelo já vêm certos no código; não precisa criar outras variáveis.)
5. Em **Settings → Observability**, deixe **Workers Logs desligado**. Assim nada do que passa pela ponte fica guardado.
6. Copie o endereço do Worker. Ele tem a forma `https://ponte-q.SEU-NOME.workers.dev`.

## Passo 3 — Celular (2 min)

1. Abra a Universidade Pessoal → botão **Q** → **IA online**.
2. Cole o endereço do passo 2.6 e toque em **Gerar código**.
3. Toque em **Copiar impressão**.

## Passo 4 — Autorizar o aparelho (1 min)

1. No painel da Cloudflare, no Worker `ponte-q`: **Settings → Variables and Secrets → Add**, tipo **Text**, nome
   `TOKENS_SHA256`, valor: a impressão copiada. Salve.
2. Volte ao Q e toque em **Testar a ponte**. Ele diz em português qual passo falta, sem gastar nenhuma pergunta:

| O Q diz | O que fazer |
|---|---|
| "Falta a chave da Groq na ponte" | Refaça o passo 2.4 (segredo). |
| "A ponte ainda não reconhece este aparelho" | Confira o passo 4.1; espere uns segundos e teste de novo. |
| "Falta ligar" | Crie `PONTE_LIGADA` = `sim`. |
| "Não consegui falar com a ponte" | Confira o endereço (precisa começar com `https://` e terminar em `.workers.dev`). |
| "Tudo pronto" | Pergunte algo. |

## Parar na hora (três jeitos, qualquer um basta)

- Na Cloudflare: mude `PONTE_LIGADA` para `nao`.
- Na Cloudflare: apague a impressão de `TOKENS_SHA256` (corta só aquele aparelho).
- No celular: Q → ⚙ → **Desligar a IA neste aparelho**.
- Para cortar tudo de vez: apague a chave `ponte-q` no console da Groq.

## Limites do plano gratuito (conferidos em 16/12/2026)

| Serviço | Limite | O que acontece ao passar |
|---|---|---|
| Groq, por modelo | 10 pedidos/min, **100 pedidos/dia**, 8 mil tokens/min, 200 mil tokens/dia | O Q avisa e responde pela consulta às aulas |
| Ponte (código) | 6 perguntas/min e 90/dia **por aparelho** (aproximado; os 100/dia da Groq valem para a conta inteira, então com 2 aparelhos o aviso pode vir da Groq) | O Q avisa |
| Cloudflare Workers | 100 mil pedidos/dia, 10 ms de processamento por pedido | Muito acima do uso real |

Fontes: [limites da Groq](https://console.groq.com/docs/rate-limits), [seus dados na Groq](https://console.groq.com/docs/your-data),
[contrato da Groq, §4.2: não treina com entradas e saídas](https://console.groq.com/docs/legal/services-agreement),
[limites dos Workers](https://developers.cloudflare.com/workers/platform/limits/).

**Mudança importante desde 12/12:** a Groq hoje mostra **100 pedidos por dia** por modelo no plano gratuito (antes
eram cerca de 1.000). A página tem uma ambiguidade (a tabela diz "Developer plan"); o número real da sua conta
aparece em console.groq.com → Settings → Limits. Por isso o teto diário da ponte caiu de 200 para 90 e a conversa
enviada caiu de 11 mil para 7 mil caracteres (cabe no limite de 8 mil tokens por minuto).

## O que mudou no código (Q1.1)

- Ponte: `GET /v1/estado` diz qual passo falta, sem chamar a Groq e sem mostrar segredo; `ORIGENS` e `MODELO`
  têm valor padrão (duas variáveis a menos); o aviso de limite da Groq separa "espere N segundos" de "acabou o
  limite de hoje"; limites ajustados ao plano gratuito atual. Ligar continua exigindo `PONTE_LIGADA=sim`.
- App: botões **Copiar impressão** e **Testar a ponte**; conversa enviada menor. Prévia, Parar, texto puro, offline,
  código fora do backup: tudo igual.
- Testes: ponte 27/27 (9 novos), app 90/90 (2 novos), suíte Python 3.199 OK.
- Revisão independente (16/12): 0 crítico, 0 alto. Médio corrigido: sem código válido, `/v1/estado` não diz nada
  da configuração. Médio aceito: `/v1/estado` não tem limite próprio (igual ao 401 do POST; adivinhar o código é
  inviável; o risco é só gastar a cota de 100 mil pedidos/dia do Worker). Baixos corrigidos: mensagem de limite,
  frase repetida, botão Testar travado durante o teste, teste de tokens que provava pouco.

## Riscos que continuam

- O plano gratuito da Groq mudou duas vezes em 2026 (modelos retirados em julho, agosto e setembro). O
  `gpt-oss-120b` e o `gpt-oss-20b` estão como "produção"; o `qwen3.8-27b` é "prévia" e pode sumir sem aviso.
- O código do aparelho fica no `localStorage` do endereço `flaaugustosilva-cell.github.io`, compartilhado com o
  TriLingua. Dano máximo se vazar: perguntas à ponte, limitadas e revogáveis. A chave da Groq nunca fica exposta.
- A Cloudflare termina o HTTPS e vê o texto que passa (sem gravar, com os registros desligados).
