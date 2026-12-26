# v128: onde começa e termina o assunto do pedido. REPROVADA nas duas tentativas, por dois portões

Protocolo e prova enviados antes do modelo (ab29393); prova nova escrita antes da 2ª tentativa. Mesmos números
com as duas sementes.

| Prova (2ª tentativa) | v121 | v128 | Portão |
|---|---|---|---|
| 114 pedidos escritos pelo Claude: certos / errados | 60 / 0 | **83 / 1** | +12 certos e até 3 errados: **passou** |
| Sugestão à toa em 1.716 frases do Flavio | 9 | **10** | até 17: **passou** |
| Em 483 mensagens de brasileiros (OpenAssistant) | 0 | **1** | até 4: **passou** |
| Em 2.930 pedidos a outros assistentes (MASSIVE) | 13 | **17** | até 14: **falhou** |
| 1.800 pedidos do gerador: certos / errados | 981 / 53 | **1.344 / 46** | até 18 errados: **falhou** |

Custo: 94 KB e 0,9 ms por frase. 1ª tentativa em `candidato1/`: 80 certos (v121: 69), 2 errados; 15 no
MASSIVE; 42 errados nos lotes.

## O que aprendemos
- O alvo melhorou: nos 114 pedidos novos, nenhum assunto saiu errado (o único erro trocou "ler" por "checar link").
- Dos 46 erros nos lotes, 35 vêm de uma só expressão que ela nunca tinha visto: "assim que der". Na 1ª tentativa
  foram "quando puder" e "pra gente". Corrigir uma expressão por vez não resolve: ela precisa ver muitos
  jeitos reais de falar.
- Nos lotes, ela acerta 363 pedidos a mais que a v121 e erra 7 a menos. O portão, porém, é um limite fixo, e
  não foi mudado depois da medição.

## Limites
Pedidos e lotes escritos pelo Claude. As frases do Flavio, o OpenAssistant e o MASSIVE já tinham sido usados na
v127 e na 1ª tentativa (só os totais tinham sido vistos). As classes de palavra vêm de textos UD (Porttinari, DANTEStocks e
Bosque) que não estão no repositório; o Bosque é CC BY-SA 4.0: conferir isso antes de distribuir a tabela.

Previsto: 50% a 65%. Resultado: reprovada. Já são três negativas seguidas (v127, v126, v128): a via de ajustar com
frases escritas pelo Claude **se esgotou**. O próximo passo é a coleta de pedidos reais no QUANTUM.
