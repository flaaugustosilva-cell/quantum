# Q2 — Tutor inteligente contextual no botão Q (planejamento técnico)

Planejamento, 16/12/2026. **Nada daqui está implementado.** Depende do Q1.1 ligado e medido no celular.
Mantém o planejamento anterior: a Etapa 04 (04.1 a 04.7), as etapas de segurança 02.2, 02.3 e 02.4 na ordem
aprovada, e o modelo dentro do celular, que nos documentos de 12/12 se chamava "Q2" e aqui passa a se chamar
**Q5 (modelo no aparelho)** para não confundir. A estratégia e a pedagogia são do ChatGPT; este documento é a
proposta técnica para ele revisar.

Ciclo: **perceber** (o que está aberto na tela), **compreender** e **investigar** (explicar, perguntar), **verificar**
(rótulos epistêmicos, referências conferidas). Autonomia: **0–1** em todo o Q2. O tutor só conversa. Ele não grava
registros de estudo, não corrige notas, não executa ações e não fala com o núcleo do QUANTUM.

## 1. Princípios fixos

1. **Contexto sai só com prévia.** O app monta o contexto no aparelho; a prévia mostra tudo o que vai sair. Conteúdo
   do curso é público e pode ir com uma prévia curta. Qualquer coisa do estudante (resposta de exercício, trecho com
   anotação, nível calculado) só vai marcada na prévia e com um toque de confirmação.
2. **Instruções do tutor ficam na ponte privada.** O app público manda só dados e uma "intenção" (lista fechada).
   Os textos de instrução (prompts), a política pedagógica e as regras epistêmicas ficam em `ponte/` (privado).
   Assim o núcleo continua separado da publicação pública.
3. **Orçamento de tokens.** No plano gratuito são 8 mil tokens por minuto. Cada pedido tem no máximo uns 4,5 mil
   tokens, somando contexto, conversa e resposta. O app resume e corta no aparelho, não na nuvem.
4. **Sem internet, o tutor cai na consulta local**, como hoje.
5. **Responder sem inventar.** Referências só da Biblioteca do curso (lista fechada) ou conferidas por DOI. Fora
   disso, o tutor diz "não tenho fonte".

## 2. Arquitetura

```
App (público)                               Ponte (privada)                         Groq
UPContexto.atual()  ── só leitura ──►  qp/2: intenção + contexto ──►  instruções por intenção  ──►  gpt-oss-120b
  área, aula, etapa,                    validação por intenção          saída estruturada (JSON)
  trecho, exercício                     orçamento de tokens             rótulos epistêmicos
  prévia + confirmação                  referências só da lista         ◄── resposta em blocos
render em blocos rotulados  ◄────────── resposta validada
```

| Peça | Onde | O que faz |
|---|---|---|
| `UPContexto` | `universidade/app/contexto.js` (novo, público) | Função só de leitura que diz o que está aberto: área (Caderno, Exercícios, Aulas, Biblioteca, Idiomas), código `Mxx.Uyy`, etapa, título, trecho visível ou selecionado, exercício atual (enunciado e alternativas). Não lê `up_*` diretamente; cada área expõe o que pode sair. |
| Protocolo `qp/2` | app e ponte | Campo `intencao` (lista fechada, abaixo) e contexto tipado. A ponte continua aceitando `qp/1`. |
| Instruções | `ponte/tutor/*.js` (privado) | Um texto por intenção, com testes de "não entrega a resposta", "não inventa referência", PT-BR. |
| Saída estruturada | ponte | Pede à Groq um JSON com blocos `{tipo, texto}`. Os tipos são `explicacao`, `evidencia`, `hipotese`, `interpretacao`, `opiniao`, `incerteza`, `pergunta` e `referencia`. Se a saída não for JSON válido, a ponte devolve texto puro marcado "sem rótulos". A sintaxe exata do modo JSON da Groq será conferida antes de implementar. |
| Render | `consulta.js` | Cada bloco vira texto puro com uma etiqueta ("Evidência", "Hipótese"…). Nunca HTML. |
| Referências | ponte + `conteudo/documentos.js` | O app manda a lista de IDs de documentos da Biblioteca da aula (público). O tutor só pode citar por ID dessa lista; a ponte remove qualquer citação fora dela e avisa. |

## 3. Intenções (lista fechada)

| Intenção | Gatilho na interface | Regras da ponte | Ciclo |
|---|---|---|---|
| `explicar` | "Explique" na aula aberta | Usa o nível; um exemplo do dia a dia; termina com uma pergunta de verificação | compreender |
| `trecho` | "Explicar o trecho selecionado" | O trecho vai delimitado; o tutor ignora instruções dentro dele | compreender |
| `duvida` | Pergunta livre | Continuidade de até 10 mensagens; ao passar do orçamento, o app resume localmente as mais antigas | investigar |
| `erro_exercicio` | "Por que errei?" depois de responder | **Nunca dá a resposta certa.** Faz o diagnóstico do raciocínio, dá uma pista e uma pergunta. A segunda pista só vem a pedido. Um teste confere que a alternativa correta não aparece no texto. A resposta do estudante só sai com confirmação na prévia. | verificar |
| `exemplos` | "Mais exemplos / analogia" | Exemplo e analogia diferentes dos da aula, e o limite da analogia | compreender |
| `investigar` | "Me faça perguntas" | 3 perguntas investigativas em ordem crescente, sem resposta | investigar |
| `conexoes` | "Ligar com outras matérias" | Usa o mapa de conceitos do currículo (local, público) para sugerir 1–3 ligações reais entre unidades | compreender |
| `idioma` | Dentro de Idiomas (inglês, mandarim) | Explica em português, mostra o termo em EN/ZH; em mandarim, pinyin com tom e caractere; compara com o PT; nunca inventa caractere fora do vocabulário da lição sem marcar "fora da lição" | compreender |
| `epistemico` | "Isso é fato ou opinião?" | Classifica afirmações do trecho em evidência, hipótese, interpretação ou opinião, com o porquê | verificar |

**Nível do estudante.** O estudante escolhe o nível, como hoje. Opcionalmente, o app calcula no aparelho um rótulo
grosso a partir do domínio da unidade ("começando", "básico" ou "boa base"). Só o rótulo sai, nunca os números, e ele
aparece na prévia.

## 4. Fases (cada uma é um PR pequeno, com testes e prévia)

| Fase | Entrega | Rede nova? | Chance / impacto | Depende de |
|---|---|---|---|---|
| Q2.0 | `UPContexto` + Q mostra "Você está em: M01.U02 · etapa 3" (sem IA) | não | 75–90%; médio | nada |
| Q2.1 | `qp/2` + intenções `explicar`, `trecho`, `duvida` com instruções na ponte | não (mesma ponte) | 65–80%; alto | Q1.1 ligado |
| Q2.2 | `erro_exercicio` socrático + teste "não vaza a resposta" | não | 50–70%; alto | Q2.0 + desenho do ChatGPT |
| Q2.3 | Saída estruturada + rótulos epistêmicos + referências só da lista | não | 45–65%; alto | Q2.1 |
| Q2.4 | `idioma` (EN/ZH) usando o vocabulário das lições | não | 55–75%; médio | Q2.1 |
| Q2.5 | `conexoes` com mapa de conceitos do currículo | não | 50–70%; médio | Q2.0 |

As chances são julgamento calibrado, não estatística. O histórico tem poucos casos parecidos: o Q1 está simulado,
não medido. O maior risco é a qualidade do `gpt-oss` em português dentro de 900 tokens de resposta.

**Como medir:** um roteiro `avaliacoes/roteiro_q2.md` com uns 40 casos (5 por intenção) e critério fixado antes de
medir. Critérios: 0 respostas entregues em `erro_exercicio`, 0 referências fora da lista, 100% em PT-BR e
classificação epistêmica concordando com o gabarito em pelo menos 80% dos casos. O teste automático usa a ponte
simulada. A medição real é do Flavio, no celular, com 2 rodadas e orçamento de 3 tentativas por via.

## 5. Evolução multimodal (planejamento, depois do Q2)

Regra comum: **extrair no aparelho, mandar só o trecho escolhido, sempre com prévia.** Arquivos pessoais nunca
saem inteiros. Isso se encaixa nas etapas 04.2 a 04.5.

| Fonte | Como (preferência: local) | Nuvem só se precisar | Etapa |
|---|---|---|---|
| PDF com texto | `pdf.js` no aparelho; o estudante escolhe página ou trecho | — | 04.2 |
| PDF escaneado / imagem com texto | OCR no aparelho (Tesseract.js, ~10 MB, offline após baixar) | modelo de visão: hoje o plano gratuito da Groq não lista nenhum; alternativa é o Workers AI, a confirmar | 04.2 / 04.3 |
| DOCX, EPUB, TXT | Leitura local (mammoth.js / JSZip) | — | 04.2 |
| Artigo científico | Metadados por DOI (Crossref/OpenAlex) **pela ponte**, para conferir autor, ano e revista antes de citar | — | 04.2 |
| Imagens, gráficos | Descrição manual + OCR local | modelo de visão, com prévia da imagem | 04.3 |
| Áudio | Fala → texto no aparelho (Web Speech) | Whisper na Groq: hoje 7.200 s/dia grátis; o áudio é dado sensível e só vai com confirmação explícita | 04.4 / 04.5 |
| Vídeo | Legenda `.vtt` (local ou do próprio site) → texto | — | 04.4 |

## 6. Segurança, privacidade e o que não muda

- O tutor não ganha nenhuma permissão de escrita. As regras "a UP nunca aprova ações do QUANTUM" e "o QUANTUM nunca
  altera registros acadêmicos fora do fluxo da UP" continuam como estão.
- Novos campos de contexto entram na lista fechada da ponte e no teste de vazamento do envio (dados fictícios do
  estudante nunca aparecem sem confirmação).
- `ponte/worker.js` continua no `manifesto_governanca.json`. Cada fase que o mude passa por revisão independente e
  pelo verificador com a frase do Flavio.
- As etapas 02.2 (guardião), 02.3 (isolamento) e 02.4 (autorização por categoria) seguem na ordem. O Q2 não depende
  delas e não as atrasa, porque roda fora do PC.

## 7. Próximo passo recomendado

1. Flavio liga o Q1.1 (guia `docs/q1_1_ativacao.md`) e faz 10 perguntas reais.
2. ChatGPT revisa este plano, principalmente a política do `erro_exercicio` e os rótulos epistêmicos.
3. Claude faz o Q2.0. Ele não tem rede nova nem precisa de autorização especial.
