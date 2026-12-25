# QUANTUM Teia 50.0 — protótipo independente

Versões cumulativas 41–50 sobre o pacote v40. Python 3.10+ e SQLite, sem pacotes de terceiros, GPU, internet ou LLM. Testado no Linux x86-64/Python 3.12.16, não no Windows nem Android. As bibliotecas C/OpenMP são opcionais e não são carregadas automaticamente.

## Iniciar

Extraia o ZIP em uma pasta. Abra um terminal e execute:

```bash
python -S teia500.py quantum.db
```

Sem o argumento de caminho, a base fica em memória. A nova memória de exemplos linguísticos e o histórico de previsões ficam persistentes quando se utiliza um banco de arquivo.

```text
:ensinar gato possui pelo
:ensinar cão possui cauda
:conector gato carrega pelo
:conector cão carrega cauda
gato carrega pelo ou gato possui asas?
:documento fonte-a|gato possui cauda e patas.
:hipoteses gato cauda asas
:planejar gato possui asas?
:limpar
:sair
```

- Ensino explícito registra proposições locais; não certifica a realidade.
- O documento adiciona alegações de fonte, não fatos. A gramática admite frases atômicas e algumas listas positivas. Negação coordenada é recusada por ambiguidade.
- O conector só aprende de uma relação positiva explicitamente registrada e única para aquele par. Dois pares com sujeitos e objetos distintos são exigidos para sugerir uma interpretação. Uma interpretação conflitante bloqueia a sugestão. Não é compreensão livre.
- Perguntas aceitam combinações de até oito proposições completas, com **e** antes de **ou**. Cada proposição recebe estado local; uma interpretação aprendida é apresentada como condicional.
- `:hipoteses` avalia atributos sem promover a fatos.
- `:prever gato cauda asas` grava explicitamente hipóteses obtidas no registro de previsões; `:auditar` compara-as com alegações recebidas posteriormente (não são verificações externas).
- `:planejar` planeja a obtenção de evidência dentro do protótipo, não executa ações externas.
- `:limpar` limpa a ativação da sessão, não os conhecimentos registrados.

## Motor nativo opcional (Linux)

Com GCC e OpenMP já instalados:

```bash
gcc -O3 -fopenmp -shared -fPIC paralelo270.c -o paralelo270.so
gcc -O3 -fopenmp -shared -fPIC paralelo450.c -o paralelo450.so
python -S teia500.py quantum.db --biblioteca ./paralelo270.so --threads 4 --biblioteca-hipoteses ./paralelo450.so --threads-hipoteses 4
```

No Windows, GCC/OpenMP configurado pode produzir DLLs em lugar de SOs; essa configuração não foi testada. Use apenas bibliotecas compiladas localmente ou confiáveis. Não distribuímos executáveis nem bases sintéticas grandes.

## API de pesquisa

```python
from teia500 import Teia
t = Teia("quantum.db")
t.aprender_documento("gato possui pelo. cão possui pelo.", "catálogo")
print(t.hierarquia_observada())
print(t.relacionar_grupos(["gato"], ["cão"], "influencia"))
print(t.avaliar_alternativas("gato", ["cauda", "asas"]))
print(t.ciclo("gato possui pelo ou cão possui pelo?"))
t.close()
```

A v45 usa uma fotografia de alegações limitada a 16 características, 8 alvos, até 16.384 entidades (4.096 por padrão) e um orçamento de instruções SQLite. O limite é sobre a união dos exemplos, mais conservador que a v25. Os bitsets não são fatos: representam presença positiva, negativa ou conflito explícito; ausência continua desconhecida. A v49 usa uma única propagação de ativação com a união das sementes das proposições. O resultado associativo muda em relação à v40, que propagava sequencialmente por proposição. O valor lógico é calculado separadamente. A ativação não constitui prova nem corrige a verdade lógica.

## Testes/ensaios

```bash
python -S -m unittest discover
gcc -O3 -fopenmp -shared -fPIC paralelo260.c -o paralelo260.so
TEIA_NATIVE="$PWD/paralelo260.so" TEIA_NATIVE27="$PWD/paralelo270.so" TEIA29_LIB="$PWD/paralelo270.so" TEIA_NATIVE45="$PWD/paralelo450.so" python -S -m unittest discover
python -S avaliar500.py "$PWD/paralelo450.so"
python -S medir410.py
python -S medir450_kernel.py "$PWD/paralelo450.so"
python -S medir500.py inducao 40 512
python -S medir500.py inducao 50 512 "$PWD/paralelo450.so"
python -S medir500.py consulta 40 100000
python -S medir500.py consulta 50 100000
python -S medir500.py consulta 50 100000 "$PWD/paralelo270.so"
python -S medir500.py consulta 50 1000000 "$PWD/paralelo270.so"
```

Medições de RSS usam resource (Unix). O ensaio com 1M conceitos cria uma base temporária de centenas de MB e elimina-a ao fim. Resultados, logs e relatório acompanham o código. Não há avaliação externa de linguagem aberta nem promessa de inteligência geral.
