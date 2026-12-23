# QUANTUM no Android: desenho curto (22/12/2026)

**Pedido do Flavio:** o próprio QUANTUM no celular, com acesso ao Android e dando assistência. Não é o botão Q do App
da Universidade. **Estado:** a 0.1 funcionou no celular do Flavio (22/12/2026: instalação e lanterna). A 0.2 traz as notificações.
**Escolha dele (22/12/2026):** o assistente deve entender a tela, cuidar das notificações e agir nos apps, nessa
ordem; nos apps, só com o sim dele antes de cada ação. A 0.1 trouxe a tela, a 0.2 as notificações; agir nos apps
vem numa versão própria.

**Estimativa** (julgamento, sem caso parecido no histórico): 60% a 80% de a 0.1 funcionar no aparelho sem correção
grande; impacto alto.

## O que do QUANTUM atual serve no celular

| Parte | No celular |
|---|---|
| Ponte para a IA (`ponte/worker.js`) | Usada como está, sem Deploy. O app assina como mais um aparelho. |
| Regras: propor antes de agir, texto de fora não é comando, bloqueio de dado pessoal | Reescritas em Java, mais simples. |
| Comandos por frase (`comandos.py`, `compreensao.py`) | Reescritos por regras fixas. |
| Modelos locais (Ollama), guardião do Windows, `agir`, `tela`, biblioteca | Não rodam no Android. |
| Memória, fatos e experiências | Ficam no PC. O celular não lê nem copia nada disso na 0.1. |

## O que a 0.1 faz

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
| Voz | nenhuma: quem ouve é o serviço de voz do celular, que pode mandar o áudio ao fabricante dele | sim |
| Ligar para um contato | nenhuma: o Android entrega só o contato tocado | sim |
| Ser o assistente padrão | escolha do Flavio nas configurações | sim |
| Ler a agenda, os contatos | permissão comum, pedida na hora | precisa do sim dele |
| Lembretes do próprio QUANTUM | mostrar notificações | precisa do sim dele |
| Ler o texto da tela, só ao chamar | ser o assistente padrão; telas protegidas não aparecem | sim |
| Ver, resumir, abrir e limpar notificações | acesso especial **restrito** | na 0.2, depois que ele libera |
| Ler SMS | permissão **restrita** (Android 15) | precisa do sim dele |
| Tocar e digitar em outros apps | acessibilidade, acesso especial **restrito**; equivale ao P12 no PC | depois das notificações, com desenho próprio |

"Restrito": em app instalado por arquivo, o Android bloqueia até o dono abrir Configurações, Apps, QUANTUM, menu ⋮,
"Permitir configurações restritas". Ouvir "ei, QUANTUM" o tempo todo fica fora: exigiria microfone sempre ligado.

## Notificações (0.2)

- Só olha quando o Flavio pede ("ver as notificações", "resumir as notificações do WhatsApp"). Não reage à chegada de
  nenhuma, não guarda histórico e não responde mensagens.
- Ver só mostra na tela, sem voz. Resumir mostra no cartão o texto que vai para a IA. Abrir e limpar pedem o "Fazer".
- Limpar tira só o que o cartão mostrou: o que chegou ou mudou depois fica.
- Códigos de confirmação aparecem como "[código escondido]" quando reconhecidos. Notificações secretas são puladas.
- Quem libera o acesso dá ao app a leitura de todas as notificações; o limite acima é do código, não do Android.

## O que sai e o que fica no celular

- Sai só para a ponte, depois do cartão: a pergunta e, se houver, o texto da tela ou das notificações mostrado no cartão ou as trocas anteriores
  da conversa.
  E-mail, telefone, CPF, cartão e senha evidentes são barrados. É uma rede de proteção, não garantia.
- Ação do Android leva o texto ao app escolhido (pesquisa e rota vão para o buscador e o mapa).
- **Gravado no celular:** o endereço da ponte e a chave do aparelho (cofre do Android, não exportável). Conversa, texto da tela, notificações,
  perguntas e histórico não são gravados. O backup do Android está desligado para o app.
- Esta é uma gravação nova feita pelo código: entra na lista de parada e só vale com o sim do Flavio ao juntar.

## Instalação e regra do Google

- O app é instalado por arquivo (APK). Desde 30/09/2026 o Brasil exige desenvolvedor verificado nas lojas
  participantes. A página do Google diz que app não registrado ainda pode ser instalado por fora das lojas, mas que a
  experiência pode mudar conforme o caminho (fluxo avançado). Pode aparecer aviso extra; isso só se confirma no aparelho.
- Alternativa se bloquear: conta de distribuição limitada, gratuita e sem documento.

## Limites conhecidos

- As frases são por regras: um jeito diferente de pedir pode virar pergunta. Nada acontece sem o cartão.
- O alarme do Android não aceita data: "amanhã" vira a próxima vez que der a hora, e o cartão avisa.
- A auditoria do código (`auditar codigo`) lê só Python: o Java é coberto pelos testes do app, não pelas regras R1 a R4.
- O Android obriga o assistente a declarar um serviço de voz. O nosso só recusa. Falta ver no aparelho se isso atrapalha
  o ditado de outros apps; se atrapalhar, basta voltar ao assistente anterior nas configurações.
- O instalador de teste usa uma chave provisória. Trocar a chave obriga a desinstalar e autorizar o aparelho de novo.

## Fontes (conferidas em 22/12/2026)

- Assistente e captura da tela: https://developer.android.com/training/articles/assistant
- Quem pode ser assistente: https://source.android.com/docs/core/permissions/android-roles
- Configurações restritas: https://support.google.com/android/answer/12623953 (como liberar) e
  https://9to5google.com/2024/09/12/android-15-sideloaded-apps-restrictions/ (lista do Android 15, fonte não oficial)
- Verificação de desenvolvedores: https://developer.android.com/developer-verification/guides
