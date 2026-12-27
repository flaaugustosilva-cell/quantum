# v114 — a TEIA aprende a ignorar palavras de cortesia (relatório)

**Resultado: aprovada no primeiro candidato, em todos os portões.** Com pedidos novos cheios de cortesia
("Olá, …", "…, valeu", "… de novo", "Lê, por favor, …"), a TEIA ganhou **12,6 pontos de utilidade** da
v111 (intervalo de 95%: 10,2 a 14,9) e errou menos: 0,6% de comandos indevidos contra 2,5%. Sem cortesia,
ficou igual à v111 em acerto e com menos erro (0,1% contra 1,9%). Nenhum "criar nota" indevido.
Autoavaliação.

Protocolo: [PROTOCOLO.md](PROTOCOLO.md) (`d14ac77`; correção do gerador antes de qualquer número em
`daaa097`). Candidato: `2a1586c` (`teia1140.py`, sha `8ca213b6…`).

## Números (30 instâncias, 60 pedidos cada, 1.800 pedidos)

Acerto / erro calado / não sei, em %; comandos indevidos entre parênteses.

| Método | Com cortesia | Sem cortesia |
|---|---|---|
| TEIA v114 (`teia1140.py`) | **78,4 / 0,6 / 20,9** (0,6) | 79,3 / 0,1 / 20,6 (0,1) |
| TEIA v111 (`teia1110.py`), mesmo treino | 67,8 / 2,5 / 29,7 (2,5) | 79,9 / 1,9 / 18,1 (1,9) |
| busca | 58,6 / 41,4 / 0 (41,3) | 65,8 / 34,2 / 0 (34,2) |
| regras escritas à mão | 87,5 / 11,1 / 1,4 (11,1) | 91,1 / 6,8 / 2,1 (6,8) |

Portões: 1 (+12,6 pontos sobre a v111, intervalo acima de zero), 2 (0,6% ≤ 1%), 3 (nenhuma nota
indevida), 4 (sem cortesia: +1,2 pontos, limite inferior −0,8 > −2; 0,1% indevidos), 5 (+60,7 sobre a
busca; +1,4 sobre as regras, limite inferior −1,6 > −5), 6 (controle 1,7%) e 7 (custo) aprovados.
Custo: modelo de 34 KB, treino de 10 ms, resposta de 0,16 ms (p95 0,38 ms), pico de 0,8 MB.

As regras acertam mais, mas erram calado em 11,1% e sugerem "criar nota" sem pedido 16 vezes; a TEIA
prefere dizer "não sei".

Técnico: respostas iguais com `PYTHONHASHSEED` 1 e 2; suíte da TEIA com 385 testes nas duas
modalidades; v111 sem mudança; sem dependência nova, `eval` ou `exec`; a TEIA não importa o QUANTUM.
Recontagem separada: [revisao_separada.py](revisao_separada.py) e [revisao.log](revisao.log).

## Como funciona

A TEIA aprende, do próprio treino, as palavras GERAIS: as que aparecem em frases de 5 ou mais comandos
diferentes ("por", "favor", "o", "você", "mostra"...). Nenhuma foi escrita à mão. Ela tira essas palavras
antes de decidir o comando, pula essas palavras entre "sobre"/"link" e o argumento, e só deixa uma
palavra geral dentro do argumento se ela ficar no meio ("contas do mês").

## O que ainda falta

- **"Não sei" em 1 de cada 5 pedidos.** Vem de palavras nunca vistas perto do argumento ("Esse link é
  perigoso mesmo? …", "Lê esta página para mim: …") e de cortesias novas no começo ("Bom, ", "Com licença, ").
- **Os 0,6% de erro** são quase todos "de novo" no fim de um tema ("experiências com backup de novo"
  virou o tema "novo"): uma palavra nunca vista no fim do argumento ainda não é reconhecida como cortesia.

O módulo é opcional e não está ligado ao QUANTUM.

## Errata (23/12/2026, feita na v115)

Dois modelos de frase do teste final (`RETIDAS3`) eram iguais a modelos do treino: "Abre a Wikipédia sobre
…" e "Abre uma nota nova chamada …" (98 dos 1.800 pedidos). Outro, "Busca nas experiências sobre …", era
da VALIDACAO, usada no ajuste. Então o teste não era todo novo, ao contrário do que este relatório dizia.
Sem as duas frases do treino (1.702 pedidos), a conclusão se mantém: com cortesia, +15,7 pontos sobre a
v111 (intervalo de 13,4 a 18,1) e 0,5% de comandos indevidos; sem cortesia, +4,0 (1,9 a 6,1) e 0,1%.
A repetição prejudicava a v114, que falhava em "Abre a Wikipédia sobre …" por um defeito corrigido na v115.
