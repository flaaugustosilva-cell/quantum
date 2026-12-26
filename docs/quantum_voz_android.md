# Chamar o QUANTUM pela voz no celular, com o app fechado (desenho)

Pedido do Flavio, por voz, em 26/12/2026: "introduzir a ativação do Quantum por voz. Mesmo não abrindo os aplicativos, tanto
no PC quanto no celular." Nada disto está programado nem publicado. Entra depois da 0.25 (`a186ae2`).

## O que o Android permite a um app comum (conferido em 26/12/2026)

- **Microfone com o app fechado:** só com um serviço de primeiro plano do tipo `microphone`, com aviso fixo e a permissão de
  microfone, que ele já dá na conversa por voz. Em regra, o serviço precisa começar com o app aberto. Há uma exceção para o app que
  oferece o serviço de assistente (`VoiceInteractionService`), e o QUANTUM oferece um.
  [Regras de início](https://developer.android.com/develop/background-work/services/fgs/restrictions-bg-start),
  [tipos de serviço](https://developer.android.com/develop/background-work/services/fgs/service-types).
- **Depois de reiniciar:** o Android não deixa começar o microfone pelo aviso de "ligou", "com algumas exceções". O caminho previsto
  é o Android ligar o serviço do assistente escolhido, e ele começar a escuta. Só vale com o QUANTUM escolhido como assistente do
  celular. Falta provar no aparelho.
- **Tela apagada:** possível, mas o processador fica acordado. O chip de baixo consumo do "Ok Google" não é aberto a apps comuns.
  A União Europeia mandou abrir, no território dela, até agosto de 2027
  ([resumo](https://openhomefoundation.org/blog/a-big-win-for-android-interoperability/)); não contar com isso no Brasil.
- **Prova de que dá:** o Home Assistant faz igual: precisa ser o assistente padrão, detecta no aparelho, funciona bloqueado, marca
  a função como experimental e avisa de "impacto perceptível" na bateria
  ([documentação](https://home-assistant.io/voice_control/android/)).
- O Android 12 ou mais novo mostra o ponto verde o tempo todo. É bom: a escuta nunca é escondida.

## Detectores comparados

| Opção | Custo e licença | Decisão |
|---|---|---|
| sherpa-onnx KeywordSpotter | Apache-2.0, uns 5 MB (medida da conversa do PC) | **Candidato**: o mesmo no PC e no celular |
| openWakeWord | código Apache-2.0; modelos prontos só para uso não comercial; treina com inglês | Reserva |
| microWakeWord | pequeno, usado pelo Home Assistant; exige treinar a palavra | Reserva |
| Vosk pequeno em português | Apache-2.0, 31 MB, uns 300 MB de memória | Pesado para escuta contínua |
| Porcupine | exige chave de uma empresa | Não: dependência de conta |
| Reconhecedor do próprio Android em laço | grátis | Não: é feito para frases curtas e o som pode ir ao Google |

O QUANTUM não usa hoje nenhuma biblioteca de terceiros no celular. O detector seria a primeira.

## Como funcionaria

1. Em Mais, "Chamar por voz" liga e desliga. Vem **desligado**. O aviso fixo tem o botão **Parar de ouvir**.
2. O detector recebe o som em pedaços na memória e joga fora. Nada é gravado nem enviado antes da palavra.
3. Ouviu a palavra: um som curto, o QUANTUM aparece em "Ouvindo" e escuta **um** pedido, como na conversa por voz. A partir daí
   quem transforma a fala em texto é o celular ou o serviço de voz dele, e o som pode sair do celular, como já é hoje.
4. A palavra **não autoriza nada** e não prova quem falou. Cartões e a digital continuam. Com o celular bloqueado, só hora,
   bateria e perguntas; o que é pessoal (agenda, notificações, memória) e qualquer ação pedem desbloqueio.
5. Para em ligação, quando outro app usa o microfone, com economia de bateria ligada ou abaixo de 20%.

## Bateria: ESTIMATIVA, não medida

Com a tela apagada, a escuta impede o celular de dormir: estimo de 1 a 3 pontos por hora, algo entre 10 e 30 por dia. Só com a tela
ligada ou carregando, estimo 1 a 5 por dia. Não achei medida confiável publicada. A conta certa sai no aparelho dele: uma noite com e
outra sem, pela tela de bateria do Android.

## Critério de pronto (fixado antes de medir)

- 18 de 20 chamadas atendidas a 1 metro, em sala quieta, e 14 de 20 com TV ligada.
- No máximo 1 ativação errada em 8 horas de uso comum.
- Volta sozinho depois de reiniciar, sem abrir o app, em 3 de 3.
- Até 5 pontos de bateria por dia no modo recomendado.

Estimativa: 40% a 65% de cumprir tudo na 1ª tentativa; impacto alto. O histórico tem um caso parecido (a conversa por voz, que
funcionou no aparelho). Riscos: palavra dita por voz real, fabricante que mata serviços e o reinício.

## O que é do Flavio decidir

Escutar sempre ou só com a tela ligada ou carregando. Recomendado: tela ligada ou carregando.
