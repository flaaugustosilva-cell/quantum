# v101 — aquisição de padrões em sequências UTF-8 (protocolo)

**Autorizada pelo Flavio em 22/12/2026, às 05:37 UTC, no cartão de decisão da conversa, com o escopo, o ramo e o limite abaixo.** O protocolo foi publicado antes, no commit `126900e`, sem candidato; hipóteses, dados, medidas e portões não mudaram desde então. Base: `ae28234` (`claude/repositorio-unico`); a suíte da v100 repetida aqui deu 286 aprovados com GCC/OpenMP e 280 + 6 pulados em Python puro (Python 3.13.18, GCC 13.3.0).

## Autorização

| Item | Limite autorizado |
|---|---|
| Escopo | Programar e avaliar só a v101: um módulo novo (`teia1010.py`), seus testes, a avaliação e o relatório, tudo em `teia/`. Só biblioteca padrão do Python. Sem rede, sem LLM, sem dado pessoal, sem ligação com o QUANTUM ou o App. |
| Ramo | `claude/project-thread-27cddo` do repositório `quantum`. Nada vai para a `main` por esta autorização. |
| Limite | Uma versão e no máximo dois candidatos. No fim, positivo ou negativo, publica o relatório e para. A v102 pede outra autorização. |

## Pergunta e hipóteses

Um aprendiz que forma unidades, classes e relações a partir de 120 textos reconhece combinações inéditas melhor do que métodos convencionais com os mesmos textos?

- **Nula:** o ganho médio nas famílias retidas é menor que 10 pontos percentuais, ou não se distingue de zero.
- **Alternativa:** o ganho médio é de pelo menos 10 pontos e o limite inferior do intervalo de 95% fica acima de zero.

O resultado mede reconhecimento de forma em textos sintéticos. Não mede significado nem compreensão, e compressão não será chamada de compreensão.

## Dados

`gerador.py` cria cada instância com alfabeto (latino, acentos NFC e NFD, grego, cirílico, CJK, símbolos, emoji), léxico e separadores próprios. O aprendiz recebe 120 textos válidos e nenhum exemplo negativo. O teste tem 40 válidos ausentes do treino e 40 inválidos, conferidos por um oráculo que segue a definição da família.

| Uso | Famílias |
|---|---|
| Desenvolvimento | `Molde` (três léxicos e separadores), `Copia` (trecho livre repetido), `Lista` (mais itens que no treino), `Colado` (duas classes sem separador) |
| Retidas | `Concordancia` (fim depende do começo), `Espelho` (trecho invertido), `Opcional` (classe facultativa sem separador), `Retomada` (repetição à distância), `Aninhada` (mais profunda que no treino), `DoisMoldes` (ordem depende do separador) |
| Controle | `Aleatoria` (sem estrutura: a resposta certa é dizer que não achou estrutura) |

A separação é por estrutura, não por troca de letras. **Sementes finais:** `<sha256 do arquivo candidato>:<0 a 29>`, 30 instâncias por família. Assim, as sementes só existem depois de o candidato estar congelado. As famílias retidas passaram apenas pela checagem do gerador e do oráculo; nenhum método foi medido nelas.

**Limite declarado:** a mesma IA escreve gerador e candidato e conhece as definições retidas. É autoavaliação, não auditoria independente. O candidato não pode conter operador criado para uma família retida; em particular, a inversão de `Espelho` fica proibida, e a falha nela é esperada. Os operadores embutidos (por exemplo, igualdade entre trechos) têm de ser listados no relatório.

## Comparadores

`comparadores.py`: memorização, n-gramas de bytes, n-gramas de caracteres, segmentação fixa por categoria Unicode, fusão de pares (BPE) e compressão zlib. Os n-gramas escolhem a ordem só com o treino, por validação interna e perturbações do próprio texto. O candidato pode usar a mesma regra e recebe os mesmos textos.

## Medidas

1. **Acerto:** média entre aceitar válidos e rejeitar inválidos, por instância. No candidato, abster-se conta como erro. Nos comparadores vale o maior entre o acerto com e sem abstenção, o que os favorece.
2. **Ganho:** candidato menos o comparador único de maior média nas seis famílias retidas, escolhido depois de ver os resultados, também a favor dos comparadores. Intervalo de 95% por reamostragem das instâncias dentro de cada família, 10.000 repetições.
3. **Risco seletivo e cobertura:** relatados à parte.
4. **Reversibilidade:** codificar e decodificar `textos_reversiveis`, inclusive bytes inválidos, NFC/NFD, nulo e ZWJ.
5. **Custo:** bytes da representação completa, tempo de treino, p50 e p95 da consulta, pico de RSS em processo novo.
6. **Secundárias, sem peso na decisão:** treino com 30 e 60 textos, 5% de textos corrompidos e ablação de cada mecanismo.

## Linha de base (24 instâncias por família)

Acerto sem abstenção; entre parênteses, com abstenção contada como erro quando muda. [Dados completos](linha-de-base.json).

| Família | Bytes | Caracteres | Categorias | Pares | zlib | Memorização |
|---|---|---|---|---|---|---|
| `Molde` | 95,0% | 96,7% | 100,0% | 85,1% | 61,4% | 50,0% |
| `Copia` | 52,1% (0,0%) | 52,6% (0,0%) | 50,0% (0,0%) | 50,3% (0,0%) | 62,2% | 50,0% |
| `Lista` | 92,2% | 95,8% | 100,0% | 50,9% (4,2%) | 50,2% | 50,0% |
| `Colado` | 70,4% (38,9%) | 65,0% (32,1%) | 50,0% (0,0%) | 49,9% (0,0%) | 55,2% | 50,0% |

Nenhum dos quatro métodos que podem se abster viu estrutura no controle aleatório. Com separadores visíveis, a segmentação simples já resolve a tarefa e não sobra ganho a obter. O espaço para a TEIA está em repetição de trechos livres e em classes sem separador. Com 5% de ruído, a maior queda entre os melhores de cada família foi de 2,6 pontos.

## Portões, fixados antes do candidato

**Técnico (todos obrigatórios):** reversibilidade de 100%; suíte da v100 sem regressão nas duas modalidades; treino e respostas iguais com a mesma entrada e outro `PYTHONHASHSEED`; nenhuma dependência nova; fontes anteriores intactas.

**Científico (todos obrigatórios):**
1. Ganho médio nas retidas de pelo menos 10 pontos, com limite inferior do intervalo acima de zero.
2. Em pelo menos quatro das seis retidas, no máximo 2 pontos abaixo do melhor comparador daquela família.
3. No controle, afirma estrutura em no máximo 10% das 30 instâncias.
4. Mediana da representação de até 8 KiB, treino p95 de até 1 s e consulta p95 de até 1 ms por texto na mesma máquina dos comparadores.

Se um portão científico falhar, o resultado é publicado como negativo e o módulo fica opcional. Nenhum limite muda depois da medição.

## Tentativas

O ajuste usa só as famílias de desenvolvimento. Um segundo candidato só é permitido para corrigir erro identificável; terá sementes novas pelo próprio hash, e as duas rodadas serão publicadas.

**Estimativa:** entre 40% e 65% de chance de cumprir todos os portões científicos. É um julgamento, não um cálculo: há poucos ensaios de aprendizagem parecidos (v63 a v65, v75 e v78), e os mais parecidos tiveram resultado misto. Impacto esperado: médio; é a primeira evidência, a favor ou contra, de que a TEIA aprende forma linguística.

## Reprodução

```sh
cd teia
python -B -m unittest test_auditoria101
python -B auditoria101/linha_de_base.py > /tmp/linha-de-base.json
```
