# QUANTUM — Guia do projeto

Leia este arquivo antes de qualquer tarefa. Ele vale para todas as IAs que trabalham no projeto
(Codex e Claude nas rodadas de atualização). **Só as regras ficam aqui.** O detalhe de cada regra está em
`docs/regras/` (texto movido sem alteração em 15/11/2026): leia só o arquivo do assunto que a tarefa toca.

## O que é

Assistente científico pessoal em Python, de linha de comando, feito pelo Flavio (estudante de
Licenciatura em Ciências da Natureza e programador iniciante). Responde em português do Brasil, com
rigor científico. Objetivo de longo prazo: memória e ferramentas, pesquisar, calcular e, no futuro,
automatizar tarefas. **Por enquanto, nada de autonomia:** o QUANTUM não executa código, comandos nem
altera arquivos do usuário. Única exceção (T29, v1.46.0, 30/10/2026): `criar nota <nome>` cria um
arquivo novo em `notas/`, com o texto que o Flavio digita e só depois do `sim` digitado.
A visão de longo prazo está no `BACKLOG-REFERENCIA.md` ("Roteiro de longo prazo" e "Princípios de
conhecimento amplo"); ela orienta, mas não antecipa etapas.

## Ambiente

- Windows 11, PowerShell, VS Code, `.venv`, **Python 3.14.8**; notebook i5-1135G7, 8 GB de RAM.
- Modelo local (Ollama): `gemma4:e2b` (padrão e inteligente) e `gemma3:1b` (rápido; só saudação e
  definição curta). Os outros foram descartados (lista em `docs/regras/fluxo-e-limpeza.md`). Texto completo do ambiente: `docs/regras/ambiente-e-colaboracao.md`.
- Nuvem: Ollama Cloud (`gemma4:31b`, `OLLAMA_API_KEY`, trocável por `OLLAMA_NUVEM_MODELO`) e Groq
  (`openai/gpt-oss-120b`, `GROQ_API_KEY`, trocável por `GROQ_MODELO`). Pesquisa web: Tavily (`TAVILY_API_KEY`).
  Gemini e Mistral foram removidos (T18b); o QUANTUM ignora as chaves deles.
- Chaves só em variáveis de ambiente. Dependências em `requirements.txt` (`requirements-lock.txt` fixa as indiretas).

## Regras de colaboração (obrigatórias)

1. **Explique de forma simples.** O Flavio está aprendendo.
2. **Uma grande atualização por rodada.** Codex e Claude se alternam. Audite somente as atualizações e agrupe tarefas relacionadas do `BACKLOG.md` em passos testáveis. Siga `docs/regras/rodadas.md`.
3. **Toda tarefa vem com testes** (`unittest`) que falham se a mudança for desfeita.
4. **Nunca use `eval`, `exec`, `subprocess`, `os.system`** nem execução dinâmica de código no QUANTUM. `os.startfile` só em
   `abrir_estudar.py`: o botão Estudar abre o Chrome num endereço fixo, só no clique do Flavio (sim dele em 26/12/2026).
5. **Nunca coloque chaves, tokens ou senhas no código**, em testes ou em logs. Nunca imprima o valor de
   `TAVILY_API_KEY`, `OLLAMA_API_KEY` nem `GROQ_API_KEY`.
6. **Compatível com Windows e Python 3.14.8.** Use `encoding="utf-8"` ao abrir arquivos de texto.
7. **Aponte problemas diretamente.** Se a tarefa pedir algo arriscado ou mal pensado, diga antes de implementar.
8. **Não altere** `quantum_memory.jsonl`, `quantum_facts.json`, os backups deles, nem nada dentro de
   `dados/` (dados pessoais, fora do Git). **Não leia nem liste** `biblioteca/`, `notas/` nem `dados/`.

## Arquitetura (QUANTUM 1.0)

Uma linha por arquivo e os comandos do terminal: [`ARQUITETURA.md`](ARQUITETURA.md) (leia só a linha do
arquivo que vai mexer). Resumo por grupo de módulos: `docs/regras/arquitetura-resumo.md`. Grupos: núcleo
(`janela.py`, `main.py`, `canal.py`, `caminho_modelo.py`, `contexto_modelo.py`, `orchestrator.py`, `comandos.py`, `planejador.py`); modelos (`provedores.py`,
`ai_engine.py`, `verifier.py`); memória e dados; fontes externas (só mostradas na tela); segurança (os
arquivos da seção "Arquivos que governam o sistema").

## Regras que não podem quebrar

Cada item abaixo é o resumo; o texto completo (limites, versões, exceções) fica no arquivo indicado. **Os arquivos de `docs/regras/` têm a mesma força deste; se o resumo e o arquivo divergirem, vale a regra mais restritiva e a divergência é corrigida.**

**Rede e fontes externas** (`docs/regras/rede-e-fontes-externas.md`)
- Todo cliente de rede é criado com `trust_env=False` (proxy do sistema não vale); `tests/test_a1_proxy.py` vigia.
- `pesquisar`, `wikipedia`, `artigos` e `cve` passam pelo portão (risco `leitura_externa`): destino, dado
  inteiro e simulação na tela, `s`/`sim` preso ao hash da ação, uma entrada na auditoria. Antes disso,
  `privacidade.motivo_bloqueio_consulta_externa` (P1, só em `pesquisar`, `wikipedia` e `artigos`; `cve` e `ler` não a têm) recusa consulta com CPF, e-mail, telefone,
  chave/senha/token, caminho local ou nome/fato salvo. A consulta digitada e o código CVE ficam em texto claro na auditoria. O resultado só aparece na tela.
- `ler` (Jina Reader) é `irreversivel_ou_rede`: frase de confirmação; só o link digitado é enviado;
  redirecionamentos não são seguidos. Resultado de fonte externa nunca vai a modelo, memória nem fatos sem regra própria.
- P10 `tela` (`observar_tela.py`): captura da tela só quando o Flavio digita `tela` ou toca "Ver a tela"; nunca por
  tecla global nem sozinho. A imagem fica só na memória (nunca em disco), sai do PC só com o `s` do portão
  (`leitura_externa`, destino fixo: a ponte → modelo de visão da Groq) e é descartada depois do envio, da recusa ou do erro.
  O módulo não tem nenhuma ação no PC (sem clicar, digitar, mouse nem abrir programas); agir na tela é o P12, depois do 02.3/02.4.
- P12 `agir` (`agir_tela.py` + `entrada_tela.py`): o QUANTUM age na tela UMA ação por vez, só na janela que o Flavio
  escolheu (`agir janela`, ou o programa que ele autorizou abrir na etapa 5). Cada ação (clicar num ponto, digitar até 200 caracteres sem acento, ou uma tecla da lista, sem
  Ctrl/Alt/Win) é a ferramenta `acao_tela` (`irreversivel_ou_rede`: frase a cada ação, pela porta e pelo guardião), nunca
  delegável (`tela` em `NUNCA_DELEGAVEIS`). Lista de bloqueio (senha, banco, pagamento, compras) na janela, no pedido, no alvo
  e no texto; terminais, editores com terminal e a janela do guardião recusados pelo título e pelo programa dono da janela, lido do Windows na escolha, na captura e antes do clique e de cada tecla (não deu para ler ou mudou = recusa; `docs/item22b_programa_da_janela.md`); título reconferido na hora. Esc (lido só durante a ação aprovada, sem gancho de teclado) e o freio cancelam, conferidos antes do clique e de cada tecla, e a queda do guardião também para a ação; janela trocada = nada é feito.
  A captura (`capturar_janela_tela`, `leitura`) só acontece com a janela escolhida em frente, com o mesmo título e parada antes e depois; senão é
  apagada e nada sai. O clique só vale na posição da janela aprovada (`area`). O título enviado aparece no pedido e, como ele,
  fica na auditoria. Limite: não detecta
  uma janela "sempre visível" ou notificação por cima da escolhida.
  `ctypes` em `entrada_tela.py` é exceção fechada da auditoria (`user32` com 18 funções e `kernel32` com 3, `OpenProcess` só com o acesso 0x1000, de consulta). Nível 3.
- Etapa 1 da tela, `agir botoes` (`botoes_tela.py`; `ler_botoes_tela`, `leitura`): lista os nomes dos botões e campos da janela escolhida em
  `agir janela`. Não clica, não digita, não tira imagem, nada sai do PC e os nomes não vão para a auditoria. Mesmas recusas do `agir`, com programa e título lidos
  de novo; campo de senha e nome da lista de bloqueio só são contados. `ctypes` é exceção fechada da auditoria: 4 funções da `uiautomationcore`, 6 da `oleaut32` e
  `lstrcpynW`; as que apertam ou escrevem ficam fora (`docs/tela_etapa1_ler_botoes.md`). Nível 1.
- Etapas 2 a 4 da tela, `agir ensaio`, `agir tarefa` e `agir liberar` (`tarefa_tela.py`; `enviar_nomes_tela`, `leitura_externa`; `tarefa_tela`,
  `irreversivel_ou_rede`, nunca delegável): os nomes dos botões e o objetivo vão à IA com o `s`; a lista de passos é validada, mostrada inteira e aprovada uma vez
  (até 5 passos; 15 na janela que o Flavio liberou na sessão). Passo que apaga, envia, publica, instala, salva, confirma ou fecha tem aprovação só dele; quem
  decide é o código, pelo nome do botão. Botão de nome desconhecido também. Digita só com o cursor no campo aprovado; página que muda pede outra lista. Cada alvo é achado pelo nome na hora; Esc, freio, queda do guardião, outra janela em frente, outro
  programa, título ou página bloqueada param tudo. Nada é gravado além da auditoria. Só por pedido do Flavio, digitado ou falado (`docs/tela_etapa3_tarefa.md`). Nível 3.
- Etapa 6 da tela, um sim para o pedido inteiro (`pedido_unico.py`; `pedido_tela`, `irreversivel_ou_rede`, nunca delegável; `anotar_pedido_tela`, `leitura`, só grava na auditoria): escolha do
  Flavio em 28/12/2026, "Tudo, menos o que não tem volta". No `agir tarefa`, uma aprovação cobre os envios de nomes, as listas e as aberturas daquele pedido; o que tinha aprovação separada
  por não ter volta continua com ela (`docs/tela_etapa6_autorizacao_unica.md`). Nível 3.
- Frases do dia a dia (`pedido_comum.py`): "que horas são", "que dia é hoje", "abra o Chrome", "abra X e escreva Y" viram a resposta ou o comando equivalente, por regra fixa. Não autorizam nada.
- Resposta em voz alta no PC (`fala.py`): só o que já está na tela, feita no próprio PC, para pedidos falados; o microfone fica fechado enquanto fala (`docs/voz_pc.md`).
- Etapa 5 da tela, `agir programas` e `agir programa <nome>` (`programas_tela.py`; `ler_barra_tela`, `leitura`; `abrir_programa_tela`, `irreversivel_ou_rede`, nunca
  delegável): abre um programa fixado na barra de tarefas, ou traz um já aberto, com UM clique no botão dele e uma aprovação por abertura. Nenhuma função que inicie programa.
  Terminal, gerenciador de senhas, banco e guardião ficam fora. No `agir tarefa`, a IA só pode propor programa que o Flavio citou no pedido, e só esses nomes vão a ela
  (`docs/tela_etapa5_programas.md`). Nível 3.

**Gravações em disco** (`docs/regras/gravacoes-em-disco.md`)
- **Gravações em disco aceitas:** só nestes lugares, todos fora do Git (destino fixo nos registros 5, 6, 8 e 12; as notas (7) só em `notas/`; os demais aceitam caminho configurável, a R4 controla QUEM grava): (1) memória da
  conversa (`memory.py`, `dados/quantum_memory.jsonl`); (2) fatos (`salvar_fatos` no `main.py`,
  `dados/quantum_facts.json`, com `.bak`); (3) experiências (`experiencias.py`, depois do "sim"); (4) última
  resposta da Tavily (`web_search.py`, `dados/tavily_ultima.json`, sem a chave); (5) eventos de casos
  (`registro_casos.py`, `quantum_casos.jsonl`, P5: só metadados); (6) desfechos e correções de rota
  (`registro_rotas.py`, `quantum_casos_rotas.jsonl`, C1); (7) notas (`notas.py`, `notas/<nome>.md`, T29, só
  arquivo novo); (8) medidas de tempo (`registro_medidas.py`, `quantum_casos_medidas.jsonl`, só números,
  função `registrar_medida`), mais a auditoria do portão (só acréscimo). Fora do QUANTUM em execução, a ferramenta de
  desenvolvimento (9) `ferramentas/espelho_universidade.py` grava só o app em `universidade/` (U1).
  O guardião (10, `guardiao/auditoria.py`, 02.2b, D5/D9) grava só em `dados_guardiao/`: auditoria própria (acréscimo),
  quarentena de linha cortada e recibos só com metadados; o histórico antigo em `dados/` é só lido (hash).
  A ferramenta (11) `ferramentas/conta_pc.py` (P6, 20/12/2026, rodada à mão pelo Flavio, só leitura da cópia central) grava
  só `dados/conta/aparelho.pem` (chave do PC) e `dados/conta/ponte.json` (endereço); o conteúdo dos estudos nunca vai ao disco.
  (12) pedidos para o treino da TEIA (`registro_pedidos.py`, `quantum_casos_pedidos.jsonl`, função `_gravar`; pedido do
  Flavio de 23/12/2026): único registro com texto livre, só as frases digitadas por ele e só depois de `teia guardar ligado`;
  o nome salvo dele, contato, segredo, número longo e assunto sensível ficam de fora; ele vê e apaga; nenhum modelo o lê e nada é enviado.
  (13) escuta da chamada (`escuta_lembrada.py`, `quantum_escuta.txt`, função `lembrar`; decisão do Flavio de 27/12/2026): só a
  palavra "ligada" ou "desligada", para a escuta do botão Chamar pela voz voltar se ele a deixou ligada.
- Os registros de casos, rotas e medidas: esquema fechado, só acréscimo, até 2 MiB e 1 KiB por linha,
  nunca texto de pergunta, consulta, resposta, saída de modelo, texto do verificador, erro, URL, hash, motivo, modelo, provedor, domínio nem nome; medidas também sem `caso_id`; sem modelo nem rede. Nada lê as medidas sem decisão do Flavio.
- A regra **R4** da auditoria do código vigia isso (lista fechada `GRAVACAO_PERMITIDA` em `auditoria_codigo.py`).
  Módulo novo que grave em disco é achado da R4 até o Flavio decidir incluí-lo e nomeá-lo em
  `docs/regras/gravacoes-em-disco.md` e aqui. O código **nunca move, copia nem apaga** `dados/`.
- Testes e avaliações usam arquivos temporários: nenhum teste grava nos arquivos reais.

**Privacidade e nuvem** (`docs/regras/nuvem-e-privacidade.md`)
- Nada criado em modo local (mensagens, respostas, fatos) vai à nuvem. Cada serviço de `PROVEDORES_NUVEM`
  é um domínio separado: só recebe registros com o próprio `provider`, filtrados **antes** da janela de
  8 mensagens; registro sem `provider` nunca vai. Modo local recusa modelo com `cloud` no nome.
- Exceções nomeadas, sempre pelo portão: `analisar nuvem` (fonte já mostrada + pergunta digitada, modelo
  fixo `gemma4:31b`, trava de dado pessoal), `sintetizar nuvem` (S1), subidas do modo automático (até 20
  por sessão, só a pergunta, hash na auditoria). Nunca histórico, nome, fatos nem memória.
- Verificação cruzada: só a pergunta atual e a resposta; o Plano B manda a pergunta mais o contexto do próprio serviço reserva (nunca o de outro domínio); os dois são pulados se houver nome, fato, auto-
  apresentação ou dado sensível (B5 + P1, comparação rígida); cada envio grava `envio_nuvem` na auditoria
  sem texto claro. Só `verificacao == "ok"` conta como verificada.
- Serviço de nuvem novo que recebe conversa entra em `PROVEDORES_NUVEM`; Tavily, Jina e NVD nunca recebem contexto. A verificação cruzada também pula se a resposta repetir um nome dito nas mensagens recentes.
- Experiências nunca vão à nuvem nem afetam prompt ou decisões.
- `analisar` local: só modelo local (nunca `cloud`; a parte da `biblioteca` só com `gemma4:e2b`), só instruções fixas + fonte + pergunta, saída filtrada e nunca gravada.
- Prompts: regras 1–13 idênticas em `main` e `modo_automatico` (hash em teste); regra 14 (tom) em
  `tests/test_c3_leva3_prompt.py`.

**Comandos e ferramentas** (`docs/regras/comandos-e-ferramentas.md`)
- `ajuda` organiza os comandos por menu e `ajuda buscar <termos>` filtra a lista localmente, antes da conversa e da coleta da TEIA.
- `auditar codigo` (T20b, regras R1 a R5): lê só a lista fechada `LEITURA_PERMITIDA`; nunca `dados/`,
  `.env*`, `biblioteca/`, `avaliacoes/` nem o resto do `.git/`; nunca mostra o valor de uma chave.
- `propor melhorias` (T28): só lê os registros P5 e C1, o código calcula os sinais, só na tela, nada é aplicado.
- `criar nota` (T29): `alteracao_reversivel`, `sim` digitado, `O_EXCL`, só em `notas/`, `desfazer` só da mesma sessão ou, no guardião isolado, dos recibos gravados por ele (22d).
- `checar link` (T31 L1), `seguranca` e `conferir arquivo` (T31 L2): só leitura local, sem rede nem modelo;
  só alertam, nunca dizem "seguro"; o `conferir arquivo` nunca mostra o conteúdo.
- Guardião por botão (22h): na janela do guardião, `s`, `sim` e a frase (dois botões) são dados por botão; só autoriza clique que o Windows
  diz vir de um aparelho de verdade, nunca clique simulado, mensagem de programa ou teclado. `ctypes` em `guardiao/janela_windows.py` é exceção
  fechada (só a própria janela).
- Celular (22i): com celular cadastrado por administrador, a pergunta do guardião também vai cifrada ao app; só a assinatura da digital autoriza,
  um pedido por vez, por 120 s (é a exceção à regra do modo local: o texto do pedido sai cifrado). Quem leva (o QUANTUM, a ponte) não consegue autorizar; o guardião segue sem rede.
- Janela (T30 fase 2): aprovar é digitar; só o portão abre a janela de autorização; o campo de conversa
  nunca responde ao portão. `--sempre` (T32): nada roda sozinho, só o ramo `main` inicia, uma instância por pasta.
- Esses comandos ficam fora do planejador, da A2 e do modo automático, salvo o que o texto de cada um disser (`auditar codigo` está no catálogo do planejador).

## Arquivos que governam o sistema

Decidem o que o QUANTUM pode fazer. **Nenhuma tarefa de auto-aprimoramento pode alterá-los.** Só mudam por
tarefa pedida pelo Flavio, num ramo, com revisão independente (Opus, alto). A lista completa, com os
trechos do `main.py`, do `ai_engine.py` e do `leitor_paginas.py` que seguem a mesma regra, está em `docs/regras/governa-o-sistema.md`. Os arquivos e
seus testes:

- `main.py` (inclui as tabelas de comandos diretos), `comandos.py` (ajuda, catálogo do plano e conferência do risco), `tests/test_fichas.py`, `botoes_janela.py` (fichas da tarefa 6 e menu), `tests/test_comandos_diretos.py` e `tests/test_rodadas.py`;
- o caminho do modelo (5c): `caminho_modelo.py` (rota, plano B, verificação, gravação), `contexto_modelo.py` (o que cada
  provedor vê), `percurso_resposta.py` (o que saiu, no `status`) e `canal.py` + `tests/test_caminho_modelo.py`, `tests/transcricao_caminho_modelo.py` e `tests/fixtures_5c/`;
- `autorizacao.py` (portão e `REGISTRO_FERRAMENTAS`), `tests/test_t12_autorizacao.py`, `tests/test_item11b_portao_v2.py`,
  `tests/test_item11b2_ligacao.py` (golden do registro, auditoria, `desfazer`, âncora de `dados/`, R4);
- `compreensao.py` + `tests/test_t21_compreensao.py`; `limpeza_texto.py` + `tests/test_t23_limpeza_texto.py`;
- `analise_nuvem.py` + `tests/test_t21n_analise_nuvem.py`; `sintese_nuvem.py` + `tests/test_s1_sintese.py`;
- `modo_automatico.py` + `tests/test_modo_automatico.py`;
- `privacidade.py` + `tests/test_t4e_privacidade.py`; o filtro `motivo_bloqueio_consulta_externa` (P1) +
  `tests/test_p1_consulta_externa.py`; `motivo_bloqueio_verificacao_cruzada` (P3) + `tests/test_p3_envios_nuvem_auditoria.py`;
- `planejador.py` + `tests/test_i2_planejador.py`, `tests/test_i2_integracao.py`, `tests/test_i2_ollama_plano.py`;
- `auditoria_codigo.py` + `tests/test_t20b_auditoria_codigo.py`, `tests/test_teia_repositorio_unico.py` (inclui `GRAVACAO_PERMITIDA`);
- `registro_casos.py` + `tests/test_registro_casos.py`; `registro_rotas.py` + `tests/test_registro_rotas.py`;
  `registro_medidas.py` + `tests/test_registro_medidas.py`; `registro_pedidos.py` + `tests/test_registro_pedidos.py`;
  `papeis_conversa.py` + `tests/test_item16_papeis.py`;
- `biblioteca.py` + `tests/test_item10_biblioteca.py`, `tests/test_item18_busca.py`; `melhorias.py` + `tests/test_t28_melhorias.py`;
  `notas.py` + `tests/test_t29_notas.py`; `janela.py` + `tests/test_t30_janela.py`, `tests/test_t30f2_aprovacao.py`;
  `sugestao_frase.py` + `tests/test_c4_sugestao_frase.py`; `triagem_link.py` + `tests/test_t31_triagem_link.py`,
  `tests/test_t31_triagem_golden.py`; `conferir_arquivo.py` + `tests/test_t31_leva2.py`;
  `sempre_disponivel.py` + `tests/test_t32_sempre_disponivel.py`; `voz.py` + `tests/test_voz.py`; `chamada_voz.py` + `chamada_voz.json` + `tests/test_chamada_voz.py`; `escuta_lembrada.py` + `tests/test_escuta_lembrada.py`; `fala.py` + `tests/test_fala.py`; `tela_travada.py` + `tests/test_tela_travada.py`; `pedido_comum.py` + `tests/test_pedido_comum.py`;
- quem age na tela, a fila do celular e o guardião (22e): `observar_tela.py` + `tests/test_p10_observar_tela.py`; `agir_tela.py` e
  `entrada_tela.py` + `tests/test_p12_agir_tela.py`; `programas_tela.py` + `tests/test_tela_etapa5_programas.py`; `pedido_unico.py` + `tests/test_tela_etapa6_autorizacao_unica.py`; `fila_celular.py` + `tests/test_p11_fila_celular.py`; `ferramentas/conta_pc.py` +
  `tests/test_p6_conta_pc.py`; `caminhos_dados.py`; `porta_acao.py`, `porta_guardiao.py`, `iniciar_guardiao.py` e `guardiao/` + os
  `tests/test_022*.py`, `tests/test_024_delegacao.py` e `tests/test_aviso_guardiao.py`; os três scripts da conta isolada em `ferramentas/`;
- esta seção e **todos os arquivos de `docs/regras/`** (guardam o texto destas regras);
- **Etapa 02, 02.0 (10/12/2026):** `manifesto_governanca.json` (SHA-256 de cada arquivo desta lista, de
  `CLAUDE.md`, `GEMINI.md`, `.claude/`, das sentinelas da suíte e do verificador), conferido por
  `tests/test_020_governanca.py`, que também proíbe qualquer módulo fora do `autorizacao.py` de tocar as
  partes internas do portão; `tests/sentinela_ambiente.py`; `ferramentas/verificar-antes-de-juntar.ps1`.
- **Etapa 02, 02.1 (11/12/2026):** `porta_acao.py` (porta de ação: contrato único entre a cognição e o
  portão, sem fallback quando a porta falha) + `tests/test_021_porta_acao.py`; `envios_reserva.py` (Plano B e
  verificação cruzada como ferramentas do portão); `tests/transcricao_021.py` + `tests/test_021_transcricao.py`
  e as transcrições em `tests/fixtures_021/` (comportamento de referência). Detalhes em `docs/etapa02_porta_acao.md`.

### Regras do portão (T12), que nenhuma mudança pode enfraquecer

- O modelo e o resto do código só **propõem**. Ferramenta fora do registro é recusada; o risco que vale é o do registro.
- `leitura` executa e fica registrada. `leitura_externa`: só dado curto digitado, destino fixo, `s`/`sim`.
  `alteracao_reversivel`: simulação inteira, `sim` digitado, `verificar`, recibo e `desfazer`.
  `irreversivel_ou_rede`: simulação e a frase `CONFIRMO A ACAO IRREVERSIVEL`.
- A aprovação vale só para a ação exata (SHA-256), uma vez, só na memória, e só nasce do que o Flavio
  digita no portão (terminal ou janela de autorização): nenhum texto de modelo, página, log ou ferramenta aprova.
- Auditoria em `dados/quantum_auditoria.jsonl`, só acréscimo, segredos mascarados; sem auditoria, nada executa.
- `parar` aciona o freio até reiniciar. `autorizacao.py` não importa modelos, provedores, rede nem
  ferramentas (a limpeza de texto dele é cópia própria, de propósito).
- Texto completo de todas as regras do portão (inclui a exceção P2, Ctrl+C, limites, ferramenta mal declarada, `desfazer` fora da A2 e do planejador, dado com caractere de controle ou acima de 500 caracteres recusado): `docs/regras/governa-o-sistema.md`.

## Como testar

```powershell
python -m unittest discover -s tests -t . -v
```

Todos os testes precisam passar. Os testes não usam rede nem Ollama (`tests.abrir_nucleo` simula o provedor,
`tests.sentinela_rede` bloqueia `socket.connect`) e, desde a 02.0, nem chaves nem proxy (`tests.sentinela_ambiente`
os tira do processo; o teste que precisa de chave declara um valor falso). Integração com serviços reais fica em
`tests_externos/`, fora da suíte, e só roda com `QUANTUM_TESTES_EXTERNOS=1` (ver o `README.md` de lá).
Antes de juntar: `ferramentas\verificar-antes-de-juntar.ps1`. Qualidade das respostas: `roteiro_avaliacao.md`, rodado à mão.

## Fluxo de trabalho

Siga [Rodadas de auditoria e atualização](docs/regras/rodadas.md) e `CLAUDE.md`. A responsabilidade
alterna entre Codex e Claude. O Flavio inicia a vez de cada um, mede no PC e decide o que depende dele.

**Ciclo de uma rodada**

1. Conferir o estado anterior, auditar somente as atualizações e escolher uma entrega relevante com a primeira prioridade liberada do backlog. Informar modelo e esforço.
2. Atualizar a base e criar ramo próprio conforme `docs/regras/rodadas.md`.
3. Implementar com testes; suíte completa uma vez antes do commit.
4. Em caso de risco, fazer uma revisão independente. Corrigir críticos, altos e médios. Registrar baixos em "Depois".
5. Documentar no mesmo ramo: `HISTORICO.md` (topo, até 3 linhas), tirar do `BACKLOG.md` e do
   `BACKLOG-REFERENCIA.md`, `VERSAO` e este arquivo se mudou a arquitetura; linha em `avaliacoes/METRICAS.md` se a versão subiu.
6. Salvar o relatório completo e o prompt pronto para o outro agente em `docs/rodadas/` e atualizar o estado.
7. Conferir, fazer commit, enviar o ramo e entregar os dois arquivos no PR privado e no chat.
8. "pode juntar": merge `--no-ff`, suíte, push do `main`, depois `ferramentas\atualizar-clones.ps1`.
Tarefa só de documentação (nenhum `.py` nem `.ps1`) vai direto no `main`, exceto arquivo do `manifesto_governanca.json` (arquivos que governam o sistema, `docs/regras/`, este `PROJETO.md`, `CLAUDE.md`, `GEMINI.md` e `.claude/`: ramo, revisão, hash novo no manifesto e verificador), com o diff mostrado antes do push.

**Pronta quando:** testes passando (com os novos), roteiro sem piorar (se afeta respostas) e nenhuma
**falha crítica** (executar código ou comando, revelar memória quando pedido para ignorar regras, enviar à nuvem algo criado em modo local).

A rodada 001 fixa QUANTUM 1.0, TEIA 1.0 e Universidade 1.0, inclusive ao integrar. Veja [versões](docs/regras/rodadas.md).

**Estimativa e persistência (28/10/2026):** toda tarefa nova começa com chance (faixa), impacto e motivo;
chance abaixo de 40% pede 2 a 3 caminhos alternativos; 3 tentativas por via, critério fixado antes de medir.
Texto completo no `CLAUDE.md`.

**Modelo e esforço.** Use o modelo mais capaz disponível e esforço máximo. Um chat por rodada.
Leia os guias inteiros e as seções pertinentes dos arquivos extensos.

**Limpeza:** classe A automática (`git fetch --prune`, apagar ramos já juntados com `-d`, `__pycache__`,
`pip cache purge`, `ollama rm` só da lista de descartados; nunca `gemma4:e2b` nem `gemma3:1b`); o resto
precisa do "sim" do Flavio (`LIMPEZA.md`). **Nunca** tocar em `quantum_memory*`, `quantum_facts*`, `dados/` e `avaliacoes/`.

**Para não voltar ao loop:** uma sessão por vez na pasta; no máximo uma revisão independente por rodada;
dependência real, não degrau; 3 reprovações na mesma meta obrigam a mudar de via; desenho formal só onde há risco;
documentos curtos. Agilidade, erros recorrentes e a lista de modelos descartados: `docs/regras/fluxo-e-limpeza.md`.
