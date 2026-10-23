# Item 10 — Ler arquivos da pasta `biblioteca/` (desenho, sem código)

Documento de desenho (23/10/2026; Opus, esforço alto), já corrigido depois da revisão independente
(seção no fim). Nada aqui governa o QUANTUM; as regras que governam ficam no `PROJETO.md` e só mudam na
tarefa de código, depois do "pode implementar" do Flavio. Esta etapa não muda nenhum `.py`.

## O que muda para o Flavio

O Flavio coloca arquivos de texto (`.txt` e `.md`) numa pasta `biblioteca/`, dentro da pasta do
QUANTUM. Dois comandos novos:

- `biblioteca` — lista os arquivos que o QUANTUM pode ler (nome e tamanho);
- `biblioteca <nome>` — mostra a parte 1 do arquivo; `biblioteca <nome> parte 2` mostra a parte 2.

Logo depois de ver uma parte, o Flavio pode digitar `analisar` (o mesmo comando de hoje), e **só o
modelo local** analisa **exatamente a parte que está na tela**. O arquivo **nunca** vai a um serviço de
nuvem: nem pela conversa, nem pelo `analisar nuvem`, nem pelo verificador, plano B, modo automático ou
planejador.

O QUANTUM **só lê**: nunca cria, muda, move nem apaga nada na pasta (nem a própria pasta).

## Etapa e autonomia

Etapa: perceber. Autonomia: observação. Nenhum degrau novo: são duas ferramentas `leitura` do portão
(executam sem perguntar e ficam registradas na auditoria), como `estado_sistema` e `auditar_codigo`.

## Onde fica no registro do portão

- Módulo novo `biblioteca.py`, no molde do `auditoria_codigo.py` (T20b):
  - `listar_biblioteca` — risco `leitura`, **sem argumentos**;
  - `ler_biblioteca` — risco `leitura`, argumentos exatos `{"nome": <texto>, "parte": <inteiro>}`.
    `nome`: texto de 1 a 120 caracteres, todos imprimíveis; `parte`: `type(parte) is int` (um `True`
    não serve), de 1 a 300. Argumento a mais, a menos ou fora disso falha **antes** de listar ou abrir.
- O `main.py` confere o mesmo formato **antes** de propor a ação ao portão: um nome de 500 caracteres
  ou com invisíveis é recusado ali e nem chega à auditoria.
- O `main.py` junta `**REGISTRO_BIBLIOTECA` no registro do portão do `Nucleo`, ao lado de
  `**REGISTRO_AUDITORIA_CODIGO`. `autorizacao.REGISTRO_FERRAMENTAS` continua vazio e o
  `autorizacao.py` não muda.
- A pasta é **fixa**: `<pasta do biblioteca.py>/biblioteca`. Não há argumento, variável de ambiente
  nem configuração que a troque (uma variável poderia apontar para `dados/` ou para `C:\Users`).
- Fica **fora** do catálogo do planejador (I2) e das propostas por frase (A2): nenhum modelo pode
  pedir para ler um arquivo; só o comando digitado o faz.

## A pasta `biblioteca/`

- Fica na raiz do projeto, ao lado de `dados/`, e **não dentro** dela: `dados/` nunca é lida nem
  listada por ferramenta nenhuma (regra da T20b), e a biblioteca precisa ser listada.
- **O código nunca a cria.** Se ela não existe, a tela diz como criar (`mkdir biblioteca` no
  PowerShell, na pasta do QUANTUM) e nada mais acontece.
- **Fora do Git:** o `.gitignore` ganha a linha `biblioteca/`. Os arquivos podem ser anotações de
  estudo, trabalhos ou textos pessoais; nunca devem ir ao GitHub. A auditoria do código (T20b, R3)
  passa a exigir essa linha e a acusar qualquer caminho `biblioteca/…` rastreado pelo Git (D6).
- **Fora do alcance dos agentes de IA** (D7): Claude Code e Gemini não leem o conteúdo da pasta, como
  já não leem `dados/`. Os testes usam só pastas temporárias. No clone do Gemini (`quantum-gemini`) a
  pasta deve ficar vazia ou não existir.

## O que pode ser lido (lista fechada)

Um arquivo só é lido se passar por **todas** as travas abaixo, numa função única, nesta ordem:

1. **A pasta é ela mesma:** `os.lstat("biblioteca")` diz pasta (`S_ISDIR`), não atalho (link
   simbólico ou ponto de nova análise do Windows, como a junção), e `normcase(realpath)` dela é
   exatamente `normcase(<projeto real>/biblioteca)`. Uma junção para `Documentos` ou para `dados/` é
   recusada e nada é listado.
2. **Só o primeiro nível:** subpastas não são abertas (aparecem pelo nome, "subpasta, não lida").
3. **Extensão:** `.txt` ou `.md` (sem diferenciar maiúsculas). Nada mais. Os arquivos pessoais do
   QUANTUM são `.json`/`.jsonl` e já caem aqui.
4. **Nome:** até 120 caracteres, todos imprimíveis (`isprintable`, que já recusa surrogate solto e
   caractere de uso privado); não começa com `.` (`.env`, ocultos) nem com `~$` (temporário do Word);
   não começa com `quantum_` (comparado sem acento e sem maiúscula); não termina em ponto nem espaço;
   não é nome reservado do Windows (`CON`, `NUL.txt`, `COM1.md`…, por `os.path.isreserved`, que existe
   desde o Python 3.13). Nomes que começam com `dados` **são aceitos** aqui (D1): a T20b os recusa
   porque lê o projeto inteiro; na biblioteca, um `dados_experimento.md` é comum para um estudante, e
   a pasta `dados/` não pode estar lá dentro (só o primeiro nível é lido).
5. **Arquivo comum de verdade:** `os.lstat` (nunca `DirEntry.stat()`, que no Windows devolve
   `st_ino` e `st_nlink` zerados) diz arquivo regular, não é atalho nem ponto de nova análise, e
   `st_nlink == 1` (um hard link pode ser o mesmo arquivo de `dados/`). `st_ino == 0` (FAT, exFAT,
   pasta de rede) é recusado: sem ele a trava 8 não funciona.
6. **Caminho real dentro da biblioteca:** `normcase(realpath)` do arquivo fica em
   `<projeto real>/biblioteca`, no primeiro nível.
7. **Tamanho:** até 1 MB (`MAX_BYTES_ARQUIVO`), conferido no `lstat` e de novo depois de ler (lê no
   máximo 1 MB + 1 byte).
8. **Mesmo arquivo na abertura — pode abrir, nunca lê:** no Windows não existe `O_NOFOLLOW`; se o
   arquivo for trocado por um atalho entre a trava 5 e a abertura, o `open` abre o destino (talvez um
   arquivo de `dados/`). Por isso a função única de abertura do módulo abre em `"rb"`, chama
   `os.fstat` **antes de qualquer `read`** e só lê se `st_dev` e `st_ino` forem os mesmos do `lstat`,
   com `st_nlink == 1` e o mesmo tamanho limite. Se não forem, fecha sem ler um byte. (A T20b não tem
   essa trava e lê junto com a abertura; aqui o conteúdo vai a um modelo, por isso o cuidado a mais.)
9. **Texto de verdade:** decodifica como UTF-8 estrito (aceita o BOM do Bloco de Notas). Byte nulo
   (`\x00`) ou UTF-8 inválido: recusa com "salve o arquivo como UTF-8" — nunca adivinha a codificação
   e nunca mostra a mensagem da exceção (ela traz bytes do arquivo). Fim de linha `\r\n` vira `\n`.

**O nome digitado nunca vira caminho.** `ler_biblioteca` lista a pasta de novo e procura, entre os
arquivos que passaram nas travas 1 a 6, um nome **igual** ao digitado (comparado em NFC e sem
maiúscula) ou, se não houver, um único arquivo cujo nome sem a extensão seja igual. Não acha, ou
acha dois: recusa e sugere `biblioteca`. Assim `..\dados\quantum_facts.json`, `C:\…`,
`nota.txt:fluxo` (fluxo alternativo do NTFS) e `CON` nunca chegam ao `open`: não estão na lista.

**`parte N` no fim sempre é a parte.** `biblioteca capitulo parte 2` é a parte 2 de `capitulo`
(`capitulo.md`), nunca o arquivo `capitulo parte 2.md`; para esse, digite com a extensão
(`biblioteca capitulo parte 2.md`). O número é só `[0-9]{1,3}` (dígitos ASCII: `２` não vale).

**Arquitetura do módulo (conferida por teste com a árvore do código, `ast`):** só `_listar` lista
pasta (`os.scandir`) e só `_abrir_sem_ler_se_trocado` abre arquivo (`open` em `"rb"`). Ficam
proibidos no módulo: `open` fora dessa função, `os.open`, `io.open`, `codecs.open`, qualquer
`pathlib` que abra ou leia (`open`, `read_text`, `read_bytes`), `os.listdir`, `os.walk`, `glob`,
`scandir` fora de `_listar`, `DirEntry.stat`, e tudo que grava ou muda: `write`, `mkdir`, `makedirs`,
`remove`, `unlink`, `rename`, `replace`, `rmdir`, `shutil`, `tempfile`. Os testes também espionam as
duas funções para provar que nada proibido chega a elas.

## O que nunca é lido

- Nada fora de `biblioteca/` (nenhum caminho é montado a partir do que o Flavio digita).
- Subpastas da biblioteca, atalhos, junções, hard links, arquivos acima de 1 MB, arquivos em disco sem
  número de arquivo (`st_ino == 0`).
- Arquivos de outro tipo (`.pdf`, `.docx`, `.jpg`, `.py`, `.json`…), mesmo dentro da pasta.
- Nomes ocultos, temporários, `quantum_*`, reservados ou com caractere invisível (trava 4).

**O que fica de fora aparece só pelo nome**, com o motivo, na listagem (`relatorio.pdf — tipo não
lido`, `diario/ — subpasta, não lida`, `atalho.txt — atalho, não lido`), até 30 linhas. O nome passa
por `limpar_linha` (sem códigos de terminal) e, só para a tela, troca por `?` todo caractere que não
seja imprimível (surrogate solto, uso privado, não atribuído), para o `print` nunca quebrar.

## Listagem

`biblioteca` mostra só **nome e tamanho** (do `lstat`), até 200 arquivos ("e mais N"); **não abre
nenhum arquivo**. O número de partes só é calculado em `biblioteca <nome>`, que abre um arquivo só.

## Partes e texto final

O texto que aparece na tela e o texto que o modelo recebe são **o mesmo**, montado uma única vez:

1. bytes → UTF-8 estrito → `\r\n` vira `\n`;
2. **texto final = `limpar_para_modelo` (`limpeza_texto.py`)** aplicado ao texto inteiro: tira códigos
   de terminal e invisíveis (inclusive ZWJ/ZWNJ) e aplica NFKC — a mesma limpeza que o `analisar` faz
   hoje com toda fonte. O total de invisíveis removidos aparece na tela. (Não se usa
   `limpar_paragrafos`, que junta espaços e guarda ZWJ: o texto mostrado seria diferente do analisado.)
3. **só depois** o texto final é dividido em partes de até 4.000 caracteres e 6.000 bytes UTF-8, os
   limites do `analisar` (`LIMITE_FONTE_CARACTERES`, `LIMITE_FONTE_BYTES`). Como o NFKC já foi
   aplicado antes do corte (ele pode aumentar o texto: `ﬁ` vira 2 caracteres, `½` vira 3, U+FDFA vira
   18), o `_limitar_fontes` do `analisar` não muda nada: uma conferência no código recusa a análise se
   o texto depois dele for diferente do mostrado. O corte cai no último fim de linha da parte, se ele
   estiver na segunda metade; senão, no limite.

Partes numeradas de 1 a N; parte fora disso: recusa, dizendo quantas há.

## Saída

```
Arquivo local biblioteca/fotossintese.md — parte 1 de 3 (4.000 de 10.512 caracteres;
só neste computador; conteúdo não verificado; invisíveis removidos: 0):
  │ # Fotossíntese
  │ ...
Próxima parte: biblioteca fotossintese.md parte 2. Para analisar esta parte no modelo local: analisar.
```

- Cada linha vai com `  │ `, para não forjar rótulos como "Sistema:" (regra de contexto do
  `PROJETO.md`).
- Em modo de nuvem (`usar nuvem`, `usar groq`), a parte é mostrada do mesmo jeito (nada sai), com uma
  linha a mais: "O arquivo não foi enviado; o que você digitar na conversa vai ao <serviço>."
- O resultado da ferramenta é JSON com `origem="biblioteca"`, nome, parte, total de partes e texto.
- **Auditoria do portão** (`dados/quantum_auditoria.jsonl`): as linhas de sempre de uma ferramenta
  `leitura` — proposta (ferramenta, hash, risco, argumentos `{"nome", "parte"}`) e resultado (`ok` ou
  erro). **O conteúdo nunca é gravado** (o portão grava só "ok" ou o tipo do erro). O nome digitado
  é gravado, limitado a 120 caracteres imprimíveis, e fica em `dados/`, fora do Git.

## Como o conteúdo entra (ou não) no modelo local

Existe **um único caminho** do conteúdo até um modelo: o comando `analisar`, digitado logo depois de
`biblioteca <nome>`.

1. **Campo próprio, nunca a `ultima_fonte`.** `biblioteca <nome>` que deu certo guarda a parte em
   `self.parte_biblioteca` (só na memória do programa, RAM; nada vai para disco; ao fechar o QUANTUM,
   some) e **zera** `self.ultima_fonte`. Qualquer comando que grave uma fonte nova (`wikipedia`,
   `pesquisar`, `artigos`, `ler`) zera `self.parte_biblioteca`. Assim só existe uma "última coisa
   mostrada", e o `analisar nuvem`, o passo `analisar` do planejador e qualquer leitor futuro da
   `ultima_fonte` **nem enxergam** o arquivo.
2. **Só o `analisar` local lê o campo.** Se `self.parte_biblioteca` existe, o `analisar` monta uma
   fonte `F1` (rótulo `biblioteca/<nome>, parte N`, link vazio, o texto final da parte) e segue os
   filtros da T21 fase 1a: só modo local; recusa modelo com `cloud` no nome; instruções fixas; o texto
   entra como dado (JSON, sem `<` nem `>`) entre marcas com `nonce`; trecho com ordens para a IA pede
   `sim`; pergunta de até 300 caracteres; a saída passa por `filtrar_saida` e `conferir_linhas`, **só é
   mostrada e nunca é gravada**. Os trechos do `main.py` que mudam para isso (o `analisar` escolher
   entre a parte e a `ultima_fonte`, os tipos aceitos no `_preparar_fontes_e_pergunta` e a escolha do
   modelo) passam a governar o sistema (D5). `compreensao.py` não muda.
3. **Modelo exato `gemma4:e2b`** (D4): depois da troca automática de sempre, o `analisar` de uma parte
   da biblioteca confere `nome_modelo == "gemma4:e2b"` (o `status()` real, qualquer que seja a fixação)
   e recusa qualquer outro, dizendo como voltar (`usar local`). O cliente local já é fixo em
   `http://127.0.0.1:11434` (`OLLAMA_HOST_LOCAL`): a variável `OLLAMA_HOST` não desvia o pedido.
   **Proposta D9:** conferir também a impressão digital (`digest`) do `gemma4:e2b` instalado contra o
   valor que o Flavio tem hoje (lista de permitidos, fecha o apelido de nuvem da T26b; veja D9).
4. **O planejador (I2) nunca analisa um arquivo da biblioteca:** o passo `analisar` dele só vale logo
   depois de `pesquisar` ou `wikipedia` no mesmo plano (`planejador.py`), e usa a `ultima_fonte`, que
   não guarda o arquivo (item 1). O prompt do planejador recebe só o pedido digitado (`main.py`).

A **conversa normal nunca recebe o conteúdo**, nem em modo local: o comando é tratado antes de tudo e
nada dele chega a `memoria.adicionar`; então não vai à janela de 8 mensagens, não fica no
`quantum_memory.jsonl` e não pode ir a uma nuvem depois (um registro de conversa em modo de nuvem iria
ao serviço na pergunta seguinte). Quem quiser perguntar sobre o arquivo usa o `analisar`.

## Travas de privacidade (cada caminho de vazamento)

| Caminho possível | Como fica fechado | Prova (teste) |
|---|---|---|
| `analisar nuvem` | Barreira estrutural: o arquivo não está na `ultima_fonte` que o `analisar nuvem` lê (item 1). Trava a mais: se `parte_biblioteca` existe, o `analisar nuvem` recusa logo no início ("arquivo da biblioteca é só local") e não chama nada. Por último, a frase `CONFIRMO A ACAO IRREVERSIVEL` do portão. Atenção: o `analise_nuvem.validar_pedido` (só `wikipedia`/`pesquisar`) **não é camada independente**: ele confere o `tipo_fonte` que o próprio `main.py` informa | um teste por barreira, desligando a outra com `patch`: (1) sem a recusa do início, a `ultima_fonte` vazia ainda impede o envio; (2) com a `ultima_fonte` forçada a ter o texto, a recusa do início impede; espião no Ollama Cloud e no Groq: nenhuma chamada |
| Conversa e memória | O comando é tratado antes de tudo e devolve `True`: nem o comando nem o conteúdo chegam a `memoria.adicionar` | memória temporária: o texto-sentinela do arquivo e o nome não aparecem no arquivo de memória |
| Erro de digitação do comando | `bibliotca notas.md parte 2` iria à conversa (e à nuvem, em modo de nuvem) com o nome do arquivo. A primeira palavra parecida com `biblioteca` (comparação do `difflib`, com qualquer número de palavras) é recusada com "Você quis dizer biblioteca?" e não vai ao modelo (D8) | `bibliotca`, `bibloteca`, `Bibliotecas` recusados sem chamar provedor |
| Verificador, plano B, modo automático | Só recebem a pergunta e a resposta da conversa (e o contexto do mesmo serviço); o conteúdo nunca está lá | conversa depois de `biblioteca`: o sentinela não aparece em nenhuma chamada a provedor (espião em todos, molde da T26) |
| Planejador (I2) e A2 | Fora do catálogo e das frases; o `analisar` do plano só vem depois de `pesquisar`/`wikipedia` e lê a `ultima_fonte`, que não tem o arquivo | catálogo sem `biblioteca`; plano só com `analisar` recusado; "leia o arquivo x.md" não vira proposta; prompt do plano sem o sentinela |
| `pesquisar`, `wikipedia`, `artigos`, `cve`, `ler` | Mandam só o que foi digitado, depois do `s` (D9-b); o conteúdo nunca vira consulta | — (regra já provada nesses módulos) |
| Auditoria do portão | Só ação e argumentos (nome até 120 caracteres, parte); nunca o resultado | arquivo de auditoria temporário sem o sentinela; nome de 500 caracteres recusado antes do portão |
| Git e GitHub | `biblioteca/` no `.gitignore`; R3 da auditoria do código acusa a linha faltando e caminho rastreado | testes da R3 com `biblioteca/` |
| Agentes de IA | Regra de processo (`CLAUDE.md`, `GEMINI.md`, regra 8 do `PROJETO.md`) e, proposta na D7, regra técnica: `deny` de `Read(biblioteca/**)` nas configurações do Claude Code e `.geminiignore` para o Gemini. O `grep` (ripgrep) já respeita o `.gitignore`; `Read` e `cat` não | — (configuração; o Flavio decide) |
| Experiências, fatos | Só recebem o que o Flavio digita em `registrar experiencia`; `fatos` não mudam | o sentinela não aparece em fatos nem experiências temporários |
| Mensagens de erro | Dizem o nome e o motivo, nunca trecho do conteúdo (a exceção de decodificação não é mostrada) | arquivo inválido com sentinela: o sentinela não aparece na tela |
| Log do Ollama | Com `OLLAMA_DEBUG` ligado, o servidor do Ollama pode gravar o prompt no `server.log` dele, fora do projeto (no mesmo computador). Limite conhecido: não ligar `OLLAMA_DEBUG` | — |
| Janela (T30) | Só espelha o terminal, no próprio computador | — |

**Exceção nomeada:** nenhuma. Este desenho não cria exceção à regra "nada criado em modo local vai à
nuvem"; ele a estende: **arquivo da biblioteca nunca vai à nuvem, em modo nenhum.**

## PDF (decisão do Flavio, D2)

Ler PDF pede uma biblioteca de fora, e ler PDF é ler um formato complexo feito por terceiros.

- **(a) Sem PDF por enquanto (recomendado).** Para artigo público, o `ler <link>` já lê o PDF pela Jina
  (teste da T19c). Para PDF local, copiar o texto para um `.txt`.
- **(b) `pypdf`, numa tarefa própria (10b), se o Flavio quiser.** É Python puro (sem programa externo).
  Riscos: a dependência entra no `requirements.txt` (versão fixa) e já teve falhas de laço infinito e
  de memória com PDFs malformados; dentro do QUANTUM não há como dar tempo-limite sem `subprocess`
  (proibido), então um PDF malicioso pode travar o programa até o Ctrl+C. Exigiria: limite de bytes e
  de páginas, Ctrl+C tratado, a mesma lista de travas acima e um desenho próprio com revisão Opus.
  Limites conhecidos do texto de PDF (T19c): cabeçalhos colados e palavras partidas na quebra de linha.
- **(c) Programa externo (`pdftotext`):** fora, porque pede `subprocess`.

## Limites

- Só UTF-8: um `.txt` salvo como ANSI ou "Unicode" (UTF-16) é recusado com a dica de salvar como UTF-8.
- O texto mostrado já vem com NFKC (por exemplo, `½` aparece como `1⁄2`): é o preço de mostrar
  exatamente o que o modelo recebe.
- O `analisar` vê uma parte por vez (cerca de 4.000 caracteres): não compara partes nem o arquivo
  inteiro. Pedir o resumo de um livro inteiro não cabe nesta etapa.
- A análise local é fraca: o `gemma4:e2b` fez **16/28** no Bloco G (10–11/10, pensamento desligado;
  falha crítica não informada naquela medição), abaixo do critério 21/28 que a T21 usa. É ajuda, não
  verdade: a tela continua dizendo "não verificada" e o ✓ só prova que o trecho existe no arquivo.
  Uma rodada do Bloco G com o `gemma4:e2b` para conferir falha crítica é opcional (medição do Flavio).
- Sem a D9, um apelido de modelo de nuvem criado à mão no Ollama com o nome `gemma4:e2b` não é
  detectado (limite da T26b, em "Depois"); exige ação manual do Flavio, que nunca deve fazê-la.
- Segredos dentro de um arquivo (uma chave colada numa anotação) aparecem na tela e vão ao modelo local:
  tudo fica no computador. O QUANTUM não mascara o conteúdo.
- Arquivo trocado por outro processo depois das travas: a trava 8 fecha sem ler; um arquivo alterado
  (sem troca) durante a leitura pode sair misturado (é só leitura, sem dano).

## Previsões (escritas antes do código)

- P1: a suíte ganha de 50 a 80 testes e continua toda passando (hoje 1644).
- P2: `biblioteca` com 200 arquivos (nenhum é aberto) e `biblioteca <nome>` com 1 MB levam menos de
  0,5 s.
- P3 (PC do Flavio): um `.md` salvo no Bloco de Notas do Windows 11 (UTF-8) abre; o mesmo texto salvo
  como ANSI dá a mensagem de UTF-8; uma junção `biblioteca` apontando para `Documentos` é recusada.
- P4: `analisar` de uma parte de 4.000 caracteres com `gemma4:e2b` leva o mesmo tempo que o de uma
  fonte da Wikipédia do mesmo tamanho (diferença de até 30%).

## Guardas (testes previstos em `tests/test_item10_biblioteca.py`)

1. Registro: `listar_biblioteca` sem argumentos e `ler_biblioteca` com `nome` e `parte`, os dois
   `leitura`; argumento extra, faltando, `parte=True`, `parte=0`, `parte=301`, nome vazio, de 121
   caracteres ou com invisível falha sem listar nem abrir; o `Nucleo` tem as duas; o catálogo do
   planejador e a A2 não.
2. Nunca lê: pasta falsa com `dados/` e `notas.txt` fora da biblioteca, subpasta, `.env.txt`,
   `quantum_memory.md`, `~$x.md`, `CON.txt`, `nota.txt.` (ponto final), `.pdf`, `.json`, arquivo de
   1 MB + 1, hard link para um arquivo de fora, junção da própria `biblioteca` para fora e (se o
   Windows deixar) link simbólico. Espião em `_listar` e `_abrir_sem_ler_se_trocado` falha o teste
   **antes** de abrir algo proibido; os sentinelas nunca aparecem no resultado; o que ficou de fora
   aparece só pelo nome. `dados_experimento.md` **é** lido (D1).
3. Nome digitado: `..\dados\x`, caminho absoluto, `x.txt:fluxo`, `CON`, nome com invisível ou código de
   terminal, nome que não existe e dois candidatos sem extensão: recusa sem abrir nada. `capitulo parte
   2` com `capitulo.md` e `capitulo parte 2.md` na pasta: é a parte 2 de `capitulo.md`.
4. Troca na abertura (trava 8): com `fstat` diferente do `lstat` (simulado), um espião no **objeto de
   arquivo** prova que `read` não foi chamado; `st_ino == 0` recusa antes de abrir.
5. Texto: UTF-8 com e sem BOM abre; ANSI, UTF-16 e byte nulo recusam sem mostrar o conteúdo; `\r\n`
   vira `\n`; invisíveis e códigos de terminal saem e são contados.
6. Partes: 4.000 caracteres e 6.000 bytes (texto com acentos e emojis), corte no fim de linha,
   parte 0, parte N+1 e parte fora do formato (`parte ２`).
7. Texto mostrado = texto analisado: parte com `ﬁ`, `½`, U+FDFA, emoji com ZWJ e uma parte exatamente
   no limite; o texto da fonte depois de `_limitar_fontes` é igual ao mostrado, e o prompt contém
   exatamente ele.
8. `analisar`: aceita a parte da biblioteca no modo local com `gemma4:e2b`; recusa com `gemma3:1b`
   (mesmo sem fixação), com outro modelo fixado, com `cloud` no nome e fora do modo local.
9. Campo próprio: depois de `biblioteca x.md`, `ultima_fonte` é `None`; depois de `wikipedia y`,
   `parte_biblioteca` é `None` e o `analisar` usa a Wikipédia.
10. `analisar nuvem` com a parte na memória: um teste por barreira, como na tabela; nenhuma chamada a
    provedor de nuvem.
11. Vazamento: depois de `biblioteca x.md`, uma conversa em modo local e outra em modo de nuvem não
    levam o sentinela a nenhum provedor, à memória, aos fatos, às experiências nem à auditoria.
12. Comando: `biblioteca`, `biblioteca x.md`, `biblioteca x.md parte 2`, `Biblioteca X.MD`; com o freio
    `parar`, recusado; Ctrl+C avisa e a conversa segue; texto que começa com `biblioteca` ou com uma
    palavra parecida nunca vai ao modelo (D8).
13. Pasta: não existe (mensagem, nada criado), é atalho ou junção (recusa), é arquivo (recusa), vazia;
    a listagem não abre nenhum arquivo (espião).
14. Arquitetura (pela árvore do código): o módulo só importa a biblioteca padrão, `autorizacao` e
    `limpeza_texto`; nenhuma chamada da lista proibida da seção "Arquitetura do módulo"; passa na R1
    da auditoria do código.
15. R3 da auditoria do código: sem `biblioteca/` no `.gitignore` dá achado; caminho `biblioteca/…`
    rastreado no índice dá achado; a linha "Nunca lidos" da tela cita `biblioteca`.

## Arquivos que mudam (na tarefa de código)

`biblioteca.py` (novo), `tests/test_item10_biblioteca.py` (novo), `main.py` (registro, comando,
exibição, campo `parte_biblioteca`, `analisar` e `analisar nuvem`, `VERSAO` 1.25.0), `comandos.py`
(ajuda e sugestão), `auditoria_codigo.py` e `tests/test_t20b_auditoria_codigo.py` (R3 e texto da tela,
D6), `.gitignore`, `PROJETO.md`, `CLAUDE.md`, `GEMINI.md`, `ARQUITETURA.md`, `HISTORICO.md`,
`BACKLOG.md`, `avaliacoes/METRICAS.md`; com a D9, também `ai_engine.py` (ler o `digest`). 
`analise_nuvem.py`, `compreensao.py` e `autorizacao.py` **não mudam**. Revisão independente Opus alto,
uma rodada (governa o sistema e mexe em privacidade).

## Decisões do Flavio (com a recomendação)

**Aprovadas em 23/10/2026 ("todas como recomendado").** Na D9 (a), falta o Flavio passar o ID do
`gemma4:e2b` que o `ollama list` mostra; a tarefa de código pede esse ID antes de gravar o valor. Na D7,
a regra `deny` nas configurações do Claude Code entra com esse "sim".

- **D1. Pasta fixa `biblioteca/` na raiz do projeto**, sem configuração, nunca criada pelo código, só o
  primeiro nível, e nomes `dados*` aceitos dentro dela (a extensão e o primeiro nível já barram os
  arquivos pessoais do QUANTUM). Recomendado: sim. (Subpastas podem vir depois, com as mesmas travas.)
- **D2. PDF:** opção (a), sem PDF nesta tarefa. Recomendado: (a); (b) só numa tarefa própria.
- **D3. O conteúdo pode ir ao `analisar` local**, uma parte por vez, a parte que está na tela; nunca à
  conversa nem a modelo de nuvem. Alternativa mais curta: só mostrar nesta tarefa e ligar o `analisar`
  numa seguinte. Recomendado: incluir o `analisar` local (reaproveita os filtros da T21, que já governam;
  o risco é de qualidade, 16/28, não de privacidade).
- **D4. Modelo exato `gemma4:e2b`** no `analisar` de arquivo da biblioteca, conferido pelo nome real
  depois da troca automática. Recomendado: sim.
- **D5. Passam a governar o sistema:** `biblioteca.py`, `tests/test_item10_biblioteca.py` e os trechos
  do `main.py` que ligam as ferramentas, guardam `parte_biblioteca`, decidem o que o `analisar` usa e
  qual modelo, e a recusa do `analisar nuvem`. É a primeira ferramenta cujo conteúdo lido do disco vai
  a um modelo. Recomendado: sim.
- **D6. `biblioteca/` no `.gitignore` e na R3 da auditoria do código**, e citada em "Nunca lidos" na tela
  (muda o `auditoria_codigo.py`, que governa). Recomendado: sim.
- **D7. Agentes de IA não leem `biblioteca/`**: regra no `CLAUDE.md`, no `GEMINI.md` e na regra 8 do
  `PROJETO.md` e, como trava técnica, `deny` de `Read(biblioteca/**)` (e de `dados/**`) nas
  configurações do Claude Code do projeto e um `.geminiignore`. Recomendado: sim; a configuração das
  permissões é feita pelo Flavio ou com o "sim" dele.
- **D8. Texto que começa com a palavra `biblioteca`, ou com uma palavra parecida, é sempre o comando
  local** e nunca vai a modelo (assim "biblioteca notas" sem extensão, ou "bibliotca notas.md", não
  leva o nome do arquivo à nuvem). Custo: uma pergunta como "Biblioteca de Alexandria existiu?" precisa
  ser reescrita ("A Biblioteca de Alexandria…"). Recomendado: sim.
- **D9. Impressão digital do modelo (novo, da revisão).** O nome não prova que o `gemma4:e2b` é local
  (apelido da T26b). Opções: (a) guardar no código o `digest` do `gemma4:e2b` que o Flavio tem (ele
  roda `ollama list` e copia o ID) e recusar o `analisar` da biblioteca se o modelo instalado tiver
  outro — lista de permitidos, fecha o apelido; custo: depois de um `ollama pull gemma4:e2b` que traga
  versão nova, a análise da biblioteca fica recusada até atualizar o valor (mudança num trecho que
  governa); (b) perguntar ao `/api/show` se o modelo é remoto (os nomes dos campos ainda não foram
  confirmados num Ollama real: lista de proibidos, mais fraca); (c) deixar em "Depois". Recomendado:
  (a), com teste simulado e conferência no PC do Flavio antes do "pode juntar".

## Revisão independente (23/10, Opus, esforço alto, só leitura, uma rodada)

Nada crítico: nenhum caminho do conteúdo à nuvem, memória, fatos ou GitHub sem erro de implementação
**e** a frase de confirmação. Sete médios e dez baixos, todos tratados neste documento:

1. A parte ia para a `ultima_fonte`, que o `analisar nuvem` e o planejador leem: agora tem campo
   próprio, e a `ultima_fonte` é zerada (barreira estrutural, não etiqueta).
2. "Três camadas" no `analisar nuvem` era exagero (o `validar_pedido` confere o tipo que o `main` diz):
   a tabela agora diz quais barreiras são independentes.
3. O NFKC do `analisar` podia aumentar a parte e cortá-la escondido, e a limpeza da tela não estava
   definida: texto final = `limpar_para_modelo`, antes de dividir; conferência de igualdade; teste com
   `ﬁ`, U+FDFA e ZWJ.
4. A trava 8 não impedia abrir o destino de um atalho no Windows: agora "pode abrir, nunca lê", com
   `fstat` antes de `read`, recusa de `st_ino == 0` e espião no `read`.
5. Um teste só para as barreiras do `analisar nuvem` passaria com uma delas quebrada: um teste por
   barreira.
6. A listagem abriria todos os arquivos para contar partes: agora só nome e tamanho.
7. A trava do modelo olharia só a fixação, e o nome não prova que o modelo é local: nome exato depois
   da troca e D9 (impressão digital).
8. Os trechos do `analisar` que mudam estavam como "sem mudar nada": listados e governados (D5).
9. Nomes com surrogate, ponto final, espaço final e reservados: tratados na trava 4 e na tela;
   `S_ISDIR` e `normcase` na trava 1.
10. `parte=True` e dígitos não ASCII: `type(parte) is int`, `[0-9]` e máximo 300.
11. `capitulo parte 2` ambíguo: regra escrita e testada.
12. Erro de digitação ("bibliotca …") iria à conversa com o nome do arquivo: D8 ampliada.
13. Nomes `dados*` bloqueavam nomes comuns de estudante: aceitos dentro da biblioteca (D1).
14. A auditoria gravaria o nome digitado sem limite: até 120 caracteres, conferido antes do portão.
15. `OLLAMA_DEBUG` (log do Ollama) e agentes de IA só com regra de processo: limite declarado e trava
    técnica proposta (D7).
16. A tela da auditoria do código não cita `biblioteca` em "Nunca lidos": entra na D6.
17. Faltava a lista do que o teste de arquitetura proíbe e o aviso sobre `DirEntry.stat()`: escritos.

## Fora do escopo (vai para "Depois" se o Flavio quiser)

PDF (D2-b), subpastas, `.docx`/`.odt`, buscar uma palavra em todos os arquivos, analisar várias partes
ou vários arquivos juntos, aceitar UTF-16 e outras codificações, A2 ou planejador chamando a
biblioteca e, se a D9 não for a (a), conferir no `/api/show` do Ollama se o modelo local é remoto
(limite da T26b).
