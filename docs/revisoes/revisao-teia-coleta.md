# Revisão da coleta da TEIA e da ponte

## Resumo

**Encontrei 16 falhas, quatro altas, dez médias e duas baixas. Nenhuma crítica.** Uma pergunta ligou a coleta. Uma sessão antiga gravou depois de outra desligar e apagar. O filtro deixou passar uma chave de acesso e um código de uso único. Na ponte, dois aparelhos receberam confirmação, mas uma das duas alterações sumiu da cópia central.

- Eu corrigiria primeiro a ativação, a conferência da escolha em cada gravação, o filtro de segredos e a troca simultânea dos estudos.
- Não encontrei envio do arquivo de pedidos à internet, execução de uma sugestão pela TEIA ou leitura dos estudos por aparelho fora da lista. A conversa tem histórico próprio. Apagar a coleta não limpa esse histórico.
- A ponte guarda por 30 dias a versão anterior à **primeira troca do dia em UTC**. Uma alteração feita e substituída no mesmo dia pode ficar sem cópia. A fila nova vence sozinha. Uma fila antiga sem prazo pode permanecer armazenada.
- Passaram os 19 testes do registro e os 71 da ponte. Dos 3.664 testes Python encontrados, deixei oito de fora para não treinar o leitor. Com tela virtual e gerenciador de janelas, houve uma falha que também reproduzi na base. As contagens completas estão no fim.

Comparei `0b3c24939853f57f79ce13738b345cfad6e24967` com `27958906572f240a2421d3572b7721f83eb6674b`, confirmado em `claude/teia-coleta-melhorada`. Usei as linhas do segundo commit. A coleta e a sugestão são novas. Na ponte, indico os problemas que já existiam. Usei frases fictícias, pastas temporárias e serviços simulados.

## Coleta e privacidade

### 1. Uma pergunta ou a palavra “ligação” liga a coleta

**Alta · Reproduzi.** `main.py:3732–3752,4734–4738` e `tests/test_registro_pedidos.py:152–164`.

1. Comecei com a coleta desligada e digitei “teia guardar ligado?”. Repeti com “teia guardar ligado ou desligado?” e “teia guardar ligação de amanhã”.
2. Nos três casos, a escolha passou a ligada, inclusive para a próxima sessão. A regra aceita palavras que começam por “liga” e ignora o restante.
3. Fiz uma pergunta comum sobre o céu. Ela apareceu em `teia pedidos`. Na base, as frases iniciais seguiam para a conversa.

**Correção mínima.** Para ligar, exigir o comando afirmativo completo `teia guardar ligado`. Tratar dúvida e texto extra como pedido de ajuda local. Preservar as formas de desligar que os testes já cobrem.

### 2. Uma sessão antiga grava depois de desligar e pode religar ao apagar

**Alta · Reproduzi com dois núcleos na mesma pasta temporária.** `main.py:2413–2423,3711–3720,3758–3767`, `registro_pedidos.py:134–153,161–163` e `tests/test_registro_pedidos.py:121–149`.

1. Liguei a coleta na sessão A e abri B. Ambas começaram a guardar.
2. Em A, digitei `teia guardar desligado` e `teia pedidos apagar tudo`. A lista ficou vazia e a escolha gravada era desligado.
3. Em B, fiz uma pergunta comum. Ela apareceu na lista com a escolha em disco ainda desligada. A sessão usa a escolha que leu ao abrir. A função `guardar` também gravou quando a chamei diretamente sem nunca ligar.
4. Em B, mandei apagar tudo. A frase sumiu, mas B regravou sua escolha antiga. Ao reabrir, a coleta voltou ligada.

**Correção mínima.** Conferir a escolha atual no próprio registro, sob a mesma trava entre processos que protege a gravação e a limpeza. Ao apagar, preservar a última escolha válida do arquivo. Uma sessão que desligou localmente deve poder continuar recusando gravações.

### 3. Uma linha cortada pode fazer valer uma autorização antiga

**Média · Reproduzi com arquivo fictício.** `registro_pedidos.py:102–110,114–143` e `tests/test_registro_pedidos.py:81–99`.

1. Liguei, guardei uma frase, desliguei e conferi que o resultado era desligado.
2. Simulei dano no fim do arquivo retirando os três últimos bytes da linha de desligamento.
3. A leitura descartou a linha incompleta e recuperou o “ligado” antigo. Ao iniciar, o programa usa esse resultado. O teste existente cobre uma linha quebrada **antes** de uma escolha íntegra.

**Correção mínima.** Se houver uma linha final incompleta que possa conter a última escolha, suspender a coleta e pedir nova autorização. Gravar a troca de estado de forma que uma interrupção não recupere permissão anterior.

### 4. Segredos escritos de forma comum entram no arquivo

**Alta · Reproduzi pelo comando de conversa com resposta simulada.** `registro_pedidos.py:44–55,65–83,146–153` e `tests/test_registro_pedidos.py:46–59`.

1. Liguei a coleta e digitei “chave de acesso: tucano”, “chave do wifi: nuvem” e “código de uso único 1234”, com valores inventados.
2. As três apareceram inteiras em `teia pedidos`. Os controles com “senha”, “minha chave” e seis algarismos ficaram de fora.
3. A regra de segredo cobre apenas algumas palavras antes de “chave”. O limite de seis algarismos deixa passar códigos curtos mesmo quando o próprio texto diz o que são.

**Correção mínima.** Descartar a frase inteira quando houver “chave”, “chaves”, “código de acesso”, “código de verificação” ou “código de uso único”, independentemente do tamanho do valor. Incluir esses exemplos nos testes com a coleta ligada.

### 5. Contatos, links e informações de saúde passam pelo filtro

**Média · Reproduzi pelo núcleo.** `registro_pedidos.py:5–9,47–51,65–83` e `tests/test_registro_pedidos.py:46–59`.

1. Com a coleta ligada, usei “meu telegram é @lilas”, “abre exemplo.org/interno”, “comecei a quimioterapia” e “tenho HIV”.
2. As quatro frases apareceram na lista. Um endereço com protocolo e os casos de saúde já cobertos pela lista de palavras têm tratamento diferente.
3. Também entrou “me passe as bibliotecas pessoais”. O padrão de biblioteca só reconhece o singular. Não abri nenhuma biblioteca.

**Correção mínima.** Recusar identificadores de contato com arroba, domínios com caminho e os termos sensíveis encontrados. Cobrir o plural de biblioteca. Manter o aviso de que uma lista de palavras tem limites.

### 6. Quando a leitura dos fatos falha, a coleta perde o filtro do nome salvo

**Média · Reproduzi com erro de leitura simulado.** `main.py:384–397,2191,2413–2423,3720` e `registro_pedidos.py:71–76`.

1. Usei o nome fictício do teste, “Zenóbio Quimera”, e liguei a coleta. Em condições normais, “o Zenóbio pediu isso” foi recusado.
2. Reabri o núcleo simulando falta de permissão para ler os fatos. O programa avisou que iniciou sem eles e leu normalmente a escolha da coleta.
3. A mesma frase passou a ser guardada. O filtro recebeu fatos vazios.

**Correção mínima.** Distinguir ausência de cadastro de uma falha ao ler o cadastro. Suspender a coleta enquanto o filtro não puder conferir os fatos salvos e informar o motivo.

### 7. Erro ao consultar o registro é mostrado como zero frases

**Média · Reproduzi com erro simulado.** `registro_pedidos.py:114–122,156–158` e `main.py:3763–3771`.

1. Guardei uma frase e simulei uma falha de permissão só durante `teia pedidos`.
2. A tela informou zero frases. Ao liberar a leitura, a frase reapareceu.
3. Quem consulta a lista para verificar a limpeza pode receber uma confirmação enganosa.

**Correção mínima.** Reservar a lista vazia para arquivo ausente ou realmente vazio. Quando a leitura falhar, informar o erro sem mostrar uma contagem.

### 8. O limite de 2 MiB não inclui as mudanças de escolha

**Baixa · Reproduzi com um arquivo de teste no tamanho limite.** `registro_pedidos.py:9,90–108,142–143` e `tests/test_registro_pedidos.py:69–79`.

1. Preparei um arquivo fictício com 2.097.152 bytes. Gravei duas vezes a escolha desligado.
2. O tamanho foi para 2.097.215 e depois 2.097.278 bytes. Só as linhas com texto passam pela conferência do limite.

**Correção mínima.** Reservar espaço para a escolha e substituir a anterior ao chegar ao limite. Continuar permitindo desligar mesmo com o arquivo cheio.

## Comandos, histórico e sugestões

### 9. Com “pedido” no singular, a ordem de apagar vai para a conversa

**Média · Reproduzi com a conversa simulada.** `main.py:4734–4738,4786–4787,5142–5151` e `tests/test_registro_pedidos.py:152–156`.

1. Liguei a coleta, selecionei o modo de nuvem com provedor falso e fiz uma pergunta.
2. Digitei `teia pedido apagar tudo`, sem o “s”. A conversa recebeu a frase. A lista manteve a pergunta e ganhou o próprio pedido de apagar.
3. Com `teia pedidos apagar tudo`, o programa apagou o registro local sem chamar a conversa. O erro de digitação encaminha a frase digitada, sem anexar a lista da TEIA.

**Correção mínima.** Reconhecer também “pedido” no singular como assunto local. Mostrar a forma correta e aguardar a ordem exata para apagar. Incluir essa variação no teste de comandos que não chegam à conversa.

### 10. “Teias alimentares” e “teria exemplos” deixam de ir para a conversa

**Baixa · Reproduzi nos dois commits, com as sugestões da TEIA desligadas.** `comandos.py:53–58,66–67,79–107` e `main.py:4822–4828`.

1. Em `0b3c249`, digitei “teias alimentares” e “teria exemplos”. Ambas chegaram à conversa simulada.
2. Em `2795890`, as duas pararam em “Você quis dizer teia?”. A correção automática procura a primeira palavra entre os comandos e agora inclui “teia”.
3. “Teia alimentar” no singular, `ajuda`, `versão` e `status` mantiveram o encaminhamento anterior.

**Correção mínima.** Incluir “teia” em `_SEM_SUGESTAO` para não corrigir frases comuns por semelhança. Manter o reconhecimento dos comandos completos.

### O que o apagamento cobre

- **Reproduzi.** Depois da ordem exata, a lista ficou vazia. A escolha de continuar coletando permaneceu, como previsto em `registro_pedidos.py:161–163`. A resposta de `main.py:3758–3761` poderia dizer “Apaguei as frases da TEIA. A coleta continua ligada. O histórico da conversa permanece”, ajustando a escolha conforme o caso.
- A pergunta que também era conversa permaneceu no histórico, no contexto local do planejador e na saída já exibida. Na simulação de nuvem, ela voltou no contexto seguinte **do mesmo serviço**. Uma pergunta feita em modo local ficou fora do contexto da Groq. Esse caminho já existia em `main.py:574–623,2432–2468,5376–5402`. Não encontrei leitura do arquivo de coleta para montar o contexto.
- `teia desligado` desliga sugestões. Reproduzi que a coleta continua se estava ligada. Para parar de guardar e depois limpar, a sequência é `teia guardar desligado` e `teia pedidos apagar tudo`. Os comandos aparecem separados em `comandos.py:53–58`.

### A sugestão vira ação?

**Não encontrei essa passagem.** Em `main.py:3697–3709,4905–4914`, a sugestão é exibida e a frase original segue o fluxo normal. Substituí a saída do leitor por “criar nota ficticia” no teste de uma pergunta comum. A sugestão apareceu, a conversa recebeu a pergunta original e os métodos de criação de nota e de tratamento de proposta não foram chamados. O planejador estava desligado. O teste não executou uma ação real.

Por leitura, `teia_sugestao.py:593–605,616–635` recusa respostas fora da lista. A nota pode descartar uma sugestão. `teia_palavras.py:14–17,725–727` contém uma tabela fixa de contagens. Não encontrei uso do registro de pedidos pelo leitor. O teste de `tests/test_registro_pedidos.py:178–183` confirmou a recusa dos quatro comandos de coleta vindos da fila nos casos cobertos.

## Cópias dos estudos

### 11. A ponte confirma dois envios simultâneos e perde um deles

**Alta · Reproduzi com dois aparelhos e armazenamento simulados · Já ocorria na base.** `ponte/worker.js:506–509,521–535` e `ponte/testes/cofre.test.js:40–47,75–85`.

1. Gravei a versão A. Dois aparelhos autorizados a gravar enviaram B e C, ambos partindo de A.
2. Fiz as duas leituras terminarem antes das gravações. As duas viram A. Ambas receberam HTTP 200 com `gravado: true`.
3. Só uma entre B e C ficou armazenada. A cópia diária continha A. Em sequência, uma tentativa com base antiga recebeu o conflito 409 esperado.

A cópia diária protege o ponto de partida. O aparelho que ainda tem a mudança ausente precisaria reenviá-la. Não concluí que a cópia local dele foi perdida.

**Correção mínima.** Fazer a leitura da versão, a comparação e a gravação em uma única operação por cofre, por exemplo em um Durable Object. Dar conflito ao segundo aparelho para ele juntar as mudanças antes de reenviar.

### 12. Uma cópia danificada pode ser tratada como cofre vazio

**Média · Reproduzi com armazenamento simulado · A leitura de JSON inválido já tinha esse problema.** `ponte/worker.js:506–512,519–534`, `ponte/testes/cofre.test.js:96–105` e `ferramentas/conta_pc.py:203–211,263–266`.

1. Com a cópia do dia já feita, simulei a perda do último caractere do registro central. O armazenamento ainda respondeu.
2. A consulta devolveu HTTP 200 e cofre vazio. Um novo envio sem versão anterior recebeu sucesso. A ponte substituiu o registro incompleto sem preservar seus restos, pois já havia uma cópia naquele dia.
3. Em um teste separado, o PC recebeu uma resposta HTTP 200 com JSON incompleto. Informou que ainda não havia cópia e terminou com código zero.

A nova proteção funcionou quando a leitura do armazenamento lançou um erro. Nesse caso obtive 503 e a versão central permaneceu intacta.

**Correção mínima.** Tratar como vazio apenas o retorno explícito de ausência. Em caso de formato inválido, interromper a troca e avisar que é preciso conferir a cópia. O PC também deve distinguir uma resposta ilegível de uma resposta válida com cofre vazio.

### 13. A instrução de cadastro do PC deixa a permissão de gravação aberta

**Média · Reproduzi na configuração simulada · A restrição é nova e opcional.** `ferramentas/conta_pc.py:104–108,251–257`, `ponte/worker.js:475–483,499–505`, `ponte/testes/cofre.test.js:88–94` e `tests/test_p6_conta_pc.py:164–174`.

1. Na primeira execução, a tela pediu incluir a identificação do PC em `TOKENS_SHA256`. A instrução de configurar `SO_LEITURA_SHA256` ficou no comentário do código.
2. Com a primeira lista apenas, a ponte simulada aceitou leitura e troca da cópia pelo aparelho de teste que representava o PC. A ferramenta Python só faz leitura. Usei o cliente dos testes da ponte para conferir a permissão de gravação.
3. Incluindo o PC na segunda lista, a leitura continuou funcionando e a gravação recebeu 403. Retirando o PC da lista de autorizados, ambas receberam 401.

**Correção mínima.** Mostrar na primeira execução as duas configurações necessárias para um PC de leitura e como conferir a recusa de gravação. A autorização para ler o bloco cifrado por si só não permite ler o conteúdo dos estudos.

### O que fica por 30 dias

**Reproduzi a escolha da versão e conferi o prazo solicitado.** Em três gravações A, B e C no mesmo dia, a ponte guardou A por 2.592.000 segundos e deixou C como central sem vencimento. B não ficou em nenhuma das duas. Isso corresponde à regra diária de `ponte/worker.js:479–481,525–534` e ao teste em `ponte/testes/cofre.test.js:75–85`.

Se a promessa for recuperar a versão imediatamente anterior a **cada** troca, a regra diária não basta. Para isso, guardar uma cópia por versão substituída, com prazo de 30 dias. Se a escolha continuar diária, explicar esse limite ao Flavio. A recuperação é manual pelo painel da Cloudflare. Não encontrei rota para um aparelho escolher e baixar o histórico em `ponte/worker.js:606–610`.

## Fila do celular

### 14. Uma fila anterior à atualização pode ficar armazenada sem prazo

**Média · Reproduzi com o formato antigo no armazenamento simulado · Falta a transição para a regra nova.** `ponte/worker.js:547–548,566–570,573–587` e `ponte/testes/fila.test.js:53–64`.

1. Simulei uma fila da versão anterior, sem prazo no armazenamento e com um pedido de 26 horas.
2. A consulta devolveu zero pedidos. O registro cifrado continuou armazenado sem prazo. Consultar a fila não altera o que está guardado.
3. Se ninguém fizer uma nova gravação, a regra de vencimento nunca alcança esse registro. Os testes novos começam com uma fila nova.

**Correção mínima.** Na atualização, fazer uma migração única da fila antiga, coordenada com as gravações. Remover os vencidos e aplicar aos demais o prazo restante do pedido mais recente.

### 15. Uma falha ao ler a fila permite substituir os pedidos pendentes

**Média · Reproduzi com falha simulada · Já existia na base.** `ponte/worker.js:566–578,584–588`.

1. Enviei dois pedidos. Simulei uma falha de leitura mantendo a gravação disponível.
2. A consulta respondeu HTTP 200 e lista vazia. Enviei um terceiro pedido enquanto a leitura ainda falhava.
3. A ponte confirmou o envio. Quando a leitura voltou, só o terceiro estava lá. O tratamento do erro monta uma lista vazia e permite gravá-la.

**Correção mínima.** Responder com erro temporário e interromper a operação se a leitura falhar ou o conteúdo for inválido. Começar uma lista vazia somente quando a fila estiver ausente ou realmente vazia.

### 16. Um pedido apagado reaparece quando chega outro ao mesmo tempo

**Média · Reproduzi com armazenamento simulado · A disputa já existia na base.** `ponte/worker.js:542–544,566–578,585–588` e `ponte/testes/fila.test.js:28–38`.

1. Com um pedido na fila, o PC pediu para apagá-lo e o celular enviou outro. Ambos leram a mesma lista inicial.
2. O PC gravou primeiro e recebeu a confirmação de um pedido apagado. O celular gravou depois a lista antiga acrescida do novo pedido.
3. Avancei dez horas no relógio do teste. Os dois ainda eram entregues. A lista antiga tinha sido gravada de novo. O efeito pode durar até o vencimento, além dos cerca de 60 segundos mencionados no comentário. Não houve execução automática no PC.

**Correção mínima.** Fazer as mudanças da fila uma por vez no servidor ou guardar cada pedido separadamente, com seu próprio vencimento, para uma inclusão não regravar um pedido apagado.

**Controle de prazo.** Em uma fila nova com dois pedidos separados por uma hora, às 24 horas só o mais recente foi entregue. Às 25 horas nenhum foi entregue. A fila guarda os dois blocos juntos até o vencimento do mais novo ou até outra gravação remover os vencidos. O teste conferiu a filtragem e o prazo passado ao armazenamento.

## Testes e limites da revisão

Usei cópias isoladas no Linux, Python 3.14.10, dependências nas versões de `requirements-lock.txt`, Node 22.24.0, Playwright 1.63.0 e Chromium 156 local. Nenhum teste usou dados do Flavio. Os números das execuções separadas estão incluídos na seleção geral de Python.

| Execução | Encontrados | Aprovados | Falhas | Erros | Pulados pelo teste | Fora da seleção |
|---|---:|---:|---:|---:|---:|---:|
| `tests/test_registro_pedidos.py` | 19 | 19 | 0 | 0 | 0 | 0 |
| `tests/test_teia_sugestao.py` | 15 | 7 | 0 | 0 | 0 | 8 |
| Python, sem tela | 3.664 | 3.632 | 0 | 0 | 24 | 8 |
| Python, com Xvfb e xfwm4 | 3.664 | 3.649 | 1 | 0 | 6 | 8 |
| `npm test` em `ponte/` | 71 | 71 | 0 | 0 | 0 | 0 |

- **A suíte Python ficou parcial.** Usei a descoberta de `unittest` em `tests` com raiz no projeto. Selecionei 3.656 dos 3.664 testes. Os oito restantes inicializam o leitor com 200 frases e chamam `Classificador.aprender` em memória, conforme `teia_sugestao.py:60–64,117–134,561–570,609–625`. Para respeitar a proibição de treino, deixei de fora os métodos de `tests/test_teia_sugestao.py` que começam nas linhas 60, 68, 72, 85, 94, 142, 155 e 169. Não mudei pesos.
- **A falha com tela também ocorreu na base.** Em `tests/test_t32_sempre_disponivel.py:885–918`, o teste abre a janela, provoca uma pergunta de autorização e fecha pelo X. Após a recusa e a minimização, a linha 917 esperava que a janela de autorização já tivesse desaparecido. Ainda havia uma referência a ela. Repeti o caso isolado com o mesmo ambiente e ele falhou na mesma linha em ambos os commits. Isso não demonstrou aprovação indevida. O teste está fora da mudança revisada.
- **Pulos do ambiente.** Cinco dependem da trava do Windows e um depende da criação de uma junção. Sem tela, outros 18 dependiam de interface gráfica. A execução com tela virtual incluiu os 18.
- **Tentativas anteriores.** A restrição de canais locais causou 67 erros no Python e bloqueou o teste de ponta a ponta da ponte. Repeti com permissão para comunicação local. A execução intermediária com Xvfb sem gerenciador registrou quatro falhas de janela e seis pulos. A tabela mostra os resultados sem tela e com o gerenciador ativo. A ponte incluiu o teste de ponta a ponta com provedor simulado.

### O que não consegui testar

- Não treinei a TEIA nem conferi em execução a qualidade das sugestões nos oito casos acima. Não rodei medições nem chamei modelos ou serviços reais.
- Não testei no Windows do Flavio, em aparelhos reais ou na Cloudflare. Usei os clientes e o armazenamento em memória dos testes da ponte. Reproduzi as ordens de leitura e gravação possíveis, sem medir sua frequência em produção.
- Não esperei 30 dias, não restaurei cópias pelo painel e não confirmei a exclusão física pelo serviço. Conferi a versão guardada, os prazos enviados e as respostas com relógio simulado.
