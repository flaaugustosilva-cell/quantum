# Rodada 009 · Android 0.29 (29)
Base 38d8fd2, cujo antecessor tem o mesmo Android de 3da71e1. Sem APK nesta rodada.
Para parar a chamada, diga “desligue o modo de chamada por voz” e confira no cartão. A conversa atual continua.
“Liberar todos os apps” orienta a selecionar um de cada vez. Nenhum acesso em lote.
Na 0.29, falha, tempo esgotado ou interrupção da leitura de um cartão exigem toque. O “sim” falado em pedido simples depende de leitura concluída e do mesmo cartão ainda aberto. Nunca vale para o Guardião do PC.
O pedido seguinte do Guardião deve aparecer mesmo que chegue durante o envio do anterior.

# QUANTUM no Android: desenho curto (22/12/2026)

**Pedido do Flavio:** o próprio QUANTUM no celular, com acesso ao Android e dando assistência. Não é o botão Q do App
da Universidade. **Estado:** a 0.1 funcionou no celular do Flavio (22/12/2026: instalação e lanterna). A 0.2 traz as notificações, mas o
Play Protect barrou a instalação dela por arquivo. A 0.3 acrescenta a atualização pelo próprio app e vai pelo PC, por Wi-Fi.
**Escolha dele (22/12/2026):** o assistente deve entender a tela, cuidar das notificações e agir nos apps, nessa
ordem; nos apps, só com o sim dele antes de cada ação. A 0.1 trouxe a tela, a 0.2 as notificações; agir nos apps
vem numa versão própria (desenho: `docs/quantum_agir_android.md`).

**Estimativa** (julgamento, sem caso parecido no histórico): 60% a 80% de a 0.1 funcionar no aparelho sem correção
grande; impacto alto.

## O que do QUANTUM atual serve no celular

| Parte | No celular |
|---|---|
| Ponte para a IA (`ponte/worker.js`) | Usada como está, sem Deploy. O app assina como mais um aparelho. |
| Regras: propor antes de agir, texto de fora não é comando, bloqueio de dado pessoal | Reescritas em Java, mais simples. |
| Comandos por frase (`comandos.py`, `compreensao.py`) | Reescritos por regras fixas. |
| Modelos locais (Ollama), guardião do Windows, `agir`, `tela`, biblioteca | Não rodam no Android. |
| Memória, fatos e experiências | Ficam no PC. O celular não lê nem copia nada disso; a memória da 0.8 é outra, só do celular. |

## O que a 0.1 faz

- **Início com botões (0.25):** Meu dia, Estudar, Notificações, Lembrete, Mensagem e Usar um app; o resto fica em "Mais".
  Depois de cada resposta aparecem os próximos passos prováveis. O botão de confirmar diz a ação (Enviar, Lembrar, Limpar):
  onde este documento fala em "Fazer", é esse botão. Sem cartão, só botão que abre uma tela ou se desfaz (lanterna, música,
  câmera, mapa, pesquisa, escolher contato ou app de mensagem, lembrete com "Desfazer", apagar lembrete com "Desfazer" e tirar app da lista).
  Enviar, perguntar à IA, limpar, esquecer, liberar e mexer em app continuam no cartão, que ignora toques nos primeiros
  0,8 s quando nasce de um botão. As cores são as do App da Universidade.
- Abre pelo ícone, pelo gesto de assistente do Android ou pelo menu "Compartilhar" e "Perguntar ao QUANTUM".
- Entende por texto ou voz: abrir app, alarme, timer, lanterna, volume, ligar, mensagem, rota, pesquisa, agenda,
  bateria, hora e espaço livre.
- **Entende a tela:** chamado como assistente, recebe do Android o texto da tela aberta. Pula senhas e telas protegidas,
  troca e-mail, telefone, CPF e cartão por "[removido]" e mostra no cartão exatamente o que vai para a IA.
- O resto vira pergunta para a IA, pela ponte.
- **Toda ação mostra um cartão e espera o toque em "Fazer".** Ligar, enviar mensagem e salvar evento têm o último
  toque no app do próprio Android.
- A resposta da IA é só texto: nunca vira ação. Texto compartilhado de outro app só pode virar pergunta.

## Permissões

| Função | Permissão | Na 0.1 |
|---|---|---|
| Perguntar à IA | internet (automática) | sim |
| Alarme e timer | criar alarme (automática) | sim |
| Conversa por voz (0.14) | microfone, só com a tela aberta e "Ouvindo" à vista; o serviço de voz do celular pode mandar o áudio ao fabricante dele | sim |
| Ligar para um contato | nenhuma: o Android entrega só o contato tocado | sim |
| Ser o assistente padrão | escolha do Flavio nas configurações | sim |
| Ler a agenda | permissão comum, pedida na hora | na 0.7 |
| Ler os contatos | permissão comum, pedida na hora | precisa do sim dele |
| Lembretes do próprio QUANTUM | mostrar notificações (pedida na hora); alarme na hora certa e aviso de que o celular ligou (automáticas) | na 0.7 |
| Ler o texto da tela, só ao chamar | ser o assistente padrão; telas protegidas não aparecem | sim |
| Ver, resumir, abrir e limpar notificações | acesso especial **restrito** | na 0.2, depois que ele libera |
| Ler SMS | permissão **restrita** (Android 15) | precisa do sim dele |
| Tocar e digitar em outros apps | acessibilidade, acesso especial **restrito**; equivale ao P12 no PC | na 0.20, com as regras de `docs/quantum_agir_android.md` |
| Autorizar pedidos do PC | notificações e microfone (pedidos na hora); digital e aviso fixo (automáticas) | programado, desligado, não publicado |

"Restrito": em app instalado por arquivo, o Android bloqueia até o dono abrir Configurações, Apps, QUANTUM, menu ⋮,
"Permitir configurações restritas". Ouvir "ei, QUANTUM" o tempo todo ficou fora na 0.1; em 26/12/2026 o Flavio escolheu ter, desligado de
fábrica: ver `quantum_voz_android.md`.

## Notificações (0.2)

- Só olha quando o Flavio pede ("ver as notificações", "resumir as notificações do WhatsApp"). Não reage à chegada de
  nenhuma e não guarda histórico.
- **Responder (0.5):** só a conversa do cartão, com o texto exato que o Flavio disse, depois do "Fazer". Desenho e limites:
  `docs/quantum_agir_android.md`.
- Ver mostra na tela; em voz alta, só se ele disser "leia" ou escolher "Tudo" em Voz das respostas (0.28). Resumir mostra no cartão o texto que vai para a IA e deixa de fora o que parece banco,
  pagamento ou senha, dizendo quantas ficaram (0.9). A tela de apps desse tipo também não é lida. Banco aberto no
  navegador ainda é lido, só com os números escondidos. Abrir e limpar pedem o "Fazer".
- Limpar tira só o que o cartão mostrou: o que chegou ou mudou depois fica.
- Códigos de confirmação aparecem como "[código escondido]" quando reconhecidos. Notificações secretas são puladas.
- Quem libera o acesso dá ao app a leitura de todas as notificações; o limite acima é do código, não do Android.

## Atualização pelo próprio app (0.3)

- Ao abrir (no máximo a cada 10 minutos) ou em Ajustes, "Procurar atualização", o app lê `versao.json` em
  `flaaugustosilva-cell.github.io/universidade-pessoal-app/android/`. Só esse endereço, por HTTPS, sem enviar dado nenhum.
- Só aceita instalador com o SHA-256 anunciado, o mesmo pacote, a mesma assinatura e versão maior. O Android confere a
  assinatura de novo.
- Instala quando o Flavio sai do app e não há texto digitado nem cartão aberto; antes, avisa que a conversa da tela se apaga (0.10). No Android 12 ou mais novo pede
  para dispensar o toque; se o sistema exigir, aparece um cartão. Depois de 3 recusas da mesma versão, só tenta a pedido.
- Duas permissões novas: instalar apps (o Flavio libera uma vez) e atualizar sem toque (automática).
- Publicar cada versão no GitHub público precisa do sim do Flavio. Ele autorizou da 0.3 à 0.6, uma de cada vez (22 e 23/12/2026).
- Quem tiver a chave de assinatura e acesso ao repositório público pode atualizar o app. A chave nunca vai para o Git.

## Universidade (0.6; dentro do QUANTUM desde a 0.18)

O botão "Estudar" abre a Universidade numa aba do Chrome dentro do próprio QUANTUM (Custom Tab). Ela usa o armazenamento do Chrome,
onde o progresso já está gravado, então nada precisa ser levado. "Voltar" retorna à conversa. Assim basta um ícone, o do livro e da
órbita, e o app instalado pelo Chrome pode ser removido depois de o Flavio ver o progresso e salvar uma cópia.

- Uma janela própria (WebView) teria armazenamento separado e começaria do zero.
- Se o app antigo foi instalado por outro navegador, o progresso está lá: o QUANTUM continua abrindo por ele e avisa para não remover.
- Desde a 0.19 o app pede ao Chrome a tela cheia (Trusted Web Activity). A barra só some quando
  `/.well-known/assetlinks.json` estiver na raiz de `flaaugustosilva-cell.github.io`, o que exige um repositório público com
  esse nome. O arquivo diz só o nome do app e a impressão pública da assinatura. Sem ele, a página abre com a barra.
- Limpar os dados do Chrome apaga o progresso, como antes.

## Lembretes e agenda (0.7)

- Lembrete só nasce depois do "Fazer", com o dia e a hora no cartão. Toca uma vez, como aviso do QUANTUM, e volta a ser
  marcado se o celular reiniciar. Até 50 lembretes. Não repete e não aceita data como "dia 25": nesses casos ele explica.
- Se os avisos estiverem desligados na hora, o lembrete fica guardado e aparece num cartão quando o app abrir.
- "Como está meu dia?" (0.13): agenda e lembretes de hoje e a contagem de notificações por app, só na tela e sem a IA.
- Agenda: lida só quando o Flavio pergunta, mostrada na tela e lida em voz alta só se ele quiser (0.28). Não é gravada nem enviada à IA.
- Forçar a parada do app silencia os lembretes até ele ser aberto de novo: é regra do Android.

## Memória (0.8)

- Só entra o que o Flavio manda guardar, depois do "Fazer". Até 200 anotações, na área privada do app.
- As anotações aparecem na tela, são lidas em voz alta só se ele quiser (0.28), e nunca vão para a IA. Quando a memória responde, a IA
  não é chamada (0.11); "perguntar à IA" manda a pergunta, sem a anotação.
- Recusa o que fala de senha ou tem número com cara de CPF, cartão ou documento. É uma rede de proteção, não garantia.
- "Esqueça…" apaga exatamente o que o cartão lista. Desinstalar o app apaga tudo: não há cópia em outro lugar.
- A tela do QUANTUM não entrega texto a nenhum assistente, nem a ele mesmo.
- Ao falar em vez de digitar, o áudio passa pelo serviço de voz do celular, como em qualquer pedido.

## Conversa por voz (0.14)

- "Falar" liga e "Parar" desliga. O app ouve uma frase, responde em voz alta (0.28) e volta a ouvir. O som nunca é gravado.
- Pausa enquanto fala, com cartão aberto (menos para ouvir o "sim" das ações simples, 0.28), resposta chegando ou outra janela na frente. Desliga ao sair, com 2 minutos de silêncio ou pausa e com
  15 minutos sem toque na tela.
- Vai direto para a IA só a pergunta falada. Recado, memória, texto da tela ou de notificações e tudo o que é digitado têm cartão.
- Recado é reconhecido por regras (`Interprete.pareceAcao`): cobre os jeitos comuns, não todos.
- Prefere o reconhecimento no próprio aparelho; se ele não souber português ou falhar duas vezes, usa o serviço de voz do celular.
- Formato dos pedidos, combinado com a TEIA: um JSON por linha com `v`, `origem`, `quando`, `texto` e `entendido`. Lembrete, recado, endereço,
  memória e dado pessoal evidente não entram.

## Autorizar pedidos do PC (programado, não publicado)

- Ajustes, "Autorizar pedidos do PC pelo celular". Desligado até o cadastro, que cria duas chaves no cofre do Android e mostra um código que
  é digitado uma vez no PC. Um aviso fixo e discreto fica à vista enquanto espera.
- O pedido aparece no alto de qualquer tela, sem o conteúdo. O toque abre uma tela curta que lê o texto, aceita "não" falado e só autoriza com a
  digital (ou o rosto, nos celulares em que o Android o considera seguro), um pedido por vez, por 2 minutos. No silencioso, não lê sozinha.
- O texto chega cifrado, some depois da resposta e não é gravado. A tela não sai em prints. Uma janela por cima bloqueia o toque de autorizar.
- Volta a esperar quando o celular liga e quando o app se atualiza. Não desenha por cima de outros apps nem usa serviço do Google.
- Sem medida: gasto de bateria e atraso com a tela apagada. Lado do PC: `docs/item22i_celular_guardiao.md`, no ramo `claude/guardiao-celular`.

## O que sai e o que fica no celular

- Sai só para a ponte, depois do cartão ou, na conversa por voz, direto quando é uma pergunta falada que não parece recado: a pergunta e, se houver, o texto da tela ou das notificações mostrado no cartão ou as trocas anteriores
  da conversa.
  E-mail, telefone, CPF, cartão e senha evidentes são barrados. É uma rede de proteção, não garantia.
- Ação do Android leva o texto ao app escolhido (pesquisa e rota vão para o buscador e o mapa).
- **Gravado no celular:** o endereço da ponte, a chave do aparelho (cofre do Android, não exportável), os lembretes que ainda não tocaram, as anotações
  da memória, o texto de perguntas e pedidos simples falados na conversa por voz (até 1 MB, para a TEIA; Ajustes mostra, copia e apaga), quantas
  vezes uma atualização foi recusada e, até instalar, o instalador baixado. Conversa, texto da tela, notificações,
  perguntas e histórico não são gravados. O backup do Android está desligado para o app.
- Esta é uma gravação nova feita pelo código: entra na lista de parada e só vale com o sim do Flavio ao juntar.

## Instalação e regra do Google

- **Play Protect (22/12/2026):** bloqueou a 0.2 no celular do Flavio. Ele barra app baixado por navegador, mensagem ou
  gerenciador de arquivos que declara acesso a notificações, acessibilidade ou SMS. Não desligar o Play Protect nem
  disfarçar o app. Escolha do Flavio: instalar pelo PC, por Wi-Fi, com o `adb` oficial do Google.
- Se a atualização pelo próprio app também será aceita, só o aparelho confirma. Se não for, repete-se a instalação pelo PC.
- A 0.1 foi instalada por arquivo (APK). Desde 30/09/2026 o Brasil exige desenvolvedor verificado nas lojas
  participantes. A página do Google diz que app não registrado ainda pode ser instalado por fora das lojas, mas que a
  experiência pode mudar conforme o caminho (fluxo avançado). Pode aparecer aviso extra; isso só se confirma no aparelho.
- Alternativa se bloquear: conta de distribuição limitada, gratuita e sem documento.

## Limites conhecidos

- As frases são por regras: um jeito diferente de pedir pode virar pergunta. Nenhuma ação acontece sem o cartão.
- O alarme do Android não aceita data: "amanhã" vira a próxima vez que der a hora, e o cartão avisa.
- A auditoria do código (`auditar codigo`) lê só Python: o Java é coberto pelos testes do app, não pelas regras R1 a R4.
- Para a 0.2: a resposta sobre a tela entra na conversa, e a pergunta seguinte a leva junto. O cartão diz quantas trocas
  vão, mas não avisa que uma delas fala da tela.
- O Android obriga o assistente a declarar um serviço de voz. O nosso só recusa. Falta ver no aparelho se isso atrapalha
  o ditado de outros apps; se atrapalhar, basta voltar ao assistente anterior nas configurações.
- O instalador de teste usa uma chave provisória. Trocar a chave obriga a desinstalar e autorizar o aparelho de novo.

## Fontes (conferidas em 22/12/2026)

- Assistente e captura da tela: https://developer.android.com/training/articles/assistant
- Quem pode ser assistente: https://source.android.com/docs/core/permissions/android-roles
- Configurações restritas: https://support.google.com/android/answer/12623953 (como liberar) e
  https://9to5google.com/2024/09/12/android-15-sideloaded-apps-restrictions/ (lista do Android 15, fonte não oficial)
- Play Protect: https://developers.google.com/android/play-protect/warning-dev-guidance
- Instalar por Wi-Fi: https://developer.android.com/tools/adb
- Verificação de desenvolvedores: https://developer.android.com/developer-verification/guides

## 0.28: mais voz e uma autorização só

- `Fala.java`: responde em voz alta quando o pedido vem por voz, só com uma voz que funciona dentro do celular. O microfone e a escuta de "Quantum" param enquanto ele fala.
- O que é pessoal fica na tela até o Flavio dizer "leia" ou tocar em Ouvir. Em Mais, Voz das respostas, dá para escolher Tudo, Menos o pessoal ou Nada.
- `Varios.java`: um pedido com até 6 tarefas vira um cartão só, com tudo listado. Só uma tarefa pode abrir outra tela, e ela fica por último. Mensagem, resposta e memória vão até o fim da frase.
- "Sim" falado (escolha dele em 28/12/2026): só para lanterna, volume, música, alarme, timer, lembrete e abrir app, com o celular desbloqueado e o cartão lido inteiro. O microfone aberto para isso fecha com o cartão. Qualquer pessoa por perto pode dizer "sim": é o risco aceito nessas ações.
- Em outros apps, ver `quantum_agir_android.md`.
