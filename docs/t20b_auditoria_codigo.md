# T20b — Auditoria do próprio código por regras fixas (desenho e resultado, v1.22.0)

Documento de desenho e de medição (22 e 23/10/2026; Opus, esforço máximo). Nada aqui governa o
QUANTUM; as regras que governam ficam no `PROJETO.md`.

## O que muda para o Flavio

Comando novo `auditar codigo` (aceita `auditar código`). O QUANTUM lê os arquivos do próprio
projeto **como texto**, sem importar nem executar nada, e aplica três famílias de regras fixas,
**sem modelo de IA**. Mostra na tela uma lista `arquivo:linha — regra`. Nada vai a modelo, nuvem,
memória, fatos nem ao `analisar`. É diagnóstico: a ferramenta **nunca corrige, apaga nem muda**
nada; quem decide e corrige é o Flavio (ou uma tarefa).

## Etapa e autonomia

Etapa: investigar. Autonomia: diagnóstico. Nenhum degrau novo: é uma ferramenta `leitura` do portão
(executa sem perguntar e fica registrada na auditoria).

## Onde fica no registro do portão

- Módulo novo `auditoria_codigo.py`, no mesmo molde do `percepcao.py` (T13):
  `NOME_FERRAMENTA = "auditar_codigo"`, `FERRAMENTA_AUDITORIA_CODIGO = Ferramenta(nome="auditar_codigo",
  risco=RISCO_LEITURA, executar=auditar_codigo_json)` e `REGISTRO_AUDITORIA_CODIGO`.
- O `main.py` junta `**REGISTRO_AUDITORIA_CODIGO` no registro do portão do `Nucleo`, ao lado de
  `**REGISTRO_PERCEPCAO`.
- `autorizacao.REGISTRO_FERRAMENTAS` continua **vazio**: o portão não importa ferramentas (regra do
  `PROJETO.md`; o teste `test_registro_real_esta_vazio_e_nao_muda` continua valendo).
- `executar` **não recebe argumentos**: a pasta auditada é fixa (a pasta do próprio
  `auditoria_codigo.py`). Uma proposta com argumento (por exemplo `{"pasta": "dados"}`) falha antes de
  ler qualquer coisa.
- Fica fora do catálogo do planejador (I2) e das propostas por frase (A2): nenhum modelo pode pedir a
  auditoria; só o comando exato a roda. Ctrl+C durante a leitura avisa e a conversa continua.

## O que a ferramenta lê (lista fechada)

| Onde | Arquivos | Para quê |
|---|---|---|
| raiz (só o primeiro nível) | `*.py`, `*.pyw`, `*.md`, `*.ps1`, `requirements.txt`, `.gitignore` | R1 e R4 nos `.py`/`.pyw`; R2 em todos; R3 no `.gitignore` |
| `tests/` e subpastas | `*.py`, `*.pyw`, `*.md`, `*.txt`, `*.json` | R1 nos `.py`/`.pyw`; R2 em todos |
| `docs/` e subpastas | `*.md` | R2 |
| `teia/` e subpastas | `*.py`, `*.pyw`, `*.md`, `*.ps1`, `*.c`, `*.txt`, `*.log`, `*.jsonl` | R1 contada à parte; R2 em todos; sem R4 nem R5; os `.json` de resultados (até 2 MB) não são lidos |
| `ferramentas/` (sem subpastas) | `*.ps1`, `*.py`, `*.pyw` | R1 e R4 nos `.py`/`.pyw`; R2 em todos |
| `.git/index` | só a lista de caminhos rastreados (arquivo binário do Git) | R3 |
| pastas da raiz | só os **nomes**, sem entrar nelas | R3 |

Limites: até 1 MB por arquivo, 3.000 arquivos e 50 MB no total.

## O que nunca lê

- **Nada** dentro de `dados/` nem de outra pasta cujo nome comece com `dados` (como
  `dados_copia_restaurada/`): nem o conteúdo, nem a lista de arquivos.
- `quantum_memory*`, `quantum_facts*`, `quantum_auditoria*`, `quantum_experiencias*`,
  `quantum_casos*` e backups, em
  qualquer pasta (mesmo dentro de `tests/`), e qualquer arquivo ou pasta com nome `dados*`.
- `.env` e `.env.*` (podem guardar chaves).
- O resto do `.git/`: nunca o `.git/config` (pode ter um token no endereço do GitHub) nem os objetos
  (guardariam o conteúdo de um arquivo pessoal, se ele tivesse ido ao Git).
- `.venv*/`, `__pycache__/`, `avaliacoes/` (saídas de modelo de rodadas reais), `biblioteca/` (a pasta
  de leitura do item 10) e qualquer pasta fora da tabela.
- Atalhos: link simbólico, junção do Windows e hard link são pulados (um atalho em `tests/` que
  apontasse para `dados/` faria a ferramenta ler um dado pessoal). Vale também para o `.git` e o
  `.git/index`.
- Três travas antes de abrir cada arquivo, numa função única: pasta da lista; nome não proibido;
  caminho real dentro do projeto e fora de `dados*`.

**O que fica de fora aparece pelo nome.** Um arquivo que seria lido, mas tem nome proibido (como
`dados_rede.py`), uma subpasta proibida dentro de `tests/`, uma pasta da raiz fora da lista, um
atalho, um arquivo grande demais ou ilegível aparecem em "Não verificado" **só pelo nome** (nunca o
conteúdo), e a regra afetada sai como **INCOMPLETO**. As pastas pessoais de sempre (`dados*` da raiz,
`.git`, `.venv`, `avaliacoes`, `biblioteca`, `__pycache__`) e os arquivos `quantum_*` da raiz, que não
seriam lidos de qualquer jeito, não fazem barulho.

## O que procura (regras fixas)

**R1 — execução dinâmica** (só `.py` e `.pyw`). Usa a árvore do código (`ast`), como os testes já
fazem; montar a árvore não executa nada. Textos e comentários não contam: "eval" dentro de uma string
de teste não é achado.

- R1a: `eval`, `exec`, `compile`, `__import__` (chamada ou referência; também `builtins.eval`,
  `__builtins__["eval"]` e `getattr(builtins, "eval")`).
- R1b: importar módulo que roda programa ou código: `subprocess`, `_posixsubprocess`, `pty`, `runpy`,
  `importlib`, `code`, `codeop`, `ctypes`, `multiprocessing`, `pickle`, `marshal`, `shelve`,
  `webbrowser`, `asyncio.subprocess` e os que rodam texto como código (`timeit`, `cProfile`,
  `profile`, `pdb`, `trace`, `doctest`).
- R1c: `os.system`, `os.popen`, `os.startfile`, `os.fork`, as famílias `os.exec*`, `os.spawn*` e
  `os.posix_spawn*`, `asyncio.create_subprocess_*` e `_winapi.CreateProcess` (a base do subprocess no
  Windows).
- Também pega o mesmo uso por outro caminho: apelido (`import os as x`, `x = os`), `from os import
  system`, `from os import *`, `getattr(os, "system")`, `vars(os)["system"]`, `os.__dict__["system"]`,
  `sys.modules["os"].system` e `sys.modules.get("os")`. O texto pode vir com escape (`"\x73ystem"`) ou
  juntado (`"sys" "tem"`): a árvore já o resolve.
- Não contam: `re.compile`, `platform.system()`, `ast.parse(..., mode="eval")`, `obj.eval()`.
- Filtro rápido (só velocidade): a árvore só é montada se o texto tiver algum nome vigiado. O filtro
  é feito das mesmas listas, normaliza o texto (NFKC) como o Python faz com os nomes (`ｅｖａｌ`, com
  letras largas, conta como `eval`) e tem um gatilho para cada caminho que usa um texto (`getattr`,
  `builtins`, `__builtins__`, `vars`, `__dict__`, `modules`). Assim nada que a R1 acharia escapa dele.

- R1d (repositório único, 21/12/2026): código fora de `teia/` que importa a TEIA (`import teia.x`, ou `import x` se `x` é
  módulo dela). O nome só é dispensado se existir na raiz ou na pasta de quem importa. Em `teia/`, os usos da R1 saem
  numa contagem própria: são experimentos rodados à mão ou no CI.

`ctypes` por outro módulo (29/12/2026): as exceções fechadas não se emprestam. `ctypes`, `wintypes` e `_bibliotecas`
são achado como atributo, em `from x import`, como texto em `[...]`, em `getattr`, `get` ou `__getattribute__` e em
`match`; `import *` de um módulo com exceção também. Limite: passa o nome escrito em f-string ou dentro de um texto
maior (`operator.attrgetter("m.ctypes")`, `pkgutil.resolve_name`, `mock.patch("m.ctypes")`).

O mesmo vale para o `connection` do canal do guardião (`recv` desserializa pickle): atributo, `from x import`,
`import *` de um módulo com a exceção, `match` e o texto em `getattr`, `__dict__`, `__globals__` ou `vars`. Qualquer
`x.connection` é recusado, mesmo o de outra biblioteca (hoje nenhum é usado). Limites: passam uma conexão já aberta,
devolvida por uma função desses módulos, o espaço de nomes guardado ou copiado antes (`d = vars(m); d["connection"]`)
e um apelido de `getattr`.

`os`, `nt`, `posix`, `sys`, `asyncio`, `builtins` e `_winapi` pegos de outro módulo (`main.os.system`, `from main
import os as o`, `getattr(main, "os")`, `vars(main)["os"]`) valem como o próprio módulo, na R1 e na R4. Limites: passam
qualquer outro módulo que a biblioteca padrão ou o QUANTUM importe por dentro (`platform.subprocess`,
`inspect.importlib`; na R4, `main.shutil.rmtree`), o nome dentro de um texto maior (`operator.attrgetter("os.system")`),
o `match` sobre o módulo, `globals()["os"]`, o espaço de nomes guardado antes (`d = vars(main)`), um apelido de `getattr`
e um apelido criado sem `=` simples (`:=`, anotação, desempacotamento ou parâmetro).

Codificação (29/12/2026): um `.py` que declara nas duas primeiras linhas algo que não é UTF-8 é achado da R1 e fica
com R1 e R4 não verificadas, porque o Python leria um código diferente do que a auditoria lê.

**R2 — formato de chave de API** (todos os arquivos lidos, como texto).

- R2a: prefixos conhecidos, com o comprimento de uma chave real: Groq `gsk_…`, Tavily `tvly-…`, Jina
  `jina_…`, Google `AIza…`, OpenAI/Anthropic `sk-…`, Hugging Face `hf_…`, GitHub `ghp_…` e
  `github_pat_…`, AWS `AKIA…`, e o bloco `-----BEGIN … PRIVATE KEY-----`.
- R2b: valor fixo junto de um nome de segredo (nome com `key`, `token`, `secret`, `senha`,
  `password` ou `chave`; valor com 16 caracteres ou mais, letras e números, sem espaço e sem `://`).
  Pega a chave do Ollama, que não tem prefixo conhecido, nas formas comuns:
  - atribuição: `OLLAMA_API_KEY = "…"`, `API_KEY: str = "…"`, `"token": "…"`, `api_key="…"`, também
    com `r"…"` e `"""…"""`;
  - PowerShell e Windows: `$env:OLLAMA_API_KEY = "…"`, `$chave = "…"`, `setx OLLAMA_API_KEY "…"`,
    `[Environment]::SetEnvironmentVariable("OLLAMA_API_KEY", "…", "User")`;
  - argumento: `os.getenv("OLLAMA_API_KEY", "…")`, `os.environ.setdefault("…", "…")`;
  - só fora dos `.py`: `OLLAMA_API_KEY=…` sem aspas (arquivo `.env`, `export` do bash).
  Os padrões não voltam atrás (quantificadores possessivos) e a linha só é contada quando há um
  achado: um arquivo enorme ou cheio de chaves não trava a busca.
- Chave de exemplo (o valor contém `exemplo`, `example`, `falsa`, `falso`, `fake`, `dummy`, `test`,
  `xxxx`, `placeholder`, `sua_chave`, `sentinela` ou `chave`) não vira achado; entra só na contagem
  "linhas com chave de exemplo ignoradas". Uma chave de verdade é aleatória: não tem palavras em
  português. Os testes de hoje têm várias (por exemplo `tvly-CHAVE-FALSA-…` e as sentinelas
  `…SENTINELA…IMPRIMIR` da T21m).
- **A chave nunca aparece**: a saída diz só `arquivo:linha — R2 possível chave (Groq)` ou o **nome**
  da variável. Nem a tela, nem o resultado, nem a auditoria recebem o valor.

**R4 — gravação em disco** (item 11b2, A7 da auditoria de marco; só os `.py`/`.pyw` da raiz e de
`ferramentas/`, não os testes, que gravam em pastas temporárias). Mesma técnica da R1 (árvore `ast`, apelidos
de módulo, `getattr`, `vars(os)[...]`, `os.__dict__[...]`), com a mesma máquina compartilhada.

- Acha: `open(...)`, `io.open`, `codecs.open`, `gzip/bz2/lzma.open`, `os.fdopen` com modo de escrita
  (`w`, `a`, `x` ou `+`) ou com modo que não dá para conferir; `objeto.open("w")`/`open(mode="w")` (por
  exemplo `Path`); `os.remove/unlink/rename/replace/rmdir/makedirs/mkdir/truncate/...`; `shutil.copy*/move/rmtree/...`;
  `tempfile.*`; `sqlite3.connect`; `zipfile.ZipFile`; `tarfile.open`; `shelve.open`, `dbm.open`, `io.FileIO`,
  `urllib.request.urlretrieve`; `fileinput`; `logging.FileHandler`/`basicConfig` e afins; os métodos
  `.write_text/.write_bytes/.mkdir/.touch/.unlink/.rmdir/.rename/.symlink_to/.hardlink_to/.chmod` e
  `.replace/.copy/.move/.copy_into/.move_into` com um só argumento (`str.replace` tem dois, `dict.copy()` nenhum);
  importar qualquer um desses nomes; e o `open` usado sem ser chamado (`abrir = open`,
  `partial(open, ...)`, `from io import open as abrir`), porque o modo não dá para conferir.
- Aceita: só os módulos da lista fechada `GRAVACAO_PERMITIDA` de `auditoria_codigo.py` (o portão, a memória, as
  experiências, o registro de casos, a pesquisa web, `caminhos_dados.py`, os 5 `avaliar_*.py`) e, no `main.py`,
  só dentro da função `salvar_fatos` (função de nível de módulo). Em `registro_casos.py`, só dentro de
  `registrar_evento`. Um módulo novo que grave em disco aparece como achado.
- Limites: não vê gravação por texto montado em tempo de execução (nada de `eval`, já proibido pela R1), por
  módulo em C, por `ctypes` (proibido pela R1), nem o registro do Windows; `.open(...)` de objeto desconhecido
  só conta com `mode=` ou um 1º argumento que pareça um modo; `zipfile`, `sqlite3.connect`, `os.open` e
  `tarfile.open` são achados mesmo só para leitura (um leitor futuro de `.docx` teria de ser liberado na lista);
  `.rename/.mkdir/.touch` contam em qualquer objeto; a lista diz QUEM grava, não PARA ONDE; função
  `async def salvar_fatos` não é liberada. Passar do limite total de leitura também deixa a R4 INCOMPLETA. Arquivo que não vira árvore ou não é UTF-8 deixa a R4
  INCOMPLETA, como na R1.

**R3 — dados pessoais e o Git** (sem `subprocess`: lê o índice do Git e o `.gitignore`).

- R3a: um caminho **rastreado** (lista do `.git/index`) parece dado pessoal: nome `quantum_memory*`,
  `quantum_facts*`, `quantum_auditoria*`, `quantum_experiencias*`, `quantum_casos*`, `.env` ou `.env.*` (menos
  `.env.example`), ou com `dados*` no nome do arquivo ou de uma pasta. O `.gitignore` sozinho não
  basta: um arquivo que entrou no Git antes da regra continua rastreado.
- R3b: o `.gitignore` precisa ter as linhas fixas `dados/`, `quantum_memory*.jsonl`,
  `quantum_facts*.json*`, `quantum_auditoria*.jsonl`, `quantum_experiencias*.jsonl`,
  `quantum_casos*.jsonl`, `.env` e `.env.*`.
  Exceção (`!…`) diferente de `!.env.example` vira achado. Sem `.gitignore`, também.
- R3c: pasta da raiz com nome `dados*` que não está no `.gitignore` como pasta.
- O índice é lido nas versões 2, 3 e 4. Se não der para lê-lo com segurança (sem `.git`, `.git` como
  arquivo de worktree ou atalho, `.git/index` como atalho ou hard link, versão desconhecida, índice
  dividido ou esparso, arquivo cortado ou fora de ordem): "não verificado" e R3 INCOMPLETO, **nunca**
  "tudo certo".

## Saída

Na tela, no molde do `sistema`:

```
Auditoria do código (regras fixas, sem modelo; só nesta tela, não vai a nenhum modelo):
  │ Lidos: 149 arquivos (93 .py). Nunca lidos: dados*, quantum_*, .env, .venv, avaliacoes e o resto do .git (só a lista do índice).
  │ R1 execução dinâmica: nenhum achado
  │ R2 formato de chave: nenhum achado (17 linha(s) com chave de exemplo ignorada(s))
  │ R3 dados pessoais e Git: 1 achado
  │   dados_copia_restaurada/ — pasta com nome de dados fora do .gitignore
  │ Limites: regras fixas só veem o que está escrito; nada foi corrigido (detalhes em docs/t20b_auditoria_codigo.md).
```

Quando algo ficou de fora, a regra mostra, por exemplo, `R1 execução dinâmica: nenhum achado —
INCOMPLETO: veja "Não verificado"`, e cada item aparece numa linha `Não verificado: …` (até 30).

Até 40 achados na tela ("e mais N"); caminhos limpos de códigos de terminal (`limpar_linha`). O
resultado da ferramenta é JSON com `origem="auditoria_codigo"` e no máximo 200 achados.

**Auditoria do portão** (`dados/quantum_auditoria.jsonl`): as linhas de sempre de uma ferramenta
`leitura`, proposta (ferramenta, hash, risco, argumentos `{}`, motivo) e resultado (`ok` ou erro).
**Os achados não são gravados** (decisão D3).

## Limites

- A R1d não vê a TEIA carregada por `pkgutil.resolve_name`, `zipimport`, `unittest` por nome ou `python teia\x.py` num `.ps1`.
- Nome montado na hora com `+`, f-string ou variável (`getattr(os, "sys" + "tem")`) não é pego.
- Chave sem prefixo conhecido, fora de uma das formas de nome de segredo acima, não é pega.
- Só o `.gitignore` da raiz; uma regra equivalente escrita de outro jeito aparece como "linha
  faltando" (para o lado seguro).
- Código numa pasta nova só entra na auditoria mudando a lista fechada (arquivo que governa); até lá,
  a pasta aparece em "Não verificado".
- Não substitui antivírus nem revisão humana.

## Previsões (escritas antes de rodar)

- P1 (quantum-gemini, código de hoje): R1 = 0; R2 = 0, com algumas chaves de exemplo dos testes
  ignoradas; R3 = 1, a pasta `dados_copia_restaurada/`. Conferido em 22/10: hoje os arquivos dela só
  ficam fora do Git porque cada nome bate com `quantum_*`; um arquivo novo com outro nome entraria no
  próximo `git add .` (testado com uma pasta de teste vazia, sem tocar na pasta de dados).
- P2: menos de 2 segundos.

**Resultado (23/10, quantum-gemini, Windows 11, Python 3.14.8, com o espião ligado):**

- P1 cumprida depois de um ajuste: a primeira rodada deu R1 = 0, R3 = 1 (`dados_copia_restaurada/`,
  como previsto) e **R2 = 3**, não 0. Os três eram valores falsos de teste sem palavra de exemplo
  (`tests/test_t21m_nuvem.py`, linhas 25 e 26: `…SENTINELA…IMPRIMIR`; `tests/test_avaliar_verificador.py`,
  linha 348: `chave…secreta…`). "sentinela" e "chave" entraram na lista de exemplos; depois disso,
  R2 = 0. Na versão final: R1 = 0, R2 = 0 (17 linhas de exemplo ignoradas), R3 = 1 e nada em "Não
  verificado". Nenhuma chave real foi encontrada.
- P2: a primeira versão levou 2,3 a 3,5 s (não cumpria); depois de tirar o retrocesso da R2, de só
  contar linhas quando há achado e de pular a árvore dos arquivos sem nome vigiado, a versão final
  levou 1,2 a 1,4 s (a revisão independente mediu 1,3 s).
- O leitor do índice devolveu exatamente a lista do `git ls-files` (203 caminhos).

## Revisão independente (23/10, Opus, esforço alto, só leitura, uma rodada)

Nenhum achado crítico nem alto. Os cinco médios e os quatro baixos foram tratados no mesmo ramo:

1. O filtro rápido da R1 deixava passar texto com escape ou juntado (`getattr(os, "\x73ystem")`):
   ganhou um gatilho para cada caminho que usa texto.
2. Faltavam formas de rodar programa ou código (`asyncio.subprocess`, `_winapi.CreateProcess`,
   `timeit`/`cProfile`/`pdb`…, `x = os`, `sys.modules["os"]`, `vars(os)[…]`, `os.__dict__[…]`): entraram.
3. A R2 recontava as linhas a cada achado (um arquivo com milhares de chaves levaria minutos) e Ctrl+C
   derrubava o QUANTUM: a linha agora só é contada uma vez, e o Ctrl+C só avisa.
4. O que ficava de fora de propósito (`dados_rede.py`, arquivo grande, hard link, pasta fora da lista,
   `.pyw`) sumia em silêncio: agora aparece pelo nome, a regra sai INCOMPLETO e o `.pyw` é lido.
5. Formas comuns de gravar a chave do Ollama no Windows (`setx`, `SetEnvironmentVariable`,
   `os.getenv` com valor padrão, sem aspas num `.md`, `r"…"`, `"""…"""`) não eram pegas: entraram.
6. "Nenhum achado" com parte não verificada parecia "tudo certo": a regra agora diz INCOMPLETO.
7. Um `.git/index` que fosse hard link para um arquivo de `dados/` seria aberto: agora é recusado.
8. Testes que passariam com a garantia quebrada: o teste agora prova que o único `open` e o único
   `os.scandir` ficam em `_abrir_bytes` e `_listar`; entraram testes de escape, de muitas chaves, de
   `.git` como junção, de índice como hard link e da versão 3 do índice.
9. Documentação: a lista fechada no `PROJETO.md` estava descrita errado e os trechos do `main.py` que
   ligam a ferramenta não estavam na regra de revisão: corrigido.

Ficou para "Depois" (no `BACKLOG-REFERENCIA.md`): o portão não grava "resultado" quando uma ferramenta
é interrompida por Ctrl+C (lacuna geral do portão, pede mudar o `autorizacao.py`).

## Guardas (testes em `tests/test_t20b_auditoria_codigo.py`, 54 testes)

1. Registro: uma ferramenta `auditar_codigo`, risco `leitura`, sem argumentos; proposta com argumento
   falha sem ler nada; o portão do `Nucleo` a tem; o catálogo do planejador não.
2. Nunca lê: projeto falso com `dados/`, `dados_copia/`, `dados_rede.py`, `quantum_*` dentro de
   `tests/`, `.env`, `.git/config`, `avaliacoes/`, `biblioteca/`, `.venv/` e atalhos para `dados/`. Um
   espião em cada abertura de arquivo e listagem de pasta falha o teste **antes** de abrir algo
   proibido; textos-sentinela nunca aparecem no resultado; o que ficou de fora aparece só pelo nome.
   No notebook do Flavio o Windows deixa criar hard link e junção sem administrador (os dois foram
   provados); link simbólico pede administrador e é pulado pelo mesmo caminho da junção.
3. R1, R2 e R3: casos que devem e que não devem dar achado (strings, comentários, `re.compile`,
   `platform.system`, `sys.modules.get("ai_engine")`, chaves de exemplo), com a linha certa.
4. A chave nunca aparece no resultado, na tela nem na auditoria (a chave é montada no teste, nunca
   escrita literal no código).
5. Índice do Git: versões 2, 3 e 4 montadas no teste; índice cortado, fora de ordem, de versão
   desconhecida, dividido, esparso, hard link ou dentro de um `.git` que é junção dá "não verificado".
6. Comando no `Nucleo`: mostra os achados, não chama o modelo, não grava memória, não muda a última
   fonte do `analisar`; com o freio `parar`, é recusado; Ctrl+C avisa e a conversa segue.
7. O módulo só importa `ast`, `bisect`, `fnmatch`, `json`, `os`, `re`, `stat`, `struct`,
   `unicodedata`, `warnings` (para calar avisos do analisador na tela), `autorizacao` e
   `limpeza_texto`; só abre arquivo em modo `"rb"`, numa função só; só lista pasta numa função só; do
   `os` só usa listar pasta, ler metadados e montar caminhos; e passa na própria R1.
8. O projeto real passa na própria auditoria em R1 e R2, com o espião ligado (se algo proibido fosse
   aberto, o teste falharia antes de abrir).

## Arquivos que mudam

`auditoria_codigo.py` (novo), `tests/test_t20b_auditoria_codigo.py` (novo), `main.py` (registro,
comando, exibição, Ctrl+C, `VERSAO` 1.22.0), `comandos.py`, `autorizacao.py` (só D5),
`tests/test_t12_autorizacao.py` (teste da D5), `PROJETO.md`, `GEMINI.md` (lista dos arquivos que
governam), `ARQUITETURA.md`, `HISTORICO.md`, `BACKLOG.md`, `BACKLOG-REFERENCIA.md`,
`docs/arquivo/backlog-concluido.md`, `avaliacoes/METRICAS.md`, `docs/ciberseguranca.md`.

## Decisões do Flavio (com a recomendação)

**Aprovadas em 22/10/2026 ("pode implementar"), todas como recomendado.**

- **D1. Ler também `.md`, `.ps1`, `.txt` e `.json`, só para a regra de chaves (R2).** O backlog
  falava só de `.py`, mas uma chave colada num documento ou script também iria ao GitHub.
  Recomendado: sim, na lista fechada acima.
- **D2. Ler o índice do Git (`.git/index`) para saber o que está rastreado.** Sem `subprocess`, é o
  único jeito: o `.gitignore` diz o que será ignorado, não o que já está no Git. Só a lista de
  caminhos; nunca `.git/config` nem objetos. Recomendado: sim.
- **D3. Os achados não vão para a auditoria do portão.** Lá fica só "rodou, deu certo ou erro", como
  em toda ferramenta; o portão não muda, e a auditoria pode ser repetida a qualquer hora. O backlog
  dizia "só na tela e na auditoria". Recomendado: assim.
- **D4. `auditoria_codigo.py` e `tests/test_t20b_auditoria_codigo.py` entram em "Arquivos que
  governam o sistema".** É a primeira ferramenta que lê arquivos do disco: a lista do que ela nunca lê
  protege a privacidade e não pode ser afrouxada por uma tarefa de autoaperfeiçoamento.
  Recomendado: sim.
- **D5. Pendência da T24b, reservada para a T20b:** o caminho padrão `ARQUIVO_AUDITORIA` do
  `autorizacao.py` passa para `dados/quantum_auditoria.jsonl` (uma linha e um teste), e a linha da
  auditoria no `PROJETO.md` também. O `main.py` já passa o caminho certo; muda só o padrão. Recomendado:
  sim.

## Fora do escopo (vai para "Depois")

Regras para `.ps1` (`Invoke-Expression`, baixar e executar), mapa de quais arquivos usam a rede,
resumo dos achados na auditoria do portão, e A2 ou planejador chamando a auditoria.
