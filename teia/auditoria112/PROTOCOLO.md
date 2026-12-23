# v112 — a TEIA responde perguntas sobre o próprio QUANTUM (protocolo)

Lote v111 e v112, autorizado pelo Flavio no cartão de 23/12/2026, 04:05 UTC. Base: `6a966ea` (a v111
foi negativa, sem nenhum comando errado). Só `teia/`; a TEIA não importa nem muda o QUANTUM. Até 2 candidatos.

## Pergunta

Treinada com 200 perguntas anotadas e com o manual de comandos, a TEIA responde perguntas novas sobre o
QUANTUM ("Como faço para criar uma nota?", "Para que serve o comando cve?", "Como mando um e-mail?")
com o que digitar e o que o comando faz, ou dizendo que não há comando, em 11 de 12 perguntas, sem
inventar comando?

- **Nula:** acerto abaixo de 91,7%, ou mais de 1% de respostas com o comando errado, ou erro calado acima de 3%.
- **Alternativa:** acerto de pelo menos 91,7%, até 1% de comando errado e até 3% de erro calado.

## Dados

`perguntas.py`, escrito à mão, sem nada de `dados/`. O `MANUAL` copia trechos da lista de comandos do
QUANTUM (`comandos.py`), que é texto público de ajuda. São 19 comandos e um grupo "nenhum" (coisas que o
QUANTUM não faz, como mandar e-mail). Cada pergunta pede COMO fazer algo (com um objetivo, como "ver a
memória do computador") ou O QUE um comando faz (com o nome dele). A resposta certa é uma só para os dois
tipos: `Digite: <sintaxe>. <descrição>` (ou "O QUANTUM ainda não tem um comando para isso.").

Modelos de pergunta e objetivos separados em `DESENVOLVIMENTO` (treino), `VALIDACAO` (ajuste) e `RETIDAS`
(teste final, escrito antes do candidato). Sementes `<sha256 de teia1120.py>:<0 a 29>`; 30 instâncias com
36 perguntas (1.080). Controle: o candidato treinado com as respostas embaralhadas. Autoavaliação.

## Linhas de base no desenvolvimento (12 instâncias)

Acerto / erro calado / não sei, em %.

| Perguntas | busca (resposta da pergunta de treino mais parecida) | regras (nome do comando ou palavras-chave da v111) |
|---|---|---|
| DESENVOLVIMENTO | 100 / 0 / 0 | 96,1 / 3,9 / 0 |
| VALIDACAO | 85,9 / 14,1 / 0 | 96,1 / 3,9 / 0 |

As regras são fortes: as perguntas "o que faz" trazem o nome do comando, e o que não tem palavra-chave
cai em "não há comando", que é a resposta certa do grupo "nenhum".

## Portões, fixados antes do candidato

**Técnico:** suíte sem regressão nas duas modalidades; respostas iguais com outro `PYTHONHASHSEED`;
nenhuma dependência nova; módulos anteriores intactos (a v112 só estende a v111, sem mudá-la); sem
`eval` nem `exec`; a TEIA não importa o QUANTUM.

**Científico, todos obrigatórios, em `RETIDAS`:**
1. Acerto médio de pelo menos 91,7% (11 de 12).
2. Respostas com comando errado em até 1% das perguntas.
3. Erro calado de até 3% (inclui dizer que não há comando quando há).
4. Utilidade acima da busca, com o intervalo de 95% da diferença acima de zero, e limite inferior da
   diferença para as regras acima de −5 pontos.
5. Controle com acerto de até 20%.
6. Custo: modelo de até 128 KB (mediana), treino até 2 s e resposta até 5 ms (p95), pico de memória até 64 MB.

Bootstrap das 30 instâncias, 10.000 repetições. Um segundo candidato exige adendo e conjunto retido novo.

## Chance estimada (julgamento, não teste)

Entre 25% e 45%. Na validação, o candidato em desenvolvimento ficou perto de 87% de acerto sem erro; o
"não sei" vem de objetivos com palavras novas e do grupo "nenhum", que só se aprende por exemplos. As
regras devem ganhar em utilidade. Um caso parecido no histórico (v111). Impacto médio: é a "ajuda" da TEIA.

## Adendo (antes do segundo candidato)

O primeiro candidato (`c7a272a`, sha `6b66e1af…`) foi **reprovado** nas RETIDAS
([bruto-candidato1.json](bruto-candidato1.json)): 84,3% de acerto, 2,7% de erro calado e 13,1% de
"não sei"; comando errado em 2,7% (portões 1 e 2) e controle com 59,5% (portão 5). Os erros: "pedir
comida" virou `propor melhorias` (só pela palavra "pedir", de "pedir melhorias") e "ler sobre um termo
na Wikipédia" virou `ler`, porque a busca do nome do comando no manual achou o verbo "ler". O controle
alto vem dessa mesma busca de nomes, que não depende do treino.

As RETIDAS foram vistas e passam a ser desenvolvimento. O segundo candidato será medido em `RETIDAS2`
(modelos de pergunta e objetivos novos, `OBJETIVOS2`), escritos agora, antes dele. Portões e linhas de
base iguais.

Mudanças planejadas: sai a busca de nomes do manual (os nomes são aprendidos como palavras do treino);
uma palavra sozinha só decide se tiver voto forte; os pedaços de quatro letras decidem sozinhos só com
folga grande. Chance estimada de passar: entre 15% e 35% (no desenvolvimento, cerca de 87% de acerto sem
erro, abaixo da meta de 91,7%). Segue por estar autorizado e porque o erro zero já é informação útil.
