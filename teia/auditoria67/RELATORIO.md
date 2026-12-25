# QUANTUM Teia Cognitiva v67 — compressão hierárquica de perfis observados

## Decisão

**Portão técnico aprovado; hipótese científica composta não confirmada.** O adaptativo preservou as alegações e foi menor ou igual ao plano em todos os casos. A economia na família aninhada alcançou 38,9%, mas na família parcialmente compartilhada foi 3,6%, abaixo dos 20% exigidos em cada uma das duas famílias no [protocolo prévio](PROTOCOLO.md). A v67 permanece uma alternativa experimental opt-in. Não há mudança no caminho v66 nem promoção de hierarquia como padrão. Nenhum fato novo foi inferido; compressão de dados não é descoberta cognitiva nem comprovação de verdade.

Base remota: `6a0118cbee168419a4d148cbef2f89e806711393` (v66 validada em `326f130069e698e74f1fac3fd5f53b41d6ecfa51`). Protocolo publicado antes do código em `c8b651aea00db66c52c123e927d678074b56e4bf`, SHA256 `1790790356156d84a605b2da1c9cd6b1eef0c35518f24a2c3bd31904234796d9`. Um candidato congelado antes de gerar os dados finais:
- `teia670.py` SHA256 `5fd5ba078d3fda9aa6aa55427f20eaacc9bcc676ef1d2eb54408cfdb27739673`;
- `test_teia670.py` SHA256 `734ab9b646c72eba330eea1a9886b14a3c9adf06a4f97d4b7e32aa9c60bbbda2`.

Planejamento, implementação e avaliação ocorreram em fases separadas do mesmo agente. O oráculo é de código independente do compressor, mas a revisão **não é auditoria por agente independente**. Não houve novo ajuste após a avaliação.

## Representação

`compactar(alegacoes, modo='adaptativo')` recebe tuplas distintas (sujeito, relação, objeto, sinal, fonte). Strings são exatas (sem normalização); sinais −1/+1 e fontes contrárias são preservados. Um dicionário textual e outro de tokens (relação, objeto, sinal, fonte) são comuns ao baseline e ao candidato. Cada sujeito tem um perfil de tokens. O plano guarda listas; o trie guarda nós (pai, token), raiz virtual e referências dos sujeitos. Token mais frequente surge primeiro, com desempate lexicográfico. Perfis menores podem terminar em nós internos. O adaptativo materializa alternativas, usa o menor JSON completo (empate favorece plano) e exporta apenas um blob. O ganho é de armazenamento; produzir ambos temporariamente tem custo.

`Arquivo(blob)` valida referências, profundidade, limites, ordem, expansão e unicidade dos registros; depois materializa perfis para consultas reutilizáveis. `expandir` devolve tuplas canônicas. `consultar` devolve estado e sinais/fontes exatos; nunca completa o desconhecido. `Teia.snapshot_alegacoes()` lê uma fotografia das alegações da v66 sem gravar na base ou promover evidência a fato. Limites: 65.536 alegações, 8.192 sujeitos, 256 tokens/perfil, textos de até 256 caracteres, blob de até 32 MiB. São limites de entrada/expansão, não promessa de um teto RSS (JSON e objetos Python têm overhead). Não é um armazenamento persistente transacional. O arquivo não substitui o livro de fatos.

Exemplo (novo caminho explícito):
```python
from teia670 import compactar, Arquivo
blob = compactar([('a', 'possui', 'x', 1, 'fonte1'),
                  ('a', 'possui', 'x', -1, 'fonte2')])
a = Arquivo(blob)
assert a.consultar('a', 'possui', 'x') == ('conflito', ((-1, 'fonte2'), (1, 'fonte1')))
assert a.consultar('outro', 'possui', 'x') == ('desconhecido', ())
```

## Qualidade: três sementes, seis famílias, três modos

18 casos de 128 sujeitos, 51.132 tuplas somadas por caso (não corpus externo); 54 avaliações de modo. Cada modo recuperou as 51.132 tuplas de entrada exatamente, incluindo sinais e fontes: TP=51.132, FP=0, FN=0, precisão/recall/F1=1 no problema de **reconstrução**, não no problema de prever fatos. Em cada modo, 56.640 consultas tiveram estado e proveniência idênticos ao oráculo; 169.920 consultas ao somar os três modos, não independentes. Distribuição por modo: 46.646 positivas, 4.198 negativas, 96 conflitantes, 5.700 desconhecidas. O oráculo é índice direto das tuplas, independente do candidato. Os exemplos unitários manuais não são essas famílias. Sementes repetem a estrutura dentro de cada família, e as famílias são sintéticas controladas; não há evidências de generalização semântica.

Nos homônimos, a identidade textual qualificada por namespace foi preservada, e a forma sem namespace foi desconhecida. Em conflito, ambos os sinais foram mantidos; em lacunas e em novos sujeitos do controle de viés, não se extrapolou o atributo correlacionado. O algoritmo não pode resolver identidade que já foi colapsada na entrada, nem identificar confusão latente. A v43 resume perfis observados e v63 procura associações; não são baselines de reconstrução integral, portanto não foi feita comparação numérica espúria com essas APIs.

## Espaço total serializado

Bytes somados nas três sementes de cada família, incluindo cabeçalho, dicionários, perfis e referências, sem incluir a base original coexistente. Zlib nível 6 aplicado ao JSON completo; bytes do zlib são armazenamento comprimido, não um índice navegável.

| Família | JSON tuplas | Plano | Trie | Adaptativo | Economia vs plano | zlib raw | zlib plano | zlib adaptativo |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Aninhada | 926011 | 93961 | 57445 | 57445 | 38,86% | 56002 | 12450 | 13896 |
| Parcial | 967393 | 92857 | 89481 | 89481 | 3,64% | 57122 | 13209 | 27458 |
| Entropia | 408704 | 375302 | 415379 | 375302 | 0,00% | 74427 | 114480 | 114480 |
| Homônimos | 193575 | 18738 | 10872 | 10872 | 41,98% | 9642 | 2415 | 2349 |
| Conflitos | 183651 | 17604 | 10647 | 10647 | 39,52% | 10497 | 2556 | 2301 |
| Viés | 191694 | 19266 | 11724 | 11724 | 39,15% | 9927 | 2655 | 2523 |

O trie venceu em 15 casos; o plano, nos três de alta entropia. Os 18 adaptativos foram ≤ plano. Contudo o trie não compacta bem padrões cruzados que não compartilham prefixos, e zlib do próprio plano foi menor que zlib do adaptativo nas duas famílias estruturadas; em alta entropia, até zlib do JSON de tuplas foi menor. Zlib não substitui a semântica da teia, mas é controle indispensável de armazenamento. A hipótese exige ganho em **ambas** as famílias estruturadas; falhou. Não houve tentativa de redefinir o critério.

## Desempenho

Linux x86-64 (kernel 6.18.64), AMD EPYC 9V74, 9 CPUs lógicas visíveis no ambiente; Python 3.12.16, SQLite 3.55.0, GCC 14.2.0, zlib 1.4. 512 sujeitos; três processos por combinação (18 processos), mesma semente 67003, SQLite temporário com PK WITHOUT ROWID e índice alegacao_perfil, fechado antes da compressão. Pico RSS do processo inteiro inclui geração, SQLite e objetos de trabalho; não isola apenas estruturas retidas. Dados raw derivados das entradas e todos os tempos/CPU por repetição no JSON. Sem paralelismo artificial. Tempos de parede em ms, medianas entre três processos; expansão quente mediana e máximo das 15 medições. O pico é máximo dos três processos. Comparações entre processos sujeitos a variação de alocação e escalonamento; não comparar estes picos com benchmarks de causalidade/propagação anteriores.

| Carga | Modo | Tuplas | Arquivo B | Pico MiB | Construção fria p50 | Expansão fria p50 | Expansão quente p50 | Quente máximo | CPU quente p50 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Aninhada | Plano | 22528 | 115346 | 29,52 | 32,398 | 12,635 | 9,161 | 13,370 | 9,163 |
| Aninhada | Trie | 22528 | 62494 | 29,52 | 35,253 | 10,221 | 6,569 | 7,114 | 6,571 |
| Aninhada | Adaptativo | 22528 | 62494 | 29,50 | 36,244 | 10,366 | 6,461 | 7,079 | 6,462 |
| Entropia | Plano | 8192 | 524473 | 28,68 | 25,653 | 15,256 | 16,670 | 20,920 | 16,675 |
| Entropia | Trie | 8192 | 581224 | 28,63 | 28,909 | 18,902 | 22,870 | 31,566 | 22,873 |
| Entropia | Adaptativo | 8192 | 524473 | 28,59 | 32,278 | 14,908 | 14,942 | 19,973 | 14,769 |

| Carga | Modo | SQLite B (mesma carga) | JSON raw B | zlib arquivo B | zlib raw B | zlib comp. p50 ms | zlib descomp. p50 ms |
|---|---|---:|---:|---:|---:|---:|---:|
| Aninhada | Plano | 2510848 | 1235368 | 13571 | 74127 | 1,290 | 0,146 |
| Aninhada | Trie | 2510848 | 1235368 | 15148 | 74127 | 1,312 | 0,124 |
| Aninhada | Adaptativo | 2510848 | 1235368 | 15148 | 74127 | 1,360 | 0,124 |
| Entropia | Plano | 1204224 | 555590 | 150347 | 99204 | 16,556 | 1,198 |
| Entropia | Trie | 1204224 | 555590 | 170218 | 99204 | 21,548 | 1,551 |
| Entropia | Adaptativo | 1204224 | 555590 | 150347 | 99204 | 17,081 | 1,218 |

A representação adaptativa em carga hierárquica economizou 45,8% de bytes em relação ao plano (512 sujeitos), com 1.192 nós, mas teve construção fria mais lenta. No cenário sem estrutura, avaliar trie e descartá-lo aumentou o custo da construção. Não se demonstrou diminuição de pico de RAM frente ao plano: as diferenças são pequenas e o decoder expande os perfis para listas internas. A economia de bytes serializados não demonstra aumento de capacidade de cognição por bit nem desempenho de linguagem.

## Portões e reprodução

- Base v66 reproduzida: 127 fontes Python/C da raiz conferidos por SHA Git no commit remoto; 244 testes nativos e 238 + 6 skips Python.
- Candidato v67: 7 testes novos, **251 passaram com GCC/OpenMP; Python puro 245 passaram + 6 skips**, mesmos casos nativos. 127 fontes anteriores permaneceram idênticos. O escopo da verificação local não inclui todos os artefatos históricos.
- Fidelidade: passou; limite adaptativo vs plano: passou; limiar de 20% nas duas famílias: **falhou**. Resultado negativo isolado, mantém caminho v66. Não há alegação de vitória sobre zlib ou de melhora generalizada.
- Limitações: memorização de padrões de prefixo apenas, dados sintéticos e autoavaliação, representação em memória expandida, sem identidade semântica externa, sem atualização incremental/persistência transacional, sem validação Windows/Android.

```sh
python -B -S auditoria67/experimento.py
python -B -S -m unittest discover -q
mkdir -p build
for v in 260 270 450; do gcc -O3 -fopenmp -shared -fPIC "paralelo$v.c" -o "build/paralelo$v.so"; done
TEIA_NATIVE="$PWD/build/paralelo260.so" TEIA_NATIVE27="$PWD/build/paralelo270.so" TEIA29_LIB="$PWD/build/paralelo270.so" TEIA_NATIVE45="$PWD/build/paralelo450.so" python -B -S -m unittest discover -q
```

[Script](experimento.py) · [Resultados brutos (por caso e por processo, hashes e matriz de estados)](resultados.json) · [Log da avaliação](avaliacao.log) · [Testes nativos](testes-nativos.log) · [Testes Python](testes-python.log)

Próxima etapa v68: comparar sincronismo lógico a paralelismo computacional real, preservar equivalência e escolher estratégia pela carga. Não inferir vitória de um arquivo menor; avaliar custos end-to-end.
