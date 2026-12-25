# v105 — ler a mesma conta em palavras, notação e Python (protocolo)

Dentro do lote v103 a v107, autorizado pelo Flavio em 22/12/2026 (ver `ESTADO_ERA_II.json`). Base: `8266911` (v104 aprovada).

## Pergunta

Com 120 triplas alinhadas (a mesma conta em palavras, em notação e em Python) de profundidade até 2, a TEIA diz se duas contas mais fundas (profundidade 3), escritas em linguagens diferentes, são a mesma conta?

- **Nula:** acerto abaixo de 95% ou erro calado acima de 3% nos domínios retidos.
- **Alternativa:** acerto de pelo menos 95% com erro calado de até 3%.

Meta do plano: 95% de equivalência correta, incluindo o contraexemplo do Plano Mestre ("a metade de lambda um" não é `2 / lambda_1`).

## Dados

`contas.py` sorteia, por instância, 7 números (de dois a doze) e escreve árvores nas três linguagens. Treino: os 11 átomos sozinhos e expressões de profundidade 1 e 2, até 120 triplas. Teste: 40 pares equivalentes (às vezes com a ordem de soma ou produto trocada) e 40 pares não equivalentes, feitos com uma mudança pequena (ordem, operação, número ou variável), todos de profundidade 3 e em linguagens diferentes. O oráculo compara as árvores por valor exato (frações) em 6 pontos sorteados.

| Desenvolvimento | Retidos |
|---|---|
| `ondas` (λ₁, v, f, T): soma, diferença, produto, razão, metade, dobro | `geometria` (ℓ, r, h, b): soma, diferença, produto, razão, metade, **triplo**, **quadrado** |
| `circuito` (U, i, R, P): as mesmas seis | `gases` (p, V, Θ, n): soma, produto, razão, dobro, **inverso**, **quadrado** |

Os retidos têm variáveis com artigo ("o raio"), nomes Python diferentes da notação (`raio`, `theta`) e três operações que o desenvolvimento não tem. Só passaram pela checagem do gerador.

**Controle:** as mesmas instâncias com a coluna de notação embaralhada entre as triplas compostas (os átomos ficam alinhados). Sem alinhamento verdadeiro, não há o que aprender.

**Par do Plano Mestre:** em cada instância de `ondas`, o gerador põe ("a metade de lambda um", `(2/λ₁)`) entre os não equivalentes e ("a metade de lambda um", `(lambda_1 / 2)`) entre os equivalentes. Nos retidos, a avaliação pergunta à parte, em cada instância de `geometria`: "a metade de o raio" contra `(2/r)` (não) e contra `(raio / 2)` (sim).

Sementes finais: `<sha256 de teia1050.py>:<0 a 29>`, 30 instâncias por domínio. Autoavaliação: a mesma IA escreve dados, candidato e avaliação.

## Linha de base no desenvolvimento (24 instâncias)

Acerto / erro calado / não sei, em %. [Por domínio](linha-de-base.txt).

| memória (só textos vistos) | superfície (compara os átomos, sem estrutura) |
|---|---|
| 0,4 / 0,0 / 99,6 | 66,7 / 33,3 / 0,0 |

## Portões, fixados antes do candidato

**Técnico:** suíte sem regressão nas duas modalidades; respostas iguais com outro `PYTHONHASHSEED`; nenhuma dependência nova; módulos anteriores intactos; sem `eval` nem `exec` (a calculadora lê a notação com um analisador próprio).

**Científico, todos obrigatórios, nos dois retidos:**
1. Acerto médio de pelo menos 95%.
2. Erro calado médio de até 3%.
3. Par do Plano Mestre certo nas 30 instâncias de `ondas` e o par análogo certo nas 30 de `geometria`.
4. Utilidade (acertos menos erros calados) acima da memória e da superfície, com os dois intervalos de 95% acima de zero.
5. Controle: acerto de até 20% e erro calado de até 10%.
6. Representação mediana de até 64 KiB, treino p95 de até 2 s e consulta p95 de até 20 ms.

**Estimativa:** entre 55% e 75%. Julgamento calibrado, não teste estatístico; há 4 casos parecidos no histórico da Era II (v101 a v104), com dois aprovados de primeira e um negativo. Riscos: as operações novas dos retidos só aparecem 15 a 20 vezes no treino; a notação de quadrado (`²`) e a de inverso (`1/`) não têm parentes no desenvolvimento; nomes com artigo podem confundir os moldes.
