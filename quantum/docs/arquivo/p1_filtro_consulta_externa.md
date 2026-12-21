# P1 — filtro de dado sensível nas consultas externas (v1.33.1, 25/10/2026)

**Problema (auditoria de 25/10):** `pesquisar`, `wikipedia` e `artigos` mandavam a consulta à Tavily, à
Wikipédia e ao OpenAlex sem conferir dado sensível; a única barreira era o s/n do portão.

**O que mudou:** `privacidade.motivo_bloqueio_consulta_externa(fatos, consulta)` (função pura) devolve um motivo
curto ou `None`. O `main.py` a chama em `Nucleo._consulta_tem_dado_sensivel`, no `_tratar_proposta` (nível 2,
antes de mostrar "→ Proposta", a simulação e o s/n) e de novo no começo do `_propor_leitura_externa`. Com motivo:
nada vai ao portão, à rede, à auditoria nem ao disco; a tela diz o tipo do dado (nunca o dado) e "Reescreva sem o
dado". Testes: `tests/test_p1_consulta_externa.py`.

## Decisões (autorização permanente, regra 1: opção recomendada)

- **D1 — Não mover a R9 do `modo_automatico.py`; padrões próprios, mais estreitos, no `privacidade.py`.**
  Recomendado. A R9 recusa qualquer número de 6 dígitos ou mais, links e as palavras "telefone" e "cpf": isso
  quebraria o item 4 da tarefa (299792458, 602214076) e consultas comuns. Mover mexeria num arquivo que governa
  o sistema sem ganho. O padrão de e-mail é o mesmo tipo de regra.
- **D2 — Ponto comum: `_tratar_proposta`.** Recomendado. O comando exato (`pesquisar`, `wikipedia`, `artigos`),
  a frase normal da I2b ("pesquise…"), a proposta da A2 e o passo do planejador chegam todos ao
  `_tratar_proposta` antes do portão. A segunda chamada no `_propor_leitura_externa` é defesa para um caminho
  futuro. Os testes provam os quatro caminhos e a ordem no código.
- **D3 — Nome e fatos pela comparação rígida da B5** (`contem_dado_pessoal_nuvem`; nome de uma palavra só vale
  inteiro). Recomendado: é a regra que já vale no `analisar nuvem` e no `sintetizar`. Erra para o lado seguro:
  com "Flávio Augusto Silva" salvo, "Silva" ou "Flávio Bolsonaro" também são recusados.
- **D4 — Autoapresentação ("sou…", "meu nome é…") não bloqueia a consulta.** Recomendado: recusaria "eu sou a
  lenda" e afins; o nome salvo já é pego pela D3.
- **D5 — Formatos dos números** (ajustados depois da revisão independente). Antes de comparar, traços Unicode
  (travessão, sinal de menos) viram "-". CPF: 11 dígitos, com ou sem pontos, espaços e hífen, sem conferir o
  dígito verificador. Telefone: o número tem 9 + 8 dígitos (celular) ou começa por 2 a 5 (fixo); vale com +55,
  com DDD entre parênteses, com DDD (sem 0, com 0 na frente opcional) seguido de separador, com 11 dígitos
  corridos (DDD e 9) e, sem DDD, só o celular com hífen ("98765-4321"). Assim "1914-1918", "2147483647", ISBN-10 e
  "capítulo 12 1914-1918" passam. 11 dígitos corridos com 9 na 3ª posição contam como telefone; os outros, como
  CPF. Um número depois de vírgula ou ponto decimal (3,14159265358) não conta. Chave: prefixos `gsk_`, `tvly-`,
  `sk-`, `jina_`, `ghp_`, `github_pat_`, `AIza`; valor até 3 palavras depois de "senha/password" (com dígito, ou
  símbolo que não seja o último caractere: "senha segura?" passa) ou de "chave/token/api key/secret" (letra e
  dígito, 12 ou mais; "chave pix <UUID>" é pego); depois de `:`/`=`, qualquer valor para senha, api key e secret,
  e valor com dígito para chave e token ("palavra-chave: fotossíntese" passa). Caminho: letra de disco (`C:\`,
  `C:/`), rede (`\\servidor\`), `%PASTA%\` e `~/`.
- **D6 — O `cve` fica de fora:** ele só aceita o código da regex fechada, com dígitos ASCII.

## Limites (o que ainda fica sem este filtro)

- **Fora do escopo, de propósito (item 6 da tarefa):** chat na nuvem (Ollama Cloud e Groq), verificação cruzada
  e plano B (têm a trava de nome e fatos da B5, não a de CPF/e-mail/chave), `analisar nuvem` e `sintetizar nuvem`
  (trava de nome e fatos), modo automático (tem a R9), `ler <link>` (o link vai à Jina sem este filtro; um token
  num link passaria).
- **Não detecta:** RG, CNH, CEP, cartão de crédito, endereço físico, caminho de Linux ou Mac (`/home/…`), chave
  colada sem prefixo conhecido e sem a palavra "senha/chave/token" antes.
- **Na tela, antes do filtro:** o planejador mostra os passos (com a consulta) antes de perguntar se executa o
  plano; é só tela, nada sai do computador.
- **Para o lado seguro:** 11 dígitos seguidos e o sobrenome do Flavio também são recusados; um nome salvo de uma
  palavra curta ("Ana") é comparado como pedaço de texto (regra da B5) e recusa "banana".
- **A chave do Ollama** (`OLLAMA_API_KEY`) não tem prefixo conhecido: colada sozinha, passa. Comparar com o valor
  real das variáveis de ambiente mexe com chaves (lista de parada d): fica para decisão do Flavio.

## Revisão independente (Opus, uma rodada, 25/10)

0 crítico, 0 alto. Corrigidos os 4 médios: M1 ("senha segura?" e "palavra-chave: …" eram recusados), M2 (números
de 10 dígitos viravam telefone), M3 (travessão, "(11) 9 8765-4321", DDD com 0, celular sem DDD e CPF com espaços
escapavam), M4 ("minha senha do banco é …", "my password is …" e "chave pix <UUID>" escapavam). Corrigidos os baixos
B1 (regex de e-mail lenta em texto longo), B3 (teste da frase "buscar na web …" e teste com o portão real) e B4
(documentação). B2 (nome curto por pedaço de texto), B5 (o `executar` das ferramentas não aplica a P1) e a chave do
Ollama foram para "Depois" no `BACKLOG-REFERENCIA.md`.
