# Comando de voz no PC

Pedido do Flavio em 24/12/2026: levar para o PC o comando de voz que já funciona no celular.

## Como funciona

1. O botão **Falar** da janela do QUANTUM abre o microfone. Ele vira **Parar de ouvir**.
2. Cada frase vira texto no próprio PC e entra como um pedido digitado. A resposta sai por escrito.
3. Depois da resposta, ele volta a ouvir sozinho.

A voz pede, mas não autoriza. Enquanto o QUANTUM trabalha, pergunta algo ou espera o guardião, o microfone fica fechado, e
o que for dito é descartado. Uma gravação dizendo "sim" não aprova nada.

| Situação | O que acontece com a frase |
|---|---|
| Modo local | vai direto |
| Modo nuvem, Groq ou automático | para no campo de texto e espera o clique em Enviar |
| `usar…`, `verificar…`, `planejar` ou `pensar ligado/desligado`, `limpar fontes`, `corrigir rota`, `agir liberar`, `sair`, "meu nome é…" | espera o clique, em qualquer modo |
| Já há texto digitado no campo | junta ao texto e espera o clique |
| "parar", "pare de ouvir" | desliga o microfone (o freio continua no botão Parar tudo) |

Uma pausa de 1 segundo encerra a frase. Uma frase ouvida enquanto você digita não entra no campo. O botão Parar tudo também desliga o microfone.

Desliga sozinho com 2 minutos de silêncio ou de pausa, e com 15 minutos sem clique ou tecla na janela, como no celular.

## Chamar pela voz, com a janela fechada (26/12/2026)

Pedido do Flavio por voz: "ativação do Quantum por voz. Mesmo não abrindo os aplicativos, tanto no PC quanto no celular".

1. O botão **Chamar pela voz**, no alto da janela, liga a espera. Ela vem desligada sempre que o QUANTUM abre.
2. Com o ícone de sempre (`--sempre`), o X só minimiza. O QUANTUM continua ali e espera "**Ei, Quantum**".
3. Uma **placa** no canto da tela, por cima de tudo, mostra que o microfone está aberto, com o botão **Desligar**.
4. Ao ouvir a chamada, a janela aparece e faz o pedido dito na mesma frase ("Ei, Quantum, que horas são?"). Se veio só a chamada, ela espera o
   pedido por 10 segundos. É um pedido por chamada; depois ela volta a esperar.

Regras:

- A chamada não prova quem falou e não autoriza nada. O pedido segue a tabela acima, e fora do modo local ainda espera o clique em Enviar.
- O microfone da espera fecha enquanto o QUANTUM trabalha, pergunta, espera o guardião ou ouve pelo botão Falar. A placa some junto.
- Parar tudo, o botão Desligar da placa, o próprio botão e fechar o programa desligam a espera.
- Se o microfone some (tirado da tomada, computador que dormiu), a placa avisa e ele tenta de novo a cada 15 segundos.

**Duas conferências.** Enquanto espera, só trabalha um detector pequeno, que não entende palavras. Quando o som parece a chamada, os últimos 2,5
segundos e o que vem depois (no máximo 40 segundos) passam pelo reconhecedor do botão Falar, e só valem se a frase começar por ela. Se for engano, nada aparece na
conversa nem é guardado: só a placa muda por alguns segundos.

### O detector e as medidas

Os critérios foram escritos antes de medir: 90% das chamadas no silêncio, 80% com ruído a 10 dB, 5% de um núcleo e 100 MB. O de enganos veio da conversa do
celular: no máximo 1 em 8 horas.

| Via | Chamadas ouvidas no silêncio | Com vozes ao fundo (10 dB) | Situação |
|---|---|---|---|
| Detector pronto em inglês (sherpa-onnx gigaspeech 3.3M) | 26 a 27 de 36 | 10 a 15 de 36 | reprovado |
| Próprio, 1ª e 2ª tentativas | perdia metade quando o pedido vinha na mesma frase | | reprovado |
| **Próprio, 3ª tentativa** | **68 de 68** | **60 de 68** | escolhido, limiar 0,7 |

- Com ruído chiado a 10 dB: 68 de 68. Com a segunda conferência, no silêncio: 62 de 68 (as perdidas viraram "E quando" ou "E quantos", que a conferência recusa de propósito). As regras de escrita dessa conferência foram ajustadas olhando essas mesmas 68 frases.
- **Enganos** em 3,2 horas de fala lida que ficaram fora do treino: o detector se enganou 11 vezes, e a segunda conferência barrou as 11. Mais 1,3 hora
  usada para escolher o detector: 4 enganos, todos barrados. São 4,5 horas sem nenhum engano aceito: **ainda não provam** o critério de 8 horas.
- **Peso enquanto espera**, medido num núcleo da nuvem: 0,023 s de processador por segundo (2,3% de um núcleo) e uns 50 MB. O reconhecedor grande só carrega depois da chamada: uns 3 segundos no PC.
- As chamadas são de vozes sintéticas que não entraram no treino. **Nunca foi testado com uma pessoa dizendo "Ei, Quantum"**, nem no PC, nem à distância.

Como foi treinado: o modelo de som do Google (`speech_embedding`, Apache-2.0, na versão do openWakeWord 0.5.1) resume cada 80 ms; uma rede de
128 neurônios olha os últimos 16 resumos. Treino com 44 vozes do Kokoro (Apache-2.0; outras 10 só para medir) e as do Piper cadu e jeff (CC0) e edresson (CC BY 4.0), com
eco, ruído e fala ao fundo, e 7,5 horas de fala comum do FLEURS pt_br (CC BY 4.0). As vozes faber, miro e dii só serviram para medir.

**Limites.** Uma TV ou outra pessoa pode chamar e fazer um pedido, mas não aprovar. "E quanto…" ou "Quanto…" dito perto do microfone pode ser aceito como chamada.
O atalho do Windows abre o QUANTUM com a espera desligada: é preciso um clique por dia. Lembrar a escolha seria uma gravação nova, e pede o sim do Flavio.
Com a tela travada (Win+L) a espera continua, e a placa não aparece por cima da tela de bloqueio: desligue antes de sair de perto.

## Privacidade

O som fica só na memória, até a frase terminar. Nada é gravado e nada sai do PC. O texto segue as regras do texto digitado,
inclusive a memória da conversa. Diferença para o celular: lá, a pergunta falada vai direto para a IA na internet; aqui, fora do modo local, espera
o clique, porque o microfone pode ouvir a conversa de outra pessoa.

**Limite do botão Falar:** coberta por outra janela, ou com a tela travada (Win+L), a janela continua ouvindo até um desses prazos. Só minimizada ela pausa.
Quem estiver perto pode fazer um pedido por voz, mas não consegue aprovar nada. Clique em Parar de ouvir antes de sair de perto.

## Escolha do reconhecedor

Medido na nuvem (4 núcleos, 2 fios), com frases lidas em português do Brasil do conjunto público FLEURS. Não é a voz do Flavio nem o PC dele.

| Reconhecedor | Palavras erradas | Memória no pico | Tempo por segundo de fala |
|---|---|---|---|
| **NVIDIA FastConformer pt, escolhido** | 11,2% (65 frases) | 448 MB | 0,04 s |
| O mesmo, versão CTC | 11,5% (65 frases) | 445 MB | 0,03 s |
| Whisper base | 16,7% (65 frases) | 732 MB | 0,13 s |
| Whisper small | 5,0% (33 frases) | 1.079 MB | 0,36 s |

O Whisper small errou menos, mas usa mais que o dobro da memória, e o PC tem 8 GB. Fica como reserva, se o escolhido errar demais com a voz do Flavio. O
reconhecimento do Windows não serve: em português ele manda a voz para a Microsoft.

Com frases curtas de voz sintética, nomes estrangeiros e comandos de uma palavra falham mais ("Groq" virou "agro", "fatos" virou "catos").
Frases inteiras saem melhor.

## Peso

Uns 130 MB baixados uma vez (107 MB do modelo e 22 MB de pacotes); uns 190 MB no disco. No teste com o código final, a memória subiu uns 350 MB com a voz ligada, e parte dela só volta quando o
QUANTUM fecha. Sem clicar em Falar ou em Chamar pela voz, nada disso carrega. A chamada pela voz acrescenta 2 arquivos (2,4 MB) e 2 pacotes (onnxruntime e numpy, uns 30 MB baixados).

## Instalar e testar no PC (só depois de o ramo entrar ou num clone de teste)

1. Feche o QUANTUM. Na pasta dele: `powershell -ExecutionPolicy Bypass -File ferramentas\instalar-voz.ps1`. Ele mostra 4 links:
   baixe os quatro pelo navegador e rode o mesmo comando de novo. (Por regra do projeto, nenhum script baixa arquivo da internet.)
2. Abra o QUANTUM, clique em **Falar** e espere "Ouvindo. Pode falar.".
3. Diga "como está o meu computador". Deve aparecer "Você (voz): …" e a resposta.
4. Diga "criar nota teste". Quando ele perguntar o texto, diga "sim": nada pode acontecer. Digite o texto e recuse no guardião.
5. Clique em Falar e minimize a janela: o ícone de microfone do Windows deve sumir.
6. Digite `usar groq`, clique em Falar e faça uma pergunta: ela deve parar no campo, sem ser enviada.
7. Diga "parar": o microfone desliga.
8. Clique em **Chamar pela voz** e feche a janela. A placa aparece no canto. Diga "Ei, Quantum, que horas são?" 10 vezes, com pausa entre elas, 5 perto e 5 a uns 2 metros, e conte os acertos.
9. Deixe ligado durante meia hora de conversa ou TV e conte quantas vezes a janela apareceu sem ser chamada.

Para tirar tudo: o mesmo comando com `-Remover`.

## O que ainda não foi testado

Microfone de verdade, Windows de verdade, a voz do Flavio e o tempo no PC dele. A captura do som usa a biblioteca `sounddevice`, que só foi
testada com som de mentira.

## Estimativa

Chance de funcionar no PC sem mudança no código: 60% a 80%. É um julgamento, sem casos parecidos no histórico do PC; o risco maior é o microfone, que
acabou de ser consertado. Impacto: alto.
