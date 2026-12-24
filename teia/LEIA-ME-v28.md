# QUANTUM Teia 28.0 — protótipo cognitivo relacional

Continuação cumulativa da versão 23.0. Python 3.10+ (ambiente testado 3.12.16, Linux x86-64); SQLite e biblioteca padrão. Não requer GPU, internet, credenciais, pacotes externos nem um LLM. O motor C/OpenMP é **opcional**.

## Uso

Extraia o ZIP e abra um terminal nessa pasta:

```bash
python -S teia280.py quantum.db
```

Exemplos de comandos (cada um em uma linha):

```text
:ensinar sabiá é uma ave
sabiá é um tipo de ave?
:observar livro-a|sabiá tem penas
sabiá tem penas?
:hipotese sabiá asas
:sair
```

Sem o argumento quantum.db, os dados ficam em memória e se perdem ao encerrar. `ensinar` é uma instrução explícita para registrar uma proposição local; não verifica a realidade. `observar` grava uma alegação com fonte, não um fato. `hipotese` busca uma relação-alvo a partir de uma ou duas características; só sugere quando a evidência registrada respeita os limites. Não coleta dados pessoais e não atua sobre o sistema operacional.

A entrada nova é propositalmente estreita: afirmações de uma relação, nomes de uma palavra, singular ou formas explícitas conhecidas, sem listas, pronomes, citações, condicionais ou modalidade. Não é um parser universal; nomes, predicados e significados ambíguos ainda podem exigir revisão humana. A API `observar_natural` mudou de contrato na v24; versões arquivadas conservam as APIs anteriores. Para hipóteses novas prefira `inferir_atributo` em vez do método histórico `induzir` (mantido por compatibilidade e com os limites da v23).

## Paralelismo e associações

```python
from teia280 import Teia

t = Teia()
t.aprender("alfa influencia beta; beta influencia gama; gama inibe alfa")
g = t.teia_compacta()  # fotografia das relações explícitas de influência/inibição
x = g.estado({t.id("alfa"): 3})
y = g.propagar(x, rodadas=2)  # Python, referência de resultado
print(g.nivel(y, t.id("gama")))
t.close()
```

O estado de cada nó ocupa dois bits (níveis 0–3); a fotografia usa CSR (representação de relações esparsas) com índice e sinal combinados em 32 bits por aresta. Nós com IDs contíguos dispensam a tabela de IDs. Cada rodada calcula todos os destinos lendo exclusivamente o estado da rodada anterior. Esse motor é associativo; não transforma ativações em verdade, nem substitui a dedução lógica. As consultas simbólicas por SQLite permanecem sequenciais. A fotografia é imutável em uso normal; reconstrua após editar os fatos.

Para executar o motor C no Linux, com GCC e OpenMP instalados:

```bash
gcc -O3 -fopenmp -shared -fPIC paralelo270.c -o paralelo270.so
gcc -O3 -fopenmp -shared -fPIC paralelo260.c -o paralelo260.so
```

No mesmo exemplo Python, após construir `g`:

```python
g.habilitar_nativo("./paralelo270.so")
y = g.propagar(x, rodadas=2, trabalhadores=4, nativo=True)
```

Windows: em ambiente GCC com OpenMP configurado, a variante de compilação deve produzir uma DLL (por exemplo `gcc -O3 -fopenmp -shared paralelo270.c -o paralelo270.dll`); não foi testada no Windows. Carregue somente uma biblioteca nativa compilada por você ou uma cópia confiável. O ZIP não inclui binários nativos. Android não foi testado.

## Reproduzir os ensaios

```bash
# Sem motor nativo, os testes de paridade nativa são pulados.
python -S -m unittest discover
# Linux, depois de compilar os dois motores:
TEIA_NATIVE="$PWD/paralelo260.so" TEIA_NATIVE27="$PWD/paralelo270.so" python -S -m unittest discover
python -S avaliar240_250.py
python -S medir260.py 1000000 "$PWD/paralelo260.so"
python -S medir270.py 1000000 "$PWD/paralelo270.so"
```

Os scripts de medição de memória usam resource (Unix) e bases temporárias de cerca de 377 MB para o ensaio maior. Os benchmarks foram feitos em Linux, não no notebook do usuário. Os arquivos de resultados e relatório registram medições, limitações e o que ainda falta.
