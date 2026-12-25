# Revisão do QUANTUM no Android 0.20

## Resumo

**Encontrei 6 falhas de gravidade alta, 7 de gravidade média e 1 de gravidade baixa.** A escrita pode continuar depois de “Parar” ou atingir outra conversa. Um recado ou código falado pode sair do aparelho sem “Fazer”. Não identifiquei falha crítica nem um caminho para instalar uma versão anterior ou um APK de outro assinante.

Até corrigir os casos de gravidade alta, recomendo deixar desligados o controle de outros apps e a conversa por voz e responder às mensagens no próprio app.

Comparei a 0.1 (`429ff765102cfd84a882766e38a37c2493ee6403`) com a 0.20 (`2d81a883f826f40efa043f9c078ed8f86366d44c`). A base já tinha o cartão da conversa. A resposta por notificação, a memória, a conversa por voz e o atualizador entraram no intervalo. A 0.20 acrescentou o controle da tela de outros apps.

Usei [o desenho das ações](../quantum_agir_android.md) e [o desenho do assistente](../quantum_android.md). As linhas abaixo são da 0.20. Os arquivos Java ficam em `android/codigo/br/quantum/assistente/`. **Todos os casos são de leitura, sem reprodução.** Os exemplos são fictícios. Faltou o Android SDK 35.

## Gravidade alta

### 1. O assistente pode escrever depois de “Parar”

**Onde** — `Mao.java:259–278, 291–300, 313–323, 339–342, 426–434`. **Só leitura.**

1. Flavio toca em “Fazer” para escrever num campo que ainda não está em foco.
2. O serviço confere se a tarefa continua válida e pede ao outro app que coloque o foco no campo. Enquanto aguarda, o cartão pode receber “Parar” ou o serviço pode receber o aviso de tela apagada. Os dois cancelam a tarefa.
3. Ao voltar do pedido de foco, o serviço manda escrever mesmo se o foco falhou ou a tarefa foi cancelada. A verificação seguinte só descarta o resultado. Há ainda uma leitura de tela antes de conferir se um trabalho na fila já foi cancelado.

**Menor correção** — Conferir o cancelamento antes de ler. Se precisar pedir foco, aguardar o resultado e conferir de novo a tarefa, o bloqueio, o app e o campo imediatamente antes de escrever. Se algo mudou ou o foco falhou, encerrar. Isso evita uma nova ordem após “Parar”, sem prometer desfazer uma ordem já entregue ao Android.

### 2. Um “Fazer” pode valer para outra conversa

**Onde** — `Mexer.java:324–336, 345–360` e `Mao.java:226–231, 251–256, 272–276`. **Só leitura.**

1. A conversa aberta é “Turma 1”. O cartão propõe escrever em “Mensagem” e não repete o nome da conversa.
2. O app reutiliza a janela e o mesmo campo para “Turma 2”. Só muda o número no título. O QUANTUM transforma os dois títulos em “Turma #” para ignorar relógios e contadores. Para escrever e confirmar, também ignora o texto em volta do campo.
3. Com o campo vazio na mesma posição, a comparação dá igual. O serviço pode escrever na segunda conversa sem renovar o cartão. Enviar por um passo separado ainda exigiria outro “Fazer”.

**Menor correção** — Preservar os números do título e da identificação da conversa. Conferir também o contexto do campo na escrita e na confirmação. Ignorar apenas contadores identificados como tais. Se não der para distinguir o destino, pedir nova confirmação.

### 3. Uma tela de pagamento pode passar pelo filtro dentro de um app liberado

**Onde** — `Mexer.java:132–145, 280–290, 349–367` e `Mao.java:196–199, 294`. **Só leitura.**

1. Em um app liberado, uma tela nativa mostra o título “Pagamento”, a opção “Pix” e o botão “Confirmar” em três elementos separados, sem preço em reais.
2. O filtro da tela procura expressões como “Confirmar pagamento” em cada elemento isolado. A lista que recusa “Pagamento” e “Pix” isolados é aplicada ao pedido e ao botão, mas os dois avisos estão fora do botão.
3. Um pedido de tocar em “Confirmar” pode ganhar cartão e, após “Fazer”, chegar ao botão. O desenho proíbe agir nessa tela mesmo com aprovação. Não há evidência de transação realizada.

**Menor correção** — Aplicar os sinais fortes de pagamento também aos títulos e às opções da tela inteira, antes de escolher qualquer alvo. Recusar ao encontrar “Pagamento” e “Pix” nesse contexto, inclusive em elementos separados.

### 4. Uma pergunta dentro de um recado pode ser enviada à IA e gravada para a TEIA

**Onde** — `Mexer.java:73–79`, `Interprete.java:86–87, 232–250`, `TelaAssistente.java:241–245, 281–282, 680–694, 711–716` e `Pedidos.java:26–46`. **Só leitura.**

1. Na conversa por voz, o reconhecimento devolve a frase “No WhatsApp, digite você já chegou?” com a interrogação no fim. A ponte está ligada, sem anexo nem conversa marcada como sensível.
2. O ponto de interrogação faz o leitor de passos desistir. A frase vira pergunta comum. A regra que procura recados também não reconhece esse começo.
3. O app grava a frase no arquivo local de pedidos, se houver espaço, e tenta mandá-la à ponte sem cartão. Flavio tinha pedido para escrever no outro app. O arquivo da TEIA não é enviado automaticamente.

**Menor correção** — Antes de gravar ou enviar direto, verificar se a frase tem a forma de um pedido para mexer em outro app, mesmo com interrogação final. Na dúvida, pedir esclarecimento e deixar a frase fora da TEIA. Preservar a pontuação do recado.

### 5. O filtro da voz deixa passar um código que o filtro da tela já reconhece

**Onde** — `Privacidade.java:25–37, 47–66, 75–80, 92–95`, `Pedidos.java:26–46`, `TelaAssistente.java:241–244, 685–694, 707–716` e `Ponte.java:98–109`. **Só leitura.**

1. Com a conversa por voz ativa e a ponte configurada, o microfone capta “884213 é sua confirmação”. É o exemplo fictício de `ProtocoloTest.java:74–77`.
2. Na leitura da tela, a proximidade de “confirmação” esconde o número. Na fala, o bloqueio não usa essa mesma verificação. A frase é tratada como pergunta.
3. Sem anexo ou histórico sensível, o app tenta enviar a frase inteira sem “Fazer”. Ela também pode ficar no arquivo local da TEIA. Para o código de segurança do cartão, a frase “Meu CVV é 123” é barrada para gravação, mas o bloqueio do envio não cobre esse caso.

**Menor correção** — Usar a mesma detecção de código perto de número e de código de segurança do cartão antes de qualquer envio e da gravação para a TEIA. Recusar a frase quando houver segredo.

### 6. Um campo de texto da notificação pode ter outra finalidade

**Onde** — `Notificacoes.java:59–62, 112–129, 135–149` e `TelaAssistente.java:629–638`. **Só leitura.**

1. Uma notificação oferece apenas uma ação com texto livre, por exemplo “Adicionar comentário”, sem indicar ao Android que é uma resposta.
2. O QUANTUM considera esse campo suficiente para oferecer “Enviar esta resposta”. Se houver duas ações marcadas como resposta, escolhe a primeira. O cartão não mostra qual ação foi escolhida.
3. Depois do “Fazer”, o código procura de novo pela chave e hora da notificação e entrega o texto à ação escolhida. O app pode tratá-lo como comentário, com outro público.

**Menor correção** — Exigir uma única ação identificada como resposta, com um único campo livre. Conferir o app criador da ação, vincular a ação e o campo ao cartão e recusar se mudarem. Se a finalidade for incerta, oferecer abrir a conversa.

## Gravidade média

### 7. Uma notificação barrada no resumo ainda pode aceitar resposta

**Onde** — `Aviso.java:66–74, 124–140`, `TelaAssistente.java:575–585, 629–638` e `Notificacoes.java:135–148`. **Só leitura.**

1. Considere uma notificação com botão de resposta, app “BB”, conversa “Atendimento” e pacote de banco reconhecido pelo próprio teste em `ProtocoloTest.java:83`.
2. Para resumir, o código confere o pacote. Para responder, procura palavras proibidas só no nome do app e da conversa. “BB” e “Atendimento” passam. Também pode deixar passar um código quando o título diz “Código de confirmação” e o corpo tem só os dígitos.
3. O cartão oferece enviar. A entrega ainda depende do “Fazer”, embora o desenho exclua essas notificações.

**Menor correção** — Reaproveitar `reservado()` na resposta e procurar código no título, na conversa e no corpo em conjunto. Repetir a verificação na notificação atual antes da entrega.

### 8. O clique em “Fazer” não comprova que Flavio tocou no cartão

**Onde** — `TelaAssistente.java:156–164`, `Mao.java:259–263, 343–348`, `android/res/layout/tela.xml:84–89` e `android/res/layout/mao.xml:31–37`. **Só leitura.**

1. Há um cartão pendente e outro serviço de acessibilidade já autorizado pelo usuário tem permissão para interagir com esse botão.
2. Os filtros de cobertura examinam eventos de toque. O Android também permite acionar um botão acessível por clique, sem uma sequência de toque.
3. Passado o tempo de espera, os dois botões aceitam o clique. Esse limite já existia no cartão principal da 0.1 e se estende ao cartão sobre outros apps. Não encontrei essa capacidade em um app comum sem acesso especial.

**Menor correção** — Vincular a aprovação ao cartão atual e rejeitar cliques sem um gesto válido iniciado após sua liberação. Para preservar o uso com leitor de tela e proteger ações sensíveis mesmo contra gestos simulados, oferecer confirmação pelo sistema com autenticação do aparelho. Só verificar os sinais de cobertura não comprova autoria.

### 9. O aviso de cobertura pode substituir a descrição e deixar “Fazer” ativo

**Onde** — `Mao.java:237–256, 343–348, 362–368`. **Só leitura.**

1. Se o Android entregar ao botão o início de um toque marcado como parcialmente coberto, o código barra esse toque e troca a descrição da ação por um aviso.
2. O alvo e o botão continuam ativos. Se o alvo permanecer igual, a conferência periódica apenas marca a próxima leitura.
3. Depois que a cobertura sai, um toque limpo pode aprovar o passo enquanto o cartão ainda mostra só o aviso.

**Menor correção** — Invalidar o passo exibido ao detectar cobertura, esconder “Fazer” e reconstruir o cartão completo com novo prazo de leitura antes de aceitar outro toque.

### 10. A troca de app nem sempre encerra a tarefa e “Voltar” vale para o sistema inteiro

**Onde** — `Mao.java:40–44, 75, 173–199, 206–221, 251–255, 272–285, 305`. **Só leitura.**

1. Entre dois passos, outro app vem à frente. Durante a busca, a falta de foco é tratada como demora para abrir o app original, por até oito segundos. Eventos de mudança de janela são ignorados.
2. Se o app original voltar nesse prazo, a tarefa pode continuar e oferecer o próximo cartão. Ainda precisa de “Fazer”. Com um cartão já aberto, uma saída breve entre duas leituras também pode passar despercebida.
3. Há risco adicional em “Voltar”. Se o foco mudar depois que a leitura escolheu a janela e antes da ordem, a ação global pode atingir a janela que assumiu o foco.

**Menor correção** — Esperar o app abrir só no início. Depois do primeiro foco válido, invalidar a tarefa ao detectar saída para outro app. Retirar o “Voltar” global enquanto não for possível limitar seu efeito à janela aprovada.

### 11. O aviso final pode mostrar o texto escrito sobre a tela bloqueada

**Onde** — `Mao.java:45, 126–128, 281–285, 329–331, 417–434` e `Mexer.java:44–48`. **Só leitura.**

1. Uma tarefa de um passo termina de escrever. A mensagem “Feito” repete o texto inteiro.
2. Ao concluir, o serviço deixa de receber o aviso de tela apagada e mantém a janela sobre os apps por dez segundos.
3. Se o aparelho bloquear nesse intervalo, falta o aviso que retiraria o cartão. A exposição depende de como o Android exibe essa janela no bloqueio. Não há uma segunda escrita nesse caso.

**Menor correção** — Mostrar apenas “Texto escrito. Confira no app” e manter a retirada automática ao apagar a tela até remover a janela final, inclusive em caso de erro.

### 12. “Perguntar à IA” pode enviar uma pergunta digitada antiga sem exibi-la

**Onde** — `TelaAssistente.java:241–249, 274–292, 685–702, 944–951`. **Só leitura.**

1. Com a ponte ligada, Flavio digita uma pergunta pessoal e a memória responde no celular. A pergunta fica em `paraIa`.
2. Ele muda de assunto, por exemplo pedindo a hora. A pergunta anterior continua guardada. Depois ele diz “perguntar à IA” na conversa por voz.
3. A autorização de envio direto da fala é aplicada à pergunta antiga. Sem histórico sensível, ela pode sair sem o cartão exigido para texto digitado. O que sai é a pergunta de Flavio. Não encontrei envio do conteúdo da nota salva.

**Menor correção** — Mostrar sempre um cartão com a pergunta recuperada, limpar a referência quando o assunto mudar e consumi-la uma única vez.

### 13. A escolha do serviço de voz pode entregar a fala a um app que Flavio não escolheu

**Onde** — `Ouvido.java:141–146, 166–175, 191–205, 225–233` e `TelaAssistente.java:130–138, 816–820`. **Só leitura.**

1. O reconhecimento local está indisponível ou falhou. Os dois serviços preferidos pelo código não estão disponíveis.
2. O app escolhe o primeiro dos outros serviços de reconhecimento disponíveis e exportados, sem conferir qual é o padrão do usuário nem mostrar o nome dele.
3. Se o Android aceitar a conexão, esse serviço passa a cuidar do ditado. O texto que ele devolver pode seguir o caminho de envio direto. O código não permite concluir se o fornecedor envia o áudio à internet.

**Menor correção** — Usar o serviço escolhido no Android. Se não houver um serviço utilizável, mostrar o nome do substituto e pedir autorização antes de iniciar a escuta.

## Gravidade baixa

### 14. Recusar uma instalação pode não contar para o limite de três

**Onde** — `Atualizador.java:93–100, 219–225` e `TelaAssistente.java:975–978, 1168–1176`. **Só leitura.**

1. Flavio recusa a instalação na janela do Android e o sistema informa que ela foi abortada.
2. O código ignora esse resultado junto com os abandonos iniciados pelo próprio app. Cancelar o cartão de confirmação pendente do QUANTUM também só limpa a confirmação.
3. Depois de três recusas desse tipo, a busca automática ainda pode oferecer a mesma versão. Isso contraria o limite descrito em `docs/quantum_android.md:74–75` e não autoriza instalar uma versão antiga.

**Menor correção** — Contar uma recusa por sessão e versão quando a decisão for de Flavio. Separar os abandonos internos para não contá-los.

## Outras verificações por leitura

- **O atualizador usa um endereço fixo** com HTTPS e recusa redirecionamento. O arquivo precisa bater com o SHA-256 anunciado, o pacote, os assinantes atuais e o número anunciado, que tem de superar o instalado (`Atualizador.java:57–62, 121–160, 177–196, 235–245`). O APK fica no cache privado. Não encontrei como um app comum poderia trocá-lo ali. A conferência final do instalador do Android ficou sem teste.
- **A lista de apps liberados começa vazia.** O código procura bancos e lojas pelo pacote e pelo nome, consulta o Android para identificar navegadores e Ajustes e verifica os tipos de campo de senha. A detecção de página interna depende de um elemento visível identificado como `android.webkit.WebView` (`Mexer.java:146–165, 193–204, 233–257`). A leitura não garante cobertura de todas as lojas, navegadores ou telas personalizadas. Abrir Ajustes para Flavio mudar algo é uma função separada de tocar nos controles do Android (`Aparelho.java:133–136`).
- **A tela pública aceita compartilhamento.** O texto recebido vira anexo, e a ação de chamar o assistente usa o texto deixado em memória pelo serviço. Não encontrei uma chamada externa comum que executasse um passo interno. Os serviços exigem permissões especiais do Android e os receptores de instalação e lembretes são privados (`android/AndroidManifest.xml:71–163`, `TelaAssistente.java:189–214`).
- **O envio direto exige ausência de anexo.** O resumo de notificações e o texto da tela passam pelo cartão. A memória mostra as notas localmente (`TelaAssistente.java:285–292, 575–585, 690–716`, `ServicoSessao.java:86–99`, `TelaReservada.java:12–15`). Não encontrei envio automático da tela ou das notas pela ponte.

## O que não consegui testar

Faltou o Android SDK 35 exigido em `android/build.gradle`. Não rodei testes Android, análise do Android Lint, compilação nem instalação. Não chamei modelos ou serviços do aplicativo.

Li os testes em `android/testes/br/quantum/assistente/`. Em `MexerTest.java:51–56` a fila executa na hora. Os casos de parada, troca de conversa e bloqueio cobrem a parada antes do clique, a troca de “Ana” por “Pedro” e o bloqueio antes do “Fazer” (linhas 211–223, 314–331 e 401–410). Eles não resolvem a dúvida sobre parar entre foco e escrita nem sobre dois títulos que só diferem pelo número.

Em aparelho ou emulador, ficaram pendentes as mudanças de foco durante uma ação, o bloqueio com o aviso final, a cobertura parcial, os cliques de acessibilidade, o comportamento real das notificações e a instalação de APKs de teste. Para voz e privacidade, o primeiro teste deve usar uma ponte simulada e conferir que nenhum recado ou código saiu nem entrou no arquivo da TEIA.
