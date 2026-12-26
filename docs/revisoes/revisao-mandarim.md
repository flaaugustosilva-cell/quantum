# Revisão do mandarim no App

## Resumo

Não encontrei falha crítica ou alta nem perda de progresso no perfil testado. **Encontrei duas falhas médias e seis baixas.** Se a Trilha não carregar, Revisar pede escrita a um iniciante. Mesmo quando tudo carrega, o App aceita números na sílaba errada e pode dar nota máxima a quem ainda não aprendeu a regra.

No uso normal, a primeira unidade ainda pede para **reconhecer** os tons entre alternativas. A primeira lição da segunda unidade explica a **escrita** dos tons, pede duas cópias e só depois pede a escrita de memória. Os 19 termos originais conferem em caracteres e tons com o dicionário consultado. Abaixo estão também as ressalvas sobre explicações, traduções e palavras trazidas de cópias antigas.

O build manteve os arquivos idênticos. O `npm test` teve **221 aprovações, 0 falhas e 0 pulos**.

Comparei `ac5d98b66bf6cd19baf6d65774e27aff58c81c8b` com `20ca10fc64b918162b98811ec0bd8c04e32fc386`, de `claude/idiomas-revisao-mandarim`. Todos os caminhos abaixo começam em `universidade/` e as linhas são da versão revisada.

## O que muda para o aluno

| Situação | Resultado observado no Chromium |
| --- | --- |
| Primeira unidade | Gerei cada uma das cinco lições 30 vezes. Em 150 listas, nenhuma pediu digitação ou ditado. Foram 210 perguntas de escolher os tons, sete por percurso, uma delas na revisão da unidade. |
| Primeira lição da segunda unidade | Também há duas escolhas de tons antes da regra. A parte final veio na ordem explicação, duas cópias, ditado e escrita de memória. As lições seguintes estavam bloqueadas. |
| Pontos fracos com seis palavras | Antes de concluir a lição, uma escolha de tons e nenhuma digitação. Depois, uma digitação. |
| Aba Revisar com a Trilha carregada | Antes, só som e fala nos 10 cartões iniciais, nas 10 repetições ao marcar “Errei” e nos 10 do treino livre. Em “Todas as aulas”, a escrita também só apareceu depois da conclusão. |
| Inglês | Continuou com ditado e escrita desde a primeira unidade. Não apareceu a explicação dos tons. |

Conferi o caminho em `app/trilha.js:49–50,99–146,214–220,393–395` e `app/revisar.js:16–18,29–40,111–118`. A distinção entre reconhecer e escrever está em `CHANGELOG.md:5–10`.

**Quem já tinha passado da lição.** Criei um perfil fictício em `ac5d98b` e abri os mesmos registros em `20ca10f`. O App manteve as seis lições concluídas com suas estrelas e repetições, as seis palavras com erros e a data da próxima revisão do cartão. Também preservou os 4.321 XP, os cinco dias seguidos e os 7 XP do dia para uma meta de 30 XP. A próxima lição continuou sendo `aula-002:2`. A escrita continuou disponível em Revisar e nos pontos fracos.

Há uma mudança de treino. Ao refazer a revisão da primeira unidade, até quem já avançou perde o ditado e a digitação que havia ali. Quem concluiu `aula-002:1` na versão anterior também não recebe a nova explicação nem as duas cópias ao refazê-la. O App considera que ela já foi ensinada. A tabela ficou disponível em “Como pronunciar”. É o comportamento previsto em `app/trilha.js:25–27,102–109,138–140,242` e nos testes em `testes/navegador/idiomas-conhecer.test.js:44–64`.

## Falhas, em ordem de gravidade

### 1. O App aprova números no lugar errado

**Média · Reproduzi no navegador.** `app/trilha.js:81,166–170,253–259,270`, `fonte/idiomas-base.html:414–423,472–477` e `app/revisar.js:106–109`. O corretor já existia. A nova cópia passou a usá-lo.

1. Na primeira lição da segunda unidade, leia que o número vai depois de cada sílaba.
2. Na cópia de 辩护, escreva `44bian hu` em vez de `bian4 hu4`. Na de 证据, basta repetir `zhèng jù` sem fazer a conversão pedida.
3. As duas respostas receberam “Muito bem!”. Também passei o ditado e a escrita com `44zheng ju` para 证据. Terminei com “Lição perfeita” e 15 XP, pulando a fala pelo botão do App.

O corretor separa todas as letras de todos os tons. Para 知识, aceitou tanto `zhi1 shi` como `zhi shi1` e até `zhi1 shi8`. A fonte é a própria regra da lição e os verbetes 辩护, 证据 e 知识 do CC-CEDICT.

**Menor correção.** Comparar cada sílaba com seu tom e recusar dígitos soltos ou inválidos. Na cópia, conferir se o aluno fez a conversão para números. Manter as alternativas válidas no ditado e na escrita livre.

### 2. Revisar libera escrita sem conseguir consultar a Trilha

**Média · Reproduzi simulando falha de carregamento.** `app/revisar.js:16–18,37–40,64,111–118` e `fonte/build_app.py:236–237,487`.

1. Abra um perfil novo sem cache e bloqueie apenas o carregamento de `app/trilha.js`.
2. Entre em Idiomas, escolha mandarim e abra Revisar.
3. A fila incluiu três cartões de escrita entre dez. Vi “Escreva em mandarim (pinyin com tons, ex.: zhi1 shi, ou caracteres)” sem ter feito nenhuma lição.

A ausência da Trilha vale como permissão para escrever. Isso contraria `CHANGELOG.md:8`.

**Menor correção.** Para mandarim, liberar escrita apenas quando a função da Trilha existir e confirmar a conclusão. Se faltar essa informação, manter som e fala. Preservar o inglês.

### 3. A correção pode ensinar uma sequência que ela mesma rejeita

**Baixa · Reproduzi com palavras fictícias salvas.** `app/trilha.js:35–41,64–66,78–79,348`, `fonte/idiomas-base.html:329,346–349` e `app/backup.js:109–110`. O problema está na nova conversão para números.

1. Abra um perfil com 你好 cadastrado na segunda unidade como `ni3 hao3` e 图书 como `túshū`.
2. Gere os exercícios da segunda lição até sair cada palavra. Confira o que o App prepara como resposta certa.
3. Para 你好 apareceu `ni33 hao33`. O próprio corretor recusou essa resposta. Para 图书 apareceu `tushu21`, com os dois tons no fim. O conversor repete dígitos existentes e só separa sílabas por espaço.

O CC-CEDICT registra `ni3 hao3` e `tu2 shu1`. Os 19 termos de fábrica já vêm separados e acentuados.

**Menor correção.** Preservar pinyin numérico já válido. Separar as sílabas antes de converter e omitir a sugestão numérica se a separação for incerta.

### 4. O exemplo entrega a resposta de “Conhecimento”

**Baixa · Reproduzi no navegador. Já existia.** `app/trilha.js:78–79`, `app/revisar.js:64` e `fonte/idiomas-base.html:142,205`.

1. Depois da lição dos tons, abra a segunda lição da mesma unidade ou os cartões de escrita de Revisar.
2. Quando sair 知识, copie `zhi1 shi` do próprio enunciado. O exemplo também aparece no ditado.
3. O corretor aceita a cópia. A resposta de memória está visível. A leitura confere com o verbete 知识 do CC-CEDICT.

**Menor correção.** Usar um exemplo que não seja a resposta do cartão, como `ma1` da tabela.

### 5. Revisar omite os números na correção

**Baixa · Reproduzi no navegador.** `app/revisar.js:64–71,106–109`. A promessa nova está em `CHANGELOG.md:9`, sem distinguir as telas.

1. Depois da lição dos tons, erre um cartão de escrita na aba Revisar e toque em “Conferir”.
2. Para “Verdade”, vi 真理 e `zhēn lǐ`. Faltou `zhen1 li3`, a forma do CC-CEDICT e da correção da Trilha em `app/trilha.js:64–66,348`.

**Menor correção.** Usar a mesma conversão nas duas telas para mostrar os números da palavra após o erro.

### 6. A dica sobre 知识 não explica o que o App aceita

**Baixa · Li a dica no arquivo e reproduzi a correção. Já existia.** `fonte/idiomas-base.html:142,185,473–477`.

1. Leia a dica que cita `zhīshi` e `zhīshí` e diz “As duas são aceitas”.
2. Para 知识, teste as duas grafias. O App aceita `zhīshi` e `zhi1 shi`. Recusa `zhīshí` e `zhi1 shi2` por erro de tom.

O CC-CEDICT registra a segunda sílaba neutra. O arquivo `phrases_dict.json` do pypinyin registra `zhī` e `shí`. A dica não avisa que só a primeira grafia vale no exercício. Não determinei a preferência regional. A tela atual de recomendações lê as notas gramaticais, sem exibir essa lista de dicas (`app/recomendacoes.js:35–40`).

**Menor correção.** Especificar na dica que o App usa `zhīshi`, com a segunda sílaba neutra.

### 7. O enunciado chama uma palavra inteira de caractere

**Baixa · Reproduzi ao gerar o exercício. Já existia.** `app/trilha.js:76`, `fonte/idiomas-base.html:142–160`.

1. Abra uma lição de palavras em mandarim e procure a pergunta “Qual é o caractere de…?”.
2. Para `zhèng jù`, a resposta é 证据. São dois caracteres, 证 e 据. Todos os 19 termos têm dois. Conferi no CC-CEDICT e na separação usada pelo próprio App em `app/escrita.js:38–45`.

**Menor correção.** Perguntar “Como se escreve esta palavra em caracteres chineses?”.

### 8. A ajuda descreve menos exercícios e mais pontos fracos do que há

**Baixa · Reproduzi a contagem e conferi a repetição pelo teste do App.** `app/trilha.js:80–81,111–119,138–140,158–160,233,330–332`. A ajuda já existia.

1. Abra “Meta diária e como funciona”. O texto anuncia 8 a 12 exercícios e diz que os erros entram nos pontos fracos.
2. Inicie a lição dos tons com a fala habilitada. Contei 17 telas, das quais 15 são perguntas, antes de qualquer repetição.
3. Erre uma cópia. Ela volta no fim e fica fora dos pontos fracos, como confirma `testes/navegador/idiomas-conhecer.test.js:76–80`.

**Menor correção.** Retirar a faixa fixa e explicar que o treino guiado volta só na própria lição.

## Conferência dos três idiomas

O vocabulário e as frases em `fonte/idiomas-base.html:141–262` são iguais nas duas versões. Li os pares com o português, as notas de gramática e as explicações de pronúncia. Incluí a terceira unidade porque ela também recebe a correção numérica. São 19 termos distintos, sete frases em mandarim e oito em inglês.

| Palavra da segunda unidade | Pinyin | Resposta com números | Inglês | Português |
| --- | --- | --- | --- | --- |
| 信念 | xìn niàn | xin4 nian4 | belief | crença |
| 真理 | zhēn lǐ | zhen1 li3 | truth | verdade |
| 证据 | zhèng jù | zheng4 ju4 | evidence | evidência |
| 辩护 | biàn hù | bian4 hu4 | justification | justificação |
| 知识 | zhī shi | zhi1 shi | knowledge | conhecimento |
| 理由 | lǐ yóu | li3 you2 | reason | razão, motivo |

- **Mandarim.** Comparei as 19 grafias simplificadas e seus tons com os verbetes do CC-CEDICT. As 19 coincidiram, contando o tom neutro 5 do dicionário como ausência de número no App. Conferi a tabela de `mā, má, mǎ, mà, ma` com 妈, 麻, 马, 骂 e 吗. Nas frases, o guia mantém `wǒ` na escrita e indica o segundo tom na fala em 我想 e 我有 (`app/pronuncia.js:78–88`).
- **Inglês e português.** Conferi as frases pelo sentido, inclusive “I have evidence” e “Eu tenho evidências”. A diferença de número é adequada. Consultei o CMUdict para os sons e a sílaba forte das palavras do guia em `conteudo/pronuncia.js:25–61`. Não confirmei erro de tradução nas frases. A grafia aproximada em português serve de apoio à fala.
- **Dúvida de tradução.** Em `fonte/idiomas-base.html:153,215`, a lição usa 辩护 para “justificação”. O CC-CEDICT dá o sentido geral de defender ou argumentar a favor e registra 理由 para razão ou fundamento. Isso não resolve o uso técnico em filosofia. Não classifico a escolha como erro sem uma fonte especializada.

**Fontes consultadas localmente.** Usei os dados do [CC-CEDICT](https://www.mdbg.net/chinese/dictionary?page=cc-cedict), publicado pela MDBG em 23/04/2019, incluído em `chinese-lexicon` 1.0.43, a tabela de expressões de `pypinyin` 0.56.0 e o dicionário de pronúncia americana de `cmudict` 1.1.3. A comparação das traduções com o português foi minha.

## Execução

Rodei os comandos em `universidade/` numa cópia isolada do commit exato. Usei Python 3.14.10, Node.js 22.24.0, Playwright 1.63.0 e Chromium local.

| Comando | Resultado |
| --- | --- |
| `python fonte/build_app.py` | 3 unidades, 216.828 bytes em `index.html`. |
| `git diff --exit-code 20ca10f -- index.html sw.js conteudo/ids-publicados.json` | Saída 0, sem diferenças após o build e após a suíte. |
| `npm test` | 221 testes, 221 passaram, 0 falharam, 0 pulados, 0 cancelados e 0 pendentes. Duração de 247,53 segundos. |

As verificações extras no Chromium usaram perfis fictícios, servidores locais e conexões externas bloqueadas. Elas não entram na conta dos 221 testes. Para comparar as versões, transferi os registros de idiomas e da Trilha entre as duas cópias.

## O que não testei

Não fiz uma atualização instalada em celular físico nem usei progresso real. Não avaliei a qualidade do áudio, o reconhecimento da voz ou teclados chineses de aparelhos reais. Não consultei serviços externos de tradução nem confirmei com um especialista as variantes regionais ou a terminologia filosófica.
