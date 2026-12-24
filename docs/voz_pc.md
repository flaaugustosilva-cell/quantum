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
| "parar", "pare de ouvir" | desliga o microfone (o freio continua no botão Parar) |

Uma pausa de 1 segundo encerra a frase. Uma frase ouvida enquanto você digita não entra no campo. O botão Parar também desliga o microfone.

Desliga sozinho com 2 minutos de silêncio ou de pausa, e com 15 minutos sem clique ou tecla na janela, como no celular.

## Privacidade

O som fica só na memória, até a frase terminar. Nada é gravado e nada sai do PC. O texto segue as regras do texto digitado,
inclusive a memória da conversa. Diferença para o celular: lá, a pergunta falada vai direto para a IA na internet; aqui, fora do modo local, espera
o clique, porque o microfone pode ouvir a conversa de outra pessoa.

**Limite:** coberta por outra janela, ou com a tela travada (Win+L), a janela continua ouvindo até um desses prazos. Só minimizada ela pausa.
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
QUANTUM fecha. Sem clicar em Falar, nada disso carrega.

## Instalar e testar no PC (só depois de o ramo entrar ou num clone de teste)

1. Feche o QUANTUM. Na pasta dele: `powershell -ExecutionPolicy Bypass -File ferramentas\instalar-voz.ps1`. Ele mostra 2 links:
   baixe os dois pelo navegador e rode o mesmo comando de novo. (Por regra do projeto, nenhum script baixa arquivo da internet.)
2. Abra o QUANTUM, clique em **Falar** e espere "Ouvindo. Pode falar.".
3. Diga "como está o meu computador". Deve aparecer "Você (voz): …" e a resposta.
4. Diga "criar nota teste". Quando ele perguntar o texto, diga "sim": nada pode acontecer. Digite o texto e recuse no guardião.
5. Clique em Falar e minimize a janela: o ícone de microfone do Windows deve sumir.
6. Digite `usar groq`, clique em Falar e faça uma pergunta: ela deve parar no campo, sem ser enviada.
7. Diga "parar": o microfone desliga.

Para tirar tudo: o mesmo comando com `-Remover`.

## O que ainda não foi testado

Microfone de verdade, Windows de verdade, a voz do Flavio e o tempo no PC dele. A captura do som usa a biblioteca `sounddevice`, que só foi
testada com som de mentira.

## Estimativa

Chance de funcionar no PC sem mudança no código: 60% a 80%. É um julgamento, sem casos parecidos no histórico do PC; o risco maior é o microfone, que
acabou de ser consertado. Impacto: alto.
