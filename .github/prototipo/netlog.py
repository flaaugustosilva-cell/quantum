import collections, json, sys
bruto = open(sys.argv[1], encoding='utf-8', errors='replace').read()
try: d = json.loads(bruto)
except ValueError: d = json.loads(bruto.rstrip().rstrip(',') + ']}')
tipos = {v: k for k, v in d['constants']['logEventTypes'].items()}
fontes = {v: k for k, v in d['constants']['logSourceType'].items()}
urls, udp, dns = collections.Counter(), {}, collections.Counter()
for e in d['events']:
    t, s, p = tipos.get(e['type'], ''), e['source'], e.get('params') or {}
    if t == 'URL_REQUEST_START_JOB': urls[p.get('url', '')[:110]] += 1
    if 'UDP' in t or fontes.get(s['type']) == 'UDP_SOCKET':
        udp.setdefault(s['id'], []).append((t, {k: v for k, v in p.items() if k in ('address', 'source_dependency', 'net_error', 'bound_to_network')}))
    if 'hostname' in p: dns[(t, str(p['hostname'])[:80])] += 1
por_id = {}
for e in d['events']: por_id.setdefault(e['source']['id'], fontes.get(e['source']['type']))
print('URLS', *urls.items(), sep='\n  ')
print('DNS', *dns.items(), sep='\n  ')
print('UDP', len(udp))
for i, l in udp.items():
    vistos = []
    for t, p in l:
        dep = p.get('source_dependency'); item = (t, p.get('address'), p.get('net_error'), por_id.get(dep['id']) if dep else None)
        if item not in vistos and 'BYTES' not in t: vistos.append(item)
    print('  ', i, vistos[:6])
