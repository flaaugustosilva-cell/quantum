# Auditoria de marco nº 2 (tarefa 22)

Data: 22/12/2026. Estado auditado: `claude/repositorio-unico` em `ae28234`. Só leitura: nenhum código mudou.
Quem auditou: Claude (Opus), uma rodada, na nuvem. O PC estava desligado e nada em `dados/`, `biblioteca/`,
`notas/` ou `.env` foi lido. Esta auditoria não passou por revisor independente.

**Pergunta.** O que passou a agir no PC desde 24/10 (guardião, delegação, `tela`, `agir`, fila do celular) está
protegido o bastante para o QUANTUM ganhar outra ferramenta que altera o sistema?

**Veredito.** Ainda não. Nenhum achado crítico: não encontrei caminho, no código atual, em que uma ação rode sem o
portão. Há 1 achado alto (latente, falta confirmar no Windows), 9 médios e 7 baixos. Antes de uma ferramenta nova
que altere o sistema, resolver M1 a M8 e decidir o que fazer com o A1. O `agir` pode continuar em uso
com três cuidados: não escolher VS Code, terminal, a janela do guardião nem gerenciador de senhas; deixar a janela
escolhida na frente e parada; e cancelar com Esc.

## 1. Como foi feito

- Leitura inteira de `autorizacao.py`, `porta_acao.py`, `porta_guardiao.py`, `guardiao/`, `iniciar_guardiao.py`,
  `agir_tela.py`, `entrada_tela.py`, `observar_tela.py`, `fila_celular.py`, `ponte/worker.js` e dos scripts da conta
  isolada; leitura por trechos de `main.py`, `janela.py`, `notas.py` e `ferramentas/conta_pc.py`.
- Suíte do QUANTUM no contêiner (Python 3.13): 3.441 testes, OK, 24 pulados. Ponte: 62 testes, OK. O CI de `ae28234`
  (Python 3.14) está verde.
- Os achados marcados **reproduzido** foram provocados fora do repositório com as classes reais, tela e teclado
  falsos e pastas temporárias. Os outros vêm da leitura do código.

**Escala.** Alta: uma proteção prometida pode ser vencida e uma ação rodar sem o Flavio. Média: resolver antes da próxima
ferramenta que altera o sistema. Baixa: registrar e fazer quando der.

## 2. Caminhos de ação conferidos

| Caminho | Quem executa | Portão | Teste | Reversão |
|---|---|---|---|---|
| `criar nota` | guardião | `sim`, ou delegação do Flavio | `test_t29_notas`, `test_022e`, `test_024` | `desfazer`, só até o guardião reiniciar (M7) |
| `desfazer` | guardião | `sim`; nunca delegável | `test_t29_notas`, `test_item11b_portao_v2` | não se aplica |
| `agir janela` | agente | `leitura`: executa e registra, sem pergunta | `test_p12` | `agir fim` |
| `agir` (captura) | agente | `s`/`sim` no guardião | `test_p10`, `test_p12` | não há: o que saiu não volta |
| `agir` (clique, texto, tecla) | agente | frase inteira a cada ação; nunca delegável | `test_p12` | não há; declarado irreversível |
| `tela` | agente | `s`/`sim` no guardião | `test_p10` | não há |
| `fila` | agente | `sim` por pedido, e depois o portão da ação gerada | `test_p11`, `fila.test.js` | a da ação gerada |
| Envios à nuvem e leituras externas | agente | `s`/`sim` ou frase | `test_item11b2`, `test_p3`, `test_021` | não há |
| Freio | os dois | vale na hora para ações novas | `test_022e`, `test_022d` | reiniciar |

## 3. O que está certo

- A aprovação vale para a ação exata, uma vez. O risco que vale é o do registro. Sem auditoria nada começa.
- Sem guardião, tudo que pede aprovação é recusado; não há volta automática para a porta antiga.
- Um pedido já recebido nunca é repetido, nem depois de reiniciar. Queda no meio vira "resultado indeterminado".
- O canal aceita só JSON com campos fechados, confere sessão e contador e, na versão isolada, o dono e o processo.
- A delegação cobre só `criar_nota`, com prazo e teto, falha fechada e não alcança `tela`, `agir` nem `desfazer`.
- `agir`, `tela` e `fila` não podem vir do celular. Os pedidos do celular chegam cifrados e a ponte não os lê.
- A ponte exige aparelho autorizado e assinatura sobre o corpo, com hora e nonce; não registra conteúdo.
- A imagem da tela não vai ao disco e é descartada depois do envio, da recusa ou do erro.

## 4. Achados

### Alto

**A1. A aprovação no guardião pode ser digitada por um programa (latente; confirmar no Windows).**
`ferramentas/guardiao-isolado.cmd:4` abre o guardião com outra conta, mas na mesma área de trabalho do Flavio. A
conta separada protege arquivos e canal; não protege o teclado. Pelo que se conhece do Windows, a barreira contra
teclas simuladas compara o nível de integridade, e os dois processos devem ter o mesmo. Um programa malicioso rodando
na conta do Flavio poderia trazer a janela do guardião à frente e digitar `sim`, a frase ou `delegar`.
`docs/etapa02_2_guardiao.md` (seção 4) promete que, na 02.3, código malicioso no agente não forja aprovação.
O uso normal do QUANTUM não faz isso: `entrada_tela.py` só digita dentro de uma ação já aprovada.
*Correção:* desenho próprio de uma aprovação fora do alcance do teclado da sessão (por exemplo, confirmar as ações
irreversíveis no celular). Até lá, corrigir a promessa no documento. Está na lista de parada.

### Médios

**M1. O freio não interrompe um `agir` que já começou (reproduzido).** `agir_tela.py:186-239` confere Esc e janela,
mas nunca o freio. Com o freio dado na 3ª letra, as 50 foram digitadas; dado na espera de 3 s, o clique saiu.
`PROJETO.md` e o cabeçalho do módulo dizem que o freio cancela. Na prática, ir à janela do guardião ou clicar em
Parar tira a janela escolhida da frente, e isso interrompe a digitação. O risco real fica na espera de 3 s.
*Correção:* conferir o freio nos mesmos pontos em que se confere o Esc.

**M2. O clique pode cair em outro lugar se a janela se mover (reproduzido).** O ponto é calculado com a posição guardada
em `agir janela` (`agir_tela.py:305`, `133-138`). Na hora de clicar só se confere se o ponto ainda está dentro da janela
(`210-212`). Com a janela 100 px mais acima e à esquerda, o clique caiu 100 px longe do alvo aprovado.
*Correção:* reler a posição antes da captura e recusar o clique se ela mudou desde então.

**M3. O `agir` pode enviar o conteúdo de outra janela (reproduzido).** A captura recorta um retângulo da tela
(`observar_tela.py:51-52`) sem conferir quem está na frente. O que cobrir a janela escolhida vai junto, inclusive o
terminal onde o comando foi digitado. `HISTORICO.md` (P12c) diz que o resto da tela não sai do PC. O modelo
também pode propor um clique em algo que não é da janela escolhida.
*Correção:* só capturar com a janela escolhida em frente e repetir a conferência depois da captura.

**M4. "Terminais recusados" falha pelo título (reproduzido).** `agir_tela.py:43-44` e `81-83` decidem só pelo título. Passaram:
VS Code (que o Flavio usa como terminal), Git Bash, Ubuntu, `flavi@PC: ~`, um título provável da própria janela do
guardião, Bitwarden, KeePassXC e gov.br. Cada ação ainda exige a frase.
*Correção:* identificar o programa dono da janela, e não só o título; bloquear terminais, editores com terminal,
o guardião e gerenciadores de senha. Exige ampliar a lista fechada do `ctypes`.

**M5. Conceder e revogar delegação não fica registrado (reproduzido).** `iniciar_guardiao.py:170` liga os comandos sem
passar a auditoria. Depois de `delegar notas.criar 30 100` e `revogar tudo`, a auditoria do guardião só tinha
`guardiao_inicio`. O uso é registrado (`delegacao_usada`); a origem da permissão, não.
*Correção:* gravar `delegacao_concedida` antes de conceder (sem registro, não concede) e `delegacao_revogada`.

**M6. A auditoria adulterada é detectada, mas ninguém é avisado (reproduzido).** `guardiao/auditoria.py:266-271` guarda
o aviso numa lista que nenhum código de produção mostra. O comando `conferir auditoria`, pedido no passo 8 do
`docs/roteiro_p9_windows.md`, não existe no `main.py`. Apagar as últimas linhas do arquivo também não é detectado.
*Correção:* mostrar os avisos ao abrir o guardião, criar o comando e guardar à parte o último `seq` e hash.

**M7. O `desfazer` se perde quando o guardião reinicia (reproduzido).** O recibo fica no arquivo
(`iniciar_guardiao.py:138-148`), mas a lista e o `desfazer` usam só a memória (`118-125`). Depois do reinício: recibo no
arquivo, lista vazia, `recusada_sem_recibo`. A D9 foi aprovada para o `desfazer` sobreviver a uma queda.
Pesa mais com a delegação, que cria notas sem pergunta.
*Correção:* aceitar o recibo do arquivo do guardião isolado, com o mesmo `sim` e a conferência do SHA-256.

**M8. Arquivos que agem ou decidem estão fora do manifesto.** Faltam `observar_tela.py`, `fila_celular.py`,
`ferramentas/conta_pc.py`, `caminhos_dados.py`, `ferramentas/preparar-conta-guardiao.ps1`,
`ferramentas/guardiao-isolado.cmd` e os testes do guardião, da delegação, do P10 e do P11. O HISTORICO chama P10 e
P11 de "governados", mas mudar esses arquivos não pede a frase do Flavio.
*Correção:* incluí-los no manifesto e no `PROJETO.md`.

**M9. Quem age na tela ainda é o processo do agente (limite conhecido, R1).** O guardião só executa `criar_nota`; em
`agir`, `tela` e envios ele só pergunta (`porta_guardiao.py:51`, `430-443`). A trava `exigir_autorizacao` vive no mesmo
processo que ela protege. O registro dessas ações fica em `dados/quantum_auditoria.jsonl`, sem encadeamento e editável
pela conta do Flavio. *Correção:* tarefa 21 para o registro; levar a execução ao guardião exige desenho à parte.

### Baixos

| # | Achado | Onde |
|---|---|---|
| B1 | O título da janela vai à Groq dentro das instruções, mas não aparece no pedido de envio (reproduzido) | `agir_tela.py:309-314` |
| B2 | O `tela` captura antes de perguntar; o aviso "feche o que for privado antes" chega tarde. Recusar e repetir resolve | `observar_tela.py:134-140`, `175` |
| B3 | A data do pedido do celular vem da ponte, sem autenticação, e é impressa sem limpeza. A data autêntica já vem dentro do pedido cifrado (`em`) e é ignorada; um pedido antigo pode ser reapresentado como novo. O `sim` continua exigido | `fila_celular.py:158-167` |
| B4 | Pedido delegado inválido ou recusado também gasta o teto (reproduzido) | `iniciar_guardiao.py:112` |
| B5 | Aprovação por delegação sai como `origem_resposta: terminal` na auditoria do portão (reproduzido) | `autorizacao.py:531-532` |
| B6 | Recriar uma nota idêntica depois de desfazer não grava recibo, por código repetido; o guardião avisa (reproduzido) | `guardiao/auditoria.py:480-481` |
| B7 | `testes_minimos` é 3.199 e a suíte tem 3.441: 242 testes poderiam sumir sem alarme. `dacl.py:5` ainda se diz o único módulo com `ctypes` | `manifesto_governanca.json:4` |

## 5. O que só o Windows prova

O CI roda só em Linux. As chamadas reais ao Windows em `entrada_tela.py` e `guardiao/dacl.py` não são exercitadas lá.

1. **A1:** com o guardião aberto, um programa de teste da conta do Flavio consegue digitar nessa janela? Fazer com uma
   pergunta inofensiva.
2. **Atalho do guardião no início do Windows:** conferir se usa `runas /savecred`. Se usar, a senha fica
   guardada e qualquer programa da conta do Flavio pode abrir processos como `quantum-exec`. O arquivo do repositório não usa.
3. O título real da janela do guardião e se `agir janela` a aceita (M4).
4. A cópia em `C:\QuantumExec` é da versão atual? Ela só muda ao rodar de novo o `preparar-conta-guardiao.ps1`, e nada avisa.
5. `agir` com escala de 125% ou 150% e com dois monitores.
6. Os acessos negados do passo 6 do roteiro do P9, depois de cada atualização.

## 6. Correções propostas (tarefas separadas)

| Tarefa | Cobre | Depende do Flavio? |
|---|---|---|
| **22a** `agir` mais firme | M1, M2, M3, B1, B2 | frase do verificador; teste curto no PC |
| **22b** Reconhecer o programa da janela | M4 | sim: amplia o `ctypes`; teste no PC |
| **22c** Guardião que presta contas | M5, M6, B4, B5, B6 | frase do verificador; rodar de novo a preparação da conta |
| **22d** `desfazer` depois de reiniciar | M7 | frase do verificador; teste no PC |
| **22e** Manifesto completo | M8, B7 | frase do verificador |
| **22f** Fila com data autêntica | B3 | não |
| **22g** Aprovação fora do alcance do teclado | A1, M9 (com a 21) | sim: desenho e lista de parada |

Ordem sugerida: 22a, 22e, 22c, 22d, 22f, 22b, 22g. A 22a vem primeiro porque o `agir` já está em uso.

## 7. Texto para o histórico (entra pelo ramo de integração)

- **Auditoria de marco nº 2 (22/12/2026, só documentação)** — `docs/auditoria_marco_2.md`, sobre `ae28234`: 0 crítico,
  1 alto latente (a aprovação do guardião pode ser digitada por programa; confirmar no Windows), 9 médios, 7 baixos.
  Nascem as tarefas 22a a 22g; nenhuma ferramenta nova que altere o sistema antes de M1 a M8 e da decisão sobre o A1.
