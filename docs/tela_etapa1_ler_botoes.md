# Tela, etapa 1: ler os nomes dos botões (24/12/2026)

Primeira de quatro etapas para o QUANTUM fazer uma tarefa inteira com uma aprovação só. **Esta etapa só lê.** As etapas 2 (ensaiar a
lista), 3 (aprovar uma vez) e 4 (tarefas maiores) não estão autorizadas nem programadas.

## O que faz

`agir janela` escolhe a janela, como antes. `agir botoes` lista os nomes dos botões, campos, links, menus e abas dela. A janela
não precisa estar em frente. Nada é clicado, digitado, capturado, enviado ou gravado; a auditoria registra só que houve a leitura.

## Decisões

- **D1. Como ler?** UI Automation, do próprio Windows, pelas funções diretas da `uiautomationcore`. A alternativa (COM) é a recomendada pela
  Microsoft, mas chama funções por posição na memória, e a auditoria do código não conseguiria garantir que só há leitura. Uma biblioteca
  pronta (`comtypes`) seria uma dependência nova que gera código ao rodar. Custo: as funções diretas são antigas e podem sair num Windows futuro;
  se saírem, o comando avisa e nada mais quebra.
- **D2. O que mostrar?** Nome e tipo. O valor digitado num campo não é pedido ao Windows. Campo de senha e nome da lista de bloqueio são só contados.
- **D3. Quando recusar?** Terminal, programa proibido ou trocado, e título, ou página dentro da janela, que fale de banco, senha ou compra.

## O que foi medido (Windows Server do GitHub, em inglês, 24/12/2026)

| Programa | Nomes lidos | Tempo |
|---|---|---|
| Bloco de Notas | 14 | 0,03 s |
| Calculadora (versão clássica) | 35 | 0,5 s |
| Explorador de Arquivos | 70 | 0,5 s |
| Configurações | 25 | 0,2 s |
| Página de teste no Edge | 22, a partir da segunda leitura | 0,1 s |

Na página, o valor digitado, o campo de senha e o botão "Pagar agora" não apareceram. O Windows Terminal foi recusado.

## Limites

- Alguns programas não dão nome aos botões. O comando conta quantos ficaram sem nome.
- O título é conferido uma vez, junto com a leitura. Se a página mudar para a do banco nesse meio segundo, os botões novos podem aparecer.
- Página de banco cujo título não cita nenhuma palavra da lista de bloqueio não é reconhecida, como no `agir`.
- A lista mostra até 60 nomes e copia até 5.000, mas o Windows monta a janela inteira na memória antes disso.
- Ler os nomes faz o navegador ligar o modo de acessibilidade dele. Não muda a página.
- Num navegador, a primeira leitura traz só os botões do próprio navegador; a página vem na segunda. O comando avisa.
- Itens de lista podem trazer nomes de arquivos ou de conversas. Aparecem só na tela do QUANTUM.
- Um programa travado pode demorar a responder, e a leitura não pode ser interrompida no meio.
- Falta medir no Windows 11 em português do Flavio, com a Calculadora e o Bloco de Notas novos.

## Pronto quando

No PC do Flavio, os nomes batem com o que se vê em 3 programas: Bloco de Notas, Calculadora e navegador. Orçamento de 3 tentativas.
Estimativa: 55% a 75%, fixada antes de programar; impacto médio, habilidade 10. Julgamento, com um caso parecido (P12).
