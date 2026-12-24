# 22i · Autorizar o guardião pelo celular, com a digital

Pedido do Flavio (24/12/2026, por voz): ouvir o pedido no celular, autorizar sem digitar, de qualquer tela, valendo no PC. No cartão ele escolheu
"Ouvir e autorizar com a digital". Ciclo: Agir. Autonomia: não muda. **Desligado até o cadastro**, que exige administrador.

## Caminho de um pedido

1. O guardião isolado abre a pergunta na janela, como hoje, e monta `corpo`: JSON com o texto inteiro, um número sorteado, a validade, o rótulo e
   quantos passos ela pede. Continua sem rede: entrega ao QUANTUM pelo canal que já existe (`qg/3`).
2. `celular_guardiao.py` cifra para a chave do celular e manda à ponte (`POST /v1/guardiao`).
3. O app, que espera com um aviso fixo discreto, mostra "O PC pede sua autorização" por cima de qualquer tela, sem o conteúdo.
4. A tela curta mostra e lê o texto. "Não" ou o botão recusa. A digital assina `"quantum-guardiao/autorizar/1\n" + corpo`.
5. A assinatura volta pelo mesmo caminho. O guardião confere contra o texto que ele mesmo montou e registra na auditoria antes de valer.

## Regras

- Só a assinatura da digital autoriza. "Sim" falado apenas abre a janela da digital. Cada digital vale para um pedido.
- Número de uso único, 120 s, até 5 assinaturas erradas por pergunta. Vencido, sai outro número enquanto a pergunta estiver aberta.
- Vale a primeira resposta, da janela ou do celular. O freio vence. Sem auditoria, a digital não vale.
- Pergunta que o guardião não reconhece, ou acima de 48 KB, fica só na janela.
- Ação sem volta pede dois passos no celular: um toque e a digital.
- A chave que assina nasce no cofre do Android, exige digital a cada uso e é inutilizada se as digitais do celular mudarem.
- Só o guardião isolado lê `dados_guardiao/celular.json`; só administrador grava. O script compara um código nas duas telas antes de gravar.

## Decisões

- **Conferência em Python puro** (`guardiao/assinatura.py`), no lugar do pacote `cryptography` que a 22g (D3) recomendava: evita levar bibliotecas de
  fora para `C:\QuantumExec`. O módulo só confere e só usa dados públicos, então não há segredo a vazar pelo tempo da conta. Os testes comparam com o
  `cryptography`. É um ponto para revisão: criptografia própria só se justifica por ser pequena e conferida.
- **D1 no lugar do KV:** o KV da Cloudflare pode levar cerca de um minuto para mostrar uma gravação. O D1 tem plano gratuito.
- **Espera longa** (a ponte segura a ligação por até 40 s) em vez de serviço de aviso do Google: não acrescenta terceiro nem biblioteca.

## O que isto não garante

- Um programa malicioso na conta do Flavio pode atrasar, esconder ou recusar pedidos e pode mandar um texto falso ao celular. A assinatura desse texto
  falso não serve no guardião, que confere contra o texto verdadeiro.
- A ponte vê que houve um pedido, a hora, o tamanho e a decisão. Não vê o texto.
- Quem tem a chave que assina o instalador do app poderia publicar uma versão que engana. **Antes de ligar, a cópia dessa chave precisa sair da conta
  do Flavio no PC** (hoje em `C:\Users\flavi\QUANTUM-chave`).
- Quem encosta o dedo sem ler autoriza. O app exige descer até o fim do texto e 1,2 s de tela.
- Economia de bateria do Android pode atrasar o aviso. O gasto do aviso fixo só dá para medir no aparelho.

## Estado dos testes

- Na nuvem: guardião, canal, mensageiro e ponte simulada, em Python; ponte com banco SQLite no lugar do D1, em Node; app com Robolectric. Cifra e
  assinatura conferidas entre Java e Python (300 assinaturas).
- Não testado: aparelho, sensor, tela apagada, D1 de verdade, o script do PowerShell e o Windows.

## Para ligar (cada parte pede o sim do Flavio)

1. Entrarem o PR 26 e este ramo; rodar `ferramentas\preparar-conta-guardiao.ps1` como administrador.
2. Na Cloudflare: criar o banco D1 `quantum-avisos`, ligar com o nome `AVISOS` e fazer o Deploy de `ponte/worker.js`.
3. Publicar a versão nova do app. No app: Ajustes, "Autorizar pedidos do PC pelo celular", Ligar e cadastrar; bateria sem restrição.
4. No PC, em até 10 minutos, como administrador: `ferramentas\cadastrar-celular-guardiao.ps1`, comparando o código. Para desligar: `-Remover`.
