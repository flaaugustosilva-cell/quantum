# Q1.1 — Roteiro de validação real no celular

16/12/2026. Faça depois do guia `docs/q1_1_ativacao.md`, **com o notebook desligado**. São 10 interações e uns 15
minutos, e só usam conteúdo público das aulas ou frases inventadas. Não digite nada pessoal.

**O que já está provado automaticamente.** O teste `ponte/testes/e2e.test.js` roda o app real no Chromium, o código
real da ponte e uma Groq **simulada**. Ele cobre os passos 1 a 9 abaixo. Ele **não** prova que a Cloudflare, a Groq, o
Chrome do Android ou a sua conta funcionam de verdade. Só este roteiro prova. Critério de aprovado, fixado antes de
medir: **todos os 10 itens "sim"**. Se algum falhar, anote o número e a mensagem exata que apareceu.

Prepare: abra uma unidade das Aulas, por exemplo **M01.U03 — Lógica e argumentação**. Depois toque em **Q → IA online**.

| # | Faça | Deve acontecer | Cobre |
|---|---|---|---|
| 1 | Toque em **Testar a ponte** | "Tudo pronto" | configuração |
| 2 | Pergunte: *O que é um argumento válido?* | A **prévia** aparece antes, mostrando a pergunta, a aula e "Não vai: seu progresso…". Toque em **Enviar**: chega uma resposta em português | prévia, confirmação, 1ª resposta |
| 3 | Pergunte: *Dê um exemplo disso.* | A resposta fala de argumento válido, sem você repetir o assunto | continuidade |
| 4 | Pergunte qualquer coisa e toque em **Cancelar** na prévia | "Cancelado. Nada foi enviado." | cancelamento |
| 5 | Pergunte: *Explique com detalhes a história da lógica.* Toque em **Enviar** e logo em **Parar** | "Parei de esperar". Se a resposta chegar depois, ela **não** aparece | descarte de resposta tardia |
| 6 | Toque em **Nova conversa** e pergunte: *Do que eu falei antes?* | A IA não sabe (a conversa foi zerada) | troca de conversa |
| 7 | Ligue o **modo avião** e pergunte: *crença* | "Sem internet agora: respondi pela consulta às aulas" e um trecho da aula | sem internet |
| 8 | Desligue o modo avião. Faça 7 perguntas curtas seguidas (*ok?*, por exemplo) | Por volta da 7ª (o limite é aproximado; pode passar 1 ou 2): "Muitas perguntas seguidas. Espere um minuto." Marque "Não perguntar de novo" na prévia para ir mais rápido | limites e mensagens |
| 9 | No painel da Cloudflare, apague a impressão de `TOKENS_SHA256` e salve. Espere 30 s e pergunte algo | "Este aparelho não está autorizado". Depois **cole a impressão de volta** | revogação |
| 10 | Feche o Q. Confira Caderno, Exercícios e o XP dos Idiomas | Tudo como antes: nenhum registro mudou | registros preservados, independência do notebook |

**Depois:** diga só "Q1.1: 10 de 10" ou os números que falharam, com a mensagem. Não mande prints com a impressão nem
com a URL da ponte se não quiser. Nada disso é segredo, mas também não é preciso.
