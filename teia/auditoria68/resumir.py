"""Resume medições brutas sem alterar os critérios pré-registrados."""
import json
from collections import defaultdict
from pathlib import Path
from statistics import median, quantiles

data = json.loads(Path('auditoria68/bruto.json').read_text())
grupos = defaultdict(list)
for row in data['ensaios']:
    grupos[row['estrato'], row['politica'], row['trabalhadores']].append(row)

print('| Estrato | Política | Trabalhadores | Construção ms | Frio ms | p50 ms | p95 ms | CPU/parede | RSS MiB |')
print('|---|---|---:|---:|---:|---:|---:|---:|---:|')
for (estrato, politica, trabalhadores), linhas in grupos.items():
    if any('falha' in r for r in linhas):
        print(f'| {estrato} | {politica} | {trabalhadores} | ensaio inválido | | | | | |')
        continue
    frios = [r['medidas_s'][0][0] for r in linhas]
    aquecidos = [r['medidas_s'][1:] for r in linhas]
    paredes = [p for medidas in aquecidos for p, _ in medidas]
    razoes = [sum(c for _, c in medidas) / sum(p for p, _ in medidas)
              for medidas in aquecidos]
    print(f'| {estrato} | {politica} | {trabalhadores} | '
          f'{1000 * median(r["construcao_s"] for r in linhas):.3f} | '
          f'{1000 * median(frios):.3f} | {1000 * median(paredes):.3f} | '
          f'{1000 * quantiles(paredes, n=100, method="inclusive")[94]:.3f} | '
          f'{median(razoes):.3f} | {median(r["rss_kib"] for r in linhas) / 1024:.2f} |')
