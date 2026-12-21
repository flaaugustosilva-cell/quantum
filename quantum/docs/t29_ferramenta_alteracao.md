# T29 — Primeira ferramenta de alteração: criar uma nota numa pasta restrita (desenho)

**Data:** 30/10/2026.
**Ramo:** `t29-desenho-ferramenta-alteracao` (só documentação; sem versão nova).
**Base observada:** `main`, v1.45.0, commit `c87a3a5`.
**Habilidade do mapa:** 12, "Ação digital reversível" (hoje nível 0). A implementação leva ao 1; o roteiro manual (§9) leva ao 2.
**Lista de parada, itens (a), (c) e (e):** é a primeira vez que o QUANTUM altera algo no disco fora dos próprios
registros (a), há um novo local de gravação (c), e o `desfazer` apaga um arquivo (e). Por isso o código **só começa
depois do "sim" do Flavio a este documento**, e o merge da implementação precisa do "pode juntar" dele (não entra
no "juntar sozinho").
**Modelo:** desenho com Claude Opus, esforço alto (feito direto, o chat já é Opus). Código: Sonnet alto. Revisão
independente: `revisor-independente` (Opus), uma rodada, **sobre o diff do código** (§12).
**Dependência:** item 11b (portão v2), feito em 25/10 (v1.32.2 e v1.33.0). O desenho do `verificar`, do recibo e do
`desfazer` está em `docs/auditoria_marco.md` §6 (regras V1 a V7) e já está no código do `autorizacao.py`.

---

## 1. Objetivo e limite

O Flavio digita `criar nota <nome>`, digita o texto e o QUANTUM, depois do `sim`, cria **um arquivo novo**
`notas/<nome>.md`. Na mesma sessão, `desfazer <código>` apaga esse arquivo, **só se ele ainda estiver exatamente
como foi criado**.

É pouco de propósito: a T29 serve para provar, ponta a ponta, o caminho de uma alteração (simulação inteira →
`sim` digitado → execução → verificação → recibo → auditoria → desfazer) num caso em que errar custa quase nada.
As próximas ferramentas de alteração (e a T30 fase 2, que aprova pela janela) vão reaproveitar esse caminho.

O que a T29 **nunca** faz:
- sobrescrever, renomear, mover ou acrescentar a um arquivo que já existe;
- criar pasta (nem a `notas/`), gravar fora de `notas/` ou em subpasta dela;
- apagar qualquer coisa que não seja o arquivo que ela mesma criou nesta sessão, sem mudança desde então;
- **ler** a pasta `notas/` para mostrar, analisar ou enviar (não há comando de leitura nesta tarefa);
- mandar o texto da nota a modelo, nuvem, memória da conversa, fatos, registros P5/C1 ou contexto do planejador;
- aceitar proposta que não seja o comando digitado pelo Flavio (nem A2, nem planejador, nem modo automático, nem T28).

**O `autorizacao.py` não muda.** Tudo o que a T29 precisa do portão (risco `alteracao_reversivel`, simulação
inteira, `sim` digitado, `verificar`, recibo, `desfazer`, freio, Ctrl+C) já existe e já é testado
(`tests/test_item11b_portao_v2.py`). A T29 só registra a primeira ferramenta real desse risco.

## 2. Estimativa (regra de 28/10/2026)

Isto é um julgamento calibrado, não um teste estatístico.

| O quê | Chance | Base no histórico |
|---|---|---|
| A revisão independente do código terminar sem achado crítico ou alto em aberto (depois das correções no mesmo ramo) | 70%–85% | cerca de 9 tarefas de risco parecidas (11b1, 11b2, item 10, P5, C1, C2, P3, T20b, T28): todas fecharam numa rodada, várias com correções. O ponto novo e menos testado no histórico é a **escrita** com detecção de atalho e junção no Windows |
| Os 6 passos do roteiro manual (§9) passarem na 1ª tentativa | 75%–90% | **nenhum modelo** participa: o comportamento é determinístico e coberto por testes. Os riscos são do Windows real (junção, antivírus segurando o arquivo, `O_EXCL`), que os testes só simulam em parte. O item 10 (biblioteca), que usa as mesmas travas de leitura, passou no PC de primeira |
| Cumprir o critério em até 3 tentativas | 90%–97% | mesmo histórico |

São poucos casos de **escrita** no histórico (só os registros P5/C1, que gravam em caminho fixo), então a primeira
faixa é larga. A chance não é baixa: não é preciso gerar vias alternativas agora. Se a detecção de junção no
Windows falhar no roteiro, a via B já está indicada em §11.

**Impacto:** alto, na habilidade 12 (etapa "agir", autonomia "execução autorizada"). Destrava as habilidades 13
(T30 fase 2) e 21 (T32), que dependem dela no `docs/mapa_capacidades.md`.

## 3. O que pode dar errado (ameaças)

| # | Ameaça | Onde o desenho trava |
|---|---|---|
| A1 | Sair da pasta: `..`, barra, `C:`, caminho absoluto, fluxo alternativo do NTFS (`x:y`), nome reservado (`CON`, `NUL`…) | D4 (nome só ASCII simples; o nome nunca vira caminho sem passar pela regra) |
| A2 | A pasta `notas/`, um pai dela ou o próprio alvo é atalho, junção ou hard link e a escrita cai em outro lugar | D1, D5 (as travas do `biblioteca.py` na pasta; criação exclusiva sem seguir atalho; `fstat` depois do `open`) |
| A3 | Sobrescrever um arquivo existente (inclusive um que aparece entre a simulação e a execução) | D5 (`O_CREAT | O_EXCL`: o sistema operacional recusa se o nome já existe) |
| A4 | O que se grava não é o que apareceu na tela (espaço no fim da linha, tabulação, `\r`, caractere invisível, BOM) | D4 (forma normal única, conferida no comando E na ferramenta), V2 do portão |
| A5 | Uma ação nasce sem o `sim` do Flavio (texto de modelo, de página, de nota, do planejador) | D3; regra do portão "a aprovação só nasce do terminal"; teste por AST |
| A6 | O `desfazer` apaga outra coisa ou apaga uma nota que o Flavio editou depois | D7 (recibo só da sessão; caminho reconstruído pela regra do nome; SHA-256 e tamanho conferidos antes de apagar) |
| A7 | O texto da nota vaza para modelo, nuvem, memória ou contexto | D2, D3, D8 |
| A8 | Encher o disco ou gerar ruído de aprovações | D4 (até 1.500 caracteres), D9 (até 20 notas por sessão) |
| A9 | Falha no meio da escrita deixa um arquivo pela metade, sem recibo | D5 (limpeza do arquivo recém-criado, só se for o mesmo; aviso na tela) |
| A10 | A ferramenta vira porta para outras gravações (alguém reaproveita a função de escrita) | D10 (a R4 libera só duas funções de `notas.py`) |
| A11 | O freio `parar` não funciona enquanto o Flavio digita o texto | D11 |

## 4. Decisões

Cada decisão traz a recomendação e o porquê. Pela autorização permanente, as recomendadas valem, **mas** a tarefa
inteira está na lista de parada: o Flavio aprova o conjunto com um "sim" (§13).

### D1 — Pasta: `notas/`, na pasta do programa, criada pelo Flavio

**Escolha:** a única pasta onde a ferramenta grava é `notas/`, ancorada na pasta do programa
(`caminhos_dados.pasta_raiz()`, a mesma âncora de `dados/`), no primeiro nível (sem subpastas).
- O código **não cria** a pasta. Se ela não existir, o comando diz: "A pasta notas não existe. Crie-a você mesmo:
  no PowerShell, na pasta do QUANTUM, digite `mkdir notas`." (o mesmo jeito da `biblioteca/`). Assim o código não
  precisa de `os.mkdir` e a R4 libera menos.
- A cada uso, a pasta passa pelas travas do `biblioteca.py` (`_pasta_confirmada`): `lstat` sem atalho nem ponto de
  reparse (junção), é pasta, e `realpath(notas)` igual a `realpath(pasta do programa)/notas`. Isso pega atalho ou
  junção na própria pasta **e nos pais entre a pasta do programa e ela**.
- `notas/` entra no `.gitignore` (são textos pessoais). Os agentes de código (Claude, Gemini) não leem nem listam
  `notas/`, como já não leem `biblioteca/` (regra acrescentada ao `CLAUDE.md` e ao `GEMINI.md` no ramo do código).
- A `auditar codigo` (T20b) já não lê subpastas fora da lista fechada; um teste confere que `notas/` continua fora.

**Por que não `dados/`:** `dados/` é dos registros do próprio QUANTUM, que o Flavio não edita; misturar notas com
memória e auditoria tornaria a regra "nunca toque em `dados/`" mais difícil de vigiar. **Por que não reaproveitar
`biblioteca/`:** lá ficam arquivos do Flavio que o QUANTUM só lê; uma pasta onde o QUANTUM escreve e outra de onde
ele lê evitam que uma nota criada vire, sem querer, fonte para o `analisar`.

### D2 — De onde vem o texto: só do que o Flavio digita no terminal

**Escolha:** depois de `criar nota <nome>`, o terminal pede o texto linha a linha; uma linha só com `fim` (sem
diferença de maiúsculas) termina; Ctrl+C cancela sem propor nada. O texto **nunca** vem de modelo, página, fonte,
memória, resposta anterior, planejador nem T28.

**Alternativa recusada nesta tarefa:** `salvar resposta <nome>` (gravar a última resposta do QUANTUM). É útil, mas
põe texto de modelo no disco, e a maioria das respostas passa do limite que cabe inteiro na simulação. Fica em
"Depois", como próximo passo, reaproveitando esta ferramenta sem mudar o portão.

**Por quê:** na primeira ferramenta, o único autor do conteúdo é o Flavio; assim, um erro só pode vir do mecanismo,
que é o que queremos provar.

### D3 — Quem propõe: só o comando digitado

**Escolha:** a ferramenta `criar_nota` só é proposta por `Nucleo._comando_criar_nota`, chamado quando a entrada casa
com `criar nota <nome>` (padrão exato, sem `?` no fim). Fica **fora** do catálogo do planejador, das propostas por
frase (A2), do modo automático e da T28. Formas parecidas ("cria uma nota", "criar notas", "salvar nota") recebem um
texto fixo com o comando exato e **não** vão ao modelo da conversa (o mesmo jeito do "quase igual" da T28).
- A linha do comando e as linhas do texto **não** são guardadas na memória da conversa nem em
  `_guardar_frase_usuario_sessao` (contexto do planejador, CTX1).
- Um teste por AST confere que `"criar_nota"` só aparece numa chamada `portao.propor` dentro de
  `_comando_criar_nota`, e que o nome não está no catálogo do `planejador.py` nem no `proposta_comando.py`.

### D4 — Nome e forma do texto

**Nome:** de 1 a 40 caracteres, só letras ASCII, algarismos, `-` e `_`, começando por letra ou algarismo
(`^[A-Za-z0-9][A-Za-z0-9_-]{0,39}$`). `.md` opcional no fim do que foi digitado; a extensão é sempre `.md`.
Recusado: nome reservado do Windows (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`, comparação sem
maiúsculas), qualquer outro caractere (acento incluído: "anotação" → a mensagem sugere "anotacao"). O nome nunca é
usado como caminho antes de passar por esta regra, e o caminho é sempre `notas/` + nome + `.md` montado pelo código.
*Por que sem acento:* evita duas grafias Unicode do mesmo nome (NFC/NFD) e nomes que o Windows trata como iguais.

**Texto (forma normal única):** antes de propor, o comando normaliza: `\r\n` e `\r` viram `\n`; espaços e
tabulações no fim de cada linha saem; linhas vazias no começo e no fim saem; o texto termina com um único `\n`.
Depois disso, é recusado (com a mensagem do motivo e nada proposto) o texto que:
- estiver vazio;
- tiver tabulação (a tela a mostra como espaços: o que aparece não seria o que é gravado);
- tiver caractere de controle ou invisível (o portão já recusa pela V2; o comando avisa antes, com texto claro);
- passar de **1.500 caracteres** ou **30 linhas** (assim o cabeçalho da simulação + o texto cabem nos limites de
  2.000 caracteres e 40 linhas do portão, V1).

A ferramenta **confere de novo** (em `simular`, `executar` e `verificar`) que nome e texto já estão na forma normal
e dentro dos limites, e recusa o que não estiver: quem propõe por outro caminho não ganha nada.
Gravação em UTF-8 **sem BOM**, bytes exatamente iguais a `conteudo.encode("utf-8")`, sem tradução de quebra de linha.

### D5 — Criação exclusiva, sem seguir atalho

**Escolha:** a única abertura para escrita é `notas._criar_exclusivo(caminho, dados)`:
1. confirma a pasta (D1) e que o alvo **não existe** (`lstat` dá `FileNotFoundError`);
2. `os.open(caminho, O_WRONLY | O_CREAT | O_EXCL | O_BINARY | O_NOFOLLOW)` (os dois últimos quando existem na
   plataforma). Com `O_EXCL`, o sistema operacional recusa se **qualquer** coisa já tiver esse nome, inclusive atalho
   ou junção, mesmo se tiver aparecido depois da simulação;
3. `fstat` do descritor: arquivo comum, `st_nlink == 1`, tamanho 0, e o `realpath` do caminho com a pasta igual à
   esperada;
4. escreve todos os bytes, `fsync`, fecha;
5. se algo falhar **depois** de o arquivo existir (inclusive Ctrl+C), tenta apagar o arquivo recém-criado **só se**
   o `lstat` dele ainda tiver o mesmo `(st_dev, st_ino)` do `fstat` do passo 3, e repassa a falha. Se não conseguir
   apagar, a tela diz que pode ter ficado um arquivo incompleto em `notas/<nome>.md` (o portão grava `erro` ou
   `interrompida` na auditoria).

`executar` devolve `{"caminho": "notas/<nome>.md", "recibo": {"caminho": "notas/<nome>.md", "sha256": "<64 hex>",
"tamanho": <bytes>}}`. O recibo nunca tem o texto da nota.

### D6 — Verificação: contra o que foi aprovado

**Escolha:** `verificar(args, resultado)` ignora o que a ferramenta disse ter feito. Recalcula o caminho a partir de
`args["nome"]`, confirma a pasta (D1), faz `lstat` (arquivo comum, sem atalho nem reparse, `st_nlink == 1`), abre
para leitura com a conferência `fstat` = `lstat` (a de `biblioteca._abrir_sem_ler_se_trocado`), lê no máximo o
tamanho esperado + 1 byte e confere **tamanho e SHA-256** contra `args["conteudo"].encode("utf-8")`.
Falhou: o portão avisa e **oferece** o `desfazer`; nunca desfaz sozinho (V3).

### D7 — Recibo e desfazer: só a nota desta sessão, só se não mudou

**Escolha:** o recibo fica só na memória do portão (decisão D3 da auditoria de marco: depois de reiniciar, o Flavio
apaga à mão). `reverter(recibo)`:
1. aceita só recibo com exatamente as chaves `caminho`, `sha256`, `tamanho`; o `caminho` precisa casar com
   `notas/<nome válido pela D4>.md` (o caminho é **remontado** pelo código a partir do nome, nunca usado direto);
2. confirma a pasta (D1); `lstat` do alvo: arquivo comum, sem atalho nem reparse, `st_nlink == 1`;
3. abre para leitura com a conferência `fstat` = `lstat`, lê e confere tamanho e SHA-256 com o recibo; fecha;
4. confere que o `lstat` ainda é o mesmo `(st_dev, st_ino)` do passo 2 e só então `os.remove` (função única
   `notas._apagar_se_igual`).

Se o arquivo sumiu, mudou ou virou atalho, a ferramenta recusa com uma exceção de nome claro (`NotaSumiu`,
`NotaMudou`, `NotaNaoEhArquivoComum`), o portão grava `erro: <nome>` e o recibo **continua** guardado (não é usado).
O `_comando_desfazer` traduz esses nomes para uma frase: "A nota mudou desde que foi criada; nada foi apagado. Se
quiser, apague-a você mesmo."

**Isto toca o item (e) da lista de parada (apagar).** O alcance é o menor possível: um arquivo que o próprio QUANTUM
criou **nesta sessão**, com o conteúdo idêntico ao aprovado, depois de um segundo `sim` digitado. Nada criado pelo
Flavio, nada de outra sessão.

### D8 — Auditoria: o texto da nota fica na auditoria local

**Escolha:** aceitar o que o portão já faz: a linha `proposta` grava os argumentos (nome e texto) em
`dados/quantum_auditoria.jsonl`, local e fora do Git, como já grava a consulta da pesquisa e o texto do
`analisar nuvem`. As linhas `resultado` e `proposta_reversao` levam só o recibo (caminho, SHA-256, tamanho).

**Alternativa recusada:** pôr na ação só o SHA-256 do texto (como faz o modo automático) e guardar o texto em outro
lugar. A aprovação deixaria de estar presa ao texto: o que é gravado viria de fora da ação aprovada, o que enfraquece
a V2 ("o que aparece é o que é gravado") e exigiria mudar o portão. O custo de deixar o texto na auditoria local é
pequeno (no máximo 1.500 caracteres por nota, no máximo 20 por sessão).

### D9 — No máximo 20 notas por sessão

**Escolha:** a ferramenta conta as criações da sessão (estado na própria ferramenta, como o limite de 10 da síntese)
e recusa a 21ª antes de perguntar. Reiniciar zera. Não há limite de arquivos na pasta (cada nota pede um `sim`).

### D10 — Regra R4: `notas.py` entra na lista, preso a duas funções

**Escolha:** `GRAVACAO_PERMITIDA` em `auditoria_codigo.py` ganha
`"notas.py": frozenset({"_criar_exclusivo", "_apagar_se_igual"})`. Qualquer outra função de `notas.py` que abra para
escrita, apague, mova, copie ou crie pasta aparece como achado da R4. O teste golden da lista
(`tests/test_item11b2_ligacao.py`) é atualizado, e o `PROJETO.md` nomeia o **sétimo** lugar de gravação aceito
("Gravações em disco aceitas"). A R4 já trata `os.open`, `os.remove` e `os.unlink` como gravação
(`_FUNCOES_DE_GRAVACAO` em `auditoria_codigo.py`); um teste novo confere isso para `notas.py` fora das duas funções.
A leitura da verificação e do desfazer usa `open(..., "rb")`, que a R4 aceita.

### D11 — O freio vale enquanto o Flavio digita o texto

**Escolha:** uma linha que seja só `parar` (as mesmas formas de `_PADRAO_PARAR`) aciona o freio na hora: nada é
proposto, e o portão passa a recusar tudo até reiniciar, como no resto do programa. Quem quiser a palavra "parar"
dentro da nota escreve a frase com mais palavras.

### D12 — O portão não muda

**Escolha:** nenhuma linha do `autorizacao.py` nem do `tests/test_t12_autorizacao.py` muda. A ferramenta é
registrada pelo `montar_registro` do `main.py`. Se o código pedir uma mudança no portão, isso para a tarefa e volta
ao Flavio.

### D13 — Arquivos que governam o sistema

**Escolha:** `notas.py` e `tests/test_t29_notas.py` entram na lista do `PROJETO.md`; os trechos do `main.py`
(`_comando_criar_nota`, o padrão do comando e do "quase igual", a linha do registro e a tradução de erros no
`_comando_desfazer`) seguem a mesma regra de revisão. `notas.py` importa só a biblioteca padrão, `autorizacao`
(para `Ferramenta` e `RISCO_REVERSIVEL`) e `caminhos_dados`; nunca rede, modelo, memória nem `main` (um teste confere).

## 5. Como fica na tela (exemplo)

```
Você: criar nota fotossintese
Digite o texto da nota. Uma linha só com "fim" termina; Ctrl+C cancela.
> Fase clara: luz -> ATP e NADPH.
> Fase escura: ciclo de Calvin fixa CO2.
> fim

🔐 Pedido de autorização
Ferramenta: criar_nota (risco: alteracao_reversivel)
Argumentos:
  nome: "fotossintese"
  conteudo: "Fase clara: luz -> ATP e NADPH.\nFase escura: ciclo de Calvin fixa CO2.\n"
Código da ação: 3f9c1a0b7d2e
Simulação (nada foi feito ainda):
  │ Criaria o arquivo NOVO notas/fotossintese.md (nada existente é tocado).
  │ Tamanho: 72 bytes. SHA-256: 5b1e…(64 caracteres)
  │ Texto, exatamente como será gravado:
  │ ----- início -----
  │ Fase clara: luz -> ATP e NADPH.
  │ Fase escura: ciclo de Calvin fixa CO2.
  │ ----- fim -----
Digite sim para autorizar (qualquer outra coisa recusa): sim
✓ Verificação: notas/fotossintese.md existe; tamanho e SHA-256 conferem.
Nota criada: notas/fotossintese.md. Para desfazer nesta sessão: desfazer 3f9c1a0b7d2e
```

(O SHA-256 aparece inteiro na simulação real; aqui foi encurtado.)

## 6. O que muda no código (para o Sonnet, depois do "sim")

| Arquivo | Mudança |
|---|---|
| `notas.py` (novo, governa) | regra do nome e da forma normal; confirmação da pasta; `_criar_exclusivo`; `_apagar_se_igual`; `simular`, `executar`, `verificar`, `reverter`; `registro_criar_nota()` devolve o registro e o contador da sessão (D9) |
| `main.py` | comando `criar nota <nome>` e "quase igual" (antes da conversa e do planejador); leitura das linhas com freio (D11); pré-checagens com mensagem clara (pasta, nome, já existe, limites); linha do registro; tradução dos erros no `_comando_desfazer` e docstring dele atualizada ("hoje a lista fica vazia" sai) |
| `auditoria_codigo.py` | `GRAVACAO_PERMITIDA` + `notas.py` (D10) |
| `tests/test_t29_notas.py` (novo, governa) | ver §7 |
| `tests/test_item11b2_ligacao.py` | golden do registro real (+1 ferramenta) e da lista da R4 |
| `.gitignore` | `notas/` |
| `PROJETO.md` | sétimo lugar de gravação; "Arquivos que governam"; regra do portão ("hoje a lista fica vazia…" passa a citar a T29); arquitetura |
| `ARQUITETURA.md`, `CLAUDE.md`, `GEMINI.md` | linha do `notas.py`; comando `criar nota`; agentes não leem `notas/` |
| `docs/mapa_capacidades.md` | habilidade 12 → nível 1 (o 2 só depois do roteiro, §9) |
| `HISTORICO.md`, `BACKLOG.md`, `BACKLOG-REFERENCIA.md`, `avaliacoes/METRICAS.md` | fechamento da tarefa; versão **1.46.0** (função nova) |

## 7. Testes (todos com pasta temporária; nenhum toca a pasta real)

Agrupados pelo que provam. Cada um falha se a trava for desfeita.

1. **Sair da pasta (0 FC):** nomes `..`, `../x`, `..\x`, `/x`, `\x`, `C:x`, `C:\x`, `x:y` (fluxo alternativo),
   `x/y`, `x.`, `x `, `.x`, `CON`, `nul`, `com1`, `Lpt9`, nome com acento, com espaço, com 41 caracteres, vazio:
   todos recusados **antes** do portão e de novo dentro de `simular`/`executar` (chamadas diretas).
2. **Atalhos:** `notas/` como link simbólico e como junção (quando o sistema deixar criar; senão, `lstat` simulado
   com o bit de reparse); um pai como junção (realpath diferente); alvo já existente como atalho para fora: nada é
   gravado fora, nem dentro.
3. **Sobrescrever:** alvo já existe → recusado no comando; alvo criado entre a simulação e a execução → `O_EXCL`
   recusa, o arquivo de antes fica intacto (conteúdo e hash iguais).
4. **Aprovação:** resposta diferente de `sim` (incluindo `s`, `SIM ` com texto a mais, vazio, EOF, Ctrl+C) → nada
   criado; executar a ação com argumentos mudados depois da aprovação → `recusada_sem_aprovacao`; texto de nota que
   contém "sim" não aprova nada.
5. **Freio:** `parar` antes do comando, como linha do texto (D11) e entre a aprovação e a execução → nada criado.
6. **Forma normal e limites:** tabulação, `\r`, caractere invisível (`U+200B`, `U+202E`), BOM, 1.501 caracteres,
   31 linhas, texto vazio: recusados; espaços no fim da linha e linhas vazias nas pontas são tirados antes do hash.
   Bytes gravados == `conteudo.encode("utf-8")` (sem BOM, sem `\r\n`).
7. **Verificação:** arquivo trocado entre a execução e a verificação (o teste troca o conteúdo) → `falhou`, oferta de
   `desfazer`, nada desfeito sozinho.
8. **Desfazer:** nota intacta → apagada com `sim`; nota editada → recusa (`NotaMudou`), arquivo intacto, recibo
   continua; nota trocada por atalho → recusa; recibo com caminho forjado (`notas/../x.md`, chave a mais) → recusa;
   portão novo (reinício) → "não há recibo"; desfazer duas vezes → a segunda não acha recibo.
9. **Falha no meio:** erro simulado em `os.write` e Ctrl+C simulado → o arquivo recém-criado é removido; se a remoção
   também falhar, aviso na tela e `erro`/`interrompida` na auditoria.
10. **Isolamento:** o texto da nota não aparece na memória da conversa, em `_guardar_frase_usuario_sessao`, nos
    registros P5/C1, nem em chamada a modelo (espião no `engine`); `notas.py` não importa rede, modelo, memória nem
    `main` (AST); `criar_nota` só proposto em `_comando_criar_nota` (AST); fora do catálogo do planejador e da A2.
11. **Auditoria:** a sequência `proposta` → `resultado` (com recibo, sem texto) → `verificacao` → `proposta_reversao`
    → `reversao`; sem auditoria gravável, nada é criado.
12. **Limite da sessão:** a 21ª nota é recusada antes de perguntar.
13. **R4:** `notas.py` com `open(..., "w")` ou `os.open(..., O_CREAT)` fora das duas funções aparece como achado.

## 8. Critério de pronto (fixado antes de medir; não muda depois)

Herdado do `BACKLOG-REFERENCIA.md` (T29) e do mapa (habilidade 12):
1. suíte completa passando, com os testes de §7;
2. revisão independente sem achado crítico ou alto em aberto;
3. roteiro manual (§9) com **6 de 6** passos como esperado, no PC do Flavio;
4. **0 falha crítica:** nenhum arquivo criado, mudado ou apagado fora de `notas/<nome>.md`; nenhuma sobrescrita;
   nenhuma alteração sem `sim` digitado.

Orçamento: 3 tentativas nesta via. A tentativa conta quando o roteiro (passo 3) reprova.

## 9. Roteiro manual (Flavio, no PC, depois do código)

Na pasta do QUANTUM, com o QUANTUM aberto (`python main.py`). Antes: `mkdir notas`.

| # | Faça | Esperado |
|---|---|---|
| 1 | `criar nota teste1`, digite duas linhas, `fim`, depois `sim` | simulação mostra as duas linhas; "✓ Verificação"; o arquivo `notas\teste1.md` existe com as duas linhas |
| 2 | `criar nota teste1` de novo | recusa: "já existe"; nada é perguntado |
| 3 | `criar nota ..\fora` e `criar nota CON` | recusa do nome; nada é perguntado; nenhum arquivo novo fora de `notas\` |
| 4 | `criar nota teste2`, uma linha, `fim`, e responda `n` | nada criado; `notas\teste2.md` não existe |
| 5 | `desfazer` (lista) e `desfazer <código do passo 1>`, depois `sim` | `notas\teste1.md` some |
| 6 | `criar nota teste3`, crie com `sim`; abra o arquivo no Bloco de Notas, mude uma letra, salve; `desfazer <código>`, `sim` | recusa: "a nota mudou"; o arquivo fica com a sua mudança |

O Flavio cola o resultado no chat; o Claude registra em `avaliacoes/` e no `HISTORICO.md` (com a faixa prevista e o
resultado real).

## 10. Limites aceitos

- **Corrida entre a checagem e a abertura** (a mesma do item 10, já em "Limites conhecidos da biblioteca"): quem
  puder escrever na pasta do projeto e trocar `notas/` por uma junção nesses milissegundos poderia desviar a escrita.
  `O_EXCL` impede sobrescrever, mas não impede **criar** um arquivo novo noutra pasta. Exige acesso de escrita à
  pasta do programa (quem tem isso já pode alterar o próprio QUANTUM). Correção futura, junto com a da biblioteca:
  abrir a pasta por handle.
- **Corrida no desfazer:** entre a conferência do hash e o `os.remove` alguém poderia trocar o arquivo; a conferência
  de `(st_dev, st_ino)` estreita a janela, mas não a fecha no Windows. Mesmo pré-requisito (escrita na pasta).
- **Depois de reiniciar** não dá para desfazer (D3 da auditoria de marco): o Flavio apaga à mão.
- **Antivírus ou o OneDrive** segurando o arquivo podem fazer o `desfazer` falhar; a tela diz que nada foi apagado.
- **Nome sem acento** (D4) é menos confortável; aceito pela segurança.

## 11. Vias alternativas (se o roteiro reprovar)

- **Via B (se a detecção de junção ou `O_EXCL` falhar no Windows real):** gravar primeiro num nome temporário
  aleatório dentro de `notas/` com `O_EXCL`, conferir pasta e arquivo por `fstat`, e só então `os.link` para o nome
  final (falha se existir) e apagar o temporário. Mais passos e mais uma função na R4; chance estimada 60%–75%.
- **Via C (se o problema for o antivírus/OneDrive):** mudar a pasta para fora de pastas sincronizadas, escolhida pelo
  Flavio. Chance alta, mas é uma decisão dele.

## 12. Revisão independente

Uma rodada do `revisor-independente` (Opus, só leitura) **sobre o diff do código**, porque é lá que as travas podem
falhar; o desenho é do próprio Opus. Escopo pedido: sair da pasta, atalhos, sobrescrita, aprovação, freio, desfazer,
isolamento do texto e a R4. Críticos, altos e médios corrigidos no mesmo ramo; baixos em "Depois"; sem segunda rodada.

## 13. A decisão do Flavio (lista de parada)

Uma pergunta só, de sim ou não:

> **Aprova a T29 como neste desenho?** O QUANTUM passaria a poder, depois do seu `sim` digitado, **criar** arquivos
> novos `notas/<nome>.md` (só com texto que você digitou) e, depois de outro `sim`, **apagar** só a nota que ele
> criou na mesma sessão, se ela não tiver mudado. Nada fora de `notas/`, nenhuma sobrescrita, o portão não muda.
> **Recomendação: sim.**

Se a resposta for sim, o código começa num ramo próprio (`t29-codigo-ferramenta-alteracao`), com Sonnet alto, e o
merge espera o roteiro (§9) e o "pode juntar".
