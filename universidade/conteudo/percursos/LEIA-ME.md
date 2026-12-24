# Percursos da trilha da Universidade (Etapa 03)

Cada unidade com trilha interativa tem um arquivo `Mxx.Uyy.js` nesta pasta. A tela da Trilha lê os percursos
validados e monta tudo sozinha: **incluir a próxima unidade não exige mudar código**.

## Como incluir a próxima unidade (ex.: M01.U02)

1. Copie `MODELO.js.txt` para `M01.U02.js` (o nome do arquivo precisa ser o código).
2. Troque os textos pelo que saiu da curadoria. Materiais ainda não verificados ficam como `"pendente": true`.
3. Rode `python3 fonte/build_app.py`. O build **recusa** percurso com dado faltando ou inválido e diz o quê.
4. Rode `npm test` (o teste `testes/unidade/etapa03.test.js` confere todos os percursos).
5. Abra o app: a unidade aparece na Trilha como **disponível**. Ela só vira a **unidade ativa** (em estudo, a que a
   Biblioteca mostra em "Agora") quando o estudante chega a ela pelo percurso oficial da unidade anterior, depois da
   devolutiva.

## Piloto → conteúdo aprovado (registros separados)

- Com `"estado": "piloto"`, tudo o que o estudante registra (respostas, ajudas, conclusão, domínio, revisões,
  transferência, devolutivas) fica em `percursoPiloto["Mxx.Uyy@vN"]`, separado por versão. Nada disso entra no
  percurso oficial, na agenda de revisões do dia nem no registro antigo da unidade (`un`).
- Nova versão do piloto: aumente `versao`. A versão nova começa vazia; a anterior fica guardada e aparece em
  "Registros de piloto guardados", no Acompanhamento.
- Conteúdo aprovado: troque para `"estado": "aprovado"`. O percurso oficial (`percurso["Mxx.Uyy"]`) começa do zero;
  os registros do piloto continuam guardados, só para consulta. Nada é apagado nem copiado automaticamente.
- O piloto nunca avança a unidade ativa.
- Num módulo com mais de uma unidade, a seguinte fica travada até o estudo da anterior terminar. Terminar o estudo não dá
  domínio. Etapa que pode ser adiada fica pendente e não trava.

## Formato (o bloco entre `/* PERCURSO-INICIO */` e `/* PERCURSO-FIM */` é JSON)

| Campo | O que é |
|---|---|
| `codigo`, `versao`, `estado` | Código do currículo; versão (aumenta a cada revisão); `piloto` ou `aprovado` |
| `pergunta`, `metaDominio` | Pergunta central; meta definida antes da avaliação (D3 nas unidades introdutórias) |
| `objetivos` | `{ id, texto, meta }`. O domínio é registrado por objetivo (NA, D0–D5). Opcionais, sempre os três juntos: `criterio` (o que conta como a meta), `critico` (erro crítico) e `aplicar` (como o avaliador pergunta); vão para o resumo |
| `passos` | Percurso principal, na ordem |
| `aprofundamento` | Opcional (outra disciplina, idioma, obra cultural) |
| `recuperacao` | Aparece quando o estudante erra (`"aparecequando": "erros:<etapa de classificar>"`) |

Toda etapa tem **obrigatoriamente**: `id`, `titulo`, `objetivo`, `duracao` (minutos), `instrucao`, `recurso`,
`ferramenta`, `evidencia`, `camada` (`principal`, `aprofundamento` ou `recuperacao`) e `tipo`:

- `registro`: campos de texto (`campos: [{ id, rotulo }]`). A primeira resposta fica guardada como original; correções
  e ajudas são registradas à parte, com data. Opcional: `pontos` (texto da aula), `provisorio`, `debate` (debate com o Q).
- `registro` com `blocos` (`{ id, titulo, texto, itens, campos }`): partes que abrem uma por vez. `itens` são perguntas de toque
  (`{ id, texto, opcoes, certo, exp }`), com retorno na hora. Comece por toques e peça escrita aos poucos (22/12/2026).
- `classificar`: `opcoes` e `itens` (`{ id, texto, certo, exp }`). A primeira escolha fica guardada.
- `fontes`: `materiais`. Use `ref` (ID do catálogo, sem duplicar a obra) ou os campos de um material novo: `tipo`
  (Artigo, Livro, Texto, Vídeo, Áudio, Filme, Série, Música, Demonstração), `titulo`, `autoria`, `link` (https),
  `paginas` ou `minutos`, `acesso`, `verificacao` (V0–V4), `extensao` (extensão consultada) e `roteiro`
  (`antes`, `durante`, `depois`). Lacuna ainda sem fonte verificada: `{ "pendente": true, "funcao": "..." }`.
  Material pendente **não pode** ser marcado como concluído. **Não invente referências para cobrir lacunas.**
- `laboratorio`: campos do experimento (condições, previsão, observação, hipótese, teste, limites), `semIA` (alternativa
  manual), `origem` (`reusar`, `adaptar`, `integrar` ou `criar`) e `modelo` (resposta-modelo, mostrada só depois que
  todas as partes forem guardadas).
- `avaliacao`: "Copiar resumo para avaliação" e registro da devolutiva antes de seguir.

IDs de etapas, campos e itens não mudam depois de usados: as respostas salvas no aparelho são ligadas a eles.

## Campos opcionais (piloto v2, 21/12/2026)

| Campo | Onde | O que faz |
|---|---|---|
| `opcional: true` | campo | Não é exigido para marcar a etapa como feita |
| `blocos` | etapa `registro` | `[{ id, titulo, texto: [parágrafos], campos }]`: abre um bloco por vez, depois da resposta do anterior |
| `contraste` | bloco | `{ ideia, sim, nao, porque }`: exemplo, contraexemplo e motivo; só aparece depois de responder ao bloco |
| `consulta` | etapa | `[{ id, titulo, texto?, tabela?: { cab, linhas }, fluxo?: [[de, para]] }]`: material "Para consultar" |
| `pistas` | etapa (nunca na `avaliacao`) | Pistas graduais; cada uma aberta vira ajuda registrada ("Pista do app") |
| `retornoAoFinal`, `depois`, `camposDepois` | etapa `classificar` | Retorno só depois de todas as escolhas; `campos` da etapa vêm antes e travam as escolhas |
| `posicaoMateriais` | etapa `fontes` | Quantos campos aparecem antes da lista de materiais (padrão 1) |
| `opcional`, `trecho` | material | Marca complementar; trecho indicado da fonte |
| `revisoesTarefas` | percurso | `[{ dias, tarefa, depois }]`: tarefa sem consulta de cada revisão. Com `depois` (opcional), a revisão tem duas telas: o resultado só aparece depois da previsão guardada |

Texto com `**negrito**` é aceito; nada mais de marcação. O rascunho automático fica em `rascunhos`, os blocos abertos em
`blocos` e as pistas em `pistas`, dentro do mesmo registro (coberto pelo backup).

## Diagnóstico do módulo

Um arquivo `conteudo/diagnosticos/Mxx.js` por módulo: `{ modulo, versao, titulo, minutos, instrucao, perguntas }`, com perguntas
de alternativa (`{ id, unidade, texto, opcoes, certo, exp }`) que cobrem todas as unidades. Vem antes da primeira etapa, não dá
nota nem domínio, e fica em `percursoPiloto["Mxx.U00@vN"]`. Módulo sem arquivo não tem diagnóstico.

## Campos opcionais (piloto v3.1, 23/12/2026)

| Campo | Onde | O que faz |
|---|---|---|
| `rotulo` | percurso | Nome da versão na tela (ex.: `v3.1`); `versao` continua inteiro e define o registro |
| `termos` | percurso | `{ "palavra em minúsculas": "definição" }`: a palavra em `**negrito**` vira um botão que abre a definição |
| `sondagem` | percurso | Perguntas `um` e `dois`: aparece uma, opcional, conforme o acerto no diagnóstico |
| `palpite: true` | pergunta de toque | Sem `certo`: não conta como acerto nem erro |
| `depois: true` | item de `classificar` | Frase com `opcoes` próprias, mostrada depois das primeiras |
| `figura`, `textoDepois` | bloco (`figura` também na etapa) | Figura de `app/figuras.js` e parágrafos abaixo dela |
| `inicio` | campo | Começo de frase para completar; a resposta guarda a frase inteira |
| `relembrar` | etapa | `[{ rotulo, de: "etapa:campo" }]`: mostra respostas anteriores para comparar |
| `adiavel: true` | `laboratorio` do percurso principal | Deixa seguir sem os materiais; a prática fica pendente, não feita |

Pergunta com 3 opções ou mais dá uma segunda tentativa; a primeira escolha é a que conta. Use `dica` (opcional) para
dizer onde olhar, sem entregar a resposta; ela aparece só depois do primeiro erro. Escreva `exp` para servir a quem acertou e
a quem errou (nada de "você identificou"). Dê o palpite antes da explicação,
use erros plausíveis de tamanho parecido e não repita padrão na ordem das respostas (o teste `etapa03.test.js` confere).

Desde a v3.2: `retornoDepois: true` no bloco mostra o `textoDepois` só depois das respostas; `exemplo` no campo abre
"Comparar com um exemplo" depois de confirmar a resposta.
