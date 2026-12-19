# Q1.1 — Validação real no celular

16/12/2026 (roteiro original de 10 itens) · **revisado em 19/12/2026**, depois da primeira resposta real.

## Marco: primeira resposta generativa real (19/12/2026)

- **Quando:** 19/12/2026, por volta de 00:32 (horário de Brasília), no Android do Flavio, app publicado (PR 17),
  ponte `ponte-q` na versão **90332166** da Cloudflare (worker do Q1.2).
- **O quê:** pergunta *"O que é crença?"*, aula M01.U03, nível "Já sei o básico". Veio uma resposta em português,
  gerada pela Groq. **Evidência:** captura de tela enviada pelo Flavio no chat do projeto. Nenhuma chave, pergunta
  ou resposta foi guardada no repositório.
- **Observações da mesma captura:** o negrito aparecia cru (`**Crença**`) e o painel de configuração continuava
  aberto. As duas coisas foram corrigidas no Q1.2 publicado (PR 18).

## A falha anterior: causa e solução

| | |
|---|---|
| Sintoma (18/12) | "Testar a ponte" dizia "Tudo pronto", mas toda pergunta voltava "A IA não respondeu agora". |
| Causa raiz | A ponte chamava a Groq com `fetch(..., { redirect: 'error' })`. No Cloudflare Workers, esse valor só existe com a flag de compatibilidade `fetch_redirect_error` (ou data de compatibilidade a partir de 22/12/2026). Sem ela, o `fetch` lançava `TypeError` **antes de sair** da Cloudflare, e a ponte transformava isso em "não respondeu". O teste da época não falava com a Groq, por isso dizia "Tudo pronto". |
| Por que os testes não pegaram | A Groq simulada aceitava qualquer `redirect`. Agora `ponte/testes` simula o Workers de verdade: `redirect: 'error'` lança o mesmo `TypeError`. |
| Solução (Q1.2) | `redirect: 'manual'`, que existe em qualquer data e também não segue redirecionamento. Diagnóstico real em `GET /v1/diagnostico` (lista os modelos da conta, sem gerar texto), causas separadas sem expor chave, pergunta ou dado pessoal, e modelo reserva também para modelo indisponível, resposta vazia ou inválida. |
| Onde está | `ponte/worker.js` (`chamarGroq`, `diagnostico`), `docs/q1_1_ativacao.md` (seção Q1.2), `HISTORICO.md`. Juntado em 44a83ec; app público em PR 18. |

## O que já está provado automaticamente

Critério fixado antes de medir: **cada item do roteiro de 10 tem prova automática ou prova no aparelho**. Os itens
com prova automática não precisam ser repetidos no celular, porque testam o mesmo código que roda lá.

| # (roteiro de 16/12) | O que prova | Prova automática |
|---|---|---|
| 1 Testar a ponte | diagnóstico por etapa, Groq conferida | `consulta-ia.test.js` "Testar a ponte diz em português…"; `ponte.test.js` diagnóstico |
| 2 Prévia, Enviar, resposta | prévia antes de enviar, só pergunta, aula e trecho | `consulta-ia.test.js` "prévia antes de enviar"; `e2e.test.js` (app real → ponte real) |
| 3 Continuidade | histórico vai junto | `consulta-ia.test.js` "conversa continua com o histórico" |
| 4 Cancelar | nada é enviado | `consulta-ia.test.js` "cancelar não envia" |
| 5 Parar | resposta tardia descartada | `consulta-ia.test.js` "resposta tardia não reabre conversa" |
| 6 Nova conversa | histórico zerado | `consulta-ia.test.js` "conversa continua…" (parte da nova conversa) |
| 7 Modo avião | consulta local | `consulta-ia.test.js` "sem internet usa a consulta local" |
| 8 Limite por minuto | aviso "espere um minuto" | `ponte.test.js` "limite por minuto por aparelho" e "limite por minuto da Groq" |
| 9 Revogação | aparelho tirado da lista é recusado | `ponte.test.js` "recusa aparelho sem token, com token errado ou revogado" |
| 10 Registros preservados | nenhum `up_*` muda | `consulta-ia.test.js` "prévia antes de enviar" e "Testar a ponte…" comparam os registros antes e depois (envio e diagnóstico) |

**O que só o aparelho prova:** que a Cloudflare, a Groq, o Chrome do Android e a conta funcionam de verdade juntos
(item 2, **já provado** pelo marco acima), que a continuidade funciona com o modelo real (item 3) e que o modo avião
do Android cai na consulta local (item 7). O resto é lógica do app ou da ponte, já coberta acima.

## Roteiro mínimo no aparelho (junto com o Q2.1)

Depois do Deploy do worker do Q2.1 e da publicação do app. Uns 3 minutos. Use só conteúdo público das aulas.

| # | Faça | Deve acontecer |
|---|---|---|
| A | Abra **Aulas → M01.U03**, toque em **Q → IA online → ⚙ → Testar a ponte** | "Tudo pronto". O painel mostra só "IA ativa neste aparelho" e se recolhe |
| B | Toque em **Explicar esta aula** → Enviar | Resposta em português, que começa pela ideia central, com exemplo e termina com uma pergunta |
| C | Pergunte: *Dê um contraexemplo disso.* | A resposta continua o assunto da aula (continuidade, item 3) |
| D | Ligue o **modo avião** e pergunte: *crença* | "Sem internet agora: respondi pela consulta às aulas" (item 7) |

**Depois:** diga só "A–D ok" ou a letra que falhou, com a mensagem que apareceu.

Com A–D ok, o Q1.1 fica **validado por inteiro**: item 2 pelo marco, itens 3 e 7 pelo aparelho, e os demais pelas
provas automáticas da tabela. Até lá, o registro honesto é **"Q1.1: resposta real obtida; validação completa
pendente de C e D"**.
