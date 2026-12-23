# v109 — ler perguntas da aula de ondas com coerência (protocolo)

Lote v108 a v110, autorizado pelo Flavio em 23/12/2026 (ver `ESTADO_ERA_II.json`). Base: `38c0542` (v108 aprovada). Retoma a pergunta da v106, que foi negativa.

## Pergunta

Treinada com os mesmos 96 problemas anotados da v106, a TEIA lê problemas com frases novas e acerta 11 em 12 em cada condição da seção 14 do Plano Mestre, sem errar calada?

- **Nula:** menos de 91,7% em alguma condição, ou erro calado acima de 3%.
- **Alternativa:** pelo menos 91,7% em cada condição, com erro calado de até 3%.

## Dados

O gerador da v106 (`auditoria106/aula.py`), com as mesmas condições, cenários, unidades e regra de acerto (valor exato, grandeza e premissas; ou o dado que falta). Os modelos de frase `RETIDAS` e `RETIDAS2` já foram vistos na v106 e passam a ser desenvolvimento. O teste final usa só `RETIDAS3`, escrito agora, antes do candidato, em `frases.py`: outras palavras em volta ("Admita que", "Atenção:", "Determine"), outras frases sem dado, a pergunta às vezes no começo, as mesmas palavras-chave.

Controle (anotações embaralhadas), sementes (`<sha256 de teia1090.py>:<0 a 29>`) e 30 instâncias com 12 problemas por condição: como na v106. Autoavaliação.

## Linha de base no desenvolvimento (24 instâncias por grupo de frases)

Acerto / erro calado / não sei, em %, média das três condições. [Arquivo](linha-de-base.txt).

| Frases | busca | regras | v106 (2º candidato) |
|---|---|---|---|
| DESENVOLVIMENTO | 34,5 / 65,5 / 0 | 100 / 0 / 0 | 100 / 0 / 0 |
| RETIDAS (vistas) | 34,1 / 65,9 / 0 | 40,7 / 9,4 / 49,9 | 100 / 0 / 0 |
| RETIDAS2 (vistas) | 33,1 / 66,9 / 0 | 40,7 / 9,4 / 49,9 | 84,0 / 16,0 / 0 |

## Portões, fixados antes do candidato

**Técnico:** suíte sem regressão nas duas modalidades; respostas iguais com outro `PYTHONHASHSEED`; nenhuma dependência nova; módulos anteriores intactos; sem `eval` nem `exec`.

**Científico, todos obrigatórios, em `RETIDAS3`:**
1. Acerto médio de pelo menos 91,7% em cada uma das três condições.
2. Erro calado médio de até 3%.
3. Nenhuma conclusão obsoleta na revisão (0 em 360).
4. Utilidade acima da busca e da v106, com os dois intervalos de 95% acima de zero, e limite inferior da diferença para as regras acima de −5 pontos.
5. Controle: acerto de até 20% e erro calado de até 10%.
6. Representação mediana de até 64 KiB, treino p95 de até 2 s e consulta p95 de até 20 ms.

**Estimativa:** entre 40% e 60%. Julgamento calibrado; a falha da v106 foi entendida (frases sem dado lidas como segunda pergunta) e a coerência a corrige no desenvolvimento, mas frases novas já surpreenderam duas vezes nesta tarefa.
