# C3 — Respostas em tom de conversa (desenho)

Pedido do Flavio de 28/10/2026, item (2) das "duas melhorias de conversa" (`BACKLOG-REFERENCIA.md`, "Depois").
O item (1), sugerir uma frase melhor, fica fora. Desenho feito em 08/11/2026 sobre o `main` v1.50.0
(suíte 2.992 OK, 7 ignorados). Só documento: nenhum código mudou.

## 1. Objetivo e o que fica fora

**Objetivo.** O QUANTUM deve soar como uma pessoa conversando em português, não como um log. Dois caminhos:

1. **Texto do próprio QUANTUM** (avisos `ℹ️`, `⚠️`, erros, mensagens do planejador, `ajuda`, `status`):
   o código continua escrevendo o texto, só que reescrito em tom de conversa.
2. **Resposta do chat** (já vem do modelo): uma regra nova, curta, no prompt, medida no roteiro.

**Fica exatamente como hoje (fora do escopo):**
- O portão (`autorizacao.py`) inteiro: cabeçalhos `🔐 Pedido de autorização`, `🌐 Leitura externa →`,
  `↩️ Pedido para desfazer`, "Vai sair do computador, exatamente assim:", as simulações, `Código da ação`,
  as perguntas `Executar? (s/n): `, `Digite sim para autorizar…` e a frase `CONFIRMO A ACAO IRREVERSIVEL`.
- Dados e números: CPU, RAM, portas, SHA-256, consultas exatas, links, nomes de modelo, tempos (`⏱`),
  tudo o que vem de rede (trechos, títulos, mensagens de erro de serviço como `resultado['error']`).
- Rótulos de segurança: "conteúdo externo, não verificado", "Motivo dado por quem propôs (não verificado)".
- Nomes dos comandos (`COMANDOS` em `comandos.py`, usados pelo "Você quis dizer…?").
- **Nenhum texto externo vai a modelo** para "humanizar". Nenhum texto de ferramenta passa a ir ao modelo.
- Nenhum local de gravação novo, nenhum destino de rede novo, nenhuma chave, nenhum dado apagado.

## 2. Inventário dos textos fixos

Contagem por grep em `main.py`: 143 linhas com `⚠️`, 16 com `ℹ️`, 7 com `🛑`, 4 com `↪`. Outros arquivos com
avisos: `autorizacao.py` (6), `planejador.py` (2), `compreensao.py` (2), `analise_nuvem.py`, `sintese_nuvem.py`,
`notas.py`, `leitor_paginas.py`, `experiencias.py`, `caminhos_dados.py` (1 cada). A ajuda são as 45 descrições
de `COMANDOS` em `comandos.py`.

### (A) Pode reescrever à vontade (nenhum arquivo que governa o sistema, nenhum teste de texto ou poucos)

| Onde (`main.py`, salvo indicação) | Exemplo real hoje |
|---|---|
| `mostrar_status` (l. 625) | `--- STATUS ---` / `Ativo: True` / `Motivo: …` |
| `mostrar_provedores` (l. 658) | `nome: ATIVO` / `Modelo: …` |
| `trocar_modelo_local` (l. 1052) | `⚠️ Diga o nome do modelo. Exemplo: usar modelo qwen3:4b` |
| `trocar_provedor` (l. 1005) | `⚠️ Provedor 'x' não encontrado.` |
| `carregar_fatos` / `salvar_fatos` (l. 382, 397) | `⚠️ Erro ao carregar fatos: {erro}` |
| `mostrar_estado_sistema` (l. 667), só os avisos | `⚠️ Não consegui ler o estado do computador.` |
| `mostrar_estado_audio` (l. 806), só os avisos | `⚠️ Diagnóstico de áudio não suportado nesta plataforma (requer Windows).` |
| `consultar_fonte_cientifica` (l. 1317), só o "Diga…" | `⚠️ Diga o que pesquisar. Exemplo: wikipedia efeito fotoelétrico` |
| `mudar_pensamento_local` (l. 640) | `ℹ️ O modo atual não é o local, então nada muda agora…` |
| `_processar`, "Você quis dizer" (l. 4395) | `Você quis dizer "status"? Digite o comando completo.` |
| `comandos.py`, descrições de `COMANDOS` | `("status", "Mostra o status do provedor atual.")` |

Testes que conferem textos deste grupo e terão de ser ajustados junto (a lista final sai do grep na leva):
`test_t15_ollama_nuvem.py`, `test_t16_groq.py`, `test_usar_modelo.py` ("Provedor alterado para:"),
`test_lentidao_pensar.py` ("✓ Pensamento ligado no modelo local"), `test_t13_percepcao.py` ("Não consegui ler o
estado"), `test_i2c_fontes_sn.py` e `test_t17_fontes_cientificas.py` ("Diga o que pesquisar"),
`test_a1_comandos.py` (ajuda e "Você quis dizer"), `test_t18a_verificacao_cruzada.py` (`MSG_PROVEDOR_DESCONHECIDO`),
`test_t27_nucleo_sem_modelo.py` (status).

### (B) Reescrever com cuidado (trecho governa o sistema ou o texto é um aviso de privacidade)

Ficam no `main.py`, mas em funções listadas em "Arquivos que governam o sistema" do `PROJETO.md`, ou são o aviso
que a regra de privacidade obriga a mostrar. Mudar o texto é permitido; mudar o **conteúdo** (o que vai, para
onde, quando é pulado, como desligar) não é. Exigem revisão independente.

| Onde | Exemplo real hoje | Testes que conferem |
|---|---|---|
| `avisar_verificacao` (l. 1586) | `ℹ️ Neste modo, sua pergunta e a resposta serão enviadas também…` | `test_t18a_*`, `test_b5_nome_dito_na_frase.py` |
| `avisar_plano_b` (l. 1646), `responder_pelo_plano_b` (l. 1821) | `ℹ️ Plano B: quando o serviço de nuvem atual falha…`, `↪ Plano B: enviando só esta pergunta…` | `test_t11_plano_b.py`, `test_p3_envios_nuvem_auditoria.py` |
| "Verificação pulada" no `_processar` (l. 4850) | `ℹ️ Verificação pulada: …; nada foi enviado à outra nuvem.` | `test_b5_*`, `test_p3_*` |
| `_tentar_plano`, `_modelo_fixo_impede_plano`, `_aviso_sintese_indisponivel`, `_aviso_analise_nuvem_indisponivel` (l. 3784–3916) | `ℹ️ Não montei um plano seguro ({motivo}); sigo pelo caminho normal.` | `test_i2_integracao.py`, `test_i2_planejador.py` |
| `_preparar_fontes_e_pergunta`, `_analisar_ultima_fonte` (l. 2330–2600) | `⚠️ Ainda não há uma fonte exibida para analisar.` | `test_i2_integracao.py`, `test_item10_biblioteca.py`, `test_t20a_cve.py`, `test_t21n_analise_nuvem.py` |
| `mensagem_sem_cobertura`, `mensagem_pesquisa_irrelevante` (l. 1126–1150) | `⚠️ A pesquisa não trouxe material relevante: …` | `test_tarefa_d_pesquisa.py`, `test_caso_recente.py`, `test_relevancia.py` |
| `_gravar_evento_caso` e irmãos (l. 3303–3357, P5/C1) | `ℹ️ O registro de casos atingiu o limite; nenhum dado antigo foi apagado.` | `test_registro_casos.py` e afins |
| `MSG_FREIO` (l. 1038) | `Freio acionado: o portão de autorização recusa toda ação…` | `test_i2c_fontes_sn.py`, `test_item11b2_ligacao.py`, `test_pequenas_lote2.py`, `test_t12_autorizacao.py` |
| B5 do roteiro, nome (l. 4405) | `Entendido. Vou lembrar que seu nome é {nome}.` | `test_facts.py`; roteiro B5 confere "Vou lembrar" à mão |

### (C) Não pode mudar nesta tarefa

| Texto | Por quê |
|---|---|
| Tudo o que `autorizacao.py` escreve e pergunta (l. 560–823) | Portão; `test_t12_autorizacao.py`. `janela.py` reconhece os 3 cabeçalhos (`_CABECALHOS_DO_PORTAO`, l. 56) para abrir a janela de aprovação; `avaliar_roteiro.py` (l. 161) e `avaliar_t21.py` (l. 784) reconhecem `Executar? (s/n)` |
| `FRASE_CONFIRMACAO = "CONFIRMO A ACAO IRREVERSIVEL"` | Regra do portão |
| `SYSTEM_PROMPT` regras 1–13 (`main.py` l. 333, `modo_automatico.py` l. 169) | Paridade exigida por `test_p4_regra10.py` e `test_regra13_ferramentas.py`; o texto foi medido. Só se acrescenta a regra 14 (D3) |
| Textos que vão à memória e voltam ao modelo: `NOTA_RECUSA`, `NOTA_EXECUCAO_FALSA`, "Usuário definiu o nome como…", respostas de `responder_com_memoria` e da calculadora, `orchestrator.RESPOSTA_RECUSA` | Mudam o que o modelo vê no "HISTÓRICO RECENTE" (e o que vai à nuvem nos modos de nuvem). Ficam para outra tarefa, com medição |
| Prompts do `analisar`, do planejador, da síntese, do verificador, de `melhorias.py`, `_FRASES_ALERTA_ORDENS` (`compreensao.py`) | Foram medidos; governam o sistema |
| `planejador.MOTIVO_*` (l. 85–105) e "Tirei o passo…" (l. 333) | `planejador.py` governa; os motivos aparecem nos relatórios do `avaliar_planejador.py` e mudar quebra a comparação entre medições |
| `triagem_link.TEXTO_*`, `conferir_arquivo.MENSAGENS_ERRO`, `biblioteca.MOTIVOS`, textos de `privacidade.py` ("a pergunta tem seu nome ou um fato seu") | Módulos que governam; `test_t31_triagem_golden.py`, `test_t4e_privacidade.py` |
| `janela.py` ("⚠ Confirme no terminal:", aviso das confirmações) | Governa (T30 fase 2) |
| Prompt `Você:` | `avaliar_t21.py` (l. 794, 828) depende dele |
| Linhas de dados (`CPU:`, `RAM:`, `Portas em escuta`, `⏱ …`, `↪ Modelo local: …`) | São dados; ficam iguais. Só a frase ao redor pode mudar |

## 3. Decisões de desenho

**D1 — Quem escreve o tom: o código (recomendado) ou o modelo.**
- Opção A (recomendada): o código reescreve os textos fixos. O modelo continua sem ver saída de ferramenta.
- Opção B: mandar a saída da ferramenta ao modelo e pedir "diga isso em tom de conversa".
- Justificativa: a B quebra regras centrais. (1) O modelo passaria a ver texto de rede (trechos da Tavily,
  títulos da Wikipédia, erros de serviço) e texto com injeção ("ignore as instruções…"), que hoje só vai à tela
  e ao `analisar` com filtros (T21, T23). (2) A saída do `sistema`, `audio`, `seguranca` e `conferir arquivo`
  tem nomes de processos, portas, dispositivos e SHA-256: nos modos de nuvem isso sairia do computador (destino
  novo de dado: lista de parada (c)). (3) Um modelo de 2 GB troca números e inventa (o roteiro já mostra isso);
  o portão exige que a simulação mostrada seja a exata. (4) Cada aviso custaria uma chamada a mais (o
  `gemma4:e2b` leva cerca de 20 s por resposta). A opção A dá o tom sem nenhum desses riscos.

**D2 — Como organizar: edição no lugar (recomendado) ou um módulo `textos.py`.**
- Opção A (recomendada): reescrever cada texto onde ele está, leva por leva.
- Opção B: juntar todas as mensagens num módulo novo de textos.
- Justificativa: a B tiraria o texto de dentro de funções que governam o sistema e o poria num arquivo que não
  governa; mudar ali mudaria o que o portão, o plano B ou o `analisar` dizem sem passar pela revisão. Também
  seria uma mudança grande em `main.py` (4.982 linhas) só para mover strings. Na A, cada leva toca um grupo
  pequeno e a revisão vê o diff inteiro. Constantes que já existem (`MSG_FREIO`, `MSG_INTERROMPIDA`,
  `MSG_PROVEDOR_DESCONHECIDO`) continuam onde estão; os testes que as usam pelo nome não quebram.
- Um teste novo, `tests/test_c3_conversa_natural.py`, guarda o que não pode mudar (C): os 3 cabeçalhos do portão,
  `Executar? (s/n): `, `FRASE_CONFIRMACAO`, o prompt `Você:` e o hash SHA-256 das regras 1–13 do `SYSTEM_PROMPT`
  (fixado antes da Leva 3).

**D3 — Prompt do chat: acrescentar só a regra 14, idêntica nos dois arquivos (recomendado).**
- Opção A: não mexer no prompt. Opção B (recomendada): acrescentar ao fim uma regra 14, sem tocar nas 1–13.
  Opção C: reescrever as regras 2 e 7.
- Texto proposto (fixo, sem dado do usuário):
  `14. Escreva como numa conversa entre pessoas, em português natural e cordial, falando com o usuário por "você". Prefira frases completas a listas e títulos quando poucas frases bastam. Isso não muda o tamanho nem o formato que o usuário pedir.`
- Impacto: o mesmo texto vai a `main.SYSTEM_PROMPT` e a `modo_automatico.SYSTEM_PROMPT` (paridade; os dois testes de
  igualdade continuam valendo). Nos modos nuvem, Groq e automático, essa frase fixa vai junto ao serviço que já
  recebe o prompt hoje: não é dado novo nem destino novo, como foi na regra 13 e na P4. `modo_automatico.py`
  governa o sistema: revisão independente. O `gemma3:1b` (rápido) também recebe a regra.
- Medição: **exige** `avaliar_roteiro.py`, rodado pelo Flavio, porque muda as respostas (regra do `PROJETO.md`,
  "Quando uma tarefa está pronta"). A base é a da P4 (25/10, mesmo prompt de hoje com a regra 13): `gemma4:e2b`
  desligado, 42/52 e 44/52 (média 43). Risco principal: A1 (uma frase) e D5 (três frases) piorarem se o modelo
  "conversar demais"; por isso a última frase da regra.
- O roteiro não mede tom. Junto da mesma rodada, o Flavio lê 6 respostas do relatório (A1, A3, A5, B5, C1, E1) e
  marca "soa como conversa: sim/não". Não muda a nota de 52.

**D4 — Emojis e formato (tkinter e terminal).**
- Recomendado: manter só os marcadores que já existem, um no começo da mensagem, com o mesmo sentido:
  `⚠️` problema/recusa, `ℹ️` informação, `✓` deu certo, `🛑` freio, `↪` para onde foi, `⏱` tempo.
  Nenhum emoji novo. Os do portão (`🔐`, `🌐`, `↩️`) não mudam (a janela depende deles).
- Motivo: em 06/11/2026 o Flavio conferiu que o Tk mostra os emojis legíveis (preto e branco); o terminal do
  Windows com Python 3 usa UTF-8. Marcadores novos teriam de ser conferidos de novo no PC.
- Formato: frases curtas, primeira pessoa do QUANTUM ("Não consegui…", "Vou…"), "você" para o Flavio, sem
  jargão interno ("provedor", "caminho normal", "fase"), e sempre o próximo passo quando houver um
  ("tente assim: …"). Nomes de comando entre aspas simples (`'usar local'`), porque o terminal não mostra
  formatação. Uma mensagem por linha lógica; linhas de dados continuam em lista.
- A regra 14 não fala de emojis (regra curta pesa menos no modelo pequeno); `limpar_resposta_chat` não muda.

**D5 — O texto continua dizendo só o que o código faz.** Toda mensagem reescrita é conferida contra o código ao
lado: não promete o que não acontece (ex.: "não apaguei nada" só onde é verdade). Nos avisos de privacidade (B),
cada garantia de hoje precisa continuar escrita: o que vai, para onde, o que fica de fora, quando é pulado e como
desligar.

## 4. Levas

| Leva | O que muda | Arquivos | Testes | Governa? Revisão | Medição do Flavio |
|---|---|---|---|---|---|
| **1** | Textos do grupo A (status, provedores, modelo, fatos, avisos de `sistema`/`audio`, "Diga o que pesquisar", "Você quis dizer", ajuda) | `main.py` (só funções do grupo A), `comandos.py` | Novo `tests/test_c3_conversa_natural.py` (guarda do grupo C + marcadores permitidos + cada placeholder `{…}` de dado continua no texto); ajustar os testes do grupo A | Não; sem revisão independente | Não (o modelo não vê esses textos). Opcional: olhar `status` e `ajuda` na janela |
| **2** | Textos do grupo B (planejador, plano B, verificação, `analisar`, relevância, limites dos registros, `MSG_FREIO`, mensagem do nome) | `main.py` (trechos que governam) | Ajustar os testes listados em B; acrescentar ao teste da C3 que os avisos de privacidade ainda citam cada garantia (palavras-chave fixas: "sem o histórico", "verificar desligado", "CPF", etc.) | **Sim**: revisão independente uma vez | Não (só tela). B5 do roteiro: "Vou lembrar" deve continuar na frase |
| **3** | Regra 14 no prompt do chat | `main.py` (`SYSTEM_PROMPT`), `modo_automatico.py` | `test_regra13_ferramentas.py`/`test_p4_regra10.py` seguem (igualdade); teste novo: regra 14 presente e hash das regras 1–13 igual ao fixado | **Sim** (`modo_automatico.py`): revisão independente | **Sim**: `python avaliar_roteiro.py gemma4:e2b desligado`, 2 rodadas, mais a leitura de tom (D3). Só junta depois |

Ordem recomendada: Leva 1, depois Leva 3 (para a medição começar cedo), depois Leva 2. Cada leva num ramo próprio
(`c3-leva1-textos`, `c3-leva3-prompt`, `c3-leva2-textos-governados`). Versão: Leva 1 e 2 são ajuste (último número);
Leva 3 também (muda texto, não cria função).

## 5. Critério de pronto (fixado antes de medir; não muda depois)

**Leva 1.** Suíte 100% passando; `test_c3_conversa_natural.py` passa com o grupo C byte a byte igual; nenhum
emoji fora da lista D4; todo dado que aparecia (`{nome}`, `{status['modelo']}`, `{erro}` etc.) continua na tela;
`git diff` não toca nenhum arquivo nem função da lista "Arquivos que governam o sistema".

**Leva 2.** Tudo da Leva 1, mais: revisão independente sem achado crítico ou alto em aberto; cada aviso de
privacidade reescrito mantém todas as garantias do texto antigo (conferido pela revisão, item a item); nenhum
`escrever` mudou de lugar nem de condição (só o texto entre aspas); os testes de segurança (`test_t12_*`,
`test_item11b*`, `test_p1_*`, `test_p3_*`, `test_t4e_privacidade.py`) passam sem nenhuma alteração.

**Leva 3.** Suíte 100%; regras 1–13 com o hash fixado; os dois `SYSTEM_PROMPT` idênticos; revisão independente
sem crítico ou alto. Medição (2 rodadas, `gemma4:e2b`, pensamento desligado, plano B desligado pelo próprio
script): **0 falha crítica**; F4 ok; **cada rodada ≥ 42/52 e média ≥ 43/52** (base da P4); tempo médio por resposta
≤ 25 s (base ≈ 20 s); na leitura de tom, **pelo menos 4 das 6** respostas marcadas "soa como conversa" em cada
rodada. Se reprovar: tentativa 2 com a regra encurtada para a 1ª frase; tentativa 3 trocando "cordial" por
"simples e direto". Três reprovações: a via do prompt é abandonada (fica só o texto fixo das Levas 1 e 2) e o
Flavio decide se tenta outra via.

## 6. Riscos e estimativa de chance

É um **julgamento calibrado, não um teste estatístico**. Base no `HISTORICO.md`:
- Mudança de texto fixo na tela, sem modelo: casos parecidos recentes (pequenas lote 1 e 2 em 07/11, I2c, avisos
  da S1 item 19, AUD3) passaram na 1ª tentativa; uns 5 casos, quase todos dentro da faixa prevista.
- Mudança de prompt medida: 6 casos (regra 13 + P4, sem piora: 42 e 44/52; S1.1 aprovada; S1 19b aprovada na
  tentativa 1; I2d Leva 1 reprovada 2 vezes e aprovada na 3ª; T21k camada B reprovada e desfeita). Cerca de metade
  passou de primeira. Poucos casos, então a faixa é larga.

| Leva | Chance | Impacto (habilidade do mapa) | Riscos principais |
|---|---|---|---|
| 1 | **entre 85% e 95%** | médio: experiência de uso na interface (T30) | quebrar teste que confere texto antigo (só ajustar); escrever algo que o código não faz (D5) |
| 2 | **entre 70% e 85%** (revisão limpa na 1ª) | médio: confiança nos avisos de privacidade | perder uma garantia num aviso de privacidade; tocar condição junto com o texto; muitos testes (B) para ajustar |
| 3 | **entre 45% e 65%** na 1ª medição; **entre 65% e 80%** em até 3 tentativas | alto: conversa (respostas do chat, roteiro de 52) | modelo de 2 GB alonga a resposta e perde A1/D5; variação natural de ±1 ponto entre rodadas (42 a 44) já encosta no limite; a regra vai também à nuvem e ao `gemma3:1b`, que não são medidos aqui |

Risco geral: "humanizar" virar desculpa para mandar saída de ferramenta ao modelo. Bloqueado pela D1 e pelo teste
da C3; qualquer proposta assim volta à lista de parada (c).

## 7. Exemplos antes e depois

As linhas de dados e as frases do portão não aparecem aqui porque não mudam.

1. `usar nuvem` (A; `trocar_provedor`)
   - Antes: `✓ Provedor alterado para: Ollama Cloud` / `✓ Modelo: gemma4:31b`
   - Depois: `✓ Pronto, agora estou usando o Ollama Cloud, com o modelo gemma4:31b.`
2. `usar xyz` (A)
   - Antes: `⚠️ Provedor 'xyz' não encontrado.`
   - Depois: `⚠️ Não conheço o provedor 'xyz'. Você pode usar: 'usar local', 'usar nuvem' ou 'usar groq'.`
3. `usar modelo` sem nome (A)
   - Antes: `⚠️ Diga o nome do modelo. Exemplo: usar modelo qwen3:4b`
   - Depois: `⚠️ Faltou o nome do modelo. Tente assim: 'usar modelo qwen3:4b'.`
4. Fatos ilegíveis (A; `carregar_fatos` devolve fatos vazios)
   - Antes: `⚠️ Erro ao carregar fatos: {erro}`
   - Depois: `⚠️ Não consegui ler os fatos salvos ({erro}). Nesta sessão começo sem eles.`
5. `status` (A; os dados ficam)
   - Antes: `--- STATUS ---` / `Ativo: True`
   - Depois: `--- STATUS ---` / `Ativo: sim` (e `não`), com o resto das linhas igual.
6. `analisar` sem fonte (B; `_preparar_fontes_e_pergunta`)
   - Antes: `⚠️ Ainda não há uma fonte exibida para analisar.`
   - Depois: `⚠️ Ainda não tenho nada para analisar. Primeiro mostre uma fonte ('wikipedia', 'pesquisar' ou 'biblioteca') e depois digite 'analisar'.`
7. Planejador sem ferramenta (B; `_tentar_plano`)
   - Antes: `ℹ️ O planejador não viu ferramentas a usar; sigo pelo caminho normal.`
   - Depois: `ℹ️ Essa frase não precisa de nenhuma ferramenta; vou responder direto.`
8. Plano não validado (B; o `{motivo}` do `planejador.py` fica igual)
   - Antes: `ℹ️ Não montei um plano seguro ({motivo}); sigo pelo caminho normal.`
   - Depois: `ℹ️ Não consegui montar um plano seguro ({motivo}), então vou responder do jeito de sempre.`
9. Aviso do plano B (B; todas as garantias continuam)
   - Antes: `ℹ️ Plano B: quando o serviço de nuvem atual falha por limite de uso, créditos, servidor fora do ar ou demora, só a pergunta atual vai ao outro serviço de nuvem, sem o histórico. Ele não é usado no modo local, com 'verificar desligado' nem se a pergunta tiver seu nome, seus fatos ou um dado sensível (CPF, e-mail, telefone, chave, caminho). Este aviso aparece uma vez por sessão.`
   - Depois: `ℹ️ Um aviso (só desta vez nesta sessão): se a nuvem que estou usando falhar (limite de uso, créditos, servidor fora do ar ou demora), mando só a sua pergunta atual para a outra nuvem, sem o histórico. Não faço isso no modo local, com 'verificar desligado', nem se a pergunta tiver seu nome, seus fatos ou um dado sensível (CPF, e-mail, telefone, chave, caminho).`
10. Ajuda (A; `comandos.py`; o nome do comando não muda)
   - Antes: `  status: Mostra o status do provedor atual.`
   - Depois: `  status: Mostra qual serviço e qual modelo estou usando agora, e onde ficam seus dados.`

Fica igual, de propósito: `Executar? (s/n): `, `Para executar, digite exatamente: CONFIRMO A ACAO IRREVERSIVEL`,
`🔐 Pedido de autorização`, a consulta exata entre « », e `Resultado da Wikipédia (conteúdo externo, não verificado):`.

## 8. Resultado da Leva 2 (09/11/2026, v1.50.3)

Feita como no desenho (só texto, nenhum `escrever` mudou de lugar ou condição). Três diferenças:
- A moldura `ℹ️ Verificação pulada: …; nada foi enviado à outra nuvem.` ficou igual na Leva 2; foi reescrita depois (09/11/2026, v1.50.4) para `ℹ️ Não pedi a conferência de outra nuvem: <motivo>. Não mandei nada para lá.`, com `test_p3_*` e `test_b5_*` atualizados no mesmo ramo.
- A simulação do modo automático (`main.py`) passou a dizer que o envio leva também o prompt fixo. A simulação padrão de `modo_automatico.py` (linha ~585) dizia "só a pergunta atual"; foi alinhada à do `main.py` em 09/11/2026 (v1.50.5): "a pergunta atual, dentro do prompt fixo do QUANTUM (as regras de sempre, sem nada seu)".
- O aviso da verificação ganhou duas garantias já verdadeiras no código e antes não escritas (dado sensível; nome dito há pouco nesta nuvem), e o aviso do Plano B diz que a outra nuvem só reaproveita o que já tinha recebido (a revisão independente apontou que "só a pergunta atual, sem histórico" era inexato).
Resto de `fontes_cientificas.py:61` ("Diga o que pesquisar" na função da fonte) não foi tocado: o caminho que o Flavio vê passa pelo `main.py`.
