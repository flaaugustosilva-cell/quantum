# Revisão separada do avaliador v85

Candidato congelado `1ed9ed56b029ccd997bd4fcc62e24fa09488bef3`. Revisão do código e controle das dimensões do bruto, sem alteração do avaliador nem reexecução dos ensaios temporizados.

## Conformidade e escopo

- As três políticas recebem o mesmo fluxo dentro de cada perfil, usam banco novo em cada processo e verificam `synchronous=FULL` e `journal_mode=DELETE`. A carga inicial é escrita em lotes de 128 para todas as políticas. A diferença de transações incide nas novas aquisições da sessão. Nos caminhos SQL, cada consulta em lote usa uma transação de leitura pela API da v84.
- Os contadores e diagnósticos conferem. Foram 18 processos, três por política e perfil, 64 lotes de leitura por processo e 36.864 verificações de estado e prova. Os perfis intermitente e frequente tiveram respectivamente quatro e 16 episódios de escrita.
- Para cada perfil, a mediana de soma das escritas foi calculada por processo. Frente aos commits individuais, as reduções foram 90,39% para SQL e 89,49% para adaptativo no intermitente, e 89,96% e 90,10% no frequente. O banco final teve o mesmo tamanho entre as políticas de cada perfil.
- O custo de sessão é a soma dos trechos cronometrados de criação e carga inicial, escrita e leitura. Exclui geração de carga, preparo dos eventos novos, verificação do oráculo, fechamento e inicialização do processo. O p50 e o p95 agregam as leituras dos três processos após remover a primeira leitura de cada processo. O RSS é o máximo do processo em Linux. O limite `RLIMIT_AS` aplicado ao processo também restringe espaço virtual a 256 MiB.
- O oráculo não chama a candidata. Usa a identidade sintética do alvo e o conjunto de refutações já incluídas no fluxo para verificar estado e IDs/fontes da prova esperada. Não inspeciona a regra e as chaves de cada premissa nem reabre o banco para conferir o conteúdo lógico persistido.

## Desvio do desenho pré-registrado

O protocolo descreve duas topologias. A função `carga` gera os mesmos conjuntos de eventos e consultas para ambos os perfis. A semente muda apenas a ordem de aquisição e consulta. A frequência de escrita difere entre os perfis e permite reportar as medições observadas. Os dados cobrem uma topologia e duas frequências, por isso não confirmam integralmente a avaliação pré-registrada em duas topologias.

Controle de reprodução da identidade topológica, a partir da raiz de uma cópia da primeira candidata `1ed9ed5`:

```sh
python -B -S - <<'PY'
from auditoria85.avaliar import carga

eventos_a, consultas_a = carga("intermitente")
eventos_b, consultas_b = carga("frequente")
assert set(eventos_a) == set(eventos_b)
assert set(consultas_a) == set(consultas_b)
PY
```

## Reteste da segunda candidata

Candidato congelado `874b31a7ca3c1dfd7ac7e6d2104d638463a4a282`. O controle estrutural confirmou 256 intermediários, cada qual com um predecessor e um sucessor, no perfil intermitente. O perfil frequente tem 16 intermediários, cada qual com 16 predecessores e 16 sucessores. Reordenação ou renomeação não explica a mudança de graus. Ambos os perfis preservam 4.096 aquisições com IDs únicos e 256 consultas únicas. Cada consulta tem uma prova plana única e os IDs e fontes esperados pelo avaliador também na topologia compartilhada.

A geração é determinística por perfil, sem parâmetro de política. As três rotas de cada perfil recebem os mesmos eventos e consultas na mesma ordem. O reteste resolve o desvio topológico documentado acima. Permanecem as ressalvas de escopo do tempo e do oráculo. A topologia e a frequência de escrita variam juntas entre os perfis, portanto a comparação entre eles não isola o efeito de cada fator.
