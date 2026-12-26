# v115 — resultado e encerramento

**Negativa.** O candidato 1 (`7fbb5dc`) falhou nos portões 1, 3 e 5. O segundo candidato não foi medido.

Acerto / erro calado / não sei, em %, 1.800 pedidos por condição:

| Condição | v115 | v114, mesmo treino | regras à mão |
|---|---|---|---|
| puro | 83,4 / 3,8 / 12,8 | 78,6 / 3,9 / 17,6 | 94,9 / 5,1 / 0 |
| palavra solta ensinada | 83,3 / 3,8 / 12,8 | 71,4 / 6,8 / 21,8 | 85,7 / 14,3 / 0 |
| palavra solta nova | 79,9 / 5,3 / 14,8 | 75,3 / 4,8 / 19,9 | 92,4 / 7,6 / 0 |

- **O que melhorou:** utilidade maior que a da v114 nas três condições (+4,9, +14,8 e +4,1 pontos), sem
  nenhum "criar nota" indevido.
- **Por que falhou:** 3,8% de comandos indevidos (limite 1%): conversas com armadilha ("Meu computador é
  azul." virou `sistema`) e "leia este link" lido como `checar link`. O "não sei" puro caiu 4,8 pontos
  (intervalo de 3,8 a 5,8), e o portão pedia o intervalo inteiro acima de 5.
- **Tentativa 2, só no desenvolvimento:** usar os testes gastos como treino levou o erro a 2,0%, ainda acima
  do limite. Parei aqui: frases escritas à mão pelo autor ensinam pouco. A v116 troca para textos de pessoas.
- **Para levar ao leitor do QUANTUM:** a v114 (e a cópia da v113) desiste de pedidos como "Abre a Wikipédia
  sobre …"; a correção está em `teia1150.py`, mas o módulo não foi aprovado como um todo.

Conferência: [candidato1/revisao.log](candidato1/revisao.log). Respostas iguais com `PYTHONHASHSEED` 1 e 2. Autoavaliação.
