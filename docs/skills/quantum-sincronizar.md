# quantum-sincronizar

## Objetivo

Continuar de onde parou em outro aparelho sem perder nem duplicar progresso.

## Quando usar

Trabalhar na continuidade entre PC, celular e outros aparelhos: conta, cópia central, fila de pedidos ou conflitos.

## Procedimento

1. Leia as regras no topo de `universidade/app/conta.js` e os limites em `docs/pc_android_site.md`.
2. Prove com aparelhos fictícios e a ponte simulada: `universidade/testes/navegador/conta.test.js`.
3. Cubra edição ao mesmo tempo, sem internet, volta, resposta perdida, cópia antiga e aparelho revogado.
4. Mostre a situação na tela em palavras. Juntar estudos continua sendo um toque do estudante.

## Limites

- Não sincronize chaves, aprovações, notas ou dados só do PC. Pedido recebido não é autorização.
- Não implante a ponte nem publique o App. Teste simulado não é aparelho real.
- Limites gerais: `CLAUDE.md`, a lista de parada e o manifesto. Esta Skill não dá permissão nova.

## Validação

- Nada se perde, nada duplica e a segunda sincronização não muda mais nada.

## Resultado esperado

Prova nos casos acima e o limite que sobrou.
