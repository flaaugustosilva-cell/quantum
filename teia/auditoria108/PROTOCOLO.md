# v108 — escrever todas as formas de resposta (protocolo)

Lote v108 a v110, autorizado pelo Flavio no cartão em 23/12/2026, 03:01 UTC: só `teia/`, no ramo `claude/project-thread-27cddo`, até dois candidatos por versão; para se duas versões seguidas falharem; sem rede, sem juntar e sem ligar ao QUANTUM. Base: `69485c9` (fim do lote anterior).

## Pergunta

A v107 escreveu certo 96% das respostas de valor e com premissa, mas só 63% das que dizem o que falta. Com o mesmo treino (60 respostas alinhadas e suas partes), a TEIA escreve as três formas com 11 acertos em 12?

- **Nula:** menos de 91,7% de frases exatamente certas em alguma forma, ou erro calado acima de 3%.
- **Alternativa:** pelo menos 91,7% em cada forma, com erro calado de até 3%.

## Dados

O gerador da v107 (`auditoria107/respostas.py`), com outra divisão dos papéis em `papeis.py`, porque a da v107 já foi vista:

| Desenvolvimento (treino) | Retidas (teste final) |
|---|---|
| pede f ou v | pede λ ou T |
| premissa λ | premissa v, f ou T |
| falta T | falta v, f ou λ |

Controle, sementes (`<sha256 de teia1080.py>:<0 a 29>`), 30 instâncias com 12 respostas por forma e a regra de "certa" (igual letra por letra) são os da v107. Autoavaliação.

## Linha de base no desenvolvimento (24 instâncias)

Acerto / erro calado / não sei, em %. [Arquivo](linha-de-base.txt).

| Forma | copia | troca | v107 |
|---|---|---|---|
| valor | 13,5 / 86,5 / 0 | 100 / 0 / 0 | 100 / 0 / 0 |
| com premissa | 12,8 / 87,2 / 0 | 99,7 / 0,3 / 0 | 100 / 0 / 0 |
| falta | 22,9 / 77,1 / 0 | 100 / 0 / 0 | 100 / 0 / 0 |

## Portões, fixados antes do candidato

**Técnico:** suíte sem regressão nas duas modalidades; respostas iguais com outro `PYTHONHASHSEED`; nenhuma dependência nova; módulos anteriores intactos; sem `eval` nem `exec`.

**Científico, todos obrigatórios, no teste retido:**
1. Pelo menos 91,7% de frases exatamente certas em cada forma.
2. Erro calado médio de até 3%.
3. Utilidade acima da copia, da troca e da v107, com os três intervalos de 95% acima de zero.
4. Controle (textos do treino embaralhados): acerto de até 5%.
5. Representação mediana de até 64 KiB, treino p95 de até 2 s, escrita p95 de até 20 ms por frase (sem `tracemalloc`) e pico de memória de até 32 MiB (medido numa passada separada).

**Estimativa:** entre 55% e 75%. Julgamento calibrado; a causa da falha da v107 foi achada (a maiúscula no começo da segunda frase impedia o alinhamento da parte), mas a nova divisão dos papéis pode revelar outra lacuna.
