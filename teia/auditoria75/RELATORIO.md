# v75 — aprendizagem supervisionada de exceções contextuais

**Marco pré-registrado atingido nos dois domínios sintéticos.** Em cada domínio, a v75 aprendeu um marcador de exceção usando 20 exemplos rotulados e aplicou o modelo em 56 relações com entidades e contextos distintos. Os falsos positivos caíram de 20 para 4 (−80%), os 36 positivos verdadeiros foram preservados e o F1 subiu de 0,783 para 0,947 (+0,165). O risco entre conclusões aceitas caiu de 35,7% para 10,0%, com cobertura de 71,4%. As quatro exceções sem marcador observado por domínio permaneceram como falsos positivos.

A API opt-in `teia750.Teia.abrir_registro_com_excecao` recebe a regra de composição e a relação que contém os possíveis marcadores. O ajuste escolhe o valor com apoio nos exemplos negativos, sem ocorrência em positivos e com diversidade mínima de intermediários e contextos. Na consulta, o marcador observado pode gerar uma abstenção, com a prova original e a testemunha do marcador. Observações diretas mantêm precedência. A revisão de um marcador altera a decisão em uma consulta posterior. O modelo opera sobre a primeira prova da v74, sem examinar caminhos alternativos após uma abstenção.

Protocolo em `a751cd54f7ed7f11d65286e4a6b3831ece6ef485`, candidato em `c10b7fd9dbeeebf82ce8024f2be1583ae19fd469`. Avaliação formal em fase separada pelo coordenador, com revisão de outro agente em contexto compartilhado. Os controles verificaram a seleção por intermediário distinto, contaminação por exemplos positivos, desempate, ausência de promoção a fato, fotografia consistente sob revisão concorrente e validação de limites. Os modelos que passam pelo ajuste carregam as chaves de treino que deram suporte. A estrutura de dados pública também permite construir um modelo manualmente.

## Avaliação

O marcador aprendeu `reserva` nos circuitos e `emprestimo_temporario` nas exposições, com oito chaves de suporte por domínio. O controle com o marcador conhecido manualmente teve as mesmas decisões. Os dois traçados de revisão passaram de abstenção por exceção para conflito, derivação após desativar a evidência positiva, e de volta à abstenção depois da restauração. As 112 decisões retidas e as 774 consultas de escala da candidata coincidiram com o oráculo plano, inclusive na identidade da testemunha e das premissas.

Nas matrizes, TN inclui exceções em que houve abstenção. Isso representa ausência de aceitação da derivação. Risco é a fração de falsos positivos entre as conclusões aceitas.

| Domínio | Política | TP | FP | FN | TN | Cobertura | Risco entre aceitas | F1 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| circuitos | v74 | 36 | 20 | 0 | 0 | 1.000 | 0.357 | 0.783 |
| circuitos | ajustada | 36 | 4 | 0 | 16 | 0.714 | 0.100 | 0.947 |
| circuitos | manual | 36 | 4 | 0 | 16 | 0.714 | 0.100 | 0.947 |
| circuitos | universal | 0 | 0 | 36 | 20 | 0.000 | — | 0.000 |
| exposicoes | v74 | 36 | 20 | 0 | 0 | 1.000 | 0.357 | 0.783 |
| exposicoes | ajustada | 36 | 4 | 0 | 16 | 0.714 | 0.100 | 0.947 |
| exposicoes | manual | 36 | 4 | 0 | 16 | 0.714 | 0.100 | 0.947 |
| exposicoes | universal | 0 | 0 | 36 | 20 | 0.000 | — | 0.000 |

| Domínio | Política | Criação ms | Ajuste ms | p50 ms | p95 ms | CPU/parede | RSS MiB | Banco B |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| circuitos | v74 | 220.914 | — | 0.033 | 0.066 | 0.996 | 20.25 | 1404928 |
| circuitos | v75 | 202.471 | 0.787 | 0.050 | 0.139 | 0.993 | 20.25 | 1404928 |
| exposicoes | v74 | 202.974 | — | 0.034 | 0.076 | 0.997 | 20.25 | 1429504 |
| exposicoes | v75 | 204.555 | 0.817 | 0.049 | 0.115 | 0.994 | 20.25 | 1429504 |

O maior p95 da candidata foi 0,139 ms para 8.192 observações, abaixo de 5 ms. p50 e p95 agregam 384 consultas aquecidas por domínio e política. A v75 reutiliza a estrutura persistente da v74, com o mesmo tamanho final por domínio. Os modelos ajustados permanecem em memória. O ambiente foi Linux x86-64, Python 3.12.14, SQLite 3.53.1 e GCC 14.2.0. Os domínios são sintéticos, cada uma das duas regras tem um atributo de exceção observável e os rótulos vieram do gerador. O teste não mede descoberta espontânea de regras nem exceções invisíveis.

## Reprodução

A árvore preserva 142 das 143 fontes de raiz anteriores byte a byte. A mudança em `teia740.py` extraiu a leitura sob fotografia para reúso, conforme pré-registro. A suíte final passou com 267 testes GCC/OpenMP e 261 testes Python puro, com seis skips esperados.

Bibliotecas nativas conforme os comandos da [auditoria68](../auditoria68/RELATORIO.md).

```sh
python -B -S auditoria75/avaliar.py
python -B -S auditoria75/avaliar.py --resumir
PYTHONPATH=. python -B -S auditoria75/revisao_separada.py
python -B -S -m unittest discover -q
TEIA_NATIVE="$PWD/build/paralelo260.so" TEIA_NATIVE27="$PWD/build/paralelo270.so" TEIA29_LIB="$PWD/build/paralelo270.so" TEIA_NATIVE45="$PWD/build/paralelo450.so" OMP_NUM_THREADS=2 python -B -S -m unittest discover -q
```

[Protocolo](PROTOCOLO.md), [dados brutos](bruto.json) e [revisão separada](revisao_separada.py).
