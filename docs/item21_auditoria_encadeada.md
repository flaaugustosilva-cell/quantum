# Item 21 — Auditoria encadeada (desenho, sem código)

Desenho de 22/12/2026, sobre `ae28234`. **O código está na lista de parada:** muda o `autorizacao.py`. Só começa com
o "sim" do Flavio.

## O que já existe

- **A auditoria do guardião já é encadeada** (`guardiao/auditoria.py`, 02.3): cada linha leva o SHA-256 da anterior.
- **A auditoria do portão não é.** `dados/quantum_auditoria.jsonl` guarda quase tudo o que o agente faz (pesquisas,
  `ler`, envios à nuvem, `tela`, `agir`) e pode ser editada sem deixar sinal (achado M9 da auditoria de marco nº 2).
- **O comando `conferir auditoria` não existe**, embora o passo 8 do `docs/roteiro_p9_windows.md` peça para usá-lo. A
  função que lê a do guardião está pronta e sem uso (`conferir_somente_leitura`; achado M6).
- **Uma aprovação não fica registrada.** Hoje há `proposta` e `resultado`. Se o programa cair entre os dois, não dá para
  saber se o Flavio disse sim.

## O que muda para o Flavio

```
conferir auditoria

Registro do QUANTUM: 1.240 linhas. Protegidas desde 05/01/2027 (linha 911). Nenhuma alteração encontrada.
Registro do guardião: 212 linhas. Nenhuma alteração encontrada.
Isto mostra se alguém mexeu no registro. Não prova que o registro está completo.
```

Etapa: verificar. Autonomia: observação.

## Estimativa

- **Chance: 80% a 90%** para o encadeamento e o comando (o backlog dizia 75% a 85%; o protótipo sobe a faixa).
- **Impacto: médio**, habilidade 10. Descobre alteração; não a impede.
- Há um caso bem parecido no projeto, o do guardião. Julgamento calibrado, não estatística.

## Decisões

O Flavio decide se o código começa. Dentro dele, estas são as opções recomendadas:

- **D1. Mesmo arquivo, um campo a mais.** Cada linha nova ganha `anterior`, o SHA-256 da linha que está antes dela no
  arquivo. Nada antigo é reescrito.
- **D2. Marco inicial.** Num arquivo que já tem linhas, a primeira gravação nova acrescenta antes uma linha
  `inicio_cadeia` com o SHA-256 e o tamanho de tudo o que havia. Assim o histórico antigo também passa a ser conferível
  daí em diante. Num arquivo vazio, começa em 64 zeros, como no guardião.
- **D3. Sem trava entre processos.** O QUANTUM e o guardião sem conta isolada podem gravar no mesmo arquivo ao mesmo
  tempo. Se dois lerem a mesma última linha, a cadeia se divide em duas pontas. O conferidor aceita isso como
  "gravação simultânea" quando o `anterior` existe entre as 50 linhas de cima, e mostra quantas foram. Uma trava de
  arquivo do Windows evitaria a divisão, mas o CI roda só em Linux e uma falha dela pararia o portão. Entre fios do
  mesmo programa há uma trava comum, porque o freio grava de outro fio.
- **D4. Evento "aprovada", gravado antes de executar:** `{"evento":"decisao","decisao":"aprovada"}`, com o hash da ação e
  a origem da resposta. **Se não conseguir gravar, não executa** e a aprovação é descartada. O `desfazer` ganha
  `reversao_aprovada`. A origem "delegação" (achado B5) fica com a tarefa 22c.
- **D5. Linha cortada por queda não é apagada.** A próxima gravação fecha a linha e continua a cadeia a partir dela. O
  conferidor mostra "1 linha incompleta". O código continua sem mover, copiar nem apagar nada em `dados/`.
- **D6. O conferidor é um módulo à parte**, `conferir_auditoria.py`, só leitura. O portão ganha só a gravação.
- **D7. O encadeamento fica dentro do `autorizacao.py`.** O script do guardião isolado copia uma lista fechada de 5
  arquivos; um módulo novo importado pelo portão quebraria o guardião até alguém mudar o script.

- **D8. `conferir auditoria` é reconhecido antes de `conferir arquivo`** no `main.py` (hoje a palavra `conferir` já é de
  comando local), para nunca virar nome de arquivo nem ir a modelo.

## O que isto prova e o que não prova

| Alteração no arquivo | Descobre? |
|---|---|
| Editar, apagar ou inserir uma linha no meio | sim |
| Mexer no histórico anterior à tarefa 21 | sim, se for depois do marco inicial |
| Apagar as últimas linhas | **não**, só com a fase 2 |
| Refazer o arquivo inteiro, recalculando os hashes | **não**, só com a fase 2 |
| O próprio agente não registrar algo | não (limite R1) |

O hash não usa segredo: quem pode gravar no arquivo pode refazer a conta. Dizer isso na tela faz parte da entrega.

**Fase 2 (21b): âncora no guardião.** A cada pedido de aprovação, o agente manda também o hash da última linha dele, e o
guardião grava esse hash na própria auditoria, que a conta do Flavio só lê. O conferidor procura cada âncora no arquivo do
agente: se sumiu, o fim foi cortado ou tudo foi refeito. Fica protegido até a última aprovação. Muda o protocolo
(`qg/2` para `qg/3`) e pede rodar de novo a preparação da conta isolada. Fazer com a 22c, que já exige isso.

## Protótipo (descartável, fora do repositório, Linux e Python 3.14)

| O quê | Resultado |
|---|---|
| Gravar uma linha | 15 µs, contra 8 µs hoje; igual num arquivo de 70 MB |
| Conferir 200 mil linhas (70 MB) | 0,6 s |
| Editar ou apagar a linha 500 de 1.000 | descoberto, com o número da linha |
| Apagar as 10 últimas | não descoberto, como esperado |
| Apagar, uma por vez, cada linha do meio de um arquivo de 600 | 599 de 599 descobertas |
| 2 processos sem trava, sem pausa (2.000 linhas) | 0 falso alarme, 597 divisões aceitas |
| 2 processos sem trava, com pausa de 10 ms (600 linhas) | 0 falso alarme, 0 divisão |

**Suíte com o portão modificado:** de 3.441 testes, falham 6 com a cadeia e mais 5 com o evento "aprovada". Todos
conferem o formato exato ou a identidade do arquivo; nenhum mostra erro de comportamento:

- hash do manifesto; hash do `autorizacao.py` em `test_t30f2_aprovacao` e em `test_t32_sempre_disponivel`;
- lista de imports e modo de abertura do arquivo, em `test_t12_autorizacao`;
- transcrição de referência (34 cenários): declarar a mudança. O gravador deve retirar `anterior`, que muda a cada vez;
- com o evento: `test_item11b2_ligacao`, `test_item11b_portao_v2` (2) e `test_p3_envios_nuvem_auditoria` (2).

O protótipo da suíte usou trava de arquivo; a versão sem trava, recomendada na D3, foi medida à parte.
Falta conferir no Windows: gravação simultânea de dois processos e o tempo com antivírus.

## Arquivos

| Arquivo | Mudança | Governa? |
|---|---|---|
| `autorizacao.py` | uma função de gravação usada nos 2 pontos que gravam hoje (`_auditar` e `auditar_envio_nuvem`); evento "aprovada" | sim |
| `conferir_auditoria.py` | novo, só leitura | proposto: sim |
| `main.py`, `comandos.py` | comando e ajuda; ferramenta de risco `leitura`, sem argumentos | `main.py`: sim |
| testes acima e `tests/test_item21_cadeia.py` | ajustes declarados e testes novos | parte |
| `PROJETO.md`, `docs/regras/governa-o-sistema.md`, `docs/regras/gravacoes-em-disco.md` | regra da cadeia | sim |

`auditoria_codigo.py` precisa aceitar o módulo novo como leitor. A lista de gravações (R4) não cresce.

## Riscos

| Risco | Como fica fechado |
|---|---|
| **Um erro na gravação para o QUANTUM**, porque sem auditoria nada executa | é o certo, mas pede cuidado: a leitura da última linha trata arquivo vazio, linha enorme, linha cortada e arquivo ausente, um teste para cada |
| Alarme falso assustar o Flavio | divisão e linha cortada têm texto próprio; "alteração" só quando a linha de cima não existe |
| Conferidor mostrar dado pessoal | mostra só números de linha, datas e contagens; nunca argumentos, consultas nem links |
| Versão antiga gravar depois da nova | linha sem `anterior` depois do marco é avisada; o guardião isolado precisa ser atualizado junto |
| Flavio apagar o registro por privacidade | a cadeia recomeça; a tela diz "registro novo desde…", sem acusar |

## Testes previstos

1. Cada linha aponta para a anterior; editar, apagar, inserir e trocar a ordem são descobertos, com o número da linha.
2. Marco inicial: o arquivo antigo fica igual, byte a byte; mexer nele depois é descoberto.
3. Arquivo vazio, ausente, com linha cortada, com linha de 100 KB, com acento e com `\r\n`.
4. Dois processos e dois fios gravando: nenhum falso alarme.
5. "Aprovada" vem depois da proposta e antes do resultado; sem conseguir gravá-la, a ferramenta **não** roda e a
   aprovação não pode ser reutilizada; recusa não gera o evento.
6. O conferidor não grava, não cria arquivo e não mostra um texto-sentinela posto nos argumentos.
7. O portão continua sem importar modelo, rede ou ferramenta.
8. `conferir auditoria` com o guardião ausente mostra o registro do QUANTUM e diz o que faltou.

## Critério de pronto (fixado antes do código)

1. Testes acima e suíte inteira passando; no máximo 1 revisão independente, sem achado crítico ou alto em aberto.
2. No PC: 20 ações normais, `conferir auditoria` sem alarme; o Flavio troca uma letra **numa cópia** do arquivo e o
   conferidor, apontado para a cópia num teste, mostra a linha.
3. Gravar uma linha leva menos de 5 ms no PC, na mediana de 100.
4. No máximo 3 tentativas; o critério não muda depois de medir.

## Pergunta para o Flavio, quando chegar a vez

"Posso mudar o portão para que cada linha do registro aponte para a anterior e cada aprovação fique anotada?"
Recomendação: **sim**. O portão não ganha poder novo e nenhuma pergunta de aprovação desaparece.

Código: Sonnet médio. Desenho da fase 2 e revisão: Opus alto. Ordem: fase 1 depois da unificação; fase 2 com a 22c.
