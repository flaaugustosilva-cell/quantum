# M01.U02 a M01.U08: fontes, decisões e limites (24/12/2026)

Pedido do Flavio (24/12/2026, 13h56, por voz): "Coloca à frente também a implementação do módulo um completo da Universidade Pessoal para a
TEIA poder realizar depois." Textos em teste (`piloto`), **sem o aceite dele**. Nada foi juntado, publicado nem usado em treino.

## 1. O que cada unidade tem

O formato é o da M01.U01 v3.2: sete etapas, palpite antes da explicação, pista na segunda tentativa, laboratório que pode ficar para depois,
revisões de 1, 7, 30 e 90 dias (a de 30 em duas telas), critério de D3, erro crítico, extras, recuperação e palavras explicadas ao toque.

| Unidade | Laboratório | Fontes principais |
|---|---|---|
| U02 Crença, verdade e conhecimento | examinar três crenças suas e conferir uma | Sober; texto sobre Gettier em português |
| U03 Lógica e argumentação | reconstruir um argumento real com justiça | validade e verdade; Wason (catálogo) |
| U04 Evidências e justificação | seguir uma afirmação até a origem | Naruhodo; Andrade (catálogo) |
| U05 Métodos de investigação | planejar e fazer um teste com uma variável | James Lind Library; Lei 14.874/2024; CDC (Tuskegee) |
| U06 Hipóteses, teorias e modelos | testar um modelo de pêndulo | UFMG (Vulcano e Netuno); Semmelweis |
| U07 História do conhecimento | ensinar uma dobradura só com palavras e mostrando | Embrapa, Documentos 499 (2025); MacTutor, história do zero (2000); Smithsonian (2014) |
| U08 Limites e transformação | dez frases com nota de confiança (calibração) | Agência FAPESP (2005); Cordani, USP (placas); BPS (2015, 100 replicações) |

A síntese da U08 fecha o módulo: reconstruir e avaliar um argumento real, dizendo o quanto a evidência pesa.

## 2. Uma unidade abre depois da outra

Pedido antigo dele: a etapa seguinte fica bloqueada até concluir a atual. Agora vale também entre unidades. Terminar o estudo libera a próxima
**sem dar domínio** e sem mudar a unidade ativa oficial. Prática adiada fica pendente e não trava. As unidades prontas continuam ali, para rever.

## 3. Conferência das fontes

- Todas em V2 (leitura parcial, em 24/12/2026). Páginas em inglês são opcionais; o estudo cabe nos textos em português do app.
- O número 36% vale para aqueles 100 estudos de psicologia; a aula diz isso, para ninguém concluir que a ciência é falsa.
- **Sem fonte conferida uma a uma:** "Mais a fundo: perguntas antigas em muitos lugares" e "traduzir também é criar" (U07), as datas de
  Copérnico e Galileu, a ideia de paradigma de Kuhn e as respostas das dez frases da U08. São conhecimento geral de enciclopédia.
- PubMed e eLife não abriram; o estudo original das replicações não foi lido, só o resumo da BPS.

## 4. Testes

- `testes/unidade/modulo01.test.js`: tamanho e posição das alternativas, pistas, 11 a 15 respostas escritas, frases de até 24 palavras.
- `testes/navegador/modulo01.test.js`: a trava entre unidades e cada unidade percorrida inteira numa tela de 390 px, sem rede externa.
- Isso confere forma e funcionamento. **Se as aulas ensinam bem, só o uso dirá:** ninguém as estudou ainda.

## 5. O que espera o Flavio

1. Aceitar ou mandar mudar os textos das unidades 2 a 8 (e os da U01, ainda em aberto).
2. Dizer se a trava entre unidades está como ele quer.
3. Dar o sim para juntar, publicar e, em separado, treinar a TEIA com os exercícios (`docs/universidade/teia/M01.U02-U08.md`).

O extra "observador quântico" (U04) resume o rascunho antigo e também espera o aceite.

## 6. Rodada 3 dos especialistas (25/12/2026)

Achados C1 a C14 conferidos no texto. Nenhum gabarito mudou. As correções continuam **sem o aceite do Flavio**.

| Achado | O que foi feito |
|---|---|
| C1 (U08) | Procede. Holmes apresentou a ideia em janeiro de 1928, em Glasgow; o artigo é datado de 1929 e saiu em 1931, e houve forte oposição ([ENS Lyon](https://planet-terre.ens-lyon.fr/article/Arthur-Holmes-convection.xml)). O capítulo da USP cita o livro de 1945. A aula diz "por volta de 1930". Uma página do museu AMNH fala em 1919, contra a fonte anterior; não foi seguida |
| C2 (U02) | Procede. A pergunta passa a ser se a razão tem ligação com o que torna a frase verdadeira; mudar um detalhe ajuda, mas não decide |
| C3 (U05) | Procede. No escuro, o caule alonga e as folhas ficam pequenas ([Unijuí](https://publicacoeseventos.unijui.edu.br/index.php/salaoconhecimento/article/view/17102/15784)). A medida virou o número de folhas; esse estudo não mostra os números de folhas, então o resultado do teste segue em aberto |
| C6 (U05) | Procede: teste em 1747, livro em 1753 (James Lind Library) |
| C4, C5, C7, C8, C9, C11, C12, C13 | Texto corrigido como proposto, com pequenos ajustes |
| C10 (U03) | Não feito: falta fonte sobre golfinhos e baleias. O argumento falha de qualquer modo |
| C14 (diagnóstico) | Corrigido na conversa da unidade 1 (`2a2f8c0`) e trazido para este ramo |
| G2 (App) | Reproduzido: a correção digitada sumia ao abrir uma dica. Corrigido em `app/percurso.js`, com teste que falha sem a correção |
