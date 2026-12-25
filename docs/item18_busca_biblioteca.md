# Item 18 — Buscar na `biblioteca/` por assunto (desenho e resultado)

Desenho de 22/12/2026, implementado no mesmo dia (seção "Resultado", no fim). Continua o
`docs/item10_biblioteca.md`: todas as travas de lá valem e nenhuma é afrouxada.

## O que muda para o Flavio

Hoje é preciso saber em qual arquivo está o assunto. Com a busca:

```
biblioteca buscar vulcões e terremotos

Achei em 2 arquivos (só neste computador; 14 arquivos lidos, 1 não lido):
  1. geologia.md, parte 3
     │ …o vulcanismo e os terremotos acontecem nas bordas das placas…
     Abrir: biblioteca geologia.md parte 3
  2. …
A busca compara palavras, não significados.
```

Ela mostra até 5 arquivos, com a melhor parte e um trecho de cada um. Depois de abrir a parte, `analisar`
funciona como hoje. A busca não usa modelo de IA, rede nem disco para gravar.

Etapa: perceber e investigar. Autonomia: observação.

## Estimativa

- **Chance de funcionar: entre 75% e 90%.** O backlog dizia 60% a 75%; a faixa sobe por causa do protótipo abaixo.
- **Impacto: médio a alto** na habilidade 7. Depende de quantos textos o Flavio guarda na pasta.
- É julgamento calibrado, com poucos casos parecidos (item 10 e linha 19b), não estatística.

## O que o protótipo mostrou

Protótipo descartável, fora do repositório. Não leu `biblioteca/`: usou textos do próprio projeto.
As perguntas foram escritas antes de rodar, com o arquivo certo marcado. Contagem de acertos:

| Técnica | Currículo: certo em 1º (de 30) | Currículo: até o 3º | Documentos: certo em 1º (de 20) | Documentos: até o 3º |
|---|---|---|---|---|
| Palavra exata, contagem simples | 14 | 14 | 14 | 17 |
| Raiz de 5 letras, contagem simples | 28 | 28 | 16 | 19 |
| Raiz de 5 letras, BM25 e nome do arquivo | 27 | 28 | 16 | 18 |
| Plural/gênero, contagem simples | 28 | 28 | 14 | 19 |
| Plural/gênero, BM25 e nome do arquivo | 26 | 28 | 17 | 19 |
| **A mesma, com o ajuste de `fóssil/fósseis`** | **27** | **29** | **17** | **19** |

(Currículo: 114 textos curtos. Documentos: 45 arquivos, 179 partes.)

O que isso ensina:

1. **O ganho grande vem de juntar as formas da palavra** (`vulcão/vulcões`), não do BM25.
2. **O BM25 quase não muda o acerto nesta amostra** e perde por um ou dois casos no 1º lugar em textos curtos.
   Nos documentos longos, pôs nos 5 primeiros o caso que a contagem simples perdeu ("cuidados ao baixar
   arquivos"). Fica porque custa cerca de 10 linhas e impede que um texto longo ganhe só por ser longo.
3. **Limite real:** "cadeia alimentar" não acha "redes tróficas". Sinônimo pede outra técnica, fora daqui.

A última linha da tabela foi ajustada depois de ver um erro nessas mesmas perguntas. Por isso ela **não vale
como prova**: o critério de pronto pede perguntas novas.

Tempo e memória, em Linux na nuvem (o PC do Flavio pode ser mais lento):

| Biblioteca | Tempo | Pico de memória do Python |
|---|---|---|
| 30 arquivos de 30 KB | 0,35 s | 1,2 MB |
| 100 arquivos de 50 KB | 2,0 s | 1,6 MB |
| 20 arquivos de 1 MB | 7,9 s | 29,7 MB |

## Decisões

Tomadas pela autorização permanente (item 1). O Flavio pode mudar qualquer uma.

- **D1. Sem índice gravado.** Cada busca lê os arquivos na hora e esquece tudo. Um índice em disco seria mais
  rápido, mas copiaria textos pessoais para outro lugar, envelheceria e é novo local de gravação (lista de
  parada, letra c). Com os tempos acima, não compensa.
- **D2. Comando `biblioteca buscar <palavras>`** (aceita `busca`). Começar por `biblioteca` mantém a proteção
  D8 do item 10: nem o comando nem um erro de digitação nele vão a modelo. Um arquivo chamado
  `buscar algo.md` ainda abre com aspas: `biblioteca "buscar algo.md"`.
- **D3. Juntar plural e gênero por regras curtas**, em vez da raiz de 5 letras do `relevancia.py`. O acerto foi
  parecido, mas a raiz de 5 confunde `fotossíntese` com `fotosfera`. O `relevancia.py` não muda.
- **D4. BM25 por parte, mais um bônus fixo quando a palavra está no nome do arquivo.** Constantes: `k1 = 1,2`,
  `b = 0,75`, bônus `1,0`. Empate: ordem alfabética, para a mesma busca dar sempre a mesma lista.
- **D5. Consulta em texto claro na auditoria local**, como já acontece com o nome do arquivo. Fica em `dados/`,
  fora do Git. Alternativa: gravar só o hash; protege pouco, porque palavras curtas são fáceis de adivinhar.
- **D6. Fora do planejador e das propostas por frase.** Entrar no catálogo muda um prompt medido e pede nova
  medição. Pode virar outra tarefa.

## Como fica no código

**`busca_texto.py` (novo, puro):** sem disco, rede, modelo ou relógio; só biblioteca padrão.
- `termos(texto)`: minúsculas, sem acento, sem palavras de ligação, forma reduzida.
- `resumir_parte(texto, procurados, formas)`: contagens e um trecho de até 200 caracteres, no ponto com mais
  palavras diferentes da busca.
- `ordenar(partes, procurados)`: notas BM25 e a melhor parte de cada arquivo.

**`biblioteca.py` (governa o sistema):**
- A leitura de um arquivo, hoje dentro de `ler_parte`, vira uma função interna usada também pela busca. São as
  mesmas travas 1 a 9, a mesma limpeza e as mesmas partes: o número mostrado é o que `biblioteca <nome> parte N` abre.
- Ferramenta nova `buscar_biblioteca`, risco `leitura`, argumento exato `{"consulta"}`.
- Só `_listar` lista e só `_abrir_sem_ler_se_trocado` abre, como hoje.
- Guarda na memória só o necessário por parte: tamanho, contagem das palavras procuradas e trecho.

**`main.py`:** mostra o resultado e zera `ultima_fonte` e `parte_biblioteca`, para `analisar` nunca usar algo
mostrado antes da busca. **`comandos.py`:** uma linha na ajuda.

## Limites fixos

| Limite | Valor | Ao passar |
|---|---|---|
| Consulta | 2 a 120 caracteres imprimíveis, até 8 palavras úteis | recusa antes do portão |
| Soma dos arquivos lidos | 10 MB, em ordem alfabética | para e diz quantos não foram procurados |
| Arquivos | 300 | idem |
| Resultados | 5 arquivos, uma parte de cada | mostra os melhores |

Um arquivo com defeito (não UTF-8, vazio, trocado) é pulado e contado; não derruba a busca. A tela nunca diz
"não existe na biblioteca" quando algo ficou sem ler. Ctrl+C interrompe sem fechar o programa.

## Privacidade e segurança

| Risco | Como fica fechado |
|---|---|
| Texto pessoal ir à nuvem | O resultado só vai à tela; não entra em memória, fatos, conversa nem `ultima_fonte` |
| Um comando agora abre vários arquivos | É o ponto novo. Abre só os que `biblioteca <nome>` já abriria, um por vez, e só com o comando digitado |
| Conteúdo na auditoria | Só a consulta e "ok" ou o tipo do erro; nunca trecho nem nomes achados |
| Texto do arquivo imitar o sistema | Cada linha do trecho leva `  │ ` e passa por `limpar_linha` |
| As palavras da busca destravarem uma pesquisa na web pelo planejador | A frase da busca não entra no contexto dele (CTX1) |
| Travar o PC | Limites acima; nada roda em segundo plano |

Não cai na lista de parada: não altera arquivos, não grava em local novo, não usa rede e não enfraquece trava.
Como muda `biblioteca.py` e `main.py`, o código pede hash novo no manifesto, revisão independente e a frase
digitada pelo Flavio no verificador antes de juntar.

## Critério de pronto (fixado antes do código)

1. **Acerto:** 20 perguntas **novas**, escritas antes de rodar, sobre textos inventados em `tests/`: arquivo certo
   entre os 3 primeiros em pelo menos 16. As 50 do protótipo não contam.
2. **Tempo no PC do Flavio:** até 3 s com 30 arquivos de 30 KB, criados pelo teste numa pasta temporária.
3. **Privacidade:** texto-sentinela nunca aparece em provedor, memória, fatos, experiências nem auditoria.
4. **Suíte inteira passando.** No máximo 3 tentativas; o critério não muda depois de medir.

## Testes previstos (`tests/test_item18_busca.py`)

1. Formas da palavra: `vulcão/vulcões`, `fóssil/fósseis`, com e sem acento; `fotossíntese` ≠ `fotosfera`.
2. Ordem estável no empate; palavra no nome do arquivo sobe; texto longo não ganha só pelo tamanho.
3. A parte indicada, aberta com `biblioteca <nome> parte N`, contém o trecho.
4. Espião em `_listar` e `_abrir_sem_ler_se_trocado`: atalhos, subpastas, `.env`, `.pdf` nunca são abertos.
5. Limites: 10 MB, 300 arquivos, consulta vazia, só de palavras de ligação ou longa demais.
6. Arquivo com defeito é pulado e contado; pasta ausente dá a mensagem de hoje e nada é criado.
7. Depois da busca, `analisar` e `analisar nuvem` não têm o que usar; nenhum provedor é chamado.
8. `biblioteca "buscar algo.md"` abre o arquivo; `bibliotca buscar x` não vai a modelo.
9. Pela árvore do código: `busca_texto.py` não abre arquivo nem importa rede; nada novo grava em disco.
10. Catálogo e prompt do planejador iguais aos de hoje.

## Fora desta tarefa

Sinônimos ou busca por significado (pede outro modelo na RAM), PDF, subpastas e busca nos textos do App.

## Resultado (22/12/2026)

- **Acerto: 18 de 20** até o 3º lugar, todos em 1º (critério: 16), na primeira tentativa e sem ajuste depois. As duas
  falhas são o limite conhecido: "por que chove" (o texto diz "chuva") e "carro acelerando" (diz "aceleração").
  Ressalva: textos e perguntas são do mesmo autor e os textos são curtos; a prova real é o uso.
- **Previsto 75% a 90%; resultado: passou** nos critérios 1, 3 e 4. O critério 2 (tempo) passou na nuvem e falta no PC.
- **Limite aceito:** a regra de plural junta `mar` e `maré`.
- **Revisão independente:** 0 crítico, 0 alto, 4 médios e 8 baixos. Corrigidos: a frase da busca ia ao contexto do
  planejador; faltava teste da fonte antiga; o dicionário de palavras não tinha teto (agora 20 mil); e os baixos.
  O quarto médio (acentos soltos travarem a leitura) não se confirmou: 80 mil marcas em 4 ms; ficou um teste.
- **Fora do prompt medido:** `biblioteca buscar` está nos comandos que o `melhorar frase` não sugere, para o prompt
  da C4 continuar igual.

Falta: o Flavio rodar o verificador, com a frase dele, e testar no PC. Só junta depois da unificação.
