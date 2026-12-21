# Relatório M0 a M2 — 21/12/2026

Escopo: inventário, backup com restauração, suítes de referência e piloto de leitura em texto. **A unificação não está
completa**: ver "Pendências". Plano Mestre v6: SHA-256 `f089058c…21f07`, 40 seções indexadas em `docs/plano/INDICE_V6.json`.

## 1. Acesso conferido
| Ambiente | Leitura | Escrita | Observação |
|---|---|---|---|
| PC | sim | sim, em `C:\Projetos\QUANTUM` | i5-1135G7, 8 GB, 0,9 GB de RAM livre na medição, 75 GB de disco |
| GitHub | sim, por `git` | ver `ESTADO_ATUAL.json` | sem `gh`; PRs dos repositórios privados não foram lidos |
| Drive | sim | só arquivos criados por este conector | pasta `QUANTUM` existente é privada |

`ANTHROPIC_API_KEY` não está definida. `/status`, `/usage` e `/context` não ficam disponíveis nesta sessão. Gasto extra: R$ 0.

## 2. GitHub
| Repositório | Visibilidade | `main` | Papel |
|---|---|---|---|
| `quantum` | privado | `0d75295` | agente, guardião, ponte e fonte única do App (`universidade/`) |
| `QUANTUM-Teia-Cognitiva` | privado | `91b046f` | TEIA; v100 em `5609403`, planejamento em `c74833b`, ambos confirmados |
| `universidade-pessoal-app` | público | `770dc7e` | App publicado; idêntico ao que o privado exporta |
| `universidade-pessoal` | privado | `953270a` | protótipo v0.1 congelado (`v0.1.0`) |

"Privado" foi inferido: acesso autenticado funciona e o anônimo recebe 404. `teoria-da-teia` não foi examinado.
Nenhum repositório tem arquivos LFS ou submódulos.

O Plano descreve um estado mais antigo que o real:
- **02.1 e 02.2** estão na `main`. **02.3 (isolamento) e 02.4 (delegação)** também têm código na `main` (P9, P9b).
  O `BACKLOG.md` ainda mostra 02.2 e 02.3 como abertas.
- O **PR 12** do App (backup) foi juntado, assim como todos até o 31, exceto 2, 13 e 19, fechados sem junção.
- O botão Q está em `universidade/app/consulta.js`, com busca local, IA pela ponte, imagem, voz e fila para o PC.

## 3. PC
| Pasta | Estado | Classificação |
|---|---|---|
| `C:\Users\flavi\QUANTUM` | `main` igual ao GitHub, 2 stashes, `.agents/` e `.codex/` sem rastreio | principal, em uso (`main.py` aberto) |
| `quantum-simplificacao`, `quantum-verificar-p10/-q11/-q12/-q21` | worktrees limpos | redundantes no Git; decidir remoção |
| `quantum-gemini` | `main` antiga `2a17c42`, 21 arquivos sem rastreio | arquivado; incerto |
| `Downloads\QUANTUM-Teia-v50.0` | clone limpo de `91b046f` | redundante com a `main` da TEIA |
| `Documents\Codex\2026-12-11\new-chat-2` | 138 MB; 7 repositórios parciais, dois com objetos ausentes | arquivado; incerto |
| `C:\QuantumExec` | guardião isolado | não aberto além da lista de nomes |

No inventário inicial, antes de ler o `CLAUDE.md` do QUANTUM, o agente listou os **nomes** dos arquivos de `dados/`,
`dados_guardiao/` e `C:\QuantumExec\programa`. A regra proíbe até listar `dados/`. Nenhum conteúdo foi aberto ou copiado, e a listagem não foi repetida.

Nenhum commit do PC falta no GitHub. Os dois stashes só existem no PC e estão no backup.

## 4. Backup e restauração (`C:\Projetos\QUANTUM\_backup\2026-12-21`)
Cinco pacotes Git (quatro remotos e o clone local com os stashes) e quatro arquivos de trabalho, com `MANIFESTO.sha256`.
Restaurados em `restauracao/`: `git fsck --full --strict` sem erro e todas as refs iguais nos cinco; arquivos comparados
byte a byte com a origem, sem diferença. A varredura do histórico inteiro só achou chaves fictícias de teste (`tvly-CHAV…`).

**Fora do backup:** `dados/`, `biblioteca/`, `notas/`, `dados_guardiao/`, `guardado_dados_gemini`,
`quantum-backup-dados-2026-10-10_1445` e `C:\QuantumExec`. As regras do QUANTUM proíbem o agente de copiá-los.
O backup está no mesmo disco: não protege contra perda do PC.

## 5. Suítes, antes e depois da integração
| Suíte | Referência | Cópia restaurada | Dentro da integração |
|---|---|---|---|
| QUANTUM | mínimo 3.199 | 3.419, 0 falha, 10 pulados | 3.419, 0 falha, 11 pulados |
| TEIA em Python | 280 + 6 pulados | 280 + 6 pulados | 280 + 6 pulados |
| TEIA nativa | 286 | **não executada**: sem GCC/OpenMP | não executada |
| App, unidade | — | 77/77 | 77/77 |
| App, navegador | — | **não executada**: sem Playwright | não executada |
| Ponte | — | 61, 1 pulado | 61, 1 pulado |
| Protótipo v0.1 | 32 | 31, 1 falha | não importado |

- As suítes Python rodaram em três processos separados por arquivo de teste, com Python 3.14.8 (a v100 registrou 3.12.14).
- O pulado a mais no QUANTUM é compatível com o teste que exige `.git` na própria pasta (`test_t20b…:812`); inferido.
- O App rodou no Node 24 embutido no VS Code; o CI usa o 22. No clone padrão do Windows falharam 10 testes por falta do
  comando `python3` e por fim de linha CRLF. Sem `PYTHONUTF8=1`, quatro falham pela acentuação da saída. Corrigido só no ambiente de teste.
- A falha do protótipo é anterior: ele grava `\r\n` no Windows e o teste espera `\n`.
- O CI público do App em `770dc7e` consta como aprovado no GitHub, no trabalho `testes`.

## 6. Piloto de ondas (M2, leitura)
O App só tem o tema "Ondas e luz" no currículo, sem aula. O ensaio usa relações fornecidas no próprio caso.
Protocolo `d37b7f3`, candidato congelado `5476be7`, resultado `025a814`.

| 36 casos | A busca | B regras | C TEIA |
|---|---|---|---|
| Dados suficientes | 0/12 | 11/12 | 11/12 |
| Informação insuficiente | 0/12 | 11/12 | 11/12 |
| Revisão de evidência | 0/12 | 11/12 | 11/12 |
| Fontes inventadas / conclusões obsoletas | 0 / 0 | 0 / 0 | 0 / 0 |
| p50 / p95 por consulta | 0,3 / 0,6 ms | 0,5 / 1,1 ms | 3,7 / 6,4 ms |
| Pico de RAM do processo | 19,9 MB | 19,9 MB | 26,3 MB |
| Gravado nos 36 casos | 0 | 12 KB | 1.008 KB |

**Decisão.** B e C cumprem o mínimo. A TEIA **não mostrou ganho**: mesmas respostas, custo maior. Pela seção 13, a
solução mais simples (B) é a candidata para o App. O registro de origem e de revisão funcionou na TEIA, mas a lista
simples também o fez neste tamanho de problema.

**Erros.** Os três são da mesma frase, "Que comprimento de onda corresponde a esses dados?", que o interpretador não
prevê. O candidato não foi corrigido para repetir nos mesmos casos.
**Limites.** A mesma IA escreveu candidato e casos. A busca A só pontua quando um parágrafo já traz a resposta. O
adaptador lista premissas por SQL interno, pois a v100 não tem listagem pública. Sem tela, voz, imagem, rede ou autenticação.

## 7. Riscos
1. `agir` (P12) já controla mouse e teclado na `main`, uma ação por vez e com frase. Não há registro de que o roteiro
   da 02.3 no Windows passou (`quantum/docs/roteiro_p9_windows.md`). O plano pede esse controle antes de ações reais.
2. O backup e os dados pessoais dependem de um único disco.
3. `C:\Projetos` herdou permissão de alteração para qualquer usuário autenticado do Windows, inclusive outra conta local.
4. Nenhum repositório próprio tem arquivo de licença na raiz; só as dependências do App (MIT e ARPHIC) têm.
5. Três agentes (Claude, Codex e Gemini) usam as mesmas pastas; a `main` mudou várias vezes em 21/12.

## 8. Numeração
| Oficial | Roteiros antigos |
|---|---|
| M0 | "Etapa 0/01" do QUANTUM; etapas 00 e 02 do texto multimodal |
| M1 | Etapa 02 (02.0 a 02.4); P0, P3, P9, P9b |
| M2 | U1, Q1, Q2; etapas 01 e 04 do texto multimodal |
| M3 | Era II da TEIA (v101 em diante), **não iniciada** |
| M4 | T28 do QUANTUM |
| M5 | P5 a P8, P10 a P12; Etapa 03 do App |
| M6, M7 | sem equivalente concluído |

## 9. Pendências
- **PC:** dados pessoais sem backup novo; roteiro da 02.3; TEIA nativa; testes de navegador; destino das cópias.
- **GitHub:** PRs privados não lidos. **Drive:** pacotes Git não enviados; a pasta `QUANTUM` contém código de 25/10.
- **M2:** contrato autenticado com o App, funcionamento offline e tela não foram feitos.
- **M3:** só o planejamento existente foi localizado; a pesquisa de fontes não começou.

## 10. Reversão
Nenhuma origem foi alterada. Para desfazer: apagar a branch `claude/integracao-m2` no GitHub, se enviada, a pasta
`C:\Projetos\QUANTUM` e a pasta criada no Drive. A pasta vazia `C:\c\Projetos` foi criada por engano e pode ser apagada.
Para recuperar um repositório: `git clone --mirror <pacote>.bundle <pasta>`.

## 11. Atualização de 21/12/2026, após respostas do Flavio
- Ele autorizou a cópia de `dados/`, `notas/`, `biblioteca/` e `dados_guardiao/` só no PC. Os 15 arquivos estão em
  `C:\Users\flavi\QUANTUM-backup-privado\2026-12-21`, fora do OneDrive e do Git, com hash igual ao da origem. A conferência
  leu os bytes para calcular o hash; nenhum conteúdo foi exibido. A pasta contém chaves: não enviar a nenhum serviço.
  Isto substitui a menção a essas quatro pastas em "Fora do backup" (seção 4) e em "Pendências" (seção 9).
- Ele informou que o roteiro 02.3 **não passou** no Windows. O risco 1 continua aberto e M1 não pode ser concluído.

## 12. Correção de 21/12/2026: o roteiro 02.3 passou
- O Flavio informou que o P9 **já passou** no Windows. Vale esta declaração, a mais recente; ela substitui o "não" da seção 11.
- O agente não assistiu ao teste nem leu a auditoria do guardião. O `HISTORICO.md` da `main` ainda diz "falta o teste no Windows".
- O código instalado em `C:\QuantumExec\programa` foi comparado com a `main` `0d75295`, sem abrir dados: 11 de 12 arquivos
  Python iguais. `guardiao/delegacao.py` é a versão `f464297`, anterior ao P12: falta `tela` na lista do que nunca se delega.
  O efeito é pequeno, pois `tela` também não está entre as categorias delegáveis e seria recusada. Repetir o passo 1 do roteiro corrige.
- O roteiro testa notas, delegação e recusa de guardião falso. Ele não testa o `agir`.
- M1 fica concluído com ressalvas: guardião a atualizar, sem cópia fora do PC e TEIA nativa indisponível.

Atualização posterior: o Flavio repetiu o passo 1, e os 12 arquivos do guardião instalado ficaram iguais aos da `main` `0d75295`. A ressalva sobre o guardião está encerrada.

## 13. Início automático e trava do QUANTUM (21/12/2026, somente leitura)
- Após reiniciar (11:07), o QUANTUM abriu sozinho às 11:11. A origem é o atalho `QUANTUM-janela.py.lnk` na pasta Inicializar do
  usuário, criado em 05/11/2026: `pythonw.exe janela.py --sempre`. É o início previsto na T32 (`quantum/docs/t32_sempre_disponivel.md`,
  D2). Nenhuma tarefa agendada do QUANTUM foi encontrada. Nada foi alterado.
- **Isso não explica o processo das 02:49.** Aquele era `python.exe main.py`, a versão de terminal, com o PC ligado desde 19/12 às 18:38.
  O Windows já o dava como encerrado, mas restava uma thread presa e a trava seguia ocupada; nem `taskkill /F` o concluiu.
  A reinicialização o eliminou. A causa da thread presa não foi identificada.
- Janela e terminal usam a mesma trava: com a janela automática aberta, `main.py` responde que o QUANTUM já está aberto.

## 14. Teste do `agir` e início automático mantido (21/12/2026)
- O Flavio informou que o teste do `agir` no Bloco de Notas deu certo, com a janela automática e o guardião isolado. É declaração dele;
  o agente não assistiu nem leu a auditoria. Cobre uma digitação simples, não outros programas nem outros tipos de ação.
- Ele disse "Quero isso e quero desenvolver". Leitura adotada: manter o início automático e desenvolver o modo sempre disponível.
- Próximo passo proposto: `docs/PROPOSTA_SEMPRE_DISPONIVEL_2.md`. Nenhum código foi alterado.

## 15. Guardião junto com o Windows e aviso na janela (21/12/2026)
- O Flavio aprovou as duas partes de `docs/PROPOSTA_SEMPRE_DISPONIVEL_2.md` e criou o atalho `QUANTUM-guardiao`. Conferido, só lendo:
  aponta para `ferramentas\guardiao-isolado.cmd`. Falta ver o pedido de senha na próxima entrada no Windows.
- O aviso está no ramo privado `claude/aviso-guardiao`, commit `a5bc44c`, feito sobre a `main` `0d75295`. Não foi juntado e não há PR.
- Revisão por outro agente, só leitura, sobre `9db5797`: 0 crítico, 0 alto, 2 médios, 6 baixos. Os 2 médios e 4 baixos foram corrigidos em
  `a5bc44c`; as correções não passaram por segunda revisão.
- Suíte em `a5bc44c`: ver `ESTADO_ATUAL.json`. Uma rodada anterior teve 4 erros de importação porque usou um Python sem `cryptography` e `PIL`.
- Falta: teste no PC com o guardião real, verificador com a frase do Flavio e a decisão dele de juntar.

## 16. TEIA nativa no Windows (21/12/2026)
- O Flavio autorizou o GCC. Foi usado o WinLibs GCC 16.2.0 (UCRT, r3), portátil, do GitHub oficial, em `C:\Projetos\QUANTUM\_ferramentas\gcc-16.2.0`.
  SHA-256 do zip conferido: `3c69305081e4a647144339a936244fcf7d3d9e558319e1ad7be2cd2886d4b6a1`. Sem instalador e sem mudar o PATH do Windows.
- `paralelo260.c`, `paralelo270.c` e `paralelo450.c` compilaram sem mudança e sem aviso (`gcc -O3 -fopenmp -shared -Wall`), em uma cópia da árvore `5609403`.
- Suíte com os motores nativos: **286 testes, 286 aprovados, 0 pulados**, em três rodadas seguidas. Os 6 testes antes pulados agora rodam.
- A primeira tentativa deu 10 erros e 1 falha: faltava `libdl.dll` ao lado das bibliotecas. O Windows precisa de `libgomp-1`, `libgcc_s_seh-1`,
  `libwinpthread-1` e `libdl` na mesma pasta. A falha era efeito do erro anterior no mesmo teste e sumiu junto.
- Medição simples, sem protocolo prévio, uma rodada do grafo por vez, resultados idênticos ao Python: `{"nos": 100000, "arestas": 400000, "python_ms": 179.9, "nativo_1_ms": 1.054, "nativo_2_ms": 0.74, "nativo_4_ms": 0.518}`.
  Vale só para esse grafo sintético neste PC. Não muda a conclusão do piloto: a TEIA não melhorou as respostas.
- Não testado: `motor.c` (sem teste na suíte) e `paralelo220.c`. A v101 continua sem autorização.

## 17. Aviso do guardião juntado na `main` (21/12/2026)
- O Flavio aprovou a junção, rodou o verificador e enviou o resultado: VERIFICADO, commit `a5bc44c`. O merge é `ea06b71`, com árvore idêntica à verificada, sem force push.
- A pasta em uso (`C:\Users\flavi\QUANTUM`) ainda está em `0d75295`: falta atualizar, reabrir e ver o aviso com o guardião real. O resultado do CI no GitHub não foi lido.
- `quantum/` nesta branch continua sendo a cópia de `0d75295`; os testes de integração valem para essa versão.

## 18. Aviso no PC e App consultando a aula (21/12/2026)
- O Flavio informou que o aviso do guardião funcionou no PC dele. A pasta em uso está em `ea06b71`.
- Contrato em `docs/CONTRATO_APP_LEITURA.md` e protótipo em `prototipos/app-ondas/`, congelados em `af02946` antes dos casos novos. O App não mudou.
- Paridade com o Python: 48 casos antigos (61 consultas) e 15 novos (20 consultas), nenhuma diferença nos campos comparados.
- **Avaliação nova: 11 de 15; o critério de avanço não foi atingido.** Suficiente 3/5 (mínimo 4), insuficiente 4/5, revisão 4/5.
  Falhas: N02 e N04 (não reconheceu "quadruplicar a frequência" e "continua igual"), N10 (grandeza em uma frase e pergunta em outra), N14 ("tamanho da onda").
  As quatro foram "não entendi" ou pedido de dado; nenhuma deu número errado. Zero fonte inventada e zero premissa retirada usada.
- Página em navegador, largura de 375 px: calcula, pede o dado que falta, não executa HTML digitado, não grava e só carrega os próprios três arquivos.
  Não testado: celular real, leitor de tela e uso sem internet.
- A aula de ondas (M03.U08) não existe no App: o currículo só tem título e temas. O exemplo do protótipo não é auditado.
- Os documentos v1.3 enviados foram lidos: o Guia mantém registros locais, IDs estáveis e auditoria antes de incorporar conteúdo.

## 19. Falha do CI na `main` (21/12/2026)
- O job "Suíte do QUANTUM" falhou em `a5bc44c` e em `ea06b71`; o job da Universidade passou. A junção foi feita sem conferir o CI.
- O log não foi lido (sem acesso autenticado ao GitHub Actions). Causa provável, pelo código: no Linux, fechar um socket que outro fio
  está lendo não avisa o outro lado; o teste novo do aviso simulava assim a queda do guardião. No Windows a suíte passou.
- Correção só no teste, ramo `claude/corrige-teste-linux`, `6d718b3`. Aguarda o resultado do CI; não juntada.
- Regra daqui em diante: juntar só com o CI do commit confirmado.

## 20. Correção do teste juntada na `main` (21/12/2026)
- CI #130 verde em `6d718b3` (print do Flavio). Isso apoia a causa da seção 19: só o teste mudou. O log da falha não foi lido.
- Verificador no Windows: 3.432 testes, 10 pulados, VERIFICADO; nenhum arquivo governado mudou. Com o ok do Flavio, juntado em `46c41f7`, árvore idêntica.
- Falta confirmar o CI da `main` em `46c41f7`.

## 21. Consulta à aula: versão 2 reprovada, versão 3 por escolhas (21/12/2026)
- **Versão 2 (frases):** congelada em `7df8c8b`, 24 casos novos, uma rodada: 13/24 (suficiente 2/8, insuficiente 5/8, revisão 6/8) e um número errado (V06). Reprovada.
- **Versão 3:** a pergunta é montada por escolhas. O texto livre só calcula depois que a pessoa confirma "Entendi assim".
  - 486 combinações das escolhas, comparadas com a conta direta feita à parte: nenhuma diferença.
  - Na página, a frase do V06 não mostra número antes da confirmação; o texto exibido permite notar o erro, mas depende de a pessoa ler.
  - Dois defeitos achados na página e corrigidos: linha da grandeza pedida aparecia, e frequência zero dava mensagem vazia.
- O intérprete de texto continua fraco; os casos antigos não mostram isso porque já foram usados para ajustá-lo.
- `prototipos/app-ondas/consulta-ondas.html` é a mesma página num arquivo só, para o Flavio experimentar.
- Não testado: celular real, leitor de tela e facilidade de uso. App e `quantum/` não mudaram. CI da `main` em `46c41f7` não confirmado.

## 22. CI da `main` verde e página 3.2 (21/12/2026)
- CI #131 da `main` em `46c41f7`: verde (print do Flavio). A falha da seção 19 está encerrada.
- Uso pelo Flavio da página 3.0: fez duas perguntas e ela entendeu. Disse que a parte de calcular ficou confusa e que a página ainda é muito limitada.
- Versão 3.2: um campo com exemplos, a conta à vista (fórmula e números), uma escolha a menos, aviso de quais informações não combinam,
  e explicações ("o que é…") com a frase da própria aula. São 7 frases de exemplo escritas pelo agente, **não auditadas**.
- Testes: 486 combinações, resposta e conta iguais à conta direta; exemplos e explicações conferidos; nenhuma pergunta de conta já usada vira explicação.
  Página conferida no navegador a 375 px, sem gravação nem rede.
- Limite que continua: só velocidade, frequência e comprimento de onda; o texto livre ainda erra a leitura de algumas frases. Falta o Flavio usar a 3.2.

## 23. Perguntar a todas as aulas (21/12/2026)
- Pedido do Flavio: tela só com pergunta e Enviar, sem escolhas nem dados, e base com todo o conteúdo das aulas.
- `prototipos/aulas/`: base gerada do App, 399 trechos (114 das aulas M01.U01 a U03, 171 do caderno, 114 títulos e temas do currículo). Fonte lida, não alterada.
  Fora da base: percurso piloto de M01.U01 (marcado como provisório) e a aula de ondas de exemplo. **A conta de ondas não está nesta página.**
- Cada resposta é cópia de trechos, com a origem, mais ligações com outras unidades. O caderno foi escrito por IA como apoio; a tela o distingue da aula.
- Avaliação, perguntas escritas pela mesma IA depois do commit de cada versão, uma rodada (busca atual do App adaptada à mesma régua):
  - versão 4 (`cee3f04`): 13/20 nas aulas, 10/10 fora; busca atual 8/20 e 7/10.
  - versão 4.1 (`ec1db0e`): **15/20 nas aulas, abaixo do mínimo de 16**, 10/10 fora; busca atual 2/20 e 9/10.
- Depois da segunda avaliação entraram três correções que não estavam no commit avaliado, por erro meu ao aplicá-las: "racionalismo" ligava a "números racionais",
  "características de X" não achava X, e a tela passa a mostrar o verbete mais próximo. Regressão: 17/20 e 15/20. Não é avaliação nova.
- Página conferida a 375 px: sem rede, sem gravação, HTML digitado não executa. Não testado: celular real e leitor de tela.
- Observação: a página mostra respostas de perguntas e exercícios das aulas, que hoje o App só revela no estudo.

## 24. Consulta às aulas dentro do App, em ramo (21/12/2026)
- O Flavio autorizou introduzir o sistema no App. Ramo `claude/app-consulta-aulas` do QUANTUM, `99ebaa5`, sobre a `main` `46c41f7`. **Não juntado e não publicado.**
- `app/consulta-aulas.js` monta a base com o que o App já carrega; unidade nova entra sozinha. O botão Q fica com a pergunta e Enviar; resumo, perguntas e pistas ficam em "Revisar uma aula".
- Durante "Revisar (sem consultar)", respostas de perguntas e exercícios não aparecem.
- "O que é o pensamento?" (print do Flavio) deixou de trazer trecho solto: diz que as aulas ainda não explicam.
- Avaliação com 30 perguntas novas, uma rodada, em `778ee46`: 13/15 nas aulas, 14/15 fora. Uma das duas falhas era gabarito mal escrito por mim: a resposta estava certa.
  A falha de fora ("Napoleão" lido como "Nápoles") foi corrigida depois; regressão 15/15 fora.
- Testes: unidade do App 82/82; suíte Python 3.432, 10 pulados, VERIFICADO; exportação simulada sem vazamento. Testes de navegador do App só rodam no CI, resultado não confirmado.
  Sem revisão independente: nenhum arquivo governado mudou.

## 25. Consulta às aulas na `main` e pronta para publicar (21/12/2026)
- CI de `99ebaa5` verde (declarado pelo Flavio). Com o ok dele, juntado na `main` em `903d392`, árvore idêntica, sem force. CI da `main` nesse commit não conferido.
- Repositório público: ramo `claude/q-todas-as-aulas`, `8213c2e`, sobre `770dc7e`. Só os 7 arquivos declarados mais `index.html` e `sw.js` gerados; verificação de vazamento sem achados; unidade 82/82.
- **Não publicado:** o Flavio abre e junta o PR. Depois disso, importar o commit juntado para zerar os pendentes do espelho.

## 26. Consulta às aulas publicada (21/12/2026)
- O Flavio não achou o botão do PR e pediu que eu fizesse. Juntei `8213c2e` na `main` pública por push direto, sem PR e sem force: `baaf598`, árvore idêntica à testada.
- CI público: ramo verde antes; "Testes" e publicação verdes depois (lidos na API pública do GitHub).
- No ar: `index.html`, `sw.js`, `consulta.js` e `consulta-aulas.js` iguais aos testados; os 36 arquivos da lista offline respondem 200; duas perguntas conferidas no navegador embutido.
- **Não testado:** uso offline. O navegador embutido não registrou o service worker ("unknown error fetching the script"), embora `sw.js` responda 200. Causa não determinada.
- Espelho: importado no ramo `claude/espelho-consulta-aulas`, `845ff16`; só `ESPELHO.json` muda; 0 pendentes. Falta juntar na `main` do QUANTUM.

## 27. Espelho juntado e autonomia ampliada (21/12/2026)
- CI de `845ff16` com sucesso nos dois jobs, conferido por outra conversa do projeto e repassado pelo coordenador. Juntado na `main` em `4145a6d`, árvore idêntica, sem force. CI da `main` nesse commit não conferido.
- O Flavio autorizou "toda a autonomia que conseguir nesse projeto": junções com testes, verificador e CI verdes seguem sem novo ok. Limites fixados antes por ele continuam.
