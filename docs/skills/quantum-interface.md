# quantum-interface

## Objetivo

Uma interface mais clara, bonita e acessível, com menos passos.

## Quando usar

Mudar ou avaliar a aparência e o uso da janela do PC, do App ou do Android.

## Procedimento

1. Tire a imagem de antes com dados fictícios. Conte cliques e letras digitadas da tarefa.
2. Janela: cores e tamanhos vêm de `aparencia.py`; o menu e as sugestões, de `botoes_janela.py`. App: `universidade/fonte/visual.css`.
3. As duas usam as mesmas cores. Mudou uma, mude a outra.
4. Confira tema claro e escuro, letra maior, teclado, escalas de 100% a 200% e larguras de 320 a 1280 px.
5. Tire a imagem de depois, no mesmo tamanho.

## Limites

- Sugestão nunca executa sozinha. Confirmação, segundo clique e o botão Parar ficam.
- Nada fica só na cor: há texto junto.
- Limites gerais: `CLAUDE.md`, a lista de parada e o manifesto. Esta Skill não dá permissão nova.

## Validação

- `tests/test_aparencia.py`, testes da janela e `universidade/testes/navegador/visual.test.js`.

## Resultado esperado

Comparação antes e depois e a contagem de passos.
