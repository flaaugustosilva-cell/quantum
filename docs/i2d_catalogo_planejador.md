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
