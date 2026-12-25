# v68 — processamento de contextos em lote

A API experimental recebe arestas assinadas e estados explícitos. O CSR v26 processa rodadas síncronas com buffers distintos. A v68 acrescenta índice de saída para fronteiras esparsas, critério de troca por custo estimado e paralelismo entre contextos com chamadas nativas de um trabalhador cada. As consultas SQLite da v62, revisão v66 e snapshots v67 permanecem disponíveis em suas APIs anteriores. Este experimento compara os kernels em memória.

Protocolo publicado em `b4c334fc24e3785b1b261494e49736feb2b363d5`. Candidato congelado em `f9d9f9b4c06d14993b0b59566d0c7115332aae9b`. Avaliação formal em fase distinta pelo coordenador. Outro agente, com contexto compartilhado, fez revisão e controles próprios com oráculo plano (semente 6841301, 13 tamanhos de 1 a 65 nós, quatro densidades, 1/2/4/8 rodadas) e relatou 29.952 comparações sem divergência, incluindo chamadas concorrentes à mesma instância. A revisão compartilhou infraestrutura e modelo com a implementação.

## Reprodução

Linux x86-64, AMD EPYC 9V74, quota cgroup de dois núcleos, Python 3.12.14, GCC 14.2.0, OpenMP. Construa as bibliotecas a partir da raiz, com o candidato congelado e os scripts desta auditoria.

```sh
mkdir -p build
for v in 260 270 450; do gcc -O3 -fopenmp -shared -fPIC "paralelo$v.c" -o "build/paralelo$v.so"; done
python -B -S -m unittest discover -q
TEIA_NATIVE="$PWD/build/paralelo260.so" TEIA_NATIVE27="$PWD/build/paralelo270.so" TEIA29_LIB="$PWD/build/paralelo270.so" TEIA_NATIVE45="$PWD/build/paralelo450.so" OMP_NUM_THREADS=2 python -B -S -m unittest discover -q
python -B -S auditoria68/avaliar.py
python -B -S auditoria68/resumir.py
```

A suíte coletou 254 testes. Em Python puro houve 248 aprovações e os seis skips esperados. Em GCC/OpenMP os 254 passaram. Os 129 arquivos Python/C de raiz da base foram preservados por comparação da árvore Git.

## Resultados e decisão

5.376 comparações nos controles formais e 6.864 em 33 ensaios de escala concluídos, sem divergência. Os primeiros lotes de escala também bateram com o oráculo plano (528 estados, contados nas 6.864 comparações). As três execuções esparsas forçadas na malha ultrapassaram 120 s. As demais políticas concluíram os três processos por estrato. Cada p50/p95 agrega 36 lotes aquecidos. CPU/parede e RSS são medianas por processo. A medição inclui reinjeção das sementes e criação do executor. Controles e testes foram executados no mesmo ambiente enquanto parte do benchmark estava em andamento, o que pode influenciar a latência.

| Estrato | Política | Trabalhadores | Construção ms | Frio ms | p50 ms | p95 ms | CPU/parede | RSS MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| local | esparsa | 1 | 55.056 | 1.468 | 1.478 | 1.986 | 1.001 | 23.87 |
| local | csr | 1 | 50.338 | 5.278 | 5.162 | 6.483 | 1.000 | 23.99 |
| local | adaptativa | 1 | 44.798 | 1.344 | 1.543 | 1.924 | 1.000 | 23.88 |
| local | adaptativa | 4 | 52.864 | 3.085 | 2.660 | 3.174 | 0.962 | 23.88 |
| estrela | esparsa | 1 | 104.657 | 552.113 | 626.301 | 744.026 | 0.998 | 32.48 |
| estrela | csr | 1 | 91.318 | 13.537 | 12.389 | 13.537 | 0.999 | 31.15 |
| estrela | adaptativa | 1 | 82.381 | 15.583 | 15.510 | 19.339 | 1.000 | 31.29 |
| estrela | adaptativa | 4 | 119.292 | 11.831 | 11.246 | 14.212 | 1.893 | 31.29 |
| malha | esparsa | 1 | ensaio inválido | | | | | |
| malha | csr | 1 | 1018.826 | 82.355 | 83.965 | 92.959 | 0.997 | 106.61 |
| malha | adaptativa | 1 | 1063.061 | 494.573 | 305.080 | 353.269 | 0.999 | 108.34 |
| malha | adaptativa | 4 | 1037.804 | 470.765 | 266.327 | 289.882 | 1.224 | 116.20 |

O payload CSR medido, com um estado, foi 223.249 B no local (8.193 nós/24.576 arestas), 580.790 B na estrela (32.769/35.873) e 1.712.145 B na malha (32.769/262.144). Cada índice Python de saída mantém uma entrada por aresta. Seu custo de alocação e o da geração da carga aparecem no RSS de processo, além do CSR, sem decomposição individual. A base sequencial temporizada usa o mesmo objeto com ambos os índices e portanto não estima o RSS de um CSR sem índice de saída.

O adaptativo com quatro trabalhadores reduziu o p50 na estrela em 9,2% contra o CSR de um trabalhador, abaixo dos 20% exigidos. A razão CPU/parede de 1,893 indicou execução concorrente nesse estrato. Na malha, o p50 foi 3,17 vezes o CSR e a razão 1,224 ficou abaixo de 1,25. No local, o adaptativo com quatro trabalhadores foi 80,0% mais lento que o esparso e ultrapassou o limite de 20%. Com um trabalhador o custo local adicional foi 4,4%. O RSS adaptativo ficou abaixo do limite de 2× em todos os estratos. O custo da fronteira não capturou bem o benefício do CSR nativo na malha com atividade inicialmente dispersa.

Portão técnico aprovado. Hipótese de ganho composta não confirmada. A API fica opt-in. O ensaio demonstra equivalência de propagação e concorrência na estrela para as cargas medidas. Avaliar a política de troca em outros regimes exige uma nova rodada, com protocolo e dados próprios. Dados e erros em [bruto.json](bruto.json) e controle adicional em [revisao_separada.py](revisao_separada.py).
