# v103 — transformar dúvida em acerto (protocolo)

**Lote v103 a v107 autorizado pelo Flavio em 22/12/2026, às 21:34 UTC, no cartão de decisão da conversa.** Escopo: as cinco versões do [plano](https://github.com/flaaugustosilva-cell/quantum/tree/claude/project-thread-27cddo/teia), só em `teia/`, no ramo `claude/project-thread-27cddo`, com até dois candidatos por versão, sem rede, sem LLM e sem ligação com o QUANTUM ou o App. O lote para se duas versões seguidas falharem, se algo sair de `teia/` ou se uma regra de segurança for tocada.

## Pergunta

A v102 diz "não sei" quando percebe uma relação que não consegue expressar, quando a estrutura é mais profunda que o treino ou quando tem poucos exemplos. A v103 consegue transformar essas dúvidas em acertos, sem voltar a errar calada?

- **Nula:** menos da metade dos "não sei" da v102 vira acerto, ou os erros silenciosos passam de 3%.
- **Alternativa:** pelo menos metade vira acerto, com erros silenciosos de até 3%.

## Dados

Desenvolvimento: as dez famílias da v101, as oito da v102 e seis novas (`desenvolvimento.py`: `Dobro`, `Palindromo`, `TresContagens`, `DoisParenteses`, `SemRepetir`, `Rotulo`).

**Incidente registrado:** essas seis foram escritas como retidas, mas a primeira linha de base mediu a v102 nelas por engano (o arquivo `retidas.py` colidiu com o da v102). Por isso viraram desenvolvimento. As retidas foram reescritas em `retidas103.py` e só passaram pela checagem do oráculo:

| Família retida | O que exige |
|---|---|
| `Cruzada` | Duas concordâncias cruzadas, com itens livres no meio |
| `Dobrada` | O segundo bloco tem o dobro de itens do primeiro, mais longo no teste |
| `IdaEVolta` | Trecho livre, depois invertido, depois repetido |
| `ListaAninhada` | Listas dentro de listas, mais profundas no teste |
| `TodosDiferentes` | De 2 a 4 itens sem repetição |
| `Medida` | Vigia de excesso de cautela |

Condição principal com 120 textos de treino e secundária com 30. Sementes finais: `<sha256 de teia1030.py>:<0 a 29>`.

**Ordem de trabalho declarada:** um protótipo foi escrito e ajustado só nas famílias de desenvolvimento antes deste protocolo. Nenhum resultado nas retidas foi visto. Mesma IA para dados, candidato e avaliação: autoavaliação.

## Medidas

Cada resposta é acerto, erro silencioso ou "não sei". **Conversão** = acerto da v103 menos acerto da v102, dividido pelo "não sei" da v102. **Utilidade** = acertos menos erros silenciosos. Intervalos de 95% por reamostragem pareada das instâncias dentro de cada família, 10.000 repetições. Comparadores: v102 e n-gramas de caracteres com abstenção.

## Linha de base nas 24 famílias de desenvolvimento (24 instâncias)

| Treino | v102 | n-gramas de caracteres |
|---|---|---|
| 120 textos | 69,3 / 5,6 / 25,1 | 43,3 / 12,9 / 43,8 |
| 30 textos | 46,9 / 3,5 / 49,6 | 32,8 / 12,8 / 54,3 |

Acerto / erro silencioso / não sei, em %. [Por família](linha-de-base.txt).

## Portões, fixados antes da medição retida

**Técnico:** suíte sem regressão nas duas modalidades; respostas iguais com outro `PYTHONHASHSEED`; reversibilidade de 100%; nenhuma dependência nova; `teia1010.py` e `teia1020.py` intactos.

**Científico, todos obrigatórios, nas seis retidas:**
1. Com 120 textos, conversão de pelo menos 50%, com o intervalo do ganho de acerto acima de zero.
2. Com 120 textos, erros silenciosos de no máximo 3%.
3. Com 30 textos, utilidade maior que a da v102 e que a dos n-gramas, com os dois intervalos acima de zero.
4. Na vigia, no máximo 5 pontos de acerto a menos que a v102.
5. Falsa estrutura no controle em até 10% das 30 instâncias.
6. Representação mediana de até 8 KiB, treino p95 de até 1 s e consulta p95 de até 1 ms.

**Estimativa:** entre 30% e 50%. Contagem com proporção (`Dobrada`) e listas aninhadas são as partes mais arriscadas, e com 30 textos a v102 se cala na maior parte das famílias.
