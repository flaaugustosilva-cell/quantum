# Etapa 02.2: guardião independente (v0). Proposta técnica revisada (11/12/2026)

**Situação (17/12/2026):** a 02.1 está juntada. **D9 aprovada pelo Flavio em 17/12**: os recibos ficam na pasta do guardião, privados e protegidos, só com caminho, tamanho, SHA-256 e estado (sem conteúdo nem dado pessoal desnecessário). Faz parte da Entrega 3 (Autonomia Segura) de `docs/entregas.md`. Pacote 02.2a (protocolo) implementado no ramo `etapa02-2a-protocolo`; 02.2b (auditoria e recibos) no ramo `etapa02-2b-auditoria` e 02.2c (servidor) no `etapa02-2c-servidor`, empilhados.

- Ciclo: decidir, agir e verificar.
- Autonomia: nenhuma muda.
- Lista de parada: (c), canal local novo e novo local de gravação (auditoria do guardião); arquivos que governam o sistema.
- Relação com o objetivo ampliado: ver `docs/plano_etapa04_universidade_pessoal.md` e `docs/integracao_up_alternativas.md`.

**Provisório (diretriz de simplicidade):** a inicialização manual e a aprovação pelo terminal são soluções de desenvolvimento. O destino é uma interface gráfica simples, em linguagem natural, com poucas intervenções e o Flavio no controle (02.3 e etapa 04).

## 1. Decisões do Flavio (11/12/2026)

| # | Decisão | Condição registrada |
|---|---|---|
| D1 | Início manual (`python guardiao.py`) na v0 | Início automático com o Windows só será apresentado à parte, com autorização própria |
| D2 | Aprovação no terminal do guardião na v0 | Provisório; janela gráfica na 02.3 |
| D3 | O guardião executa o que altera o sistema; leituras usam bilhete | **Provisória:** as limitações de isolamento ficam explícitas (seção 4) e cada uma tem etapa e medida de solução (seção 5) |
| D4 | Um único cliente (o agente) | O protocolo já prevê `origem`; outros clientes só com desenho e autorização próprios |
| D5 | Auditoria própria do guardião | Preservar o histórico existente e permitir recuperação segura (seção 3.9) |
| D6 | Resultado indeterminado, sem repetição automática | Vale para o guardião e para o agente (contrato 2 da 02.1) |
| D7 | Revisão documental da T32 **só** para o canal local do guardião | As demais restrições da T32 continuam. Nenhuma outra comunicação ou serviço fica autorizado |
| D8 | `PortaLocal` só para testes e comparação de transcrição | O `main` nunca volta sozinho para ela |

## 2. Arquitetura revisada

```
AGENTE (processo do Flavio)                         GUARDIÃO (processo separado; v0: mesmo usuário)
 núcleo, modelos, memória                            portão (regras atuais), catálogo fechado,
 PortaGuardiao ──── pipe local, só bytes JSON ────►  auditoria própria, freio, aprovação no terminal
   (cliente)        autenticação mútua (authkey)     execução só do que altera o sistema
```

**Três tipos de autorização, separados (pedido do Flavio):**

| Tipo | Exemplo | Quem autoriza | Quem executa (v0) |
|---|---|---|---|
| **Leitura** (local) | `conferir arquivo`, percepção do sistema, `biblioteca` | guardião (bilhete) | agente |
| **Processamento** | modelo local sobre o que foi lido; `analisar` | guardião, quando o dado é protegido | agente |
| **Transmissão externa** | pesquisa, Plano B, verificação, `analisar nuvem` | guardião, com destino, `hash_conteudo` e modelo | agente, com bilhete de transmissão |
| **Alteração** | `criar_nota`, `desfazer` | guardião | **guardião** (catálogo fechado) |

Um bilhete de leitura **não** autoriza transmitir o que foi lido. Cada proposta declara os efeitos: `le`, `processa` (`local` ou `nuvem`) e `transmite` (destino ou `null`). O guardião decide sobre cada efeito.

## 3. Revisão complementar (os 12 pontos do Flavio)

### 3.1 Segurança e permissões do canal local no Windows

- O pipe vem da biblioteca padrão (`multiprocessing.connection`, `AF_PIPE`). Conferi no código do Python:
  - a primeira instância é criada com `FILE_FLAG_FIRST_PIPE_INSTANCE`. Se outro programa já tiver criado um pipe com o mesmo nome (pipe sequestrado), o guardião **falha ao iniciar** e avisa, em vez de dividir o nome;
  - o descritor de segurança é `NULL`, ou seja, o **DACL padrão**. Ele dá controle total ao LocalSystem, aos administradores e ao dono, e leitura a "Todos" e ao anônimo ([Microsoft](https://learn.microsoft.com/en-ie/Windows/Win32/ipc/named-pipe-security-and-access-rights));
  - não há `PIPE_REJECT_REMOTE_CLIENTS`.
- Medidas na v0:
  - nome do pipe com o nome do usuário;
  - autenticação mútua (3.2) antes de qualquer mensagem;
  - limite de tamanho;
  - só bytes JSON;
  - recusa de quem falhar na autenticação, com linha na auditoria.
- Na 02.3:
  - DACL explícito (só a conta do agente conecta e só a do guardião cria instâncias);
  - `PIPE_REJECT_REMOTE_CLIENTS`.

  Isso exige `ctypes` ou chamada nativa equivalente, o que é uma **decisão sua na 02.3**, porque a T32 D3 hoje proíbe `ctypes`.

### 3.2 Limitações do authkey

- O que ele faz: um desafio HMAC-SHA256 **nos dois sentidos** na conexão. O `Client` responde e desafia, e o `Listener` desafia e responde (conferido no código). Um programa sem a chave não conversa com o guardião, e o agente não conversa com um guardião falso.
- O que ele **não** faz:
  1. não protege contra quem lê o arquivo da chave: na v0, o próprio usuário, inclusive o agente;
  2. não autentica cada mensagem depois do aperto de mão (só a conexão);
  3. não cifra nada: o pipe é local e o conteúdo vai em claro na memória;
  4. não prova que *o Flavio* aprovou: isso vem da aprovação no terminal do guardião.
- Tratamento:
  - chave nova a cada início do guardião, com 32 bytes de `secrets`;
  - arquivo da chave fora de `dados/`;
  - `sessao` aleatória e `contador` (3.5) em cada mensagem;
  - ACL da chave na 02.3;
  - opção de HMAC por mensagem na 02.3, se o isolamento pedir.

### 3.3 Validação estrita das mensagens

- Cada `tipo` tem uma lista fechada de campos, com tipo, tamanho máximo e valores permitidos. Campo a mais, campo faltando ou tipo errado leva a `erro: mensagem_invalida`, e nada é executado.
- Diferente do contrato `quantum-up`, aqui campo desconhecido é **recusado**, porque os dois lados são do mesmo repositório e da mesma versão.
- `ferramenta` precisa estar no catálogo do guardião, e os argumentos passam pelas validações atuais do portão (`problema_na_definicao`, limites de tamanho e caracteres).
- Tamanho máximo de mensagem: 256 KiB (`recv_bytes(maxlength)`). Acima disso, a conexão é encerrada e auditada.

### 3.4 Formato seguro (sem desserializar objetos)

- `Connection.recv()` e `send()` usam **pickle** (confirmado no código do Python: `_ForkingPickler.loads`). Pickle de origem não confiável pode executar código.
- Regra: o guardião e o cliente usam **só** `send_bytes` e `recv_bytes` com `json.loads` (texto UTF-8, `parse_constant` recusando `NaN` e `Infinity`). Um teste por AST proíbe `.recv(`, `.send(`, `pickle`, `marshal` e `ConnectionWrapper` nos módulos do guardião e da `PortaGuardiao`.

### 3.5 Reutilização de aprovações

Cinco camadas:

1. A aprovação continua presa ao `hash_acao` (ferramenta mais argumentos, inclusive `hash_conteudo` e `modelo`) e é **consumida uma vez**, como hoje.
2. `sessao` aleatória por conexão: nada aprovado numa conexão vale em outra.
3. `contador` estritamente crescente por sessão: mensagem repetida ou fora de ordem é recusada.
4. **Bilhetes** de leitura e transmissão: uso único, validade curta (padrão de 120 s), presos ao hash e à sessão.
5. Freio ou reinício do guardião invalidam todas as aprovações e bilhetes pendentes.

### 3.6 Desconexões

| Quando cai | O que acontece |
|---|---|
| Antes da aprovação | A proposta é cancelada (`cancelada_desconexao` na auditoria); o prompt do guardião é retirado |
| Durante a pergunta `s/n` no guardião | A resposta digitada depois é ignorada; registra `cancelada_desconexao` |
| Durante uma execução no guardião | O guardião **termina** a ação (as do catálogo são curtas e atômicas), audita e guarda o resultado pelo `id`. Se o agente reconectar e perguntar pelo `id`, recebe o resultado. **Nunca executa de novo** |
| Do lado do agente | Tempo esgotado ou fim do pipe: `resultado_indeterminado` (contrato 2), sem nova tentativa; a tela diz para conferir |

### 3.7 Falha do guardião durante uma execução

- O guardião grava `inicio_execucao` (com `fsync`) **antes** de executar e `resultado` depois.
- Ao reiniciar, procura `inicio_execucao` sem `resultado`. Para cada um, mostra no terminal do guardião "execução sem desfecho: <ferramenta>, <código>; confira" e grava `desfecho_desconhecido`. Nunca repete.
- Recibos do `desfazer`: hoje ficam só na memória e se perdem se o guardião cair. **D9 (aprovada pelo Flavio em 17/12/2026):** gravar os recibos na pasta do guardião para o `desfazer` continuar possível depois de uma queda. É mais um local de gravação, só do guardião, sem conteúdo da nota: caminho, tamanho e SHA-256.

### 3.8 Interrupção de operações em andamento

- O `parar` tem prioridade. O servidor atende o freio num fio próprio, que não espera a pergunta `s/n` terminar. Com o freio:
  - toda pergunta pendente vira `negada`;
  - todo bilhete é anulado;
  - novas propostas são recusadas até reiniciar.
- No terminal do guardião, digitar `parar` aciona o mesmo freio, mesmo com o agente travado.
- Ctrl+C no guardião durante a pergunta vale como `negada`. Durante uma execução, a ação é auditada como `interrompida` e o resultado fica `indeterminado`.
- As leituras e transmissões executadas pelo agente continuam interrompíveis pelo Ctrl+C do agente, como hoje. O bilhete correspondente é invalidado.
- Meta: freio efetivo em **menos de 1 s** (teste).

### 3.9 Integridade e recuperação da auditoria

- **Arquivo novo** na pasta do guardião: JSONL só de acréscimo, `fsync` a cada linha, campo `seq` sequencial (um buraco ou repetição é detectado).
- **Histórico preservado (ajustado na 02.2b, 19/12/2026):** o guardião **só lê** `dados/quantum_auditoria.jsonl` e grava o SHA-256 e o tamanho na auditoria nova (evento `historico_anterior`, uma vez). A cópia prevista antes foi trocada por essa âncora, mais restritiva, porque a regra de gravações diz que o código nunca copia `dados/` e a cópia duplicaria consultas em texto claro. O original não é apagado nem alterado.
- **Recuperação:**
  - se a última linha estiver cortada (queda no meio da gravação), ela vai para `quarentena_<data>.jsonl` com cópia conferida e uma linha `recuperacao` é acrescentada;
  - se houver `seq` fora de ordem, o guardião avisa e **não** apaga nada.
- O comando `conferir auditoria` (leitura) mostra `seq`, buracos e quarentenas.
- **Limite na v0:** o mesmo usuário pode editar o arquivo. O encadeamento por hash e a ACL ficam para a 02.3 (tarefa 21).

### 3.10 Separação entre leitura, processamento e transmissão

Ver a tabela da seção 2. Na v0, a garantia de que um dado lido com bilhete de leitura não sai sem bilhete de transmissão depende do **código do agente**, com teste estrutural (R1). A garantia real vem com a 02.3, quando a saída de rede da conta do agente poderá ser controlada; isso precisa de estudo.

### 3.11 Windows 11 Home e PowerShell 5.1

- Named pipes, `multiprocessing.connection`, `secrets`, `json` e `os.fsync` funcionam no Windows 11 Home e no Python 3.14. A v0 não usa política de grupo, serviço do Windows, Agendador nem registro.
- O guardião roda com `python guardiao.py` num segundo terminal (PowerShell 5.1 serve). O verificador continua igual e ganha a contagem dos testes do guardião.
- Na 02.3, contas locais no Home são criadas por Configurações ou por `net user`. Isso será apresentado à parte, como pede a sua diretriz.
- O teste real do `AF_PIPE` precisa ser feito no seu PC (o contêiner é Linux). Haverá um roteiro curto por entrega.

### 3.12 Memória e processamento (8 GB, sem GPU)

- O guardião não carrega modelo nem `httpx`/`ollama` e importa só a biblioteca padrão mais `autorizacao`, `notas` e os módulos do catálogo.
- Estimativa: **30 a 50 MB de RAM** e CPU perto de zero quando parado (espera bloqueada no pipe). A medir no seu PC.
- Critério: menos de 100 MB e menos de 1% de CPU parado.
- O agente não muda de peso. Cada proposta custa um ida e volta no pipe, desprezível perto do tempo do modelo.

## 4. Garantias: o que a 02.2 entrega e o que depende da 02.3

| Garantia | 02.2 (mesmo usuário) | 02.3 (outra conta) |
|---|---|---|
| Decisão, aprovação, freio e auditoria fora do **processo** do agente | **Sim** | Sim |
| Um bug ou dependência no agente não troca a resposta da aprovação | **Sim**, porque a pergunta está em outro processo | Sim |
| Código **malicioso** no agente não forja aprovação | **Não**: o mesmo usuário lê a chave e pode iniciar um guardião falso antes do verdadeiro (este falha ao iniciar e avisa) | **Parcial** (corrigido em 22/12/2026, achado A1): a ACL protege a chave e o pipe, mas não a janela; um programa da conta do Flavio talvez consiga digitar nela. Ver `docs/item22g_aprovacao_fora_do_teclado.md` |
| Auditoria à prova de edição | **Não**: detecta buracos e cortes (`seq`), mas não impede edição | **Sim**, com encadeamento e ACL (tarefa 21) |
| Leitura ou transmissão só com bilhete | **Só por convenção e teste** | Parcial; controle de rede a estudar |
| Alteração do sistema só pelo guardião | **Sim** para o catálogo (o agente não tem mais o executor de `criar_nota`) | Sim, com ACL nas pastas |
| Proteção contra outros programas da máquina | **Sim** (authkey mútuo, primeira instância) | Sim, mais DACL e recusa de remotos |
| Sem repetição automática e com resultado indeterminado | **Sim** | Sim |

## 5. Riscos restantes e tratamento

| Risco | Gravidade | Tratamento | Quando |
|---|---|---|---|
| R1: mesmo usuário (chave legível, guardião falso) | Alta | Primeira instância e aviso na v0; conta separada, ACL e DACL | 02.3 |
| Leituras e transmissões ainda executadas pelo agente (D3) | Média | Bilhete, teste estrutural e auditoria do bilhete usado; estudar controle de saída de rede por conta | 02.3 (estudo) e 02.4 |
| Janela de aprovação de outra conta na sessão do Flavio | Alta para a 02.3 e a 04.x | Teste de viabilidade no PC do Flavio **antes** do desenho da 02.3 | Início da 02.3 |
| `ctypes` necessário para DACL | Média | Decisão do Flavio; alternativa: módulo nativo mínimo revisado | 02.3 |
| Perda de recibos se o guardião cair | Baixa | D9 (gravar recibos) | 02.2b |
| Dois terminais (pouca simplicidade) | Baixa e provisória | Janela gráfica do guardião | 02.3 |
| Teste do `AF_PIPE` só no Windows | Média | Roteiro curto e testes com `AF_UNIX` no contêiner | cada entrega |
| Pickle por engano | Alta se acontecer | Só `*_bytes` e JSON; teste por AST | 02.2a |

## 6. Pacotes pequenos e verificáveis

Cada pacote fica num ramo próprio, tem um critério de pronto definido antes, roda a suíte completa e compara a transcrição quando muda comportamento.

| Pacote | O que entrega | Pronto quando | Governado / revisão |
|---|---|---|---|
| **02.2-0** | Revisão documental da T32 (D7): permite **só** o pipe do guardião, e só o guardião escuta | Texto revisado; o resto da T32 igual; hash no manifesto | Sim / revisão independente |
| **02.2a** | `guardiao/protocolo.py`: mensagens, validação estrita, JSON só em bytes, limites. Sem rede e sem execução | Testes de mensagens válidas e inválidas; AST sem pickle; 100% puro | Sim / revisão |
| **02.2b** | `guardiao/auditoria.py`: JSONL com `seq` e `fsync`, importação do histórico com SHA-256, quarentena da linha cortada, recibos (D9) | Testes de queda simulada, linha cortada e `seq` com buraco; original intacto | Sim / revisão |
| **02.2c** | `guardiao/servidor.py`: listener, sessão, contador, desconexões, freio prioritário, resultado por `id`. Testado com `AF_UNIX` num fio | Testes de repetição, reconexão sem nova execução e freio em menos de 1 s | Sim / revisão |
| **02.2d** | `PortaGuardiao` (cliente, contrato 2) com tempo limite, que dá indeterminado e nunca repete | Testes do contrato 2 nas duas implementações | Sim / revisão |
| **02.2e** (feito) | Aprovação e freio no terminal do guardião; bilhetes de leitura e transmissão | Testes de bilhete único e com validade; aprovação fora do agente | Sim / revisão |
| **02.2f** (feito) | `main` passa a usar a `PortaGuardiao` sem fallback; transcrição comparada; roteiro Windows (`AF_PIPE`, RAM, freio) | Transcrição só com diferenças declaradas; roteiro aprovado por você | Sim / revisão; **merge só com o seu "pode juntar"** |

**02.2a feito (17/12/2026, ramo `etapa02-2a-protocolo`).** `guardiao/protocolo.py`: tipos `ola`, `propor` (com `efeitos` e `risco`), `desfazer` (código hexadecimal de 12 a 64), `consultar`, `recibos`, `freio`; respostas `pronto`, `resultado` (os mesmos campos do contrato 2, inclusive `verificacao`; `resultado` estruturado limitado), `lista_recibos` (só código e ferramenta, como `recibos_pendentes`), `erro` (lista fechada). Textos sem caracteres de controle, ANSI, bidi ou substitutos soltos, para o terminal de aprovação mostrar exatamente o que será aprovado. Revisão independente: 2 altos (formato do resultado e `verificacao`) e 4 médios corrigidos no mesmo ramo.
**02.2b feito (19/12/2026, ramo `etapa02-2b-auditoria`, empilhado sobre a 02.2a).** `guardiao/auditoria.py`: auditoria JSONL só de acréscimo (`seq`, `fsync` por linha, até 8 KB, tipo em formato fechado, trava entre fios); depois de qualquer falha de gravação a instância recusa tudo até ser reaberta, e a reabertura põe o pedaço em quarentena (nunca repete `seq`). Linha final cortada vai para `quarentena_<data>.jsonl` (cópia conferida antes de cortar) com uma linha `recuperacao`; quarentena sem registro (queda no meio) também ganha a linha; buracos, repetições e linhas inválidas são só avisados. `conferir_somente_leitura` serve ao comando de conferência sem mexer no arquivo. Histórico antigo só ancorado por hash (3.9). Recibos (D9): 6 campos, caminho igual à regra do `criar nota` (sem espaço, ponto ou nome reservado do Windows), reescrita atômica, falha fechada, limite de 500 tirando primeiro os inativos. Pasta fixa `dados_guardiao/` na pasta do programa. Regra de gravações ganhou o item (10). Teste novo `tests/test_022b_auditoria.py` (33). Revisão independente: 2 altos e 6 médios, corrigidos no ramo. Para a 02.2c: trava de instância única entre processos, lista fechada de chaves por tipo de evento, estender a R4 a `guardiao/`.
**02.2c feito (19/12/2026, ramo `etapa02-2c-servidor`, empilhado sobre a 02.2b).** `guardiao/servidor.py`: o pipe local (`AF_PIPE` com o nome do usuário no Windows; `AF_UNIX` fora dele) é criado ANTES de abrir a auditoria e trocar a chave, então um segundo guardião falha sem mexer no primeiro (instância única). Só `send_bytes`/`recv_bytes` (sem pickle); aperto de mão HMAC nos dois sentidos com prazo total de 5 s por conexão (quem fica calado perde a vaga; no máximo 4 ao mesmo tempo), chave nova de 32 bytes a cada início (`chave_guardiao`, 0o600); `ola` também com prazo; um agente por vez (o segundo recebe `ocupado`); sessão e contador conferidos nos dois sentidos, com sessão do guardião própria de cada conexão. `freio` é atendido no fio de leitura, nunca espera a execução: cancela a pergunta em curso, chama `ao_frear` e recusa propostas até reiniciar (teste: menos de 1 s); freio ou queda entre o pedido e o começo dá `recusada_freio` sem chamar o executor. Cada pedido tem `id`: `inicio_execucao` (com o hash do pedido, nunca os argumentos) antes, `resultado` depois; um `id` já recebido nunca é executado de novo, nem depois de reiniciar (os ids vêm da auditoria): volta o resultado guardado ou `resultado_indeterminado`; queda no meio: a ação termina e `consultar` a devolve; falha do executor ou formato fora do contrato 2 vira `resultado_indeterminado`; auditoria que falha impede a execução. Ao iniciar, execução sem desfecho vira `desfecho_desconhecido` e aparece no terminal (só nomes no formato fechado). Resposta ao `freio`: `erro freio_acionado`. A sentinela de rede dos testes aceita só `AF_UNIX` com caminho dentro da pasta temporária. A R1 ganhou uma exceção fechada (`_CONEXAO_LOCAL_PERMITIDA`): só nos dois arquivos do servidor e do teste, só `from multiprocessing import connection`, só os atributos `Listener`, `Client`, `deliver_challenge`, `answer_challenge`, `AuthenticationError` e `families`, nunca `recv`, `send`, `ConnectionWrapper` nem `_ForkingPickler`. Os testes usam `AF_PIPE` no Windows (rodam no verificador do Flavio). Teste novo `tests/test_022c_servidor.py` (29). Revisão independente: 2 altos (instância única; id que podia rodar de novo depois de reiniciar) e 5 médios (prazo do aperto de mão, freio antes do início, brechas da exceção da R1, testes pulados no Windows, fechar durante envio) corrigidos; dos baixos ficaram documentados: hash sem sal (B5) e socket que sobra no Linux depois de queda (B11). O que decide e executa (`executar`, `desfazer`) entra na 02.2e.
**02.2d feito (19/12/2026, ramo `etapa02-2d-porta-guardiao`, empilhado sobre a 02.2c).** `porta_guardiao.py`: `PortaGuardiao`, a mesma interface da `PortaLocal` (contrato 2), falando com o guardião pelo pipe local (só bytes JSON; chave lida de `dados_guardiao/`). Um fio lê as respostas e entrega cada uma a quem espera por ela (por `id`, `recibos` ou `freio`), conferindo a sessão e o contador do guardião. Guardião ausente, chave velha ou canal que cai ANTES do pedido sair: `recusada_falha_porta`, `nao_iniciada`. Depois de o pedido sair, tempo esgotado (600 s, para caber a resposta no terminal do guardião) ou queda: `resultado_indeterminado`, sem repetir; `consultar(id)` pergunta depois. Cada `propor` é um `id` novo. O freio vale primeiro na porta (sem depender do guardião) e é avisado ao guardião em menos de 1 s; freio vindo do guardião também trava a porta. Ainda fora do guardião (para a 02.2e): a auditoria dos envios à nuvem usa o objeto `envio_nuvem` recebido (sem ele, o envio é recusado) e `ferramentas()` é o registro local, só leitura. Limite conhecido: no Linux, `parar` do guardião não derruba a conexão já aberta (o processo do guardião, ao sair, derruba). Teste novo `tests/test_022d_porta_guardiao.py` (28), com o servidor de verdade num fio e guardiões falsos (cai no meio, congela no aperto de mão, responde com sessão ou contador errados, responde `ocupado`).
Revisão independente da 02.2d: 1 alto e 4 médios, corrigidos. (A1) o freio é conferido de novo dentro da trava, depois de abrir a conexão e logo antes de enviar; freio que não chegou ao guardião fica pendente e é enviado por quem segura a trava ou no próximo pedido. (M1) a conexão abre num fio auxiliar com prazo (guardião congelado não trava o agente nem o freio). (M2) Ctrl+C na espera fecha o canal (o guardião trata como cancelado e retira a pergunta s/n). (M4) espera nova em canal morto falha na hora. Baixos: resposta atrasada de `recibos`/`consultar` não vaza para a pergunta seguinte (o canal fecha quando o prazo esgota); freio dado no terminal do guardião aparece na porta pelo fio leitor; `ultimo_pedido` começa `None`; argumento que não é dicionário vira `recusada_argumentos`; falha no `ola` fecha a conexão.
**Pendência M3 (para a 02.2e/02.2f):** o protocolo aceita só valores simples (texto ≤ 8000, inteiro, booleano, nulo), mas `analisar_nuvem` (main.py, `fontes`) e `sintetizar_nuvem` (`pesquisas`, até ~9100 caracteres) mandam listas; com a PortaGuardiao elas virariam `recusada_argumentos`. Na 02.2e: ou essas ações usam o bilhete do agente (3.8), ou o protocolo ganha um tipo fechado para lista de textos; a 02.2f traz um teste que percorre o registro real. Também na 02.2f: `recibos_pendentes` distinguir "nada a desfazer" de "guardião sem resposta".
**02.2e feito (19/12/2026, ramo `etapa02-2e-aprovacao`, empilhado sobre a 02.2d).** Protocolo `qg/2`: pedido `aprovar` (id, ferramenta, pergunta) e resposta `resposta` (id, texto digitado de até 200 caracteres, hash da pergunta mostrada). `guardiao/terminal.py`: a pergunta aparece no terminal do guardião; a próxima linha é a resposta; `parar` aciona o freio a qualquer momento (a pergunta aberta vira recusa); Ctrl+C com pergunta aberta = recusa (sem pergunta, encerra); uma pergunta por vez; pedido cancelado (queda, freio do agente) retira a pergunta. `iniciar_guardiao.py` (`python iniciar_guardiao.py`, D1): monta o servidor com o portão de sempre (`PortaLocal`) e o catálogo FECHADO (`criar_nota`, D3), guarda o recibo (D9) e liga os dois freios. **Decisão D10 (recomendada, adotada pela autorização permanente):** na v0, leituras e transmissões continuam executadas pelo agente com o portão de sempre, mas a pergunta s/n (com o que vai sair, o destino e a simulação) é feita no terminal do guardião; a resposta volta presa à sessão, a um `id` de uso único e ao hash da pergunta mostrada, e é usada na hora (o "bilhete" da 3.5 é essa resposta: único, preso ao hash e à sessão; a validade é o tempo de espera). Motivo: reaproveita as regras do portão sem cópia (menos risco), resolve o M3 (as listas de `analisar_nuvem`/`sintetizar_nuvem` não passam pelo protocolo; só a pergunta em texto) e não precisa de rede no guardião (D7). Limite (seção 4, já previsto): o agente ainda executa leituras e transmissões; a garantia real vem na 02.3. Sem guardião, nada que precise de aprovação executa; leituras locais sem pergunta seguem como antes. A auditoria do guardião guarda só o hash da pergunta e a categoria da resposta (sim, não, vazia, outra), nunca o texto. Pendente para depois: `desfazer` depois de reiniciar o guardião (o recibo gravado existe, mas o portão só desfaz recibos da memória, regra D3 da auditoria de marco). Teste novo `tests/test_022e_aprovacao.py` (29).
Revisão independente da 02.2e: 1 alto e 4 médios, corrigidos. (A1) `parar` no guardião não travava a porta do agente para leituras locais e envios à nuvem: agora o guardião empurra `erro freio_acionado` à conexão ativa (e a quem conectar depois do freio), responde `freio_acionado` à pergunta aberta, e a porta liga o próprio freio e o do portão daqui; `PortaGuardiao.conectar()` abre o canal já no início (a 02.2f chama). (M1) a pergunta tem prazo no guardião (540 s, menor que os 600 s do agente): nunca fica aberta segurando a vaga. (M2) o portão do guardião grava a auditoria no mesmo arquivo que o `main` usa (âncora de `caminhos_dados`), nunca num `dados/` relativo. (M3) pergunta que não aparece na tela (erro de escrita, ex.: console sem emoji) é recusada. (M4) a exceção do teste da T29 ficou estreita (a porta só cita o nome; o guardião só usa `notas` dentro de `catalogo()`; `guardiao/` entrou na varredura). Baixos: linha digitada menos de 0,7 s depois de a pergunta aparecer é ignorada (evita o "s" da pergunta anterior); pergunta aberta não vira "execução sem desfecho"; `cancelada_desconexao` auditada; ferramenta no cabeçalho do guardião; nome de ferramenta inválido fica no contrato. Fica para depois: origem `guardiao` na auditoria do portão do agente (arquivo governado `autorizacao.py`, B4) e acréscimo simultâneo de dois processos no mesmo arquivo de auditoria (B5, risco pequeno, 02.3).

**02.2f feito (19/12/2026, ramo `etapa02-2f-main-guardiao`, empilhado sobre a 02.2e; merge só com o "pode juntar" do Flavio).** O `main` monta a porta por `_montar_porta`: sempre a `PortaGuardiao` (D8, sem voltar sozinho para a `PortaLocal`), que abre o canal já no início para o freio do guardião chegar; sem guardião, avisa e recusa tudo que pede aprovação. Só a suíte troca a porta (`porta_guardiao.PORTA_DOS_TESTES`, atribuída apenas em `tests/__init__.py`; um teste por AST impede qualquer outro arquivo de atribuí-la). Ctrl+C esperando o guardião marca a interrupção no `main`, como antes. Freio também cancela o envio à nuvem sem derrubar o `main`. A janela da T30 continua mostrando o pedido, mas a aprovação passa a ser no terminal do guardião (D2) até a 02.3. Roteiro no Windows: `docs/roteiro_guardiao_windows.md` (substitui a transcrição comparada: os mesmos comandos, com as diferenças declaradas: a pergunta muda de janela). Teste novo `tests/test_022f_main_guardiao.py` (12).
Revisão independente da 02.2f: 1 alto e 7 médios, corrigidos. (A1) o botão Parar da janela passa a acionar o freio da porta na hora (antes a pergunta já não estava na janela). (M1, M2, M6) roteiro corrigido (Ctrl+C no passo 7, `desfazer <código>`, texto da nota no passo 8) e com a transcrição comparada como passo 11, mantendo o critério da tabela. (M3) teste por AST de que o `main` passa `ao_interromper` e `escrever_portao`. (M4) `recibos_pendentes` devolve None quando o guardião não responde e o `main` avisa em vez de dizer "nada para desfazer". (M5) regras e aviso da janela atualizados. (M7) um QUANTUM por vez com o guardião: declarado. Baixos: teste da troca de porta mais estreito (uma só atribuição em porta_guardiao.py; `tests` não é importado fora da suíte); Ctrl+C em qualquer ponto da aprovação avisa o `main`; mensagem do envio à nuvem pela causa. Fica para depois: o freio vindo do guardião ainda não liga o freio do modo automático nem mostra o 🛑 na janela (nada sai: a porta recusa).

Pendências registradas para os próximos pacotes: (1) 02.2b grava auditoria, recibos (D9) e chave numa pasta de dados **fora** de `guardiao/` (ignorada pelo Git e proibida para a auditoria de código); o recibo gravado aceita só caminho relativo `notas/<nome>.md`; (2) 02.2d/02.2e acrescentam mensagens para o estado do freio (pode ir no `pronto`), `ferramentas()` e as linhas `envio_nuvem` (`preparar_envio_nuvem`/`auditar_envio_nuvem`), para a PortaGuardiao não inventar canal; (3) o servidor (02.2c) entra com lista própria de importações no teste por AST.

**Estimativa (regra de 28/10):** entre 50% e 70% de chance de concluir sem retrabalho grande. Subiu porque os pacotes ficaram menores e cada um tem teste próprio. Continua larga porque não há caso anterior com vários processos e o `AF_PIPE` só é testado no Windows.

**Modelo:** desenho com Opus alto; código com Sonnet alto; revisão independente com Opus em cada pacote.

## 7. Decisões que ainda dependem do Flavio

1. ~~D9~~ **aprovada em 17/12/2026** (recibos na pasta do guardião, só metadados).
2. Na 02.3: `ctypes` ou módulo nativo para DACL e recusa de remotos; teste da janela de outra conta.
3. Início automático do guardião com o Windows, apresentado à parte quando chegar a hora.
