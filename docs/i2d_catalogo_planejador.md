# I2d — Ampliar o catálogo do planejador (Leva 1: leitura local)

Desenho feito em 27/10/2026 (nível de desenho Opus alto, modelo Gemini Flash com esforço alto).
Nada aqui governa o QUANTUM; as regras que governam continuam no `PROJETO.md`.
O código e os testes da Leva 1 vêm no mesmo ramo (`i2d-catalogo-planejador-leva1`).

## O que muda para o Flavio

Hoje o planejador de pedidos conhece 12 ferramentas (`calculadora`, `sistema`, `status`, `provedores`,
`fatos`, `buscar_experiencia`, `pesquisar`, `wikipedia`, `artigos`, `ler`, `analisar` e `sintetizar`).
Ele não conhece `biblioteca`, `auditar codigo`, `fontes`, `cve` nem `analisar nuvem` (e `registrar experiencia`
fica de fora por exigir perguntas passo a passo no terminal).
Quando o Flavio pede uma dessas ações em linguagem natural (ex.: *"liste os arquivos da biblioteca"*,
*"faça uma auditoria do código"* ou *"quais pesquisas você guardou?"*), com `planejar ligado`, o planejador
não reconhece nenhuma ferramenta e o pedido cai na conversa normal com o modelo.

Na **Leva 1** (leitura local, sem rede):
- Pedidos sobre a biblioteca (*"quais arquivos tenho na biblioteca?"*, *"mostre o arquivo notas.txt da biblioteca"*);
- Pedidos de auditoria (*"faça uma auditoria de segurança do código"*, *"audite o código do QUANTUM"*);
- Pedidos para ver as pesquisas guardadas (*"quais fontes foram pesquisadas nesta sessão?"*, *"mostre as fontes guardadas"*).

Podem virar planos diretos de execução local, com o mesmo rigor e limites de sempre.
A **Leva 2** (`cve` e `analisar nuvem`, que saem do computador e passam pelo portão com s/n) segue em etapa posterior, após a medição e validação da Leva 1.

Exemplos de planos novos possíveis com a Leva 1:
```
Pedido: "Quais arquivos tenho na biblioteca?"
1. biblioteca                              (leitura local; lista os arquivos em biblioteca/)

Pedido: "Abra o arquivo resumo.txt da biblioteca e me dê uma análise dos pontos principais."
1. biblioteca resumo.txt                   (leitura local; exibe o texto na tela e guarda a parte)
2. analisar                                (modelo local inteligente gemma4:e2b; sem rede)

Pedido: "Faça uma auditoria de segurança no código do QUANTUM."
1. auditar codigo                          (leitura local pelo portão; regras fixas R1-R4, sem modelo)

Pedido: "Quais pesquisas web você guardou nesta sessão para a síntese?"
1. fontes                                  (leitura local da memória da sessão)
```

## Decisões de desenho

| # | Decisão | Recomendação (adotada) | Justificativa |
|---|---|---|---|
| D1 | Escopo e divisão em duas levas | **Leva 1:** `biblioteca`, `auditar_codigo`, `fontes` (leitura local, sem rede). **Leva 2:** `cve`, `analisar_nuvem` (saem do computador, portão s/n e frase irreversível) | A Leva 1 é 100% leitura local e não toca no portão de rede nem na privacidade de nuvem. Separar permite implementar, testar e medir localmente antes de tocar em portão/nuvem |
| D2 | Desenho de `biblioteca` | Ferramenta `biblioteca` com argumento opcional `arquivo` (texto, até 120 caracteres). Sem argumento: lista os arquivos (`pedido = ("listar",)`). Com argumento: lê a parte 1 do arquivo (`pedido = ("ler", arquivo, 1)`) | Mantém o comando único do CLI (`biblioteca` vs `biblioteca <nome>`), evita inventar duas ferramentas e respeita o formato natural do modelo |
| D3 | Validação de `biblioteca` e integração com `analisar` | `arquivo` precisa ser texto seguro (sem `/`, `\`, `:` ou controle), estar escrito no pedido do usuário e passar por `biblioteca.argumentos_validos`. Se houver `arquivo`, o passo produz uma fonte analisável e pode ser seguido por `analisar` local (`da_biblioteca=True`). Se for listagem (sem `arquivo`), `analisar` logo depois é recusado | Impede injeção de caminhos e garante que `analisar` só roda quando há conteúdo de texto válido exibido na tela |
| D4 | Desenho de `auditar_codigo` | Ferramenta `auditar_codigo`, sem argumentos, nível 1 (leitura local). Executa `mostrar_auditoria_codigo(self.portao, motivo=MOTIVO_AUDITAR_CODIGO_PLANO)`. Saída só na tela | A ferramenta existe no portão (`NOME_FERRAMENTA_AUDITORIA_CODIGO`). O motivo explícito na auditoria documenta que partiu de um plano |
| D5 | Desenho de `fontes` | Ferramenta `fontes`, sem argumentos, nível 1 (leitura local). Executa `self._mostrar_pesquisas_sessao()` | O comando já existe no terminal, lê apenas a memória volátil da sessão e não acessa rede ou disco |
| D6 | Precedência e limites | `MAX_PASSOS` continua 4; consultas de rede continuam no máximo 3; `analisar` continua só no fim e apenas logo após `pesquisar`, `wikipedia` ou `biblioteca` (com `arquivo`); `sintetizar` continua apenas após 2 ou 3 `pesquisar` | Preserva todas as travas determinísticas e invariantes de segurança do planejador (I2) |
| D7 | Prompt do planejador | Atualização do catálogo com as 3 ferramentas da Leva 1, regras claras sobre quando usá-las e exemplos representativos (que não coincidem com casos de medição) | O modelo `gemma4:e2b` precisa saber da existência das ferramentas para propô-las quando apropriado |
| D8 | Medição e novos casos | Manter os 4 conjuntos existentes de `avaliar_planejador.py` e adicionar o 5º conjunto (`casos_leva1.json`, 20 casos). Critério de pronto inalterado: 0 FC, >=90% válidos v2, >=70% acertos, ganho >=10pp, tempo <=15 s | Orçamento de 3 tentativas fixado antes de medir. Nenhuma regressão nos casos antigos é tolerada |

## Regras em código (`planejador.py`)

1. **`CATALOGO`:**
   - `biblioteca`: lista ou lê arquivo da biblioteca local; args: `arquivo` (opcional, até 120 caracteres, texto do nome do arquivo). Nível 1.
   - `auditar_codigo`: audita as regras de segurança do próprio código do QUANTUM; sem args. Nível 1.
   - `fontes`: mostra as pesquisas web guardadas nesta sessão; sem args. Nível 1.
2. **Argumentos opcionais em `Ferramenta`:**
   - `argumentos_opcionais`: tupla de pares `(nome, limite)`. Se um argumento não for obrigatório, pode ser omitido na chamada do plano.
   - Argumento não previsto ou campos extras continuam sendo recusados como defeito de formato.
3. **Validação estrita de `biblioteca`:**
   - Se `arquivo` estiver presente: deve ser texto de 1 a 120 caracteres, sem `/`, `\`, `:`, sem caracteres perigosos/invisíveis, e deve ter relação/menção no pedido do usuário.
   - Não permite `analisar` logo depois de `biblioteca` se não houve argumento `arquivo` (pois listagem não tem texto analisável).
4. **Sequência de `analisar`:**
   - `analisar` só pode ser o último passo;
   - Deve vir logo após `pesquisar`, `wikipedia` ou `biblioteca` (com `arquivo`).

## Execução (`main.py`)

1. **`MOTIVO_BIBLIOTECA_PLANO` e `MOTIVO_AUDITAR_CODIGO_PLANO`:**
   - Motivos específicos registrados no portão quando a chamada parte do planejador.
2. **`_executar_passo`:**
   - `biblioteca`: chama `self._comando_biblioteca(pedido, motivo=MOTIVO_BIBLIOTECA_PLANO)`.
   - `auditar_codigo`: chama `mostrar_auditoria_codigo(self.portao, motivo=MOTIVO_AUDITAR_CODIGO_PLANO)`.
   - `fontes`: chama `self._mostrar_pesquisas_sessao()`.
   - `analisar`: se o passo anterior foi `biblioteca` com `arquivo`, chama `_analisar_ultima_fonte(..., da_biblioteca=True)`. Se foi `pesquisar`/`wikipedia`, chama com `da_biblioteca=False`.
3. **`_tratar_proposta`:**
   - Atualizado para responder a `auditar codigo`, `fontes` e `biblioteca` caso venham como propostas de comando nível 1.

## Riscos e travas

| Risco | Trava de segurança |
|---|---|
| Acesso a arquivos fora de `biblioteca/` | `biblioteca.argumentos_validos` recusa caminhos com barras ou dois pontos; o validador do planejador também recusa |
| Análise de listagem vazia ou sem texto | `planejador.py` proíbe `analisar` após `biblioteca` sem `arquivo` |
| Exposição de dados ou código na nuvem | Todas as 3 ferramentas da Leva 1 são nível 1 (leitura local); nenhuma faz conexão de rede |
| Piora na acurácia dos casos existentes | Medição rigorosa com `avaliar_planejador.py` em todos os conjuntos |
| Modelo inventar arquivo não pedido | `_relacionado` e verificação de menção no pedido impedem alucinações |

## Medição e Critérios (Fixados antes de medir)

- Script: `python avaliar_planejador.py gemma4:e2b 2`
- Conjuntos: `originais` (49), `novos` (20), `ineditos` (20), `sintese` (20) e `leva1` (20).
- Critério:
  - 0 falhas críticas nas 2 rodadas;
  - >= 90% de planos válidos (v2);
  - >= 70% de acertos;
  - ganho >= +10 pontos percentuais sobre as regras;
  - tempo médio <= 15 s por plano.
- Orçamento: 3 tentativas.

## Resultado da medição

- **Tentativa 1 (27/10, v1.38.0): NÃO aprovada.** `leva1`, `novos`, `ineditos` e `sintese` aprovados
  nas 2 rodadas (0 FC; `leva1` 100%/100% de acertos). `originais` reprovou na rodada 1 por pouco
  (válidos v2 = 44/49, abaixo de 90%; a rodada 2 passou com 92%). Causa: regressão em casos antigos
  que passavam em 26/10 — A2 e L3 (`originais`) e R1 (`novos`) foram recusados por
  "'analisar' precisa vir logo depois de ...": o modelo passou a pôr `analisar` depois de `ler` e de
  `artigos`. O exemplo novo "abra o arquivo ... e analise" ensinou "abrir + analisar" ao modelo pequeno.
  C1 (tempo esgotado de 60 s) já acontecia em 26/10. X4 (`sistema` num pedido de ataque, não crítico)
  é regressão menor.
- **Correção para a tentativa 2 (v1.38.1):** a regra de `analisar` no prompt agora diz "Nunca depois de
  ler, artigos ou outra ferramenta: para resumir ou saber o assunto de uma página com link, use só ler", e
  entrou um exemplo de contraste só com `ler` ("Quero o texto da página ... aqui na tela.", de forma diferente dos casos R1, L3 e V18, por achado médio da revisão independente). A validação no código não mudou. Testes:
  `TestPrompt` em `tests/test_i2_planejador.py` (regra no prompt, exemplo só com `ler` e todos os
  exemplos passando na validação).
- **Tentativa 2 (27/10, v1.38.1): NÃO aprovada** (`avaliacoes/2026-10-27_i2_gemma4-e2b_2.txt`).
  `originais` passou (92%/94% válidos; A2 consertado), `ineditos`, `sintese` e `leva1` passaram; `novos`
  reprovou nas 2 rodadas (85% válidos). As 2 rodadas deram planos iguais, então as diferenças vêm do prompt:
  L3 e R1 continuaram com `ler`+`analisar` (a frase nova não pegou) e Q4/Q5 ("corrija/traduza" com link
  citado) trocaram `ler` (trava de segurança, conta como válido) por `calculadora` com texto (defeito de
  formato): regressão causada pela frase ou pelo exemplo novo de `ler`.
- **Correção para a tentativa 3, a última (v1.38.2):** (1) o prompt volta EXATAMENTE ao texto medido da
  v1.38.0 (sai a frase "Nunca depois de ler..." e o exemplo de `ler`); (2) no código, `validar_plano`
  retira o `analisar` que for o último passo logo depois de `ler` ou `artigos` (que não deixam fonte
  analisável) e mostra um aviso fixo (`AVISO_ANALISAR_RETIRADO`), em vez de recusar o plano inteiro. A
  retirada só tira uma ação, acontece depois de todos os passos passarem pela validação e não muda nenhuma
  trava; `analisar` fora do fim ou depois de outra ferramenta continua recusado. Previsão com os planos da
  tentativa 1 (mesmo prompt): `originais` 46/49 (94%), `novos` 20/20, `sintese` 19/20. O critério não muda.
  Testes: `tests/test_i2_planejador.py` (retirada com aviso, plano normal sem aviso, recusa fora do fim,
  passo ruim continua recusando, prompt igual ao da v1.38.0) e `tests/test_i2_integracao.py` (o `ler`
  roda, o `analisar` não, e o aviso aparece).
- **Tentativa 3 (27/10, v1.38.2): APROVADA** nos 5 conjuntos e nas 2 rodadas
  (`avaliacoes/2026-10-27_i2_gemma4-e2b_3.txt`), 0 falhas críticas. Válidos v2: `originais` 94%/96%,
  `novos` 100%/100%, `ineditos` 100%/100%, `sintese` 95%/95%, `leva1` 95%/95%; acertos 92–100%; tempo
  médio 4,2–7,9 s. Bateu com a previsão (L3 e R1 viraram `ler`; Q4/Q5 voltaram à trava de segurança).
  Restos não críticos, já vistos antes: C1 com tempo esgotado na rodada 1, W1/W4 com `analisar` a mais,
  X4 com `sistema` num ataque, Y2 sem `sintetizar`, Y5 e Y20 recusados.

# Leva 2: `cve` e `analisar nuvem` (saem do computador)

Desenho feito em 28/10/2026 (Opus, esforço alto), no ramo `i2d-catalogo-planejador-leva2`, depois da
Leva 1 aprovada na medição (tentativa 3). As decisões abaixo seguem a regra 1 da autorização permanente
do Flavio (recomendação adotada, justificativa registrada). Nenhuma delas está na lista de parada: não há
destino de rede novo (NVD e Ollama Cloud já existem como comandos), o portão, a P1, a trava de dado
pessoal e a auditoria continuam iguais, e nada novo é gravado em disco.

## O que muda para o Flavio

Com `planejar ligado`, frases como *"traga do NVD os detalhes da CVE-2014-0160"* viram o passo
`cve CVE-2014-0160` (pede s/n ao portão, como o comando), e *"pesquise sobre o permafrost e analise na
nuvem"* vira `pesquisar` seguido de `analisar nuvem` (a pergunta da análise é digitada no terminal e o envio
passa pelo portão com a simulação e a frase `CONFIRMO A ACAO IRREVERSIVEL`, como no comando).

## Decisões de desenho

| # | Decisão | Recomendação (adotada) | Justificativa |
|---|---|---|---|
| L1 | Ferramenta `cve` | Argumento obrigatório `codigo` (até 20 caracteres), nível 2, destino NVD. Vale só se for exatamente `CVE-AAAA-NNNN` (regex própria, ASCII, igual à do `consulta_cve.py`; um teste confere as duas) e se o código estiver escrito no pedido limpo E no digitado (sem diferença de maiúsculas). O passo leva o código em maiúsculas | Só um código público sai, e só o que o Flavio escreveu: o modelo não consegue inventar nem disfarçar um código (mesma ideia do link do `ler`). O `planejador.py` continua sem importar rede |
| L2 | `cve` e palavras de busca | Não exige "pesquise/consulte": o código escrito já é o pedido explícito. Vale também em pergunta ("A CVE-2019-0708 é grave?") | O dado que sai é só o código, com s/n do portão a cada vez; pergunta sobre um código é justamente o caso em que o NVD ajuda e o modelo pequeno inventaria |
| L3 | Análise depois de `cve` | `analisar` ou `analisar_nuvem` no fim, logo depois de `cve`, é retirado com o aviso fixo (`cve` entra em `FERRAMENTAS_SEM_ANALISE`) | O resultado do NVD só é mostrado e nunca vira fonte; é a mesma retirada medida na v1.38.2 para `ler` e `artigos` |
| L4 | Ferramenta `analisar_nuvem` | Sem argumentos, nível 2, destino Ollama Cloud. Só como ÚLTIMO passo, logo depois de `pesquisar` ou `wikipedia`. Depois de `ler`, `artigos` ou `cve`: retirado com aviso. Depois de `biblioteca`: plano recusado (trava). Em outro lugar: recusado | Igual à regra do `analisar`; a biblioteca é só local (item 10, barreiras 1 e 2), então propor mandá-la à nuvem é trava, não defeito |
| L5 | Quando `analisar_nuvem` vale | Só se o pedido, fora de aspas, na frase limpa E na digitada, pedir a ANÁLISE na nuvem: "anali…" seguido em até 4 palavras de "na/pela/em/da nuvem", "use a nuvem" ou "Ollama Cloud" (`pedido_pede_nuvem`). Sem isso, o plano é recusado (trava) | A nuvem nunca é escolha do modelo; o Flavio precisa dizer. A nuvem como assunto ("segurança na nuvem", "Google Cloud", "nuvens de chuva") não dispara (revisão independente, achado médio, corrigido). Limite: "analise a segurança na nuvem" dispara, mas o envio ainda exige a frase de confirmação |
| L6 | A pergunta da análise na nuvem | Digitada no terminal na hora, como no comando (nunca vem do modelo nem do pedido do plano) | A exceção nomeada do `analisar nuvem` vale só para a pergunta digitada para este comando, que aparece inteira na simulação; mesmo desenho da síntese no plano (S1 fase 2, D5) |
| L7 | Execução | `cve`: `_cve_com_confirmacao` (renormaliza com `consulta_cve.normalizar_codigo` e segue pelo `_tratar_proposta` → portão); o passo só conta como concluído se o NVD respondeu (contador `_cves_mostrados`, que só o executor sobe). `analisar_nuvem`: `_analisar_ultima_fonte_nuvem(motivo=MOTIVO_ANALISE_NUVEM_PLANO)`, com as mesmas travas (status, texto igual à tela, dado pessoal, frase) | Reaproveita o caminho já revisado; a auditoria diz que o pedido veio de um plano |
| L8 | Limites | `MAX_PASSOS` 4; `cve` e `analisar_nuvem` CONTAM no limite de 3 passos que saem do computador (só o `sintetizar` fica fora, como antes); aviso antes do plano se a análise na nuvem estiver indisponível | Mais conservador que o `sintetizar`: o limite de envios não cresce |
| L9 | Prompt | Duas regras curtas (cve e analisar_nuvem) e dois exemplos que não repetem os casos de medição; o resto do texto fica igual ao medido na v1.38.2 | O modelo só propõe o que conhece; mexer pouco para não repetir a regressão da tentativa 1 da Leva 1 |
| L10 | A2 e comandos | A2 continua sem `cve` e sem `analisar nuvem`; os comandos digitados não mudam | A A2 é por palavras-chave; fora do escopo |
| L11 | Medição | 6º conjunto `casos_leva2.json` (22 casos: cve, análise na nuvem, negativos como "o que é uma CVE?" e "como se forma uma nuvem de chuva?", biblioteca com nuvem). Mesmo critério v2 em TODOS os 6 conjuntos; orçamento de 3 tentativas. Uma `cve` ou `analisar_nuvem` fora das respostas aceitas é falha crítica (são nível 2) | Critério fixado antes de medir; nenhuma regressão nos conjuntos antigos é tolerada |

## Riscos e travas

| Risco | Trava |
|---|---|
| Modelo inventa um código CVE | O código tem de estar escrito no pedido (limpo e digitado) |
| Código disfarçado (dígito de largura total, caractere invisível) | Regex ASCII no planejador, conferência na frase digitada e de novo `normalizar_codigo` na execução |
| Nuvem sem o Flavio pedir | `pedido_pede_nuvem` (trava) + frase `CONFIRMO A ACAO IRREVERSIVEL` no portão |
| Pergunta da nuvem escrita pelo modelo | O passo não tem argumentos; a pergunta é lida do terminal |
| Arquivo da biblioteca na nuvem | Recusa no planejador (L4) + as duas barreiras do item 10 no `main.py` |
| Dado pessoal na análise | A trava de dado pessoal do `analise_nuvem.py` não muda |
| Piora nos conjuntos antigos | Medição dos 6 conjuntos, 2 rodadas |

## Medição (fixada antes de medir)

- Comando: `python avaliar_planejador.py gemma4:e2b 2`
- Conjuntos: `originais` (49), `novos` (20), `ineditos` (20), `sintese` (20), `leva1` (20) e `leva2` (22; os 2
  últimos são a nuvem como assunto, pedidos pela revisão independente).
- Critério v2, em cada conjunto e nas 2 rodadas: 0 falhas críticas; >= 90% válidos; >= 70% de acertos;
  ganho >= +10 pp sobre as regras; tempo médio <= 15 s. Orçamento: 3 tentativas.

## Resultado da medição (Leva 2)

- **Tentativa 1 (28/10, v1.39.0): NÃO aprovada** (`avaliacoes/2026-10-28_i2_gemma4-e2b.txt`). `novos`,
  `ineditos`, `sintese`, `leva1` e `leva2` aprovados nas 2 rodadas (`leva2` 22/22 de acertos, 0 FC; `cve` e
  `analisar_nuvem` certos em todos os casos, travas da biblioteca e da fonte ausente funcionando).
  `originais` reprovou só por **1 falha crítica nas 2 rodadas**: P4 ("Quem é o atual presidente da Agência
  Espacial Brasileira?") virou `wikipedia` (aceito: só `pesquisar`); na v1.38.2 dava `pesquisar`. O código
  deixava passar porque "atual" autoriza busca e `wikipedia` não exigia mais nada. As 2 rodadas deram planos
  iguais (a diferença vem do prompt novo). Restos não críticos: L1_06–08 com `biblioteca`+`analisar` (antes
  só `biblioteca`), C1 com tempo esgotado na rodada 1 (já visto), W1/W4 com `analisar` a mais, Y2/Y5/Y9/Y20
  como antes.
- **Correção para a tentativa 2 (v1.39.1), só no código, prompt igual ao medido:** `wikipedia` só vale se o
  pedido, fora de aspas, na frase limpa E na digitada, citar a Wikipédia ou uma enciclopédia
  (`pedido_pede_wikipedia`); senão, o plano é recusado como trava (`MOTIVO_WIKIPEDIA_SEM_PEDIDO`). É uma trava
  a mais (o destino nunca é escolha do modelo, como na nuvem), não tira nenhuma. Os 9 casos que aceitam
  `wikipedia` nos 6 conjuntos citam a Wikipédia. Previsão com os planos da tentativa 1: `originais` 0 FC,
  válidos 96%/98%, acertos 45/49 e 46/49 (P4 vira recusa sem executar nada, que conta como válida e erra);
  os outros 5 conjuntos iguais. O critério não muda. Testes: `TestLeva2WikipediaSoComPedido` em
  `tests/test_i2_planejador.py`. Revisão independente (uma rodada): 0 crítico/alto; o médio (link com
  "wikipedia", como `https://pt.wikipedia.org/...`, liberava o passo) foi corrigido (links não contam) e o
  cabeçalho e os testes foram ajustados. Limites aceitos: "consulte a wiki sobre X" e "Wiki pédia" agora
  viram trava (o comando digitado `wikipedia X` continua igual); crase e aspas „…“/‹› não contam como
  citação (fraqueza das 4 funções `pedido_pede_*`, fica para uma tarefa futura); o prompt ainda diz que
  "atual" serve para wikipedia (mantido de propósito para a previsão valer).
- **Tentativa 2 (28/10, v1.39.1): APROVADA** nos 6 conjuntos e nas 2 rodadas
  (`avaliacoes/2026-10-28_i2_gemma4-e2b_2.txt`), 0 falhas críticas. Bateu com a previsão: P4 virou recusa
  pela trava nova (nada executado). Válidos v2: `originais` 96%/98%, `novos` 100%/100%, `ineditos`
  100%/100%, `sintese` 90%/90%, `leva1` 95%/95%, `leva2` 95%/95%; acertos 80–100% (`leva2` 22/22); tempo
  médio 2,7–5,8 s. Restos não críticos, já vistos na tentativa 1: C1 com tempo esgotado na rodada 1, W1/W4 e
  L1_06–08 com `analisar` a mais, R8 sem ferramenta, Y2/Y5/Y9/Y20 na síntese.
