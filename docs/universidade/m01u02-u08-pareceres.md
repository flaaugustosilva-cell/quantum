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

## 7. Parecer do GPT (25/12/2026)

O Flavio mandou o parecer com 87 apontamentos por unidade (U02 a U08) e 3 correções comuns. Notas do GPT: U02 8,0; U03 8,1; U04 7,8; U05 7,6; U06 7,4; U07 8,2; U08 8,0. O GPT leu o texto de 24/12, antes da seção 6. Cada ponto foi conferido no texto da aula. Continua **sem o aceite do Flavio**.

| Destino | Pontos |
|---|---|
| Corrigidos agora | 83 |
| Já corrigidos na seção 6 | 3: U02.07, U05.11 e U08.03 |
| Problema do arquivo exportado, e não da aula | 1: U02.04. O app já mostrava o começo da frase; o arquivo agora mostra também |

**As três correções comuns**

- O palpite agora vem antes da primeira pergunta nas sete aberturas. Na U07, a explicação dessa pergunta entregava parte da resposta.
- Quando a prática ficou para depois, o app diz que a pessoa pode usar o caso da aula e avisar que os dados são do exemplo. Vale também para a U01.
- O arquivo diz "1 dia" e "7 dias". Ele também omitia os textos mostrados depois de uma resposta; agora aparecem.

**Erros de conteúdo ou de gabarito**

- U03.01: uma alternativa errada também permitia a conclusão.
- U06.01: a explicação dizia "a primeira", mas a posição das alternativas é sorteada. Agora cita a frase.
- U06.02: "lagartas invisíveis" ainda poderiam ser testadas. O problema passou a ser não aceitar resultado contrário.
- U02.01, U04.01, U05.01, U05.02, U07.01, U07.02, U08.01 e U08.02: corrigidos como o GPT pediu, com frases mais curtas.

**Onde a solução ficou diferente da proposta**

| Ponto | O que foi feito e por quê |
|---|---|
| U02.12 | A frase de Dora entrou na explicação, sem mais um campo escrito: a unidade já tem 12 |
| U04.11 | Saiu o número de testes. As referências do rascunho não estão no repositório; o extra agora diz isso e pede que o aluno aponte o que falta para conferir |
| U05.01 | Todos os copos no mesmo lugar claro; o sorteio decide quais ficam sob uma caixa escura com ar. A medida passou a ser a cor das folhas |
| U08.09 | O caso dos dois estudos virou a pergunta e também a resposta escrita. A escrita sobre passar de "Esperar" a "Rever" saiu; o reforço A treina algo parecido |
| U08.11 | O gabarito das dez frases aparece na parte 4, depois das respostas. Antes, vinha na resposta-modelo, que só abre depois de tudo escrito, e o campo novo ficaria sem saída |

As distâncias de Manaus (cerca de 1.700 km até Caracas e 1.900 km até Brasília) foram conferidas por cálculo com as coordenadas. As fontes que o GPT cita não foram reabertas nesta rodada.

## 8. Correção no extra de física quântica da U04 (25/12/2026)

- **Erro corrigido:** o texto dizia que a repetição foi "maior, feita por outros". O artigo de 2019 diz que ela foi encomendada
  por outro grupo, conduzida pelo mesmo pesquisador do estudo original e analisada pelo grupo que encomendou.
- **Fontes incluídas** em "Para consultar". Isso substitui a nota da U04.11 na seção 7. Consulta parcial (V2), em 22 e 25/12/2026.
- O extra continua opcional, sem o aceite do Flavio e sem revisão de especialista em física.

## 9. Fontes do Gemini para as unidades 5 a 8 (27/12/2026)

Conferência completa, com licenças: `/mnt/project-files/gemini/fontes-modulo1-u05-u08-conferidas-2026-12-27.md`. Nenhum erro de fato nas aulas. Cinco ajustes, sem o aceite do Flavio:

| Unidade | Mudança | Fonte |
|---|---|---|
| U05 | Texto opcional em português sobre grupo controle, antes do texto em inglês sobre Lind | [Pesquisa FAPESP, 2026](https://revistapesquisa.fapesp.br/as-origens-e-a-logica-do-grupo-controle/) |
| U07 | A linha do tempo ganhou as técnicas africanas de mineração em Minas Gerais | [Silva e Dias, 2020](https://educa.fcc.org.br/scielo.php?script=sci_arttext&pid=S1981-04312020000100122), que citam Paiva (2002). O texto de Paiva não foi aberto |
| U08 | Novo "Para consultar" sobre revisão por pares, separado do outro sentido de "revisão" | [Jornal da USP, 2017](https://jornal.usp.br/artigos/o-processo-de-validacao-do-conhecimento-cientifico/) e [Saber Ciência](https://saberciencia.tecnico.ulisboa.pt/aulas/pdfs/ciencia-em-acao-16.pdf) |
| U08 | Texto opcional sobre repetir estudos agora em português | [Pesquisa FAPESP, 2018](https://revistapesquisa.fapesp.br/para-prevenir-novas-crises/) |
| U08 | Holmes: palestra em 1928 e texto completo em 1931 | [Sociedade Geológica de Glasgow](https://geologyglasgow.org.uk/?p=1094) |
