# Revisão do App e da ponte em ac5d98b

## Resumo

**Há risco alto de perder progresso e expor dados pessoais.** Não encontrei falha crítica. Eu começaria pela gravação da cópia central, pela restauração com duas abas abertas e pelos avisos antes de enviar à IA.

- A ponte confirmou duas gravações concorrentes, mas guardou apenas uma. Quando simulei uma falha de leitura, ela aceitou substituir uma cópia existente como se o cofre estivesse vazio.
- Uma aba antiga apagou do registro ativo uma síntese recém-restaurada em outra aba. Também consegui juntar a resposta de um aparelho com a correção de outra resposta.
- Um código de uso único foi encaminhado sem o aviso prometido. Um rascunho local reapareceu na conversa online. Os testes usaram um destino falso, sem enviar dados a serviços externos.
- O build não mudou os três arquivos conferidos. **Passaram 218 testes do App e 67 da ponte**, sem falhas nem testes pulados. Os casos extras abaixo ficam fora dessa contagem.

Comparei `1ad5a79897c4afa30419707ab36045ef8fc1f344` com `ac5d98b66bf6cd19baf6d65774e27aff58c81c8b`, conferido em `claude/project-thread-fpz6s6`. As linhas são da versão revisada. Examinei o App e a ponte, deixando os textos das aulas fora da revisão. Não alterei o código.

## Progresso, cópias e sincronização

### 1. Uma aba antiga pode sobrescrever o que outra acabou de restaurar

**Alta · Reproduzi no Chromium · Já existia na base.** `universidade/app/backup.js:670–676`, `universidade/app/nucleo.js:76–87,171–172` e `universidade/app/universidade.js:182,1169–1172`.

1. Abri duas abas do App no mesmo perfil. Na primeira, recuperei uma cópia com uma síntese fictícia do dia.
2. Confirmei a presença da síntese no armazenamento e esperei a primeira aba recarregar.
3. Na segunda, escolhi o plano de uma hora. A aba gravou a versão inteira que tinha na memória. O plano mudou e a síntese sumiu do registro ativo.

A restauração suspende gravações só na aba que a executou. A cópia prévia guarda o estado anterior, que ainda não tinha a síntese.

**Correção mínima.** Antes de gravar, comparar a versão do registro com a que a aba carregou. Se mudou, suspender a gravação e pedir atualização. Avisar também as outras abas quando a restauração terminar.

### 2. Falha de leitura pode apagar a cópia central ou esvaziar a fila

**Alta · Reproduzi com armazenamento simulado · Já existia na base.** `ponte/worker.js:498–515,543–563` e `universidade/app/conta.js:128–133,149–163`.

1. Guardei uma cópia central e simulei um erro temporário de leitura, mantendo a gravação disponível.
2. A consulta devolveu sucesso e cofre vazio. Enquanto a leitura ainda falhava, uma gravação inicial, sem versão anterior, foi aceita e substituiu o registro que já existia.
3. Repeti na fila com dois itens guardados. Ao receber um novo pedido, a ponte informou sucesso e deixou na fila só o último.

**Correção mínima.** Tratar como vazio apenas o retorno explícito de registro inexistente. Se houver erro na leitura, no formato ou na interpretação dos dados, interromper antes de gravar e pedir nova tentativa.

### 3. Duas gravações diferentes recebem sucesso para a mesma versão

**Alta · Reproduzi com dois aparelhos de teste e armazenamento simulado · Já existia na base.** `ponte/worker.js:477–479,498–499,511–516` e `universidade/app/conta.js:153–164`.

1. O PC e o celular partiram da mesma versão e fizeram alterações diferentes.
2. No teste, as duas leituras da ponte terminaram antes da primeira gravação. Ambas passaram pela comparação de versão.
3. As duas respostas foram HTTP 200 com `gravado: true`. Só uma das versões ficou no cofre. Nenhum aparelho recebeu o conflito 409.

O aparelho que ainda contém a alteração ausente pode reenviá-la depois. Até lá, a cópia central está incompleta. O teste de `ponte/testes/cofre.test.js:40–48` cobre gravações em sequência.

**Correção mínima.** Fazer a conferência da versão e a gravação em uma operação indivisível por conta, por exemplo em um Durable Object. A segunda gravação deve receber conflito e fazer a junção antes de tentar novamente.

### 4. A correção de uma resposta pode aparecer ligada a outra

**Média · Reproduzi na restauração em memória · A regra geral já existia na base.** `universidade/app/backup.js:272–279,289–318,342–350` e `universidade/app/percurso.js:219–220,324–335,604–606`.

1. Simulei duas respostas originais diferentes para o mesmo campo da mesma etapa. Só a resposta do celular tinha uma correção.
2. Juntei a cópia do celular ao PC. A junção escolheu a original do PC, mas acrescentou a lista de correções do celular.
3. O registro passou a ter uma sequência que nunca existiu. A tela usa a última correção como resposta atual.

**Correção mínima.** Comparar as respostas originais antes de unir correções. Se forem diferentes, preservar cada original com suas próprias correções e guardar o outro conjunto inteiro como conflito.

### 5. O resultado de uma revisão ou avaliação do mesmo dia depende da ordem da troca

**Média · Reproduzi em memória · A escolha da agenda e a ordenação mudaram nesta versão.** `universidade/app/backup.js:245–269,290–296,300–315` e `universidade/app/universidade.js:187,1052–1054,1113–1114`.

1. Simulei uma revisão da mesma etapa em 2 de janeiro, com acerto em um aparelho e falha no outro. As agendas marcavam 9 e 3 de janeiro.
2. Repeti três rodadas de troca. Começando por um aparelho, ambos terminaram com dia 9. Invertendo a ordem inicial, ambos terminaram com dia 3.
3. Em outro teste, duas avaliações do mesmo objetivo no mesmo dia deixaram D3 como nível atual em um aparelho e D1 no outro após quatro rodadas. O App usa o último item e os registros não tinham hora para desempatar.

**Correção mínima.** Gravar hora e identificador nos novos eventos e ordenar pelos mesmos critérios nos dois aparelhos. Para registros antigos empatados, mostrar a divergência e pedir uma escolha antes de tratar uma agenda como continuação da outra.

### 6. Idiomas recebe a lição nova, mas mantém pontos e tentativas antigos

**Média · Reproduzi na função de junção · Já existia na base.** `universidade/app/backup.js:32–35,272–276,289–296,317–318`, `universidade/app/trilha.js:176–181,204,212` e `universidade/fonte/idiomas-base.html:339–340`.

1. O PC tinha 20 XP e uma tentativa sem estrela. Na cópia mais avançada, havia 60 XP, duas tentativas, uma conclusão perfeita e outra lição concluída.
2. A junção trouxe a outra lição, mas o resultado ativo continuou com 20 XP, uma tentativa e sem estrela. A regra geral preserva o valor local em cada diferença.
3. A divergência pode ser guardada no registro de conflitos. O estudante vê o progresso antigo e não há tela de escolha para esses conflitos, conforme `universidade/docs/formato-backup.md:112`.

**Correção mínima.** Para uma continuação comprovada, adotar o registro completo mais avançado e manter uma conquista já obtida. Para atividades independentes, guardar identificadores de conclusão e calcular os totais sem duplicar pontos.

## Privacidade e conteúdo recebido

### 7. Um código de uso único passa sem o aviso de dado pessoal

**Alta · Reproduzi no Chromium com provedor falso · O aviso é novo.** `universidade/app/consulta.js:552–579,604–617` e `universidade/CHANGELOG.md:12–16`.

1. Autorizei uma pergunta comum e marquei “Não perguntar de novo nesta conversa”.
2. Na mesma conversa, enviei “Código de uso único do banco” seguido de seis algarismos fictícios. A pergunta chegou ao destino simulado sem aviso nem prévia.
3. Uma pergunta com “senha” seguida de dois-pontos e texto acionou o aviso. O reconhecimento de código aceita só algumas formas de escrever a frase.

**Correção mínima.** Incluir as formas “código de uso único”, “código do banco” e “código por SMS” e testar com a autorização contínua ligada. Na dúvida sobre um código, mostrar a prévia.

### 8. A resposta anterior da IA pode levar um dado pessoal de volta sem aviso

**Média · Reproduzi com resposta simulada · A verificação do histórico é nova.** `universidade/app/consulta.js:486–495,571–575,621–624`.

1. Autorizei a conversa contínua e fiz o provedor falso devolver uma resposta com um endereço de e-mail fictício.
2. Enviei “Pode continuar?”. O pedido seguinte continha o endereço e saiu sem nova prévia.
3. O App verifica só as falas anteriores do estudante, embora envie também as respostas da IA. Isso importa, por exemplo, se a resposta trouxer uma transcrição de uma imagem.

**Correção mínima.** Verificar todas as mensagens que realmente vão no pedido e avisar quando o dado estiver em uma resposta anterior. O teste não usou foto real.

### 9. Um rascunho local reaparece na conversa online

**Média · Reproduzi no Chromium com provedor falso · A separação das conversas é nova.** `universidade/app/consulta.js:679–687,709–716,931–937` e `universidade/CHANGELOG.md:65–66`.

1. Na tela inicial, autorizei a conversa online contínua. Entrei no estudo e abri “Minhas aulas”, em modo local.
2. Digitei um rascunho sem enviar, fechei a janela e voltei à tela inicial. O mesmo texto estava no campo da IA online.
3. Ao pressionar Enter, o rascunho chegou ao provedor falso sem prévia. A troca de tela sozinha não enviou nada. O App separa os históricos, mas reutiliza o campo de texto.

**Correção mínima.** Guardar o rascunho junto com cada conversa e restaurar só o texto do destino. Exigir prévia se um texto de origem local for transferido ao modo online.

### 10. A sincronização ainda pode começar um envio depois de sair da conta

**Média · Reproduzi com a ponte simulada no Chromium · Já existia na base.** `universidade/app/conta.js:120–133,149–167,200–204,253`.

1. Iniciei a sincronização e mantive a resposta de leitura aguardando.
2. Saí da conta e esperei o App registrar a conta como inativa. Só então liberei a resposta simulada de cofre vazio.
3. O App iniciou uma gravação com a conta já inativa, informou sucesso e anotou uma versão central. Era uma cópia cifrada destinada ao cofre, sem participação da IA.

**Correção mínima.** Invalidar a sincronização ao sair ou trocar de conta. Antes de enviar e antes de registrar sucesso, confirmar que a sessão que iniciou a operação continua ativa.

### 11. O App pode interpretar campos da cópia como parte da página

**Alta · Reproduzi a aceitação de campos inválidos, examinei a exibição por leitura · Já existia na base.** `universidade/app/backup.js:85–94,178–188,206–214` e `universidade/app/universidade.js:84,234,339–345,997–998`.

1. A análise aceitou uma cópia fictícia com nível de avaliação fora da lista e uma data que não era data. Ela confere que o histórico é uma lista, sem validar todos os seus campos.
2. Ao montar o registro de uma unidade, a página coloca valores de nível e partes de datas diretamente no HTML. Nesses pontos falta a proteção usada para o restante do texto.
3. Uma cópia recebida pode, assim, alterar a estrutura exibida. Não executei código vindo de uma cópia nem confirmei execução de script.

**Correção mínima.** Validar níveis e datas na entrada e exibi-los como texto, usando `textContent` ou a função `esc` já existente. Manter essa proteção também para cópias antigas.

## Atualização e uso sem internet

### 12. Uma aba em uso pode receber arquivos da versão seguinte

**Média · Reproduzi no Chromium com duas versões de teste · Regra nova.** `universidade/fonte/sw-molde.js:22–35,39–48`, `universidade/sw.js:22–35,39–48`, `universidade/fonte/build_app.py:490–499` e `universidade/app/escrita.js:15–18`.

1. Usei o servidor de `universidade/testes/navegador/atualizacao.test.js`. Abri a versão 1 e pressionei uma tecla para que a atualização preservasse a aba em uso.
2. Disponibilizei a versão 2. O novo controlador assumiu as abas e apagou o cache anterior. A página e o código já carregado continuaram na versão 1.
3. Na mesma aba, solicitei de novo o endereço original de `app/consulta.js`, com a versão antiga na URL. Recebi o arquivo marcado como versão 2. O controlador consulta apenas o caminho. Recursos carregados depois, como os traços do mandarim, dependem desse comportamento.

O teste confirmou a entrega de versões diferentes. Não observei execução automática do script solicitado de novo nem perda de estudo nesse teste.

**Correção mínima.** Deixar o controlador novo aguardar o encerramento das abas antigas antes de assumir e apagar o cache anterior. Se a troca imediata for necessária, vincular os pedidos de cada aba à versão que ela abriu.

### 13. Se faltar um arquivo do cache, ele volta sem conferência e não fica disponível offline

**Média · Reproduzi no Chromium simulando a falta de um item · Regra nova.** `universidade/fonte/sw-molde.js:13–19,44–57` e `universidade/sw.js:13–19,44–57`.

1. Com a versão 1 instalada, simulei a ausência de uma entrada do cache de teste. Mantive a página e o restante da versão 1.
2. O servidor local devolveu a versão 2 desse arquivo. O App a aceitou sem a conferência de conteúdo usada na instalação.
3. Desliguei o servidor e pedi o mesmo endereço. O arquivo ficou indisponível. A gravação da linha 52 só ocorre para arquivos fora da lista.

**Correção mínima.** Se faltar um arquivo da lista, usar a mesma função de download e conferência da instalação e salvar a cópia correta. Se não conferir, informar que a atualização ainda está incompleta. Ajustar o molde e gerar `sw.js` pelo build.

## Pedidos e respostas da ponte

### 14. Repetir um envio já recebido cria dois pedidos na fila

**Média · Reproduzi com a fila simulada · Já existia na base.** `ponte/worker.js:556–564`, `universidade/app/consulta.js:867–880` e `universidade/app/conta.js:266–270`.

1. Simulei o celular enviando o mesmo bloco de pedido duas vezes, com duas solicitações válidas. É o caso de repetir após perder a confirmação do primeiro envio.
2. Ambas retornaram HTTP 200. A ponte criou identificadores diferentes e deixou dois pedidos na fila.
3. A interface sugere tentar de novo em caso de falha de comunicação. A duplicação na fila não demonstra execução no PC.

**Correção mínima.** Criar um identificador por pedido no celular, mantê-lo nas tentativas seguintes e fazer a ponte devolver o resultado já guardado para aquele identificador.

### 15. A ponte só reconhece a repetição de uma mesma solicitação dentro de uma instância

**Média · Só li o caso de várias instâncias · Limite já reconhecido na base.** `ponte/worker.js:135–136,175–187` e `ponte/testes/ponte.test.js:455–482,524–533`.

1. Uma instância da ponte atende o pedido e anota que já o viu em uma tabela na própria memória.
2. Se outra instância receber a mesma solicitação ainda dentro do prazo, ela não terá aquela anotação. Uma reinicialização também perde a tabela.
3. Os testes de repetição na mesma instância passaram. Eles não comprovam a proteção entre instâncias diferentes. Este caso é distinto de uma nova tentativa feita pelo celular no item 14.

**Correção mínima.** Reservar a identificação de cada pedido em armazenamento compartilhado, em uma operação indivisível e com expiração. Aplicar a regra antes de causar qualquer efeito.

### 16. Uma resposta maior que o solicitado é repassada inteira

**Média · Reproduzi com provedor simulado · Já existia na base.** `ponte/worker.js:76–82,191–207,413–415,459–464,628` e `universidade/app/consulta.js:616–624`.

1. A ponte pediu ao provedor falso uma resposta de até 900 tokens.
2. O provedor de teste devolveu texto com 899.999 caracteres e informou 5.000 tokens de saída. A ponte retornou HTTP 200 com os 899.999 caracteres.
3. O limite em bytes do pedido de entrada não protege a leitura da resposta. O App também lê o corpo inteiro e só corta a cópia destinada ao histórico, depois de mostrar o texto.

**Correção mínima.** Definir um teto em bytes para a resposta e interromper a leitura ao ultrapassá-lo, antes de montar o JSON. Recusar também o uso declarado acima do limite de tokens. Aplicar uma conferência no App para proteger a tela.

## Teclado, leitor de tela e letra grande

### 17. O foco sai da autorização da IA enquanto ela continua aberta

**Média · Reproduzi no Chromium · A prévia e o controle de foco mudaram nesta versão.** `universidade/app/consulta.js:162–167,577–579,928` e `universidade/app/acesso.js:14–18,54–62`.

1. Abri a prévia de envio na tela inicial e usei apenas Tab.
2. O foco passou pela opção de autorização contínua, por Cancelar e por Autorizar. Depois foi ao campo da pergunta, à foto e ao seletor de modo, atrás da prévia ainda aberta.
3. A prévia se anuncia como janela modal ao leitor de tela. A função que limita o foco reconhece outras janelas e não inclui essa prévia.

**Correção mínima.** Usar um diálogo modal nativo ou manter Tab e Shift+Tab dentro da prévia, impedir interação com o fundo e devolver o foco ao campo ao fechar.

### 18. Escape não fecha a prévia de recuperação

**Baixa · Reproduzi no Chromium · Controle de teclado novo.** `universidade/app/acesso.js:54–62` e `universidade/app/backup.js:660–668`.

1. Abri uma cópia válida até a tela que oferece Cancelar e Recuperar.
2. Pressionei Escape. A janela ficou aberta. A ação de teclado procura um botão chamado `fechar`, enquanto a prévia usa `cancelar`.

**Correção mínima.** Fazer Escape acionar Cancelar nessa janela e conferir que o foco volta ao controle anterior. Preservar a confirmação explícita para recuperar.

### 19. Os nomes das áreas se sobrepõem com letra grande

**Média · Reproduzi com um perfil temporário do Chromium · Barra nova.** `universidade/fonte/visual.css:32–38` e `universidade/testes/navegador/acessibilidade.test.js:37–45`.

1. Configurei o navegador com fonte mínima de 24 px e abri o App com 320 px de largura.
2. O botão Universidade tinha 98 px de largura. Seu texto ocupava cerca de 150 px e entrou no espaço de Conversa e Idiomas. A 360 px, os textos também se sobrepuseram.
3. O teste de largura da página pode passar mesmo com dois rótulos ocupando a mesma área.

**Correção mínima.** Permitir quebra dos rótulos e altura variável da barra, reservando na página o espaço que ela realmente usa. Conferir os limites dos textos com fonte ampliada.

## Build e testes executados

Usei uma cópia isolada do commit no Linux, com Python 3.14.10, Node 22.24.0 e Playwright 1.63.0. Instalei as dependências do App com `npm install --no-audit --no-fund`. O download do navegador do Playwright recebeu HTTP 403. Usei o **Chromium 156.0.8078.79** instalado no ambiente, em modo de teste. O navegador e os servidores de teste precisaram de permissão para comunicação local.

| Conferência de `.github/workflows/ci.yml` | Resultado |
|---|---|
| `python fonte/build_app.py` em `universidade/` | Concluiu. O build informou 3 unidades. |
| `git diff --exit-code index.html sw.js conteudo/ids-publicados.json` | Código de saída 0, sem diferenças. Repeti a conferência após os testes. |
| `python ferramentas/espelho_universidade.py conferir` | 0 problemas e 67 arquivos aguardando publicação no registro local. |
| `npm test` em `universidade/` | 218 aprovados de 218, zero falhas, zero pulados, zero cancelados. |
| `npm test` em `ponte/` | 67 aprovados de 67, zero falhas, zero pulados, zero cancelados. Inclui o teste de ponta a ponta com provedor simulado. |

Os exemplos adicionais usaram dados fictícios, cópias em memória, armazenamento simulado e navegadores locais. Os testes da ponte recusaram os aparelhos fora da lista e revogados nos casos cobertos. Não confirmei acesso de aparelho sem autorização. A resposta da IA passou pelo teste de formatação segura e `universidade/app/consulta.js:215–233` cria nós de texto para a resposta. O risco do item 11 está na exibição da cópia recebida.

## O que ficou sem testar

- Deixei de fora o download do repositório público, a exportação, a comparação pública e a verificação de vazamentos da exportação. Não publiquei nada.
- Não usei contas ou dados reais, Cloudflare, Groq, outros modelos ou serviços externos para os testes. Não medi a frequência de falhas do armazenamento real nem a repetição entre instâncias reais.
- Não testei o App instalado em Android ou iPhone, nem TalkBack, VoiceOver ou NVDA. Testei teclado, foco e fonte ampliada no Chromium. Os testes automáticos de acessibilidade não substituem o uso com leitor de tela.
- Não usei a versão exata do Chromium distribuída pelo Playwright. Os testes de atualização usaram versões locais identificadas por marcadores. Não reproduzi perda espontânea do cache em um aparelho.
