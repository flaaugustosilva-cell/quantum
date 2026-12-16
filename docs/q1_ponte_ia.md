# Q1 — IA generativa no botão Q pela ponte privada (Cloudflare → Groq)

> **Atualização Q1.1 (16/12/2026):** o passo a passo para ligar e os limites atuais estão em
> [`q1_1_ativacao.md`](q1_1_ativacao.md). A Groq hoje mostra 100 pedidos/dia por modelo no plano gratuito (não 1.000);
> o teto da ponte caiu para 90/dia e 6/min. O resto deste documento continua valendo.

Pacote Q1, 12/12/2026. Ramo `q1-ponte-ia` (sobre o U1). Caminho escolhido pelo Flavio no cartão de decisão
("Ponte privada → Groq") e confirmado por escrito. **Código pronto e testado com serviços simulados. Nada foi
publicado, nenhuma conta foi criada, nenhuma chave foi usada.**

Ciclo e autonomia: **compreender** e **investigar** (explicar conteúdo). Nível **0–1**: a IA só conversa; não grava
registros de estudo, não executa ações e não fala com o QUANTUM do PC.

## Como funciona

```
Celular (app publicado)                       Cloudflare (conta do Flavio)            Groq (conta do Flavio)
botão Q, modo "IA"  ──HTTPS + código do──►  ponte-q (worker.js)  ──HTTPS + chave──►  gpt-oss-120b
  prévia do que sai     aparelho (qp1_…)     confere aparelho, origem,     (segredo só na     (reserva:
  conversa só na página                      limite, tamanho; sem logs     Cloudflare)         gpt-oss-20b)
```

- **Funciona com o notebook desligado.** Só precisa de internet no celular.
- **Consulta offline preservada.** O modo "Aulas" continua igual e sem rede. Sem internet, o modo IA avisa e responde
  pela consulta local.
- **Conversa em português, com continuidade.** As últimas 10 mensagens da conversa vão junto, só enquanto a página
  estiver aberta. O botão "Nova conversa" zera.
- **Explicação adaptada.** Você escolhe o nível (começando / básico / boa base). A aula atual e um trecho dela vão
  como contexto. "Explicar o trecho selecionado" usa o texto que você marcou na tela.

## O que sai do celular (e o que nunca sai)

| Vai (sempre mostrado antes, na prévia) | Nunca vai |
|---|---|
| Sua pergunta | Progresso, domínio, revisões, XP |
| Código e título da aula atual | Suas respostas, anotações, materiais, contribuições |
| Um trecho da aula (conteúdo do curso) **ou** o texto que você selecionou | Cópias, backups, quarentenas |
| As mensagens anteriores desta conversa | Qualquer chave `up_*` do aparelho |

A prévia aparece antes de cada envio. Dá para marcar "não perguntar de novo nesta conversa". A prévia volta numa
conversa nova e sempre que houver texto selecionado. O teste `consulta-ia.test.js` confere que nenhum dado fictício
do estudante aparece no envio.

## Proteções da ponte (`ponte/worker.js`)

| Requisito | Como |
|---|---|
| Nenhuma chave no código público nem no privado | A chave da Groq existe só como **segredo** da Cloudflare (`GROQ_API_KEY`), colado por você no painel. O `wrangler.toml` não tem segredo. |
| Autenticação | Cada aparelho gera no próprio celular um código aleatório `qp1_…` (32 bytes). Você cola na ponte só a **impressão** SHA-256 dele (`TOKENS_SHA256`), que não é segredo. Revogar = apagar a impressão. |
| Uso indevido | O código do aparelho é a proteção principal. A conferência do endereço do app (`ORIGENS`) só barra outros sites abertos num navegador; fora do navegador ela pode ser falsificada. Só `POST /v1/conversa`, só os 3 modelos da lista, pedido até 24 KB, 12 mensagens, resposta até 900 tokens, 25 s. |
| Limite de consumo | 8 perguntas por minuto e 200 por dia por aparelho (`LIMITE_POR_MINUTO`, `LIMITE_DIARIO`). Esses contadores ficam na memória de cada cópia da ponte, então são **aproximados**; o Rate Limiting da Cloudflare deixa o limite por minuto exato. O teto real é o do plano gratuito da Groq (cerca de 1.000 pedidos/dia por modelo). Quando a Groq diz "limite", a ponte não tenta outro modelo. |
| Controle de custo | Os dois serviços ficam **no plano gratuito, sem cartão**. Sem cartão, nenhum dos dois cobra: ao passar do limite, o pedido falha e o app avisa. **Se um dia a conta da Groq tiver cartão, a ponte não é teto de custo**: os contadores aproximados não bastam. |
| Parar na hora | `PONTE_LIGADA` diferente de `sim` desliga tudo. No celular, "Desligar a IA neste aparelho" apaga o código. |
| Sem registros | Nenhum `console.log`. Observabilidade desligada no `wrangler.toml`. Erros da Groq não são repassados ao aparelho. |
| Injeção pelo trecho | O trecho vai delimitado, sem nenhum "<" dentro, e marcado como conteúdo, não como instrução. A resposta aparece como texto puro (nunca HTML). |

O código do aparelho fica em `localStorage` na chave `quantum_ponte_v1`. De propósito, ela fica **fora** das chaves
`up_*`: não entra no backup (testado) nem nas cópias. Limite conhecido: o `localStorage` do endereço
`flaaugustosilva-cell.github.io` é compartilhado entre todos os seus sites do GitHub Pages (hoje, este app e o
TriLingua). Se um deles fosse comprometido, poderia ler o código. O dano fica limitado: só perguntas à ponte, com
limite por minuto, revogáveis. A chave da Groq nunca fica exposta.

## Políticas de retenção (conferidas em 12/12/2026)

- **Groq** ([Your Data](https://console.groq.com/docs/your-data)): por padrão não guarda entradas nem saídas de
  inferência, só metadados de uso. Exceção: pode guardar por até 30 dias para investigar abuso ou falhas. Com a
  **Retenção Zero (ZDR)** ligada, essa exceção some. Você ligou a ZDR em 25/10/2026; confira que continua ligada na
  conta da chave nova. A página não diz se os dados são usados para treino.
- **Cloudflare Workers** ([Workers Logs](https://developers.cloudflare.com/workers/observability/logs/workers-logs/)):
  Workers novos vêm com registros **ligados**. Eles guardam URL, cabeçalhos (os sensíveis mascarados) e o status,
  nunca o corpo do pedido, por até 7 dias. O `wrangler.toml` desliga isso. Se você colar o código pelo painel,
  desligue "Observability/Logs" nas configurações do Worker.
- A Cloudflare vê o tráfego que passa pela ponte (ela termina o HTTPS). Não há gravação do conteúdo.

## O que só você pode fazer (passo a passo, quando quiser ligar)

Ninguém pede chave pelo chat. Você faz tudo nos sites oficiais:

1. **Groq:** em console.groq.com, crie uma chave nova chamada "ponte-q" e confira que a Retenção Zero continua
   ligada. Não cadastre cartão.
2. **Cloudflare:** crie a conta gratuita (sem cartão). Em Workers, crie um Worker chamado `ponte-q` e cole o
   conteúdo de `ponte/worker.js`. Em Settings → Variables and Secrets:
   - segredo `GROQ_API_KEY`: a chave da Groq;
   - variáveis `PONTE_LIGADA=sim`, `MODELO=openai/gpt-oss-120b`, `ORIGENS=https://flaaugustosilva-cell.github.io`;
   - desligue Observability/Logs.
3. **Celular:** quando a versão do app com o modo IA estiver publicada (passo do U2, com o seu "sim"), abra o Q →
   "IA" → cole o endereço do Worker → "Gerar código" → copie a impressão.
4. **Cloudflare:** cole a impressão na variável `TOKENS_SHA256`. Para mais aparelhos, separe por vírgula.
5. Pergunte algo no Q. Para parar: `PONTE_LIGADA=nao`, ou apague a impressão, ou desligue no celular.

## Testes (só simulados)

- `ponte/testes/ponte.test.js`: 18 testes (5 vieram da revisão independente: teto diário, limite sem dobrar
  chamadas, raciocínio baixo no gpt-oss, delimitação do trecho, tamanho declarado). Cobrem autorização, revogação, origem, desligamento, limite, tamanho,
  validação, modelo fora da lista, reserva, limite do plano, tempo esgotado, a chave nunca voltar ao aparelho e o
  trecho delimitado.
- `universidade/testes/navegador/consulta-ia.test.js`: 5 testes no Chromium com a ponte simulada. Cobrem: sem
  configuração não há rede; o código fica fora do backup; prévia e cancelamento; campos enviados; continuidade;
  resposta como texto puro; offline; aviso de limite; desligar.
- Os testes antigos do botão Q continuam passando, com os seletores ajustados. App: 85/85.

## Fora do escopo do Q1 (próximos)

- Publicar a versão do app com o modo IA (U2: exportar + vazamento + PR no público, com o seu "sim").
- Áudio, imagens e documentos (04.2–04.5).
- Modelo no próprio celular para uso offline (**Q2**, mantido no planejamento): WebLLM/MediaPipe com um modelo
  pequeno (~0,5–1,5 GB), como mais um motor do mesmo botão Q. Chance 30–50%, por qualidade em português e
  hardware. O Gemini Nano não existe no Chrome para Android.

Chance estimada do Q1 funcionar no celular depois da configuração: 60–80%. É um julgamento, não estatística: o
projeto não tem caso parecido, e o maior risco são limites e formatos da Groq diferentes do simulado. Se a Groq
falhar, o plano B é o Workers AI da Cloudflare (10 mil "neurons"/dia grátis), na mesma ponte, com o seu "sim".
