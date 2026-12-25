# v103 — transformar dúvida em acerto

**Resultado negativo.** A v103 cumpriu cinco dos seis portões científicos, mas falhou no que proibia erro calado acima de 3%: ficou em 11,2%. Pela regra, o módulo fica opcional e não é promovido. Não houve segundo candidato, porque a correção dependeria do que foi visto nas famílias retidas.

## O que melhorou

Com 120 textos, 64,1% dos "não sei" da v102 viraram acerto (portão: 50%). O acerto médio subiu 20,6 pontos (intervalo de 20,0 a 21,2) e os erros calados caíram de 20,9% para 11,2%. Com 30 textos, a utilidade (acertos menos erros calados) superou a da v102 em 20,1 pontos e a dos n-gramas em 6,3 pontos, com os dois intervalos acima de zero.

## Por família retida, com 120 textos

Acerto / erro calado / não sei, em %.

| Família | v102 | v103 | O que aconteceu |
|---|---|---|---|
| `IdaEVolta` | 37,5 / 0,0 / 62,5 | 100 / 0 / 0 | A relação de inversão resolveu tudo. |
| `TodosDiferentes` | 74,8 / 25,2 / 0,0 | 100 / 0 / 0 | A proibição de repetir foi aprendida. |
| `ListaAninhada` | 47,5 / 47,8 / 4,7 | 72,3 / 23,7 / 4,0 | O encaixe aceitou muitas listas mais fundas. Quando não fechou, a gramática recusou listas válidas sem avisar. |
| `Dobrada` | 22,5 / 52,0 / 25,5 | 33,5 / 43,2 / 23,4 | **Falhou:** não aprendeu "o dobro de itens". O encaixe aceitou inválidos. |
| `Cruzada` | 0 / 0 / 100 | 0 / 0 / 100 | **Falhou:** as duas versões dizem que não acharam estrutura. |
| `Medida` (vigia) | 99,7 / 0,3 / 0,0 | 99,7 / 0,3 / 0,0 | Sem excesso de cautela. |
| **Média** | **47,0 / 20,9 / 32,1** | **67,6 / 11,2 / 21,2** | |

## Portões

| Portão | Limite | Medido |
|---|---|---|
| 1. Conversão com 120 textos | ≥ 50%, intervalo acima de zero | 64,1%; ganho de 20,6 pontos (20,0 a 21,2) |
| 2. Erro calado com 120 textos | ≤ 3% | **11,2%: reprovado** |
| 3. Utilidade com 30 textos | acima da v102 e dos n-gramas | +20,1 (18,3 a 21,8) e +6,3 (2,4 a 10,4) |
| 4. Vigia | perda de até 5 pontos | 0 |
| 5. Controle | ≤ 10% | 0 de 30 |
| 6. Custo | 8 KiB, 1 s, 1 ms | 424 bytes, 66 ms, 0,026 ms |
| Reversibilidade e suíte | 100%, sem regressão | 3.396 de 3.396; 314 testes nas duas modalidades |

## O que se aprende

- **Erros herdados.** Quase todo o erro calado que restou já existia na v102: a gramática recusa, sem avisar, textos válidos mais fundos que o treino. A dúvida da v102 só aparecia quando dois caracteres tinham a mesma contagem, o que não vale nas listas.
- **Encaixe é promissor, mas solto.** Ele levou a profundidade além do treino nas listas, mas também aceitou inválidos em `Dobrada`, porque tirar um começo e um fim não garante a proporção.
- **O desenvolvimento enganou.** Nas 24 famílias de desenvolvimento, o erro calado foi de 2,6%. Nas retidas, de 11,2%. As famílias de desenvolvimento ficaram parecidas demais com o que o candidato já sabia fazer.
- Previsão: de 30% a 50% de chance. Resultado: negativo em um portão.

## Incidente

As seis primeiras famílias retidas foram medidas na v102 por engano, por um nome de arquivo repetido. Viraram desenvolvimento antes de qualquer candidato, e novas retidas foram escritas. O protocolo registra isso. Um protótipo do candidato foi ajustado nas famílias de desenvolvimento antes do protocolo, sem contato com as retidas.

## Próximo passo no lote

A v104 trata exatamente da falha: aprender gramática com recursão a partir de exemplos, para aceitar o que é mais fundo e recusar o que quebra a regra, com dúvida quando a gramática não cobre o texto. A regra do lote para só depois de duas versões negativas seguidas.

## Evidências

- [Protocolo](PROTOCOLO.md) em `76e76a6`, antes do candidato. Candidato e avaliador congelados em `a04e9aa`; SHA-256 de `teia1030.py` em [bruto.json](bruto.json).
- [Contas refeitas à parte](revisao_separada.py) e [saída](revisao.log). A avaliação foi executada duas vezes, com as mesmas respostas.
- Suítes: [nativa](testes-nativos.log) e [Python puro](testes-python.log).
