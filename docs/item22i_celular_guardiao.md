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

- Só a assinatura liberada pela digital autoriza (em celular com rosto de segurança forte, o Android aceita o rosto também). "Sim" falado só faz o
  papel do toque: abre a janela da digital ou passa ao segundo passo. Cada digital vale para um pedido.
- Número de uso único, 120 s, até 5 assinaturas erradas por pergunta. Vencido, sai outro número enquanto a pergunta estiver aberta.
- Vale a primeira resposta, da janela ou do celular. O freio vence. Sem auditoria, a digital não vale.
- Pergunta que o guardião não reconhece, ou acima de 48 KB, fica só na janela.
- Ação sem volta pede dois passos no celular: um toque (ou "sim") e a digital.
- A chave que assina nasce no cofre do Android, exige digital a cada uso e é inutilizada se as digitais do celular mudarem.
- Só o guardião isolado confia em `dados_guardiao/celular.json` (o QUANTUM também o lê, para cifrar); só administrador grava.
- No cadastro, o Flavio **digita uma vez** no PC o código que está no celular. O PC não mostra o código certo: uma janela falsa por cima não teria
  o que mostrar. A parte de administrador roda de `C:\QuantumExec`, que a conta dele não altera, sem rede nem Python.
- O `preparar-conta-guardiao.ps1` separa `celular.json`, delegações e recibos quando a pasta não era dos administradores.

## Decisões

- **Conferência em Python puro** (`guardiao/assinatura.py`), no lugar do pacote `cryptography` que a 22g (D3) recomendava: evita levar bibliotecas de
  fora para `C:\QuantumExec`. O módulo só confere e só usa dados públicos, então não há segredo a vazar pelo tempo da conta. Os testes comparam com o
  `cryptography`. É um ponto para revisão: criptografia própria só se justifica por ser pequena e conferida.
- **D1 no lugar do KV:** o KV da Cloudflare pode levar cerca de um minuto para mostrar uma gravação. O D1 tem plano gratuito.
- **Espera longa** (a ponte segura a ligação por até 40 s) em vez de serviço de aviso do Google: não acrescenta terceiro nem biblioteca.

## O que isto não garante

- Um programa malicioso na conta do Flavio, a ponte ou outro aparelho ligado a ela pode atrasar, esconder ou recusar pedidos e pode mandar um texto
  falso ao celular. A assinatura desse texto falso não serve no guardião, que confere contra o texto verdadeiro.
- Um programa malicioso na conta dele pode trocar o comando antes da janela de administrador. Vale para todo script que ele roda assim.
- A ponte vê que houve um pedido, a hora, o tamanho e a decisão. Não vê o texto.
- Quem tem a chave que assina o instalador do app poderia publicar uma versão que engana. **Antes de ligar, a cópia dessa chave precisa sair da conta
  do Flavio no PC** (hoje em `C:\Users\flavi\QUANTUM-chave`).
- Quem encosta o dedo sem ler autoriza. O app exige descer até o fim do texto e 1,2 s de tela.
- A ponte tira o pedido vencido no uso seguinte, não no segundo exato, e o D1 guarda por alguns dias um histórico para restauração (cifrado). O limite
  por minuto é aproximado: fica na memória de cada cópia da ponte.
- Pedido já respondido no PC pode continuar à vista no celular por até 2 minutos; a resposta tardia é recusada.
- Com a tela apagada, a economia de bateria do Android pode atrasar o aviso, e o pedido pode vencer sem aparecer. O gasto do aviso fixo só dá para medir no aparelho.

## Estado dos testes

- Na nuvem: guardião, canal, mensageiro e ponte simulada, em Python; ponte com banco SQLite no lugar do D1, em Node; app com Robolectric. Cifra e
  assinatura conferidas à mão entre Java e Python (300 assinaturas; esse teste não ficou na suíte, porque junta os dois ramos).
- Revisão independente: 0 crítico, 2 altos (a entrada da chave no cadastro), 7 médios. Altos e médios corrigidos, menos o atraso com a tela apagada, que
  só o aparelho mostra. Dos baixos, ficou separar o que o PC e o celular podem fazer na ponte.
- Não testado: aparelho, sensor, tela apagada, D1 de verdade, o script do PowerShell e o Windows.

## Para ligar (cada parte pede o sim do Flavio)

1. Entrar na `main` a junção `claude/rodada-004-janela-unica` (o código está lá, **desligado**); o `celular_guardiao.py` passar a aceitar só o
   cadastro da pasta isolada (achado B4 da revisão de 27/12/2026); rodar `ferramentas\preparar-conta-guardiao.ps1` como administrador.
2. Na Cloudflare: criar o banco D1 `quantum-avisos`, ligar com o nome `AVISOS` e fazer o Deploy de `ponte/worker.js`.
3. Publicar a versão nova do app. No app: Ajustes, "Autorizar pedidos do PC pelo celular", Ligar e cadastrar; bateria sem restrição.
4. No PC, em até 10 minutos, `C:\QuantumExec\cadastrar-celular-guardiao.ps1` duas vezes: num PowerShell comum, na pasta do QUANTUM (busca as chaves
   públicas), e num PowerShell de administrador (pede o código do celular e grava). Para desligar: como administrador, `-Remover`.
