"""Da raiz: python -B -S auditoria70/resumir.py."""
from collections import defaultdict
import json
from pathlib import Path
from statistics import median, quantiles

dados = json.loads(Path('auditoria70/bruto.json').read_text())
grupos = defaultdict(list)
for ensaio in dados['ensaios']:
    grupos[ensaio['estrato'], ensaio['politica']].append(ensaio)

print('| Estrato | Política | Construção ms | Frio ms | p50 ms | p95 ms | CPU/parede | Atualizações ms | RSS MiB | Snapshot B | SQLite B |')
print('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
for (estrato, politica), linhas in grupos.items():
    latencias = [p * 1000 for e in linhas for p, _ in e['consulta_s'][1:]]
    razoes = [sum(c for _, c in e['consulta_s']) / sum(p for p, _ in e['consulta_s'])
              for e in linhas]
    print(f'| {estrato} | {politica} | '
          f'{1000 * median(e["construcao_s"] for e in linhas):.3f} | '
          f'{1000 * median(e["consulta_s"][0][0] for e in linhas):.3f} | '
          f'{median(latencias):.3f} | {quantiles(latencias, n=100, method="inclusive")[94]:.3f} | '
          f'{median(razoes):.3f} | '
          f'{1000 * median(sum(p for p, _ in e["atualizacao_s"]) for e in linhas):.2f} | '
          f'{median(e["rss_kib"] for e in linhas) / 1024:.2f} | '
          f'{linhas[0]["arquivo_bytes"]} | {linhas[0]["banco_bytes"]} |')

print()
print('| API de consulta | Acertos | p50 µs |')
print('|---|---:|---:|')
for versao, rodadas in dados['comum'].items():
    total = sum(n for r in rodadas for _, _, n in r['matriz'])
    acertos = sum(n for r in rodadas for a, b, n in r['matriz'] if a == b)
    print(f'| {versao} | {acertos}/{total} | '
          f'{1e6 * median(t for r in rodadas for t in r["medidas_s"]):.3f} |')
