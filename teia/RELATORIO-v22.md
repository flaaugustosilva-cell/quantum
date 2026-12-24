# QUANTUM Teia — v22.0 experimental
Base: arquivos locais da v21, preservados. Nenhuma alteração no repositório principal.

## Implementações
- Carga SQL em lote para ensaio sintético de escala, preservando tabelas e fontes; não equivale à aprendizagem por texto.
- Registro persistente de alegações extraídas por gramática controlada, com fontes distintas e detecção de conflito. Não promove alegações a fatos; não verifica independência ou veracidade das fontes.
- Ensaio nativo OpenMP separado, com atualização síncrona em topologia artificial fixa. Não integrado ao motor semântico.

## Reprodução
Python: `python -S -m unittest discover -q`; `python -S medir220.py 100000`; `python -S medir220.py 1000000`. Dados em resultados.jsonl; 5 lotes de 1000 consultas aleatórias, mediana, cache aquecido, incluindo assert. RAM: pico RSS do processo Linux, não inclui cache de páginas do SO. Disco: arquivo SQLite, sem temporários. A base sintética possui duas propriedades por objeto e 101 conceitos compartilhados. Não representa uma rede de conhecimento natural.
C: `gcc -O3 -fopenmp paralelo220.c -o paralelo220 && ./paralelo220`. Resultado em paralelo.log. Ensaio de uma rodada repetida, não uma conversa ou inferência completa.

## Metas
- Escala de um milhão: atingida em dados sintéticos.
- RAM abaixo de 32 MiB e consulta estruturada abaixo de 10 µs: atingidas neste ambiente e ensaio; não garantidas em Windows/Android.
- Consulta textual abaixo de 10 µs: não atingida.
- Aprendizagem autônoma: parcial, extração controlada de alegações, sem verificação independente.
- Comunicação livre e generalização ampla: não demonstradas.
- Paralelismo físico: ensaio separado, não demonstra benefício no sistema integrado.
- Testes: 125 descobertos pelo unittest; não comparáveis diretamente às contagens de execuções anteriores.
