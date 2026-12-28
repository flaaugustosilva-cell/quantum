# QUANTUM · Rodada 010 · Claude · 28/12/2026

## Resultado

- Ramo `claude/rodada-010`, sobre `codex/rodada-009` (`f8b9cc6`), [PR 54](https://github.com/flaaugustosilva-cell/quantum/pull/54) em rascunho.
  A `main` continua em `431d050`. Nada foi juntado, instalado nem publicado.
- **QUANTUM 1.8.** Universidade 1.6, Android 0.29 (29) e TEIA 1.0 sem mudança (são de outras frentes).
- Configuração confirmada: Claude Code com `claude-sonnet-5-6` e esforço `max`. Tentei trocar para `claude-fable-5-2`;
  um gancho do app recusou e não insisti.

O que muda para você (no PC):

1. Dá para pedir do seu jeito: "abra o Bloco de Notas", "o que tem na tela?", "como está o meu computador?", "que horas são?".
   Uma linha acima do campo mostra como o QUANTUM entendeu, antes de você mandar.
2. Ele **abre programas** pela barra de tarefas (o PR 32, que você aprovou programar em 25/12 e a 009 não trouxe), sempre com o seu sim.
3. Pedido de tela sem janela escolhida: pede o clique na janela e segue. Não precisa mais de `agir janela` e digitar de novo.
4. O que ele não faz (volume, desligar o PC, mandar mensagem, pix…) é dito na hora, sem ir ao modelo fingir que fez.
5. "Procura no Google…" e "procure … na Wikipédia" viram a mesma pergunta de s/n de sempre.
6. A voz ficou mais segura (achados da auditoria, abaixo).

**Olhar e mexer na tela continuam só pelo comando digitado**, como diz o `PROJETO.md`: a frase comum deixa `tela` ou `agir tarefa …`
pronto no campo e você manda com Enter. Se quiser que a frase já execute, é uma mudança de regra que só você pode aprovar.

Imagens com dados fictícios: [antes](imagens/janela-antes.png) · [depois](imagens/janela-depois.png).

## Depois da rodada (28/12/2026, a pedido do Flavio)

As frases deste relatório sobre "nada instalado" valem até o fim da rodada. Depois, o QUANTUM 1.8 foi instalado na pasta
`QUANTUM-1.5` (voltar: `git switch claude/rodada-008` nela), o ícone passou a se chamar "QUANTUM" e a voz foi instalada com
`ferramentas\instalar-voz.ps1`, conferida sem ligar o microfone. O guardião instalado continua o da 008. Pedidos novos para a
012: tirar a faixa branca do topo da janela e corrigir o aviso "Pronto: pode me chamar" sem a voz instalada.

## Diretrizes registradas

As seis diretrizes de 28/12/2026 (um agente por vez, frentes fixas, ordem das rodadas) estão em `docs/regras/rodadas.md`.

**Nova, pedida por voz no fim da rodada** (chegou por outra sessão do Claude): a partir da 011, gastar o mínimo de tokens e de
limite de uso e começar cada prompt pelo modelo e esforço necessários. Entendi "etapa 11" como rodada 011 e "Cloud Code" como
Claude Code. Registrada em `docs/regras/rodadas.md`; as linhas antigas "sempre o mais capaz e esforço máximo" do `CLAUDE.md`,
`AGENTS.md`, `PROJETO.md`, `docs/regras/fluxo-e-limpeza.md`, `.claude/commands/proxima.md` e `BACKLOG.md` foram trocadas, e
`test_rodadas` passou a exigir a linha de modelo e esforço nos prompts a partir deste. O `GEMINI.md` não mudou. Essa troca veio
depois da revisão independente e não foi revisada; o Codex a audita na 011. Testes, auditoria e segurança não mudaram.

## Auditoria da 009 (`68348a6..f8b9cc6`) e impactos diretos

Leitura, sem execução no celular. A parte do PC foi revisada por um subagente Claude Opus só de leitura (0 crítico, 2 altos,
6 médios, 11 baixos e 3 hipóteses). A Universidade e os apps foram lidos pelo Claude Code.

### No QUANTUM (minha frente): corrigido nesta rodada

| Gravidade e local | Como reproduzir e impacto | Correção e prova |
|---|---|---|
| **Alto** · `janela.py`, `voz.py` | Fora do modo local, uma frase ouvida esperava o "enviar". Um "enviar" falado muito depois (TV ou outra pessoa) mandava a frase antiga, inclusive à nuvem. | Vale 60 s e é esquecida ao parar de ouvir, no Parar tudo e com a tela travada. `test_voz`. |
| **Alto** · coleta da TEIA em `main.py` | Frase ditada ia para a coleta como se fosse digitada (a regra é só as digitadas). | Marcada como voz até o núcleo; fica de fora. `test_voz`. |
| Médio · `janela.py` | Win+L no meio de uma resposta não calava. | Cala. `test_voz`. |
| Médio · `pedido_comum.py` | Frases de estudo e conversa viravam ação na tela ou "abra o programa" ("abra o capítulo 3"). | Regras refeitas; casos em `test_rodada010`. |
| Médio · `fila_celular.py` | Pelo celular, "clique em Arquivo" virava tarefa de tela no PC. | Recusado. `test_p11_fila_celular`. |
| Médio · `voz.py`, `janela.py` | Depois de uma chamada, qualquer fala virava pedido por até 15 min e dava para ouvir `fatos` em voz alta. | Conversa de no máximo 3 min; chamado de longe, dado pessoal só na tela. `test_chamada_voz`. |
| Médio · pergunta do `analisar nuvem` | Aceitava texto ditado numa pergunta que sai do computador. | Pergunta própria "Pergunta à nuvem…", sem ditado. `test_voz`, transcrição v1.8. |
| Baixos | Parar tudo mexia no som antes do freio; "teia, guarda" falado sem clique; "como se escreve X?" tratado como tela; aprovação do celular que vencia na auditoria; comentário sobre escuta lembrada. | Corrigidos, com teste onde dá. |
| Baixos, em funções desligadas | Digital: auditoria sem o código e o resultado, e assinador preso bloqueava os próximos. Plano único: sem o aviso "troca tudo". | Corrigidos. `test_rodada009`. |

Ficou aberto (baixo): o registro de auditoria de um comando **falado** de leitura ainda diz "digitado pelo Flavio". Mexer no texto
da auditoria é área protegida; corrijo se você pedir. O `parar` digitado não desliga o microfone (documentado; o "parar" falado desliga).

Hipóteses, sem prova, para testar no PC antes de confiar: **H1** se a saída de som travar, o microfone pode travar a janela (o freio
agora vem antes); **H2** se o Windows esconder o nome do programa da tela de bloqueio, o QUANTUM pode achar a tela destravada;
**H3** com a digital ligada, outro programa da mesma conta talvez peça assinatura: avaliar antes de ativar.

### Na Universidade e nos apps: só apontado, para o Codex na 011

Nenhum crítico ou alto. A1 (médio): o app pode se atualizar sem pedir toque (`Atualizador.java:180`). A2 (baixo): o Android pede um
conjunto grande de permissões. A3 (observação): os testes Android da 009 nunca rodaram. U1 (baixo): o cartão da M01.U03 depende da
posição do texto na aula. Detalhes e reprodução em [`PROMPT-CODEX.md`](PROMPT-CODEX.md).

## A atualização: entender o pedido comum com menos trabalho manual

Plano, critério e estimativa escritos antes em [`PLANO.md`](PLANO.md). Regras fixas, no PC, sem modelo e sem internet; o que não
combina com nenhuma segue para o modelo, como antes. Lista completa em `docs/linguagem_comum.md`.

- `pedido_comum.py`: mais jeitos de falar para os comandos que só leem, "abra o X" pela barra de tarefas, "abra X e faça Y" como
  tarefa de tela, aviso do que ele não faz e dica na janela.
- `proposta_comando.py`: "procura no Google" e "na Wikipédia" viram a pergunta de s/n de sempre.
- `tarefa_tela.py`: sem janela escolhida, pede o clique nela; CPF ou chave no pedido é recusado; se o programa citado não está
  na barra, para e avisa em vez de seguir na janela de outro.
- `janela.py`, `voz.py`, `main.py`: dica antes de enviar, frase de tela vira comando no campo, dado pessoal fora da voz alta.

Portão, frase de confirmação, listas de bloqueio e auditoria não foram afrouxados.

**Trabalho manual**, exemplo "abra o Bloco de Notas e escreva lista de compras": antes, abrir o programa à mão, digitar
`agir janela`, clicar nele e digitar `agir tarefa escreva lista de compras`; agora, a frase e 2 Enter. Os sins continuam.
Um custo: um pedido de tela em frase comum agora pede um Enter a mais que na 009, que executava direto, contra a regra escrita.

## Revisão independente da 010

Um subagente Claude Opus só de leitura, uma vez, sem segunda rodada: **0 crítico, 1 alto, 5 médios, 5 baixos**. As correções têm
teste de regressão, mas não passaram por uma segunda revisão.

| Gravidade | O que achou | Correção |
|---|---|---|
| **Alto** | Chamado de longe, "o que você sabe sobre mim?" lia dados seus em voz alta. | O que decide é o comando que a frase vira. |
| Médio | "Repita" chamado lia a resposta pessoal pedida antes pelo botão. | Guardado como pessoal sempre. |
| Médio | "Tocar música ajuda a estudar?" e parecidos viravam aviso ou ação. | Exigem o complemento certo. |
| Médio | "Abra X e faça Y" sem X na barra seguia na janela de outro programa. | Para e avisa. |
| Médio | Frase ditada, trazida pela seta e corrigida, contava como digitada. | Continua marcada como falada. |
| Médio | A regra escrita diz tela só por comando; a frase comum executava. | A frase só prepara o comando. |
| Baixo | Win+L não esquecia o "enviar"; CPF no pedido ia à IA; substantivo virava pesquisa; "pesquisar X na wikipédia" mudava de destino; faltavam testes. | Corrigidos, com testes. |

## Testes

Comandos no Windows: `python -m unittest discover -s tests -t . -v`, `ferramentas\conferir-tudo.ps1 -SoAmbiente` e
`ferramentas\conferir-tudo.ps1`.

Conferidor completo no conjunto final (Windows, Python 3.14.8, Node 26.15.1, Chromium de teste, uma suíte por vez, RAM livre
0,7 GB): **tudo passou**, com build, espelho, barreira de vazamento e auditoria R1–R5.

| Suíte | 009 | 010 | Passaram | Pulados | Falhas |
|---|---:|---:|---:|---:|---:|
| QUANTUM | 4183 | 4260 | 4250 | 10 | 0 |
| TEIA | 506 | 506 | 500 | 6 | 0 |
| Universidade | 239 | 239 | 239 | 0 | 0 |
| Ponte | 82 | 82 | 82 | 0 | 0 |
| Total | 5010 | 5087 | 5071 | 16 | 0 |

Antes, a suíte do QUANTUM sozinha também passou (4260, 11 pulados). Numa rodada anterior, um teste de tempo e dois de
geometria da janela falharam com o PC carregado e passaram sozinhos; nas duas execuções finais não falharam. O código de saída
2 do processo foi só o último comando interno; o resumo do conferidor é "Tudo o que rodou passou".

Testes que mudaram de expectativa, e por quê (nenhum critério afrouxado):

- `test_memoria_conversacional`: a frase "O que você sabe sobre mim?" agora responde no PC, sem modelo. Os três testes usam outra
  frase para continuar provando o filtro da nuvem, e um teste novo prova que nada vai ao modelo.
- `test_teia_sugestao`: mesma coisa com "Mostra o seu status". A TEIA não foi desenvolvida, só a ligação continua testada.
- `test_fichas` e a transcrição de referência: os comandos `agir programas` e `agir programa` entraram na lista (v1.8). Restaurei a
  cópia antiga `transcricao_v1.52.0-r2.txt`, que o PR 32 tinha editado.
- `test_rodada010`: o critério fixado antes passou inteiro (um valor foi ajustado durante a implementação, registrado em `PLANO.md`);
  as frases da revisão ficam num conjunto separado.

**Previsto x real** (julgamento, 1 caso parecido no histórico): regras passarem no critério sem afrouxar o portão, 85% a 95%:
passaram, mas a revisão achou enganos fora do critério, corrigidos. Reconhecer melhor seus pedidos reais, 40% a 70%, e abrir
programas funcionar no seu PC sem ajuste, 45% a 65%: **não medidos** (sem exemplos reais e sem teste no seu PC).

## Doze frentes

| Frente | Antes (009) | Agora e evidência | Limite e próximo passo |
|---|---|---|---|
| Autonomia | Não abria programa; tela pedia `agir janela` antes | Abre pela barra e pede o clique sozinho (`test_tela_etapa5`, `test_linguagem_comum`) | Não testado no PC. Exemplos reais. |
| Velocidade | Sem medida | Frases novas respondidas por regra, sem modelo | Não medida. |
| Inteligência | Poucas frases; 2 enganos de classe média | Muito mais jeitos; critério fixo 100% e conjunto da revisão | Regra acerta o previsto. Colher falhas reais. |
| Disco e RAM | Sem mudança pedida | Nenhuma dependência, modelo ou gravação nova | Estável. |
| Funções e ferramentas | 1 janela escolhida à mão | Abrir e trocar de programa | Teste no PC. |
| Teclado e mouse | Comando e clique manuais | Frase + Enter (+ Enter para tela) | Medir no uso real. |
| Programação | Sem mudança | Sem mudança | Fora do recorte. |
| Segurança | 2 altos abertos na voz | Fechados, mais 1 alto da revisão; CPF fora do pedido à IA | H1 a H3 e auditoria "digitado" abertos. |
| TEIA | Ponteiro em 1 de 6 | Sem mudança (frente do Gemini) | Ver abaixo. |
| Universidade | 1.6 | Sem mudança (frente do Codex) | U1 na 011. |
| Interface | Sem exemplos na janela | Linha "entendi assim" e saudação com exemplos (imagens) | Ver no seu monitor. |
| Integração entre aparelhos | Pedido do celular podia clicar no PC | PC recusa pedido de tela vindo do celular | App avisar antes de enviar (011). |

## Para a frente do Gemini (anotado, sem execução)

O prompt da 009 pedia ampliar os casos da comparação de modelos (`docs/rodadas/009-codex/MODELOS.md`): mais pares no mesmo
conjunto (Gemma 3 1B IT no GSM8K, Gemma 4 E2B e 31B no MMLU Pro, GPT-OSS 120B no MMMLU em português) e um lote reservado novo
(o atual deu 11/12, com 1 resposta indevida). Nenhum modelo real foi executado e nada da TEIA foi treinado.

## Como testar e voltar atrás

Nada foi instalado. Depois da sua aprovação (ou numa cópia paralela, que o agente prepara se você pedir), experimente:
"que horas são?", "abra o Bloco de Notas", "como está o meu computador?", "o que tem na tela?" (deve aparecer `tela` no campo),
"clique em Arquivo" (Enter e ele pede o clique na janela) e "aumente o volume" (deve avisar que não faz).
Para voltar atrás, a versão instalada continua como estava e o ramo da 009 está preservado.

## Riscos

- As regras reconhecem o que foi previsto; sua fala real pode ser outra.
- Abrir programas depende dos nomes na sua barra de tarefas, ainda não testados.
- Mudam arquivos que governam o sistema (`PROJETO.md` e regra da etapa 5 vindas do PR 32, `docs/regras/rodadas.md`, código
  de voz, tela e portão de entrada). A junção exige a sua frase.
- A proteção de "dado pessoal não é lido" é por regras: uma pergunta que não mostre ser sobre você ainda pode ser lida.

## O que ainda depende exclusivamente do Flavio

- Testar no PC os pedidos comuns e a abertura de programas; se aprovar, rodar o verificador e digitar a frase do commit final.
- **Mandar exemplos reais** de pedidos que falharam (a frase, o que esperava e o que aconteceu; sem nomes, senhas ou endereços).
- Decidir se a frase comum pode olhar ou mexer na tela direto, sem o segundo Enter (mudança de regra do `PROJETO.md`).
- Testar com microfone e Win+L (inclusive H1 e H2).
- Decidir se o "Chamar pela voz" volta ligado ao abrir (a 009 tirou) e se o "enviar" falado fica com 60 s ou passa a exigir o
  clique fora do modo local.
- A digital (Windows Hello) continua desligada; só ativar depois de avaliar H3.
- No celular: quem assina o app e se ele pode se atualizar sem pedir toque (achado A1).
- Voltar o repositório a **privado** por volta de 01/01/2027.
- As pendências antigas (medições, tarefa 7, aula M03.U08, publicação, ponte, decisões de parada) continuam como estavam.

## Próxima prioridade

011, do Codex: corrigir A1, A2, A3 e U1, auditar a 010 e avançar a Universidade ou o app. Na 012, o Claude volta ao QUANTUM do
PC com os exemplos reais, se houver.
