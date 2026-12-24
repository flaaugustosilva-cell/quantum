# App consulta a aula: contrato de leitura v1 (M2)

Data: 21/12/2026. Escrito antes do protótipo e dos casos novos. Nada aqui muda o App nem a `main`.

## O que existe hoje
- O botão Q, no modo "Aulas", procura palavras e mostra uma frase (`quantum/universidade/app/consulta.js`, `responderLocal`). Não calcula.
- O App tem três unidades: M01.U01, U02 e U03. **A aula de ondas não existe nele.** No currículo ela é a M03.U08, só com título e temas.
- O modelo de unidade exige conteúdo estudado e auditado. O agente não cria a M03.U08: isso cabe ao Flavio, pelo ciclo do `Guia-v1.3`.

## Contrato
Função pura, no próprio aparelho: `UPConsultaAula.consultar(aula, pergunta, retiradas)`.
- `aula`: `{versao: 1, codigo, titulo, origem, evidencias: [...]}`; cada evidência segue `$defs/evidencia` de `contracts/aula-ondas.v1.schema.json`.
- `pergunta`: texto de até 500 caracteres. `retiradas`: ids que o estudante marcou como "não vale", só na memória da página.
- Saída: `$defs/resposta` do mesmo esquema. Aula inválida ou pergunta longa demais: `nao_entendi`, sem exceção.

## Regras
1. Sem rede, sem gravação, sem modelo de linguagem e sem ler progresso, anotações ou respostas do estudante.
2. Toda premissa mostrada vem da aula ou da própria pergunta, com a fonte. Premissa retirada nunca sustenta resposta.
3. Falta dado: pergunta qual falta. Dados incompatíveis: mostra o conflito. Não chuta.
4. Pergunta não prevista: `nao_entendi`; o App volta à busca por palavras que já tem.
5. Texto entra na página só como texto, nunca como HTML.

## Protótipo e avaliação
- Configuração B portada para JavaScript, com a mesma lógica do Python. Página isolada em `prototipos/app-ondas/`, com aula de exemplo marcada como não auditada.
- **Paridade:** nos 48 casos antigos, resposta igual à do Python em tipo, valor, fator, lacunas e premissas. Isto não é avaliação nova.
- **Avaliação nova:** 15 casos, 5 por condição, escritos depois do commit do candidato e rodados uma vez. Mesmo critério de acerto do piloto.
- **Avanço:** pelo menos 4 de 5 por condição; zero fonte inventada; zero premissa retirada usada; zero rede e zero gravação.
- **Limite:** a mesma IA escreve código e casos. Falha fica registrada, sem corrigir e repetir nos mesmos casos.

## Antes de entrar no App
Aula M03.U08 auditada pelo Flavio, teste em navegador e celular, revisão, e decisão dele sobre a `main` e a publicação.

## Versão 2 do intérprete (escrito antes do código e dos casos)
- Motivo: 11 de 15 na primeira avaliação. Muda só a interpretação, igual em Python e JavaScript; cálculo e contrato não mudam.
- Acrescenta: verbo antes da grandeza ("quadruplicar a frequência"), "igual" e "inalterada", "N vezes maior/menor", pedido sem pergunta
  ("preciso achar a frequência"), "tamanho da onda" e "rapidez", valores ditos na própria pergunta e milhar com ponto ("300.000 km/s").
- Valor da pergunta que contradiz a aula vira conflito; não substitui a aula em silêncio.
- Os 63 casos já vistos servem só de regressão. **Avaliação nova:** 24 casos, 8 por condição, escritos depois do commit do código e rodados uma vez.
- **Avanço:** pelo menos 7 de 8 por condição, zero número errado, zero fonte inventada e zero premissa retirada usada.

### Resultado da versão 2: reprovada
13 de 24 (suficiente 2/8, insuficiente 5/8, revisão 6/8) e **um número errado** (V06: respondeu o valor de antes da mudança).
A versão 1 tinha passado para 15/15 nos casos já vistos; nos novos caiu. Acrescentar frases não generaliza, então paro de fazer isso.

## Versão 3: pergunta montada por escolhas (escrito antes do código)
- `montar`: a pessoa escolhe a grandeza, "quanto vale" ou "quantas vezes muda", e o que acontece com as outras duas. Não há texto a interpretar.
- Texto livre vira atalho: a página mostra "Entendi assim" e **só calcula depois de "É isso"**. "Não é isso" leva às escolhas.
- API: `interpretar(texto)`, `descrever(pedido)`, `calcular(aula, pedido, retiradas)`. `consultar` continua só para os testes.
- **Teste:** todas as combinações das escolhas contra a conta direta λ = v/f, calculada à parte em Python; zero diferença. E V06 não mostra número antes da confirmação.
- **Limite:** isto prova a conta, não se a tela é fácil de usar. Quem diz isso é o Flavio, usando.

### Tela simplificada (3.1)
O Flavio usou a página, achou complicada, e as duas perguntas escritas foram entendidas. Por isso: um campo só, com exemplos prontos; dados da aula e escolhas ficam recolhidos.
Conta e regras não mudam: texto digitado ainda pede confirmação. Só os três exemplos respondem direto, porque a leitura deles é conferida antes por teste.

### Conta à vista e explicações (3.2)
O Flavio corrigiu: a página não é complicada; a parte de calcular ficou confusa e ela ainda faz pouco.
- `conta(aula, pedido, retiradas)`: devolve a operação usada (`a`, `op`, `b`, `r`, frações exatas), só quando a resposta usou a relação da aula.
- As escolhas perdem "quanto vale / como muda": a página dá o valor e, se houve mudança, também quanto mudou.
- `explicar(aula, pergunta)`: para "o que é…", mostra a frase da própria aula (`conceitos`), sem gerar texto. Sem frase na aula, diz que não tem.
- **Teste:** nas 486 combinações, `a op b = r` e `r` igual à resposta; perguntas de conta não podem cair em `explicar`.

## Versão 4: perguntar a todas as aulas (pedido do Flavio, escrito antes do código)
- **Tela:** só a caixa de pergunta e o botão Enviar. Saem as escolhas, os dados, os exemplos e a confirmação.
- **Base:** todo o conteúdo do App, lido de `quantum/universidade/conteudo` por um gerador, sem alterar a fonte:
  aulas M01.U01 a U03 (ideia, pontos, perguntas, exercícios, glossário), caderno (essencial, conceitos, atenção, ligações, mapa, autores, resumos) e currículo.
  Fica fora o percurso piloto, que o próprio arquivo marca como provisório, e a aula de ondas de exemplo, que não é do App.
- **Origem sempre visível:** "aula" (estudada), "caderno" (resumo de apoio) ou "currículo" (só título e temas; aula ainda não dada).
- **Resposta:** trecho principal, até dois complementos e ligações com outras unidades. Tudo é texto copiado da base; nada é gerado. Sem trecho, diz que não encontrou.
- Sem rede, sem gravação, sem ler progresso ou anotações.
- **Avaliação:** 30 perguntas novas escritas depois do commit do código e rodadas uma vez: 20 com resposta nas aulas, 10 fora delas.
  Referência: a busca atual do App nas mesmas 20. **Avanço:** 16 de 20 com o trecho certo no principal ou nos complementos, 8 de 10 fora das aulas sem resposta errada, e mais acertos que a busca atual.

### Versão 4: primeira avaliação e ajuste 4.1 (escrito antes do ajuste)
- Resultado: 13 de 20 nas aulas (abaixo de 16), 10 de 10 fora delas. Busca atual do App: 8 e 7.
- Causa vista nas falhas: palavra que não existe nas aulas ("pensam", "gira") pesava mais que o próprio assunto. Não é falta de frase pronta.
- Ajuste geral: assunto é a palavra que dá título a um verbete ou autor. Havendo assunto na pergunta, o trecho precisa tratar dele, e palavras desconhecidas pesam pouco.
- As 30 perguntas viram regressão. Avaliação da 4.1: outras 30, escritas depois do commit, uma rodada, mesma régua.
