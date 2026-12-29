# Comando de voz no PC

**Como está desde a rodada 010 (28/12/2026):** a chamada começa desligada a cada abertura (o "lembrar ligada" de 27/12 saiu na
rodada 009; só volta se o Flavio pedir). A voz nunca aprova no PC. Pedido que mexe na tela espera o clique em Enviar.

Pedido do Flavio em 24/12/2026: levar para o PC o comando de voz que já funciona no celular.

## Como funciona

1. O botão **Falar** da janela do QUANTUM abre o microfone. Ele vira **Parar de ouvir**.
2. Cada frase vira texto no próprio PC e entra como um pedido digitado. A resposta sai por escrito **e em voz alta**.
3. Depois da resposta, ele volta a ouvir sozinho.

A voz pede, mas não autoriza. Enquanto o QUANTUM trabalha, fala ou espera o guardião, o microfone fica fechado, e
o que for dito é descartado. Uma gravação dizendo "sim" não aprova nada.

| Situação | O que acontece com a frase |
|---|---|
| Modo local | vai direto |
| Modo nuvem, Groq ou automático | para no campo de texto, é lida em voz alta e espera **"enviar"**, falado ou clicado |
| `usar…`, `verificar…`, `planejar` ou `pensar ligado/desligado`, `limpar fontes`, `corrigir rota`, `agir…`, `tela`, `teia…` (menos `teia pedidos`), `sair`, "meu nome é…", e pedido comum de tela ("abra…", "clique em…") | espera o clique, em qualquer modo |
| Já há texto digitado no campo | junta ao texto e espera o clique |
| "parar", "pare de ouvir" | desliga o microfone (o freio continua no botão Parar tudo) |

Uma pausa de 1 segundo encerra a frase. Uma frase ouvida enquanto você digita não entra no campo. O botão Parar tudo também desliga o microfone.

Desliga sozinho com 2 minutos de silêncio ou de pausa, e com 15 minutos sem clique ou tecla na janela, como no celular.

## Resposta em voz alta e conversa sem clique (28/12/2026)

Pedido do Flavio, por voz: "a usabilidade seja o mais por voz possível (…) tanto da minha fala quanto da resposta".

- **Quando fala:** o que foi pedido falando é respondido falando. O que foi digitado fica só na tela, mas "leia a resposta" funciona.
- **O que fala:** só o que já está na tela, com números, horas, datas e medidas por extenso. Links, código e linhas técnicas são pulados. Depois de 600 letras, para; "continue" lê o resto.
- **O microfone fica fechado enquanto ele fala**, para não ouvir a si mesmo. Por isso não dá para interromper falando: use **Parar a fala** (o botão Falar) ou Parar tudo.
- **Depois da chamada "Quantum"**, a conversa segue sem repetir a palavra. São 10 segundos de espera depois de cada resposta; "obrigado" ou o silêncio encerram.
  A conversa dura no máximo 3 minutos; dizer "Quantum" de novo renova. Chamado assim, o que traz dados dele (`fatos`, `biblioteca`, `teia pedidos`,
  experiências, casos, pesquisas, tela), a pergunta sobre você ("qual é o meu nome?", "o que você sabe sobre mim?") e a resposta a um pedido
  digitado aparecem só na tela: quem está perto não ouve, nem com "repita". Uma pergunta que não mostre que é sobre você ainda pode ser lida.
- **"Enviar" falado** vale por 60 segundos e é esquecido ao parar de ouvir, no Parar tudo e com a tela travada.
- **Pergunta que vai à nuvem** (`analisar nuvem`, síntese) não aceita texto ditado, só o botão falado ("Só resumir") ou o teclado.
- **Autorização:** ele avisa em voz alta que precisa dela e onde ela está. O sim continua no guardião ou na digital.

| Diga | O que acontece |
|---|---|
| "enviar" / "apagar" | manda (em até 60 s) ou descarta a frase que ele leu; não vale para o que muda configuração nem para texto digitado |
| "continue" / "repita" | lê o resto / lê de novo |
| "responda só na tela" / "responda em voz alta" | muda até o QUANTUM fechar |
| "obrigado", "é só isso" | encerra a conversa |

Perguntas do QUANTUM: as de conteúdo ("O que você quer saber sobre o texto?", "Resolveu o problema?") podem ser respondidas falando. Nas que fazem algo, só o "não" vale falado.

**Pedidos do dia a dia** (falados ou digitados): "que horas são", "abra o Chrome", "abra o Bloco de Notas e escreva lista de compras", "como está o meu
computador?", "o que tem na tela?". Olhar ou mexer na tela deixa o comando pronto no campo (você manda com Enter) e pede o sim antes de cada passo; sem janela escolhida, ele pede o clique
nela. O que ele não faz (volume, desligar o PC, mandar mensagem) é dito na hora. Lista completa: `docs/linguagem_comum.md`.

A voz é a Supertonic 2, que roda no PC. Na nuvem: abre em 0,5 s, uns 340 MB de memória, e faz 8,8 segundos de fala em 0,75 s. O reconhecedor de fala entendeu uns 93% do texto lido por ela; é a melhor das 10 vozes, empatada com outras duas.
Lê mal algarismos e siglas, e por isso eles são escritos por extenso antes. **Nunca foi ouvida no PC do Flavio.** Com o reconhecedor junto, a memória sobe uns 700 MB: num PC de 8 GB, é o ponto a medir.

Estimativa: 60% a 80% de falar certo no PC sem mudança no código; o risco maior é a saída de som. Sem casos parecidos no histórico.

## Chamar pela voz, com a janela fechada (26/12/2026)

Pedido do Flavio por voz: "ativação do Quantum por voz. Mesmo não abrindo os aplicativos, tanto no PC quanto no celular".

1. O botão **Chamar pela voz**, no alto da janela, liga a espera. Ela vem desligada a cada abertura.
2. Com o ícone de sempre (`--sempre`), o X só minimiza. O QUANTUM continua ali e espera "**Quantum**".
3. Uma **placa** no canto da tela, por cima de tudo, mostra que o microfone está aberto, com o botão **Desligar**.
4. Ao ouvir a chamada, a janela aparece e faz o pedido dito na mesma frase ("Quantum, que horas são?"). Se veio só a chamada, ela espera o
   pedido por 10 segundos. Depois de cada resposta, ouve por mais 10 segundos; sem fala, volta a esperar a chamada.

Regras:

- A chamada não prova quem falou e não autoriza nada. O pedido segue a tabela acima, e fora do modo local ainda espera "enviar" ou o clique.
- O microfone da espera fecha enquanto o QUANTUM trabalha, pergunta, espera o guardião ou ouve pelo botão Falar. A placa some junto.
- Parar tudo, o botão Desligar da placa, o próprio botão e fechar o programa desligam a espera.
- Nada é lembrado entre aberturas (rodada 009 tirou o `dados/quantum_escuta.txt` pedido em 27/12/2026).
- Se o microfone some (tirado da tomada, computador que dormiu), a placa avisa e ele tenta de novo a cada 15 segundos.

**Duas conferências.** Enquanto espera, só trabalha um detector pequeno, que não entende palavras. Quando o som parece a chamada, os últimos 2,5
segundos e o que vem depois (no máximo 40 segundos) passam pelo reconhecedor do botão Falar, e só valem se a frase começar por ela. Se for engano, nada aparece na
conversa nem é guardado: só a placa muda por alguns segundos.

### O detector e as medidas

Em 27/12/2026 o Flavio trocou a chamada: "Não quero 'Ei Quantum', só quero falar Quantum e ele responde". O detector foi treinado de novo.
Critérios escritos antes de medir: 90% das chamadas no silêncio, 80% com ruído a 10 dB, 5% de um núcleo, 100 MB e no máximo 1 engano aceito em 8 horas.

| Medida (vozes sintéticas fora do treino) | "Ei, Quantum" (26/12) | **"Quantum" (27/12, em uso)** |
|---|---|---|
| Ouvidas no silêncio | 68 de 68 | **81 a 82 de 86** |
| Ouvidas com chiado a 10 dB | 68 de 68 | **80 de 86** |
| Ouvidas com vozes ao fundo a 10 dB | 60 de 68 | **56 de 86: reprovado** |
| Aceitas depois da conferência, no silêncio | 62 de 68 | **77 de 86** (89,5%, um triz abaixo) |
| O detector acorda à toa, por hora de fala lida | 3 | **14** |
| Enganos aceitos em 3,2 horas de fala lida | 0 | **0** |

O detector acorda mais vezes à toa porque a palavra é curta. A segunda conferência barrou todas, mas cada uma carrega o reconhecedor grande por alguns
segundos: com TV ou conversa perto, o PC trabalha mais. As 3,2 horas ainda não provam o critério de 8.

Palavras parecidas, no silêncio, já com a segunda conferência:

| O que foi dito | Vezes em que foi aceito como chamada |
|---|---|
| "física quântica", "O Quantum abriu", "Eu abri o Quantum agora" e outras assim | 0 de 86 |
| "Quanto custa isso?", "Quantos anos…", "Quando…", "Enquanto…" e outras assim | 4 de 80 ("Quanto?" sozinho e "Quanto um carro desses gasta?") |

As regras de escrita da conferência foram ajustadas olhando essas mesmas frases. Foram 3 tentativas de treino; a escolhida é a média das redes da
1ª e da 3ª. Peso: uns 50 MB e 2% de um núcleo da nuvem. O reconhecedor grande leva uns 3 segundos para carregar no PC.
**Nunca foi testado com uma pessoa dizendo "Quantum"**, nem no PC, nem à distância. "Ei, Quantum" costuma funcionar também, mas não foi medido de novo.
O detector pronto em inglês (sherpa-onnx gigaspeech 3.3M) tinha sido reprovado: 26 a 27 de 36 "Ei, Quantum" no silêncio.

Como foi treinado: o modelo de som do Google (`speech_embedding`, Apache-2.0, na versão do openWakeWord 0.5.1) resume cada 80 ms; uma rede de
256 neurônios olha os últimos 16 resumos. Treino com 44 vozes do Kokoro (Apache-2.0; outras 10 só para medir) e as do Piper cadu e jeff (CC0) e edresson
(CC BY 4.0), com eco, ruído e fala ao fundo, e 7,5 horas de fala comum do FLEURS pt_br (CC BY 4.0). As vozes faber, miro e dii só serviram para medir.

**Limites.** Uma TV ou outra pessoa pode chamar e fazer um pedido, mas não aprovar. "Quanto…" ou "quando um…" dito perto do microfone às vezes é aceito como chamada.
Com a tela travada (Win+L), o microfone fecha e ele não fala: senão, quem estivesse perto poderia pedir "leia a resposta". Ele reconhece a trava pelo programa da tela de bloqueio (`tela_travada.py`), o que falta conferir no PC.

## Privacidade

O som fica só na memória, até a frase terminar. O som não é gravado e nada sai do PC. O texto segue as regras do texto digitado,
inclusive a memória da conversa, menos na coleta de frases da TEIA, que só guarda o que foi digitado (frase ditada, mesmo corrigida à mão, fica de fora). Diferença para o celular: lá, a pergunta falada vai direto para a IA na internet; aqui, fora do modo local, espera
"enviar" ou o clique, porque o microfone pode ouvir a conversa de outra pessoa.

**Limite do botão Falar:** coberta por outra janela, a janela continua ouvindo até um desses prazos. Minimizada ou com a tela travada, ela pausa.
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
QUANTUM fecha. Sem clicar em Falar ou em Chamar pela voz, nada disso carrega. A resposta falada acrescenta 85 MB baixados. A chamada pela voz acrescenta 2 arquivos (2,4 MB) e 2 pacotes (onnxruntime e numpy, uns 30 MB baixados).

## Instalar e testar no PC (só depois de o ramo entrar ou num clone de teste)

1. Feche o QUANTUM. Na pasta dele: `powershell -ExecutionPolicy Bypass -File ferramentas\instalar-voz.ps1`. Ele mostra os links do que falta (5 no total):
   baixe-os pelo navegador e rode o mesmo comando de novo. (Por regra do projeto, nenhum script baixa arquivo da internet.)
2. Abra o QUANTUM, clique em **Falar** e espere "Ouvindo. Pode falar.".
3. Diga "como está o meu computador". Deve aparecer "Você (voz): …" e a resposta.
4. Diga "criar nota teste". Quando ele perguntar o texto, diga "sim": nada pode acontecer. Digite o texto e recuse no guardião.
5. Clique em Falar e minimize a janela: o ícone de microfone do Windows deve sumir.
6. Digite `usar groq`, clique em Falar e faça uma pergunta: ela deve parar no campo, sem ser enviada.
7. Diga "parar": o microfone desliga.
8. Clique em **Chamar pela voz** e feche a janela. A placa aparece no canto. Diga "Quantum, que horas são?" 10 vezes, com pausa entre elas, 5 perto e 5 a uns 2 metros, e conte os acertos.
9. Deixe ligado durante meia hora de conversa ou TV e conte quantas vezes a janela apareceu sem ser chamada.

10. Diga "que horas são?": ele responde falando. Peça algo comprido e diga "continue".
11. Durante uma resposta, confira que o ícone de microfone do Windows sumiu.
12. Com "Chamar pela voz" ligado, trave com Win+L e diga "Quantum, leia a resposta": nada pode acontecer. Destrave: a espera volta em poucos segundos.
13. Diga "abra o Bloco de Notas e escreva bom dia", confira e clique em Enviar: ele pede o sim para abrir e outro antes de digitar.

Para tirar tudo: o mesmo comando com `-Remover`.

## O que ainda não foi testado

Microfone e alto-falante de verdade, Windows de verdade, a voz do Flavio e o tempo no PC dele. A captura do som usa a biblioteca `sounddevice`, que só foi
testada com som de mentira.

## Estimativa

Chance de funcionar no PC sem mudança no código: 60% a 80%. É um julgamento, sem casos parecidos no histórico do PC; o risco maior é o microfone, que
acabou de ser consertado. Impacto: alto.
