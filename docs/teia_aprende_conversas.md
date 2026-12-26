# A TEIA aprende com as conversas do Flavio

Pedido dele (26/12/2026, por voz): "que todas as interações minhas com o Quantum seja de treinamento para o modelo de linguagem
teia". **Estado: a coleta está programada e desligada. O treino é só desenho: nada treina nada ainda.**

## 1. O que é guardado (só no PC, só depois de ligar)

Um botão no menu Memória: **TEIA: aprender com as minhas conversas** (`teia guardar ligado`).

| Entra | Não entra |
|---|---|
| a frase digitada na conversa, com a hora e o comando reconhecido; o texto de uma pesquisa também | respostas do QUANTUM, da IA da internet ou de outro modelo |
| o nome do comando sem argumento que ele digitou ou clicou ("sistema"); comando com argumento opcional ("audio") fica de fora | o que ele escreve depois de um comando (nota, objetivo de `agir`, texto para a tela ou para a fila) |
| "não é isso" e a repetição do pedido, como frases comuns | pedido vindo da fila do celular |
| a pergunta de aula que ela errou ou não soube | frase com nome salvo, contato, senha, chave, código, número longo, saúde, dinheiro ou família |

O filtro é por padrões e pode falhar: nome de outra pessoa passa. Se os dados salvos dele não puderem ser lidos, nada é guardado na
sessão, porque o filtro não saberia o nome. **Parar** e **apagar tudo** também são um clique. A memória da conversa
(`quantum_memory.jsonl`) é outra coisa, já existia e não muda.

## 2. Formato combinado com o celular

Uma linha JSON por frase. PC: `{"v":1,"quando","texto","entendido"}` ou `{"v":1,"quando","comando"}`. Celular (`Pedidos.java`):
`{"v":1,"origem":"voz","quando","texto","entendido"}`; frase escrita usa `"origem":"digitado"`. Até 500 letras. O PC ainda não lê
arquivo do celular: trazer as frases é decisão do Flavio.

## 3. Como ela aprenderia (proposta, não programada)

1. **Onde:** só no PC dele. Frases e pesos treinados nunca vão ao GitHub, ao Drive nem ao App público.
2. **O que vira lição:** frase seguida de "não é isso" ou repetida, e depois o comando certo (pista forte); comando aceito sem
   reclamação (pista fraca). Frase sem pista não ensina nada sozinha.
3. **Método:** o da v118, que com 1.450 correções simuladas foi de 54,6% para 77,8%. Com o Flavio ainda não foi medido.
4. **Quando:** a partir de umas 200 frases com pista; depois, a cada 50 novas, no máximo uma vez por semana. São pontos de partida,
   sem medição. O primeiro treino é por clique ("Treinar agora").
5. **Barreira:** a versão nova só troca a antiga se não piorar na prova pública fixa **nem** nas frases dele mais recentes (um quinto,
   nunca usado no treino) e se não sugerir nenhum comando errado a mais. Com poucas frases a segunda prova é fraca, e a tela diz isso.
6. **Volta:** a versão anterior fica guardada; um clique volta para ela.
7. **Limite:** isto melhora entender os pedidos dele. Não ensina a TEIA a escrever respostas livres.
