# QUANTUM no Android: agir nos apps (desenho, 22/12/2026)

**Estado:** o Flavio escolheu o caminho A (22/12/2026). Programado na 0.5; funcionou no celular dele em 23/12/2026. O B não foi programado.
**O que já vale:** ele quer que o QUANTUM aja nos apps, só com o sim dele antes de cada ação.

## Dois jeitos de agir

| | A. Responder pela notificação | B. Tocar e digitar na tela |
|---|---|---|
| Exemplo | "responder a Mari no WhatsApp: chego em 10 minutos" | "no Spotify, tocar minha lista de treino" |
| Permissão nova | nenhuma: usa o acesso às notificações já liberado | acessibilidade: ver e controlar a tela de qualquer app |
| Alcance | mensagens que têm notificação aberta e botão de responder | quase qualquer app |
| Risco | baixo: o texto sai só para a conversa do cartão | alto: é o acesso que os golpes de banco usam |
| Chance de funcionar no aparelho | 70% a 85% | 35% a 60% |

As chances são julgamento, com poucos casos parecidos no histórico (0.1 a 0.4 no celular e P12 no PC).

## A. Responder pela notificação (recomendado para a 0.5)

1. O Flavio diz a quem e o quê. O QUANTUM não inventa nem melhora o texto; a IA não participa.
2. O cartão mostra app, conversa, última mensagem recebida e o texto exato. Só "Fazer" envia. Enviar não tem volta.
3. Se houver mais de uma conversa com o nome pedido, ele pergunta qual, em vez de escolher.
4. Se a conversa mudou depois do cartão, não envia: mostra o cartão de novo.
5. Não responde a notificação sem botão de resposta, de banco, de senha ou de código de confirmação.
6. Nada é guardado. O texto vai só para o app da conversa.

## B. Tocar e digitar na tela (depois, se ainda fizer falta)

- Uma ação por vez, com cartão e "Fazer" em cada uma, como o `agir` do PC (P12).
- Só em apps que o Flavio puser numa lista, que começa vazia. Banco, pagamento, loja, senha e configurações do Android
  ficam fora sempre, pela mesma lista de bloqueio do P12.
- O alvo é um botão ou campo pelo nome que aparece na tela, nunca um ponto solto. Se o botão sumiu ou mudou, para.
- O texto da tela é conteúdo, nunca ordem. Um botão de parar fica visível enquanto a função estiver ligada.
- Limites conhecidos: com a Proteção Avançada do Android 17 ligada, o sistema corta esse acesso para apps que não são de
  acessibilidade. Alguns apps, como os de banco, podem se recusar a abrir com ele ligado; isso não foi medido aqui. O Play
  Protect também pode barrar a atualização que trouxer esse pedido.

## Critério de pronto da A, fixado antes de medir

No celular do Flavio: 3 respostas em 3 chegam à conversa certa com o texto exato, "Cancelar" não envia nada, e uma
notificação sem botão de resposta gera explicação em vez de erro. Orçamento de 3 tentativas.

## Fontes (22/12/2026)

- Resposta direta pela notificação: https://developer.android.com/develop/ui/views/notifications/build-notification
- Serviço de acessibilidade: https://developer.android.com/guide/topics/ui/accessibility/service
- Proteção Avançada: https://www.androidauthority.com/android-17-beta-2-advanced-protection-mode-accessibility-apps-3648860
