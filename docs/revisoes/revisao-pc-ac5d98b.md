# Revisão do QUANTUM no PC em ac5d98b

## Resumo

Encontrei **um risco alto de privacidade**, oito achados médios e onze baixos. Nenhum foi crítico. Uma busca colada com um espaço visualmente igual ao comum pode levar as palavras da consulta à conversa com o provedor de nuvem. Reproduzi o encaminhamento com um provedor falso. Não houve transmissão real nem observei envio do conteúdo de um arquivo.

Também confirmei uma conta que dá zero no lugar de aproximadamente 0,7071, uma sugestão que abre outro arquivo e pedidos do celular que ainda podem ser aceitos vencidos ou repetidos. A fila exigiu um novo “sim” a cada vez. No Windows, a escolha do aplicativo e a restauração dos atalhos merecem correção antes da instalação.

**Suíte final em Python 3.14.10** — 3.634 testes contabilizados, 3.610 aprovados, 24 pulados, zero falhas e zero erros. Há casos abaixo que a suíte não cobre.

Comparei `1ad5a79897c4afa30419707ab36045ef8fc1f344` com `ac5d98b66bf6cd19baf6d65774e27aff58c81c8b` de `claude/project-thread-fpz6s6`. Os números de linha são da versão revisada. Limitei a leitura aos arquivos e testes pedidos, às mudanças de `main.py` e aos documentos de referência. Não alterei código.

## Privacidade e leitura local

### 1. Uma busca local pode virar conversa com a nuvem

**Alta · Reproduzi com provedor simulado.** `biblioteca.py:184–201`, `main.py:4357–4366`, `comandos.py:19`. O separador já era restrito na base. O comando de busca é novo.

1. Com o provedor configurado como nuvem no teste, digitei `biblioteca buscar FICTICIOXYZ`. A busca ficou local.
2. Repeti trocando só o primeiro espaço por um espaço não separável (U+00A0), comum em texto copiado. Uma tabulação deu o mesmo resultado.
3. O primeiro corte procura apenas o espaço comum. O comando deixou de ser reconhecido e a consulta apareceu na sessão e no argumento de `gerar_resposta` do provedor falso. A proteção que exclui buscas da conversa só atua depois do reconhecimento.

**Correção mínima.** Separar as duas primeiras palavras com `split(maxsplit=1)` em cada etapa, preservando o restante. Recusar localmente uma busca malformada. Ampliar `tests/test_item18_busca.py:383–412` com os dois separadores e verificar que o provedor não recebe a consulta.

### 2. A auditoria abre pastas com nomes diferentes dos permitidos

**Média · Reproduzi em projeto temporário.** `auditoria_codigo.py:77–80,167–170,352–358,378–381,1490–1496`. A comparação antiga agora vale também para as duas novas pastas.

1. Criei arquivos fictícios em `téia/amostra.txt`, `androíd/a.md` e `fora/texto.md`.
2. Rodei a auditoria com um registro das aberturas. Ela abriu os dois primeiros e pulou o terceiro. A remoção de acentos transforma pastas distintas em `teia` e `android`.
3. A leitura ficou dentro do projeto, mas fora dos nomes autorizados. Não observei envio para a rede.

**Correção mínima.** Para conceder leitura, comparar o nome e a extensão reais segundo as regras do sistema de arquivos. Reservar a comparação mais ampla para bloquear nomes proibidos.

### 3. A auditoria não confirma a identidade do arquivo aberto

**Média · Só li.** `auditoria_codigo.py:299–305,400–416`. Já existia em `1ad5a79`.

1. A auditoria verifica o caminho, o tipo, os vínculos e o tamanho do arquivo.
2. Se o caminho mudar entre essa conferência e a abertura, as verificações continuam sendo as do arquivo anterior.
3. A função de leitura abre o caminho novamente e lê direto. Assim, a verificação não garante que o arquivo lido permaneça na pasta permitida.

**Correção mínima.** Seguir a conferência de `biblioteca.py:250–265`. Comparar dispositivo, número do arquivo, tipo, vínculos e tamanho no arquivo já aberto, antes da leitura. Recusar a troca e impedir que a abertura siga atalhos quando o sistema oferecer essa opção.

### 4. O comando sugerido pela busca pode abrir outro arquivo

**Média · Reproduzi com dois arquivos fictícios.** `biblioteca.py:124–136,143–153,206–208,337–342,608–613`. A nova sugestão de abertura reutiliza o nome preparado para a tela.

1. Usei dois nomes, um com dois espaços entre `meu` e `texto.md` e outro com um só. Só o primeiro continha “fotossíntese”.
2. Busquei essa palavra. O comando sugerido reduziu os dois espaços a um.
3. Copiei a sugestão. O programa abriu o segundo arquivo, com outro conteúdo. Os dois estavam na pasta permitida.

**Correção mínima.** Gerar o comando com o nome exato validado, sem reduzir espaços. Se a entrada não puder representar o nome sem ambiguidade, avisar e omitir a sugestão.

## Cálculo e fila do celular

### 5. Uma conta científica mostra zero depois de ultrapassar o limite numérico

**Média · Reproduzi.** `calculator.py:109–114,267,310–331,382–392`. A versão nova aceita essa expressão científica.

1. Digitei `raiz(1e308 / (1e308 * 2))`. A resposta foi `0.0`.
2. A multiplicação intermediária vira infinito. A divisão por esse valor dá zero, que passa pela conferência da raiz.
3. A conta equivalente `raiz(1 / 2)` devolveu `0.7071067811865476`.

**Correção mínima.** Usar a conferência `_numero_real` nos números de entrada e a cada operação intermediária. Quando a conta ultrapassar o limite, devolver o erro já existente.

### 6. Um pedido vencido ainda pode ser aceito

**Média · Reproduzi com a ponte falsa dos testes.** `fila_celular.py:20–21,130–145,174,200–212`. A versão nova avisa, como diz `HISTORICO.md:15`. A aceitação após o aviso continua possível.

1. Fixei o relógio em 21/12 às 11h UTC e forneci um pedido de 19/12 às 10h UTC. Fazia 49 horas, além das 24 horas e dos 10 minutos de tolerância.
2. O PC mostrou o aviso e perguntou se devia fazer. Ao responder “sim”, o pedido chegou a `processar`. O mesmo ocorreu com data futura além da tolerância ou ausente.
3. O teste em `tests/test_p11_fila_celular.py:115–127` responde “não” nesses casos. O relógio também é lido uma única vez por lote.

**Correção mínima.** Conferir a data de cada pedido de novo antes de processá-lo. Para data inválida ou fora da validade, pedir um novo envio e impedir a execução do antigo.

### 7. O mesmo pedido volta a ser oferecido depois de uma falha ao apagar

**Média · Reproduzi com a ponte falsa.** `fila_celular.py:87–90,172–181,193–200,209–224`. A proteção nova só elimina repetições no mesmo lote e com data em texto.

1. Confirmei um pedido fictício de `2+2` e simulei falha ao removê-lo da ponte.
2. Rodei `fila` de novo com o mesmo item. O conjunto de pedidos vistos recomeçou vazio e não apareceu o aviso de repetição.
3. Um segundo “sim” entregou o pedido de novo. Com data ausente, duas cópias também chegaram a ser aceitas no mesmo lote, cada uma após confirmação.

**Correção mínima.** Manter um identificador estável de cada pedido já tratado até acabar a validade, inclusive entre consultas e reinícios. Se a remoção falhar, tentar apenas remover de novo. Recusar pedidos sem data válida.

## Atalhos do Windows

### 8. O ícone pode abrir um aplicativo ou perfil diferente

**Média · Só li.** `ferramentas/icone-unico.ps1:24–35,85–87` e `ferramentas/abrir-tudo.cmd:13–16`. Arquivos novos.

1. Considere dois atalhos de aplicativos do navegador, um de outra universidade e o do QUANTUM. Ambos têm `--app-id=` e um nome que contém “universidade” ou “quantum”.
2. O instalador aceita os dois e copia o primeiro para `app.lnk`. Ele não confere o valor do identificador, o programa de destino ou o perfil.
3. Ao clicar no ícone, o Windows recebe esse atalho. Pode abrir outro app ou um perfil sem os estudos esperados.

**Correção mínima.** Conferir o navegador e o identificador esperado do app. Se restar mais de um perfil, pedir a escolha antes de mover ou copiar atalhos. Se nenhum for reconhecido, usar o iniciador do projeto.

### 9. Desfazer pode apagar um atalho de outra instalação

**Média · Só li.** `ferramentas/icone-unico.ps1:24–27,32–33,73–83,91–97`. A proteção descrita em `HISTORICO.md:5` não cobre este caso.

1. Considere um `QUANTUM.lnk` já existente cujo destino seja o `abrir-tudo.cmd` de outra pasta.
2. O instalador procura esse nome em qualquer parte do destino e dos argumentos juntos. Ele reaproveita o atalho sem guardar o original e pode manter argumentos antigos da área de trabalho.
3. Ao desfazer, a mesma comparação permite remover o atalho sem ter como restaurar o anterior. Até um atalho de outra instalação que nunca passou por este instalador pode ser removido.

**Correção mínima.** Comparar o caminho completo com o iniciador desta instalação e tratar os argumentos separadamente. Guardar os atalhos diferentes, definir explicitamente os argumentos novos e remover só o que esta instalação criou e continua igual.

### 10. A instalação pode parar pela metade quando o app só está no menu Iniciar

**Baixa · Só li.** `ferramentas/icone-unico.ps1:40–44,61–87` e `tests/icone_unico_windows.ps1:33–46`.

1. Na primeira instalação, considere a área de trabalho e a inicialização sem atalhos antigos. O menu Iniciar já tem o app.
2. Nenhum atalho precisa ser movido. Só a função de mover criaria a pasta de cópias.
3. Os dois novos ícones são salvos antes da cópia de `app.lnk` para uma pasta ainda inexistente. O erro interrompe o script. O teste do Windows começa com atalhos para mover.

**Correção mínima.** Criar a pasta de cópias e verificar se o atalho escolhido pode ser guardado antes de trocar os ícones.

## Outros casos reproduzidos

### 11. Um recorte vazio pede a tela inteira

**Baixa · Reproduzi só na função, com uma imagem gerada em memória.** `observar_tela.py:49–53,83–89,163–169`. Já existia na base.

1. Passei um retângulo válido a `capturar`. O capturador falso recebeu as quatro coordenadas.
2. Repeti com uma lista vazia e com uma tupla vazia. Nos dois casos ele foi chamado sem coordenadas, como no pedido explícito de tela inteira.
3. O capturador padrão usaria a tela inteira. Não confirmei que a interface de escolha de janela produza esses valores. O envio ainda depende do portão.

**Correção mínima.** Reservar `None` para a tela inteira. Se vier um recorte, exigir quatro coordenadas válidas e área positiva. Interromper a captura em caso de erro.

### 12. A busca perde uma palavra cortada entre duas partes

**Baixa · Reproduzi.** `biblioteca.py:385–404,507–509` e `busca_texto.py:116–135`. Busca nova.

1. Em uma linha de teste, repeti “a ” 1.998 vezes e acrescentei “fotossíntese no mar”.
2. A primeira parte terminou em “foto” e a próxima começou com “ssíntese”. A busca pela palavra inteira não encontrou o arquivo.
3. Com 2.000 repetições, a palavra começou inteira na parte 2 e a busca a encontrou.

**Correção mínima.** Ao contar os termos, recompor a palavra que atravessa a divisão e associá-la à parte em que começa, sem contá-la duas vezes.

### 13. A busca pode ler mais que o limite total

**Baixa · Reproduzi com o limite reduzido no teste.** `biblioteca.py:51–52,250–265,497–503`. Limite novo de 10 MiB por busca.

1. Simulei um limite total de 6 bytes e dois arquivos de 3 bytes cada.
2. Depois da listagem, o primeiro cresceu para 20 bytes no mesmo arquivo. O programa verificou sua identidade e o limite individual, mas descontou os 3 bytes antigos.
3. A busca leu os dois arquivos, 23 bytes ao todo. O limite individual de 1 MiB continuou valendo.

**Correção mínima.** Passar o saldo da busca para a leitura, conferir o tamanho atual no arquivo aberto, limitar a leitura ao saldo e descontar os bytes efetivamente lidos.

### 14. O logaritmo aceita duas bases e escolhe a última

**Baixa · Reproduzi.** `calculator.py:267–277`. Função nova.

1. `log(8,base=2,base=4)` devolveu `1.5`.
2. Inverti a ordem das bases. O resultado passou a `3.0`. Ao montar o dicionário, a segunda base substitui a primeira antes da validação.

**Correção mínima.** Recusar mais de um argumento nomeado antes de criar o dicionário. Para `log`, o único aceito é `base`.

### 15. O pedido “calcule pi” segue para a conversa comum

**Baixa · Reproduzi sem modelo.** `calculator.py:31,216–221,345–346` e `orchestrator.py:329–354,385–406`. A constante é nova e consta em `HISTORICO.md:21`.

1. A calculadora devolveu `3.141592653589793` para `pi` e `π`.
2. Passei `pi`, `π` e `calcule pi` ao orquestrador sem contexto. Ele selecionou `model` e parou por falta de contexto. Para `pi+0`, escolheu `calculator`.
3. O filtro inicial reconhece operações e chamadas, mas deixa de fora o nome isolado da constante.

**Correção mínima.** Compartilhar com a calculadora a verificação dos dois nomes de pi e aceitá-los também quando aparecem sozinhos.

## Mudanças que o histórico não explica por completo

### 16. A lista de alterações oculta códigos mais antigos

**Baixa · Reproduzi com recibos simulados.** `main.py:1315,3962–3970`, `comandos.py:43` e `HISTORICO.md:14`.

1. Forneci 21 recibos pendentes e pedi `desfazer`. A base percorria a lista inteira.
2. A versão nova informou o total e mostrou apenas os 20 mais recentes. Faltou o primeiro código e não há opção de página anterior nessa lista.
3. Quem ainda tiver o código pode digitá-lo. O histórico descreve recuperar recibos depois de reiniciar, sem mencionar o corte na listagem.

**Correção mínima.** Voltar a listar todos os códigos ou oferecer páginas de 20 e explicar como ver as anteriores.

### 17. As palavras da busca ficam no registro local

**Baixa · Reproduzi no teste isolado.** `main.py:2663–2671`, `tests/test_item18_busca.py:414–423` e `HISTORICO.md:29`.

1. O teste executa `biblioteca buscar ensaio` e confere o registro local da proposta.
2. A palavra “ensaio” fica gravada no argumento `consulta`. O teste também confirma que o nome do arquivo e o trecho não aparecem ali.
3. A descrição “só na tela” omite essa retenção das palavras digitadas. É um registro local, sem evidência de envio pela rede nesse fluxo.

**Correção mínima.** Explicar na ajuda e no histórico que a consulta fica no registro local. Se a intenção for manter as palavras apenas na tela, omitir o texto da consulta do registro e ajustar o teste.

### 18. A limpeza de PDF muda também páginas comuns

**Baixa · Reproduzi com resposta HTTP simulada.** `leitor_paginas.py:267–275`, `texto_pagina.py:90–108,111–134` e `HISTORICO.md:16`.

1. Simulei uma página `.html` com a expressão “saldo-” no fim da linha e “despesa = lucro” na linha seguinte.
2. O leitor juntou os termos em “saldodespesa” e perdeu o sinal de subtração. A nova limpeza roda em toda resposta, embora o histórico descreva a mudança para PDFs.

**Correção mínima.** Aplicar a junção de palavras apenas quando a origem for identificada como PDF. Preservar a quebra nos casos duvidosos, especialmente em fórmulas.

### 19. A auditoria separa todos os avisos de execução da TEIA

**Baixa · Reproduzi com análise de texto fictício.** `auditoria_codigo.py:82–84,1528–1542,1675–1679` e `HISTORICO.md:31`.

1. Entreguei à auditoria dois textos de teste iguais, um na raiz e outro na pasta de pesquisa `teia`. Ambos continham uma referência de exemplo a `os.system`. Nenhum deles foi executado.
2. O aviso da raiz apareceu com a descrição. O da TEIA entrou apenas no total separado e perdeu o detalhe da linha e do motivo na lista principal.
3. O histórico cita a contagem separada de `subprocess` e `ctypes`. O código retira da lista principal todos os achados da regra R1 para a TEIA.

**Correção mínima.** Separar só as exceções documentadas e manter os demais avisos com arquivo, linha e motivo.

### 20. Nomes que começam por “busca” ou “buscar” passaram a exigir aspas

**Baixa · Reproduzi no interpretador da versão nova e li o da base.** `biblioteca.py:56,149–153,198–208`, `comandos.py:17–19` e `HISTORICO.md:29`.

1. Na base, `biblioteca busca ativa.md` pedia a primeira parte do arquivo com esse nome (`biblioteca.py:155–172` da base).
2. A versão nova interpreta a mesma entrada como busca por “ativa.md”. A mudança também vale para nomes que começam pela palavra “buscar”.
3. Com `biblioteca "busca ativa.md"`, o interpretador voltou a pedir a leitura. O histórico e a ajuda não explicam essa mudança de sintaxe.

**Correção mínima.** Mostrar a forma com aspas na ajuda e na listagem desses arquivos. Registrar que “busca” e “buscar” passaram a ser palavras reservadas nessa posição.

## Testes executados

Rodei em Linux a etapa `quantum` de `.github/workflows/ci.yml:18–49`, com Python 3.14.10, as 17 dependências de `requirements-lock.txt` e as três chaves da etapa vazias. Usei uma cópia isolada do commit, sem os diretórios privados nem o arquivo de ambiente do usuário. Os testes usaram dados fictícios e o bloqueio de serviços externos da suíte.

```sh
python -m unittest discover -s tests -t . 2>&1 | tee saida.txt
```

| Execução | Total | Aprovados | Falhas | Erros | Pulados |
|---|---:|---:|---:|---:|---:|
| Primeira, sem permissão para conexões locais | 3.634 | 3.542 | 0 | 67 | 25 |
| Com comunicação local, em cópia sem índice Git | 3.634 | 3.609 | 0 | 0 | 25 |
| Final, com comunicação local e índice Git do commit | 3.634 | 3.610 | 0 | 0 | 24 |

Os 67 erros iniciais foram `PermissionError` na criação ou configuração de conexões locais. A repetição detalhada da segunda execução confirmou os motivos dos testes pulados. O teste do índice Git passou isoladamente e entrou na execução final. O resultado final foi `OK (skipped=24)` em 36,778 segundos. A verificação do fluxo de CI aceitou o total de 3.634 para o mínimo de 3.590.

Os 24 pulados na execução final foram 18 por falta de tela ou Tk utilizável, 5 por dependerem de `msvcrt` do Windows e 1 porque o sistema não permitiu criar uma junção de diretórios. Os exemplos extras desta revisão não entram na contagem da suíte.

## O que não consegui testar ou confirmar

- **Windows.** Não executei `tests/icone_unico_windows.ps1`, atalhos reais, inicialização, restauração, troca de perfil ou pedidos de administrador. Nos dois scripts examinados não vi pedido explícito de elevação. O iniciador solicita a abertura do app a cada clique antes de verificar o estado dos outros programas (`ferramentas/abrir-tudo.cmd:13–21`). Não confirmei se o navegador reaproveita a janela como sugere `HISTORICO.md:12`.
- **Tela.** Não capturei uma tela real. O recorte de `observar_tela.py:49–53` usa os pixels do retângulo. Não confirmei captura sem pedido, de outra janela ou com uma janela sobreposta. A seleção e a validação da janela em outros módulos ficaram fora do escopo.
- **Celular.** Não usei aparelho nem ponte reais. Em `fila_celular.py:46–71,179–193`, vi a identificação do PC perante a ponte e a leitura do pedido da conta. Não vi nessa etapa uma conferência individual do celular remetente. Sem avaliar a ponte e o pareamento, não posso afirmar que um aparelho sem autorização consiga enviar pedidos.
- **Nuvem e calculadora.** Não chamei modelos ou serviços reais. A prova do item 1 termina na chamada simulada. Não encontrei execução de funções fora da lista permitida nem travamento nas entradas verificadas. Uma entrada de 10 mil dígitos foi recusada pela calculadora.
