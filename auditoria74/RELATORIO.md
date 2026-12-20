# v74 — inferência contextual com prova revisável

**Marco pré-registrado atingido.** Nos dois domínios sintéticos retidos, o F1 subiu de 0,400 na consulta direta v73 para 1,000 na v74, acima do ganho exigido de 0,25. A v74 derivou 24 novas relações por domínio com prova, preservou os oito positivos diretos e evitou os 32 falsos positivos por domínio da composição ingênua. A API experimental aceita regras fornecidas pelo chamador. Cada prova identifica a regra aplicada e duas observações ativas, com seus IDs, fontes e chaves de contexto.

O protocolo foi publicado em `0882dc0a518e4e07222761a37c726b8aa31cd39c`. O candidato foi congelado em `f056d415c04b0fa9a57191d3934741869fb09be1`. A avaliação formal ocorreu em fase separada. Um segundo agente em contexto compartilhado verificou a prova sob revisão concorrente, a busca com regras múltiplas e limites, a precedência de observação direta negativa e a ausência de gravação de inferência.

## Evidência e limites

Dos 72 casos por domínio sob as regras declaradas, 32 retornaram positivos (oito diretos e 24 derivados), oito refutados, oito contraditórios e 24 desconhecidos. A consulta direta devolveu 48 desconhecidos. Considerando positivo ou refutado como saída decisiva, a cobertura passou de 16/72 para 40/72 por domínio. As 48 provas derivadas foram verificadas com o oráculo plano, com zero cruzamentos de contexto e zero passagem de premissa contraditória. Oito revisões retiraram a prova imediatamente e preservaram a retirada após reabertura. As oito reativações restauraram a prova.

Os dois contraexemplos pré-registrados, um em cada domínio, violavam uma regra expressa por uma exceção ausente dos dados. A v74 derivou ambos mesmo assim. Ao incluir esses contraexemplos, a precisão passa a 32/33 (97,0%) em cada domínio. Provas atestam a aplicação de uma regra aos dados registrados. Validar se a regra descreve a realidade depende de evidência adicional. A candidata faz uma composição de duas premissas, sem empilhamento automático. Quando o prefixo de busca termina sem testemunha e há intermediários além do limite, a saída é `limite`.

## Métricas

Precisão e revocação tratam positivo direto e derivado como decisões positivas. O universo da matriz inclui todos os casos sob as regras declaradas. Desconhecido e contraditório contam como ausência de decisão positiva, com as contagens de estado descritas acima. Os dois contraexemplos são reportados separadamente conforme o protocolo.

| Domínio | Política | TP | FP | FN | TN | Precisão | Revocação | F1 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| componentes | estado | 32 | 0 | 0 | 40 | 1.000 | 1.000 | 1.000 |
| componentes | direto | 8 | 0 | 24 | 40 | 1.000 | 0.250 | 0.400 |
| componentes | ingenua | 32 | 32 | 0 | 8 | 0.500 | 1.000 | 0.667 |
| acervo | estado | 32 | 0 | 0 | 40 | 1.000 | 1.000 | 1.000 |
| acervo | direto | 8 | 0 | 24 | 40 | 1.000 | 0.250 | 0.400 |
| acervo | ingenua | 32 | 32 | 0 | 8 | 0.500 | 1.000 | 0.667 |

| Condição | Política | Criação ms | Frio ms | p50 ms | p95 ms | CPU/parede | RSS MiB | Banco B |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| prova | v73 | 173.021 | 0.149 | 0.005 | 0.007 | 1.008 | 20.75 | 770048 |
| prova | v74 | 156.829 | 0.601 | 0.145 | 0.284 | 1.001 | 21.38 | 1175552 |
| ausente | v73 | 164.958 | 0.129 | 0.005 | 0.007 | 1.009 | 20.75 | 770048 |
| ausente | v74 | 156.466 | 0.451 | 0.136 | 0.213 | 1.001 | 21.38 | 1175552 |
| limite | v73 | 144.879 | 0.127 | 0.006 | 0.007 | 1.012 | 20.75 | 774144 |
| limite | v74 | 159.459 | 0.499 | 0.175 | 0.270 | 1.001 | 21.38 | 1179648 |

Em 18 processos, o p95 da v74 foi até 0,284 ms nas três condições de escala (limite 5 ms), com 8.192 observações e fanout até 384. Cada p50/p95 aquecido agrega 384 consultas após a primeira chamada. A criação inclui as aquisições iniciais na base. O índice de testemunhas acrescentou 405.504 bytes por banco (aproximadamente 53%). A v73 executa apenas a consulta direta da chave nos controles de custo. Seu tempo mede uma operação menor. O RSS mediano inclui o processo completo. Python 3.12.14, SQLite 3.53.1, Linux x86-64 e GCC 14.2.0.

## Reprodução

Foram preservadas as 141 fontes Python/C anteriores. A suíte final coletou 265 testes. Em GCC/OpenMP passaram 265. Em Python puro passaram 259, com seis skips esperados. Compile as bibliotecas pelos comandos da [auditoria68](../auditoria68/RELATORIO.md).

```sh
python -B -S auditoria74/avaliar.py
python -B -S auditoria74/avaliar.py --resumir
PYTHONPATH=. python -B -S auditoria74/revisao_separada.py
python -B -S -m unittest discover -q
TEIA_NATIVE="$PWD/build/paralelo260.so" TEIA_NATIVE27="$PWD/build/paralelo270.so" TEIA29_LIB="$PWD/build/paralelo270.so" TEIA_NATIVE45="$PWD/build/paralelo450.so" OMP_NUM_THREADS=2 python -B -S -m unittest discover -q
```

[Protocolo](PROTOCOLO.md), [dados brutos](bruto.json) e [revisão separada](revisao_separada.py).
