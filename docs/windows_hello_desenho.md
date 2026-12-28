# Confirmação no PC pela digital: desenho para a rodada 009

Rodada 008, 28/12/2026. **Nada foi implementado, ativado ou cadastrado.** Cronograma: seção 11.1 do
[prompt da 008](rodadas/007-codex/PROMPT-CLAUDE.md). O caminho pelo celular está em
[22i](item22i_celular_guardiao.md).

## O que o Windows permite comprovar

Conferido em 28/12/2026 nas páginas da Microsoft indicadas.

| Interface | O que devolve | Diz se foi a digital? |
|---|---|---|
| [`UserConsentVerifier`](https://learn.microsoft.com/en-us/uwp/api/windows.security.credentials.ui.userconsentverificationresult) (tela do Windows Hello) | `Verified`, `Canceled` etc. | **Não.** O resultado não informa o fator; PIN também passa por essa tela |
| [`KeyCredentialManager`](https://learn.microsoft.com/en-us/uwp/api/windows.security.credentials.keycredentialmanager) (chave do Hello) | assinatura RSA | A página lida não informa o fator. Não presumir digital |
| [`WinBioVerify`](https://learn.microsoft.com/en-us/windows/win32/api/winbio/nf-winbio-winbioverify) (serviço de biometria) | sim/não para a identidade pedida; hoje só impressão digital | **Sim**, mas sem assinatura do pedido |

`WinBioVerify` exige a janela em foco (ou `WinBioAcquireFocus`). A página não diz se um processo de **outra conta**,
como a do guardião isolado, pode conferir a identidade do Flavio.

Ainda não lido: a página de `KeyCredential` (assinatura), a estrutura da resposta do WebAuthn e as regras de acesso
de `WinBioOpenSession`.

## Consequência

Não dá para ter, com o que foi lido, as duas coisas numa só chamada: saber que foi a digital **e** receber uma
assinatura do conteúdo exibido. A frase "autorizado com a digital" só pode aparecer quando a via usada for a
`WinBioVerify`. Pela tela do Windows Hello, a frase correta é "confirmado pelo Windows Hello (digital ou PIN)".

## Caminhos, do mais provável ao menos

As faixas são julgamento, sem precedente no projeto para a parte do Windows.

1. **`WinBioVerify` dentro do guardião isolado.** 35–60%. O guardião monta o texto, abre a própria janela, confere a
   identidade e decide ele mesmo. A dúvida é a conta: o primeiro passo da 009 é um ensaio só de leitura que diga se a
   conta do guardião consegue conferir a identidade do Flavio. Exige o sim dele e o dedo dele.
2. **Ajudante na sessão do Flavio que só mostra e repassa.** 30–50%. Um sim/não vindo da conta dele pode ser
   falsificado por qualquer programa dessa conta. **Não serve como autorização** e não deve ser feito assim.
3. **Chave do Windows Hello criada na conta do Flavio, conferida pelo guardião.** 55–75%. O guardião confere a
   assinatura sobre o pedido (como faz com o celular), então nada é falsificado sem o gesto. Mas o gesto pode ser o
   PIN. É a mais provável de funcionar, com um limite: a tela do Hello não mostra o conteúdo assinado. Um programa na conta do
   Flavio poderia pedir a assinatura de outro pedido na mesma hora, e o dedo confirmaria o que não foi lido. O
   cadastro da chave na conta comum tem o mesmo risco. No celular isso não acontece, porque o próprio app mostra o texto.
   Por isso a via 3 exige a janela do guardião com o texto e um código curto e o cadastro da chave por administrador, e
   continua mais fraca que o caminho do celular.

**Decisão do Flavio em 28/12/2026: aceita "digital ou PIN" no PC.** A 009 segue a via 3, com o rótulo correto e as
exigências acima. A via 1 fica como alternativa caso um dia ele queira exigir só a digital. A função continua
desligada até a validação no aparelho.

## Regras comuns aos dois caminhos (celular e PC)

- Desligado de fábrica. Ligar pede o sim do Flavio e, no guardião, administrador.
- A confirmação vale para o conteúdo exibido, um número sorteado, 120 s, uma vez.
- Vale a primeira resposta válida (janela, celular ou PC). O freio vence. Sem auditoria, nada vale.
- Falha, cancelamento, sensor ocupado ou indisponível: nada é autorizado; os botões do guardião continuam.
- Nenhuma imagem ou modelo de digital é lido, gravado ou sincronizado; fica com o sistema operacional.
- Voz nunca autoriza. Ação sem volta continua com dois passos.

## Critérios de teste para a 009

Com o sensor simulado, na suíte: aceite; recusa; cancelamento; prazo vencido; pedido alterado depois de exibido;
assinatura de outro pedido; resposta repetida; respostas do PC e do celular ao mesmo tempo (só a primeira vale);
resposta tardia depois do freio; sensor ausente, ocupado ou com tentativas esgotadas; função desligada não chama o
Windows; a auditoria registra a via usada e não registra dado biométrico.

No aparelho, separado e com o Flavio presente (rodada 010): o leitor Goodix MOC, um pedido inofensivo, recusa,
cancelamento e tampa fechada. Teste simulado não vale como validação do sensor.

## Revisão do Android 0.27 (PR 50), só leitura do código

Não compilado nem executado: este PC não tem Java nem Android SDK.

- Confere com o desenho: a assinatura só sai depois da digital forte; "sim" falado só abre a janela da digital;
  pedido trocado enquanto o dedo encosta não é assinado; prazo de 120 s; texto inteiro na tela por 1,2 s; toque com
  janela por cima é ignorado; o aviso não mostra o conteúdo; a tela não entra em capturas.
- **Baixo:** em `TelaGuardiao.respondido`, um pedido que chega enquanto a resposta anterior é enviada fica sem aviso
  e a tela fecha em 2,5 s. Ele vence sem autorizar nada. Correção: se `VigiaGuardiao.atual()` não for nulo, mostrá-lo.
- **Lacunas de teste:** `GuardiaoTest` não cobre aceite, cancelamento nem erro do `BiometricPrompt`, nem falha da
  ponte ao responder.
- **Observação:** um "não" dito perto do celular recusa. É falha para o lado seguro.
- Pendente antes de ligar, do próprio 22i: a cópia da chave que assina o APK precisa sair da conta do Windows.
