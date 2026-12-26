# 22k · A digital no lugar da frase do verificador (desenho)

O Flavio escolheu em 26/12/2026, no cartão: "Sim, trocar pela digital. O celular mostra o que muda e pede a digital. A frase fica só como
reserva. Nada entra na versão principal sem outro sim seu." Governado. Só desenho; nada foi programado. Base lida: `cfad85d`.

Ciclo: Verificar. Autonomia: não muda. Depende de a 22i (digital) passar no teste do PC.

**Estimativa:** 55% a 75% de passar no PC na 1ª tentativa; impacto médio. É julgamento, com dois casos parecidos (22h e 22i), e a 22i ainda não foi
medida.

## O caminho

1. `verificar-antes-de-juntar.ps1` faz tudo o que faz hoje: suíte, número mínimo de testes, repositório limpo e lista de arquivos governados.
2. No lugar da frase, chama `ferramentas/liberar_com_digital.py`, que abre o canal do guardião **instalado** (nunca o do ramo) e manda `liberar`:
   commit inteiro, ramo, testes e lista de arquivos.
3. O guardião confere o formato e monta ELE o texto, com nomes simples ("Guardião", "Janela do QUANTUM") e o nome do arquivo ao lado.
4. O pedido vai ao celular pelo caminho da 22i: texto lido, um toque e a digital. O app não muda: ele já mostra texto e dois passos.
5. O guardião confere a assinatura e grava `versao_liberada` (commit, ramo, hash da lista) na auditoria dele. Só então responde sim.
6. O script confere de novo que o commit e o repositório não mudaram e mostra `VERIFICADO`.
7. Antes de juntar, `ferramentas/conferir_liberacao.py <commit>` procura esse registro na auditoria do guardião e confere o encadeamento.

## Regras

- **Só a digital libera uma versão.** Na janela do guardião, este pedido mostra o texto e só tem Recusar: um botão do guardião não aprova a
  troca do guardião (regra da 22h).
- Vale para um commit inteiro, uma vez. Commit novo pede outra digital.
- Nunca pode ser delegada. O freio recusa. Sem auditoria, não vale.
- Lista grande demais para o celular (48 KB), formato errado ou ramo com caractere estranho: recusa, nunca corta a lista.
- **Reserva:** sem celular cadastrado, sem resposta ou com guardião antigo, o script oferece a frase de hoje e escreve "liberado pela frase".
  Recusar no celular encerra: não cai na frase.
- A primeira entrada desta mudança ainda usa a frase, porque o guardião instalado não conhece `liberar`.

## Cuidados ao programar (leitura da conversa dona da 22i, 26/12/2026)

1. Esconder o botão não basta: no modo de emergência `digitar`, "sim" autorizaria. `_fechar_pergunta` precisa marcar de onde veio a resposta;
   neste pedido, a que vem da janela ou do teclado só recusa.
2. Pergunta não reconhecida ou acima de 48 KB hoje fica "só pela janela", em silêncio, por até 540 s. Aqui é recusada na hora, e também ao chegar
   a 5 assinaturas erradas. `interpretar_pergunta` precisa conhecer o formato novo.
3. `celular_autorizou` é gravado antes de a resposta valer e pode virar `celular_ignorado`. `conferir_liberacao.py` só aceita `versao_liberada`,
   gravada depois, com o corpo e a assinatura guardados, e confere a assinatura de novo com a chave pública do celular.
4. A chave da ponte é lida de `dados/conta` na pasta atual, e o verificador roda na pasta do ramo, onde ela não existe. O envio roda a partir da
   pasta do QUANTUM do dia a dia.
5. `conferir_liberacao.py` roda da `main`, nunca do ramo verificado, que poderia mudá-lo.
6. `enviar_ao_celular` exige um pedido em curso: `liberar` segue o mesmo fluxo de `aprovar`.
7. Versão nova do protocolo: guardião e QUANTUM são trocados juntos.

## O que muda na segurança

- **Melhora:** a frase é texto; um programa da conta do Flavio poderia, em tese, digitá-la, e o registro não mostra quem foi. A assinatura exige o
  celular e o dedo dele, e o registro fica numa pasta que a conta dele só lê.
- **Piora:** encostar o dedo sem ler é mais fácil do que copiar uma frase. Por isso há a lista, o toque e a espera do app.
- **Continua igual:** quem monta a lista e diz que os testes passaram é o PC. Um programa malicioso na conta dele poderia mandar um resumo falso; o
  guardião não lê o Git. O commit aparece no celular, e quem junta confere o commit registrado.
- **Limite da reserva:** enquanto a frase existir, quem conseguir digitá-la ainda passa pelo script. O ganho fica no passo 7: o registro mostra
  qual dos dois jeitos liberou.

## Onde mexe

| Arquivo | Mudança |
|---|---|
| `guardiao/protocolo.py` | mensagem `liberar`, com lista fechada de campos; versão nova do protocolo |
| `guardiao/servidor.py`, `iniciar_guardiao.py` | tratar `liberar`, montar o texto, gravar `versao_liberada` |
| `guardiao/botoes.py`, `guardiao/celular.py` | pedido que só o celular autoriza |
| `ferramentas/liberar_com_digital.py`, `conferir_liberacao.py` | novos; usam `porta_guardiao.py` e `celular_guardiao.py` |
| `ferramentas/verificar-antes-de-juntar.ps1` | chama a digital antes da frase |

A ponte e o app não mudam. O guardião atende um programa por vez: com o QUANTUM aberto, o script avisa e espera ele fechar.
O guardião precisa ser reinstalado (administrador e senha), uma vez.

## Ordem

1. A 22i passa no PC e entra. 2. Entra ou é descartado `claude/guardiao-parada-segura`, que mexe nos mesmos arquivos. 3. Programar num ramo novo, com
revisão independente. 4. Teste no PC e frase, pela última vez no dia a dia.

## Pronto quando

No PC: digital libera o commit certo; Recusar não libera; o botão do PC não oferece autorizar; commit trocado depois da digital reprova; sem celular, a
frase funciona; `conferir_liberacao.py` acha o registro certo e recusa outro commit. Orçamento de 3 tentativas.
