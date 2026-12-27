# A TEIA aprende com as conversas do Flavio

Pedido dele (26/12/2026, por voz): "que todas as interações minhas com o Quantum seja de treinamento para o modelo de linguagem
teia". **Escolha dele no cartão, no mesmo dia: "Sim, e treina sozinha".** Estado: coleta e treino
programados, desligados até a versão entrar no PC e ele clicar em Ligar.

## 1. O que é guardado (só no PC, só depois de ligar)

Um botão no menu Memória: **TEIA: aprender com as minhas conversas** (`teia guardar ligado`).

| Entra | Não entra |
|---|---|
| a frase digitada na conversa, com a hora e o comando reconhecido; o texto de uma pesquisa também | respostas do QUANTUM, da IA da internet ou de outro modelo |
| o nome do comando sem argumento que ele digitou ou clicou ("sistema"); comando com argumento opcional ("audio") fica de fora | o que ele escreve depois de um comando (nota, objetivo de `agir`, texto para a tela ou para a fila) |
| "não é isso" e a repetição do pedido, como frases comuns | pedido vindo da fila do celular |
| a pergunta de aula que ela errou ou não soube; o nome do que a TEIA mostrou (um comando ou "aula") | frase com nome salvo, contato, senha, chave, código, número longo, saúde, dinheiro ou família |

O filtro é por padrões e pode falhar: nome de outra pessoa passa. Se os dados salvos dele não puderem ser lidos, nada é guardado na
sessão, porque o filtro não saberia o nome. **Parar** e **apagar tudo** também são um clique. A memória da conversa
(`quantum_memory.jsonl`) é outra coisa, já existia e não muda.

## 2. Formato combinado com o celular

Uma linha JSON por frase. PC: `{"v":1,"quando","texto","entendido"}` ou `{"v":1,"quando","comando"}`. Celular (`Pedidos.java`):
`{"v":1,"origem":"voz","quando","texto","entendido"}`; frase escrita usa `"origem":"digitado"`. Até 500 letras. O PC ainda não lê
arquivo do celular: trazer as frases é decisão do Flavio.

## 2b. Corrigir uma resposta de aula e comparar versões (27/12/2026)

Duas ideias do PR 38 (GPT) aproveitadas sem o código dele e sem um segundo sistema. O nome continua TEIA.

- **Corrigir:** depois de "não é isso", ela mostra até três outros trechos com botões. O escolhido passa a ser a resposta daquela pergunta;
  com a permissão de anotar ligada, o título entra em `quantum_casos_aulas.jsonl` ("certa"). É uma lista de correções, não um treino.
- **Comparar:** `teia comparar` mostra em quais frases guardadas a versão em uso responde diferente da anterior. Não grava nada.

## 3. Como ela aprende (`teia_treino.py`, medido em `teia/auditoria135/`)

1. **Onde:** só no PC dele, num fio à parte e com pausas (uns 0,3 s de conta na nuvem; falta medir no PC). Sem rede e sem outro modelo.
2. **O que vira lição:** frase que virou comando sem reclamação; frase seguida, em até 3 minutos, do comando que a TEIA sugeriu ou que tem
   a ver com ela; frase seguida de "não é isso" e do comando certo; pedido repetido de outro jeito. Frase repetida conta uma vez. Se o filtro
   deixou uma frase de fora, fica só um sinal de que havia algo ali, para não ligar a frase anterior ao comando errado. Só comandos sem assunto e que não ligam a internet, não apagam e não autorizam (`COMANDOS_ENSINAVEIS`).
3. **Quando:** com 200 lições diferentes (pode levar semanas; `teia pedidos` mostra quantas já há); depois, com 20 novas e pelo menos 7 dias do último treino. Confere ao abrir e, no máximo, uma vez por hora.
4. **Barreira:** as lições mais novas (um quinto) nunca são estudadas. A versão nova só entra se acertar mais nelas, não acertar menos na
   prova pública fixa (304 pedidos e 399 frases de conversa) e não sugerir mais comandos errados em nenhuma das duas. Ela recusa com frequência: ver o relatório.
5. **O que fica no arquivo:** só uma linha com data, contagens e uma marca de conferência. Não há arquivo de pesos: ao abrir, o QUANTUM refaz
   a mesma TEIA com as mesmas frases. Nenhum arquivo do código muda, e a auditoria não muda.
6. **Voltar:** `teia voltar` (botão) desfaz o último treino. **Desligar** para de guardar e de treinar, e mantém o que ela aprendeu.
   **Apagar tudo** apaga também o que ela aprendeu.
7. **Aviso:** o resultado aparece na mensagem seguinte. Com algo aprendido, as sugestões abrem ligadas; continuam só mostrando o comando.
8. **Limite:** melhora entender pedidos. Não ensina a TEIA a escrever respostas livres. As perguntas de aula erradas ainda não treinam nada.
