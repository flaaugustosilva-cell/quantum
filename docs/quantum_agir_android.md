# QUANTUM no Android: agir nos apps (desenho, 22/12/2026)

**Estado:** o A está no app desde a 0.5 e funcionou no celular dele em 23/12/2026. O B foi programado na 0.20 (24/12/2026), a pedido do
Flavio; falta testar no aparelho.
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

### Como ficou na 0.20

- Regras em `Mexer.java`; quem age é `Mao.java`, um serviço de acessibilidade que só o Flavio liga e pode desligar em Ajustes.
- "Pesquise X" e "digite X em Pesquisar" abrem antes o botão da pesquisa, se o campo estiver escondido, com um "Fazer" a mais (0.21).
- Passos: tocar, escrever, confirmar no teclado (Android 11 ou mais novo), rolar e voltar. Até 6 por pedido, um "Fazer" para cada.
- "Parar" fica à vista durante a tarefa. Parado, o serviço não olha a tela e não aparece.
- Navegadores ficam fora, porque neles pode haver um banco. Pela mesma razão, para em página da internet aberta dentro de um app.
- O cartão guarda a posição do alvo, o que há em volta e o alto da tela. Se algo mudou, pede de novo.
- A IA não participa: os passos são só os que ele disse.
- Limites: as listas de palavras não reconhecem toda tela de pagamento; um alvo coberto por outra parte do mesmo app ainda conta como visível;
  no Android 14 ou mais novo, um app pode esconder partes da tela deste acesso, e o QUANTUM não fica sabendo.

### Como ficou na 0.28

- Pedido do Flavio (28/12/2026): "só uma autorização única". O cartão do começo lista os passos e vale para o pedido todo.
- Segue sem outro toque: pesquisar (abrir, escrever em campo vazio e confirmar), abas que só mostram outra parte do app, item de lista com exatamente o mesmo nome, e rolar.
- Pede "Fazer" na hora: todo o resto, como botões soltos, enviar, publicar, apagar, ligar, chaves, voltar, escrever numa conversa, nome só parecido e tela de escolher para quem.
- Antes de cada passo há 1,5 segundo com o alvo contornado e "Parar" à vista. As telas proibidas continuam proibidas.
- Limite: a lista de palavras não conhece todo app. Um item de lista com nome comum pode ter efeito que o nome não diz.
- Em "apps liberados", "Pedir em cada passo" volta ao jeito da 0.20.

**Critério de pronto da B, fixado antes de medir:** no celular dele, 3 pedidos em 3 tocam o lugar certo só depois do "Fazer"; "Parar" encerra;
um app fora da lista e um de banco são recusados. Orçamento de 3 tentativas.

## Critério de pronto da A, fixado antes de medir

No celular do Flavio: 3 respostas em 3 chegam à conversa certa com o texto exato, "Cancelar" não envia nada, e uma
notificação sem botão de resposta gera explicação em vez de erro. Orçamento de 3 tentativas.

## Fontes (22/12/2026)

- Resposta direta pela notificação: https://developer.android.com/develop/ui/views/notifications/build-notification
- Serviço de acessibilidade: https://developer.android.com/guide/topics/ui/accessibility/service
- Proteção Avançada: https://www.androidauthority.com/android-17-beta-2-advanced-protection-mode-accessibility-apps-3648860
