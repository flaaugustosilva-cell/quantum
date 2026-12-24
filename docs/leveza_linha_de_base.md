# Linha de base de leveza (22/12/2026)

Origem: Plano Mestre v6, seção 6 (p50/p95 de abertura e meta de RAM do núcleo até 1 GB no PC de 8 GB).
Ferramenta: `ferramentas/medir_leveza.py`. Só mostra na tela; não usa modelo, rede, guardião aberto nem dados pessoais.

## Resultado na nuvem (commit `ae28234`, v1.52.0)

Linux, Python 3.14.6, 4 processadores lógicos. Três lotes de 30 rodadas por cenário, com os cenários alternados.
Cada célula mostra o menor e o maior valor entre os três lotes.

| Cenário | Abertura p50 | Abertura p95 | RAM p50 | Pico de RAM | Módulos |
|---|---|---|---|---|---|
| `vazio` (só o Python) | 26 ms | 30 a 32 ms | 17 MiB | 17 MiB | 70 |
| `nucleo` (`main.py` pronto para conversar) | 270 a 275 ms | 292 a 295 ms | 49 MiB | 50 MiB | 406 |
| `janela` (núcleo + Tk, janela escondida) | 324 a 331 ms | 349 a 354 ms | 60 MiB | 60 MiB | 413 |
| `guardiao` (sem abrir o canal) | 50 a 52 ms | 57 a 61 ms | 22 MiB | 22 MiB | 148 |

Janela e guardião somam 82 MiB de pico, 8% da meta de 1 GB. **Isso não prova a meta**: ela só vale medida no PC.

| Em disco | Tamanho |
|---|---|
| Código do QUANTUM (sem testes) | 1,3 MiB |
| App | 2,3 MiB |
| TEIA | 11,9 MiB |
| Testes | 2,4 MiB |
| Documentação | 4,4 MiB |
| Histórico do Git | 8,2 MiB |
| Bibliotecas do Python | 44,3 MiB |

## Onde está o peso

Carregar a biblioteca `ollama` (que traz `httpx` e `pydantic`) leva cerca de 170 ms e 27 MiB, em 5 repetições. O resto
do `main.py`, com todos os módulos do QUANTUM, leva cerca de 60 ms e 5 MiB. O código próprio é leve: o peso da
abertura é dessa biblioteca. Carregá-la só na primeira pergunta deixaria a abertura mais rápida, mas passaria a
espera para a primeira resposta e mexe no `ai_engine.py`, que tem trechos governados. É tarefa à parte e só vale a
pena se o PC mostrar uma abertura lenta.

## Como usar para saber se uma mudança pesa

1. Medir o commit de antes e o de depois na mesma máquina, no mesmo dia, com 20 rodadas ou mais.
2. Na nuvem, o p50 variou até 7 ms entre lotes iguais, e a RAM não chegou a variar 1 MiB. Diferença menor que cerca
   de 10 ms ou 1 MiB é ruído.
3. Nunca comparar um número da nuvem com um do PC.

## O que só o PC mede

Na pasta do QUANTUM, no PowerShell, sem o Ollama respondendo e com o editor e o navegador como no uso normal:

```powershell
1..20 | % { foreach ($c in 'vazio','nucleo','janela','guardiao') { .venv\Scripts\python.exe ferramentas\medir_leveza.py $c } } | .venv\Scripts\python.exe ferramentas\medir_leveza.py resumo
.venv\Scripts\python.exe ferramentas\medir_leveza.py tamanho
```

- os números acima no Windows 11 com o i5-1135G7 e 8 GB, que são os que valem para a meta de 1 GB;
- a primeira abertura depois de ligar o PC (coluna `1ª`, se for a primeira coisa rodada após o reinício);
- o peso do antivírus na abertura.

A ferramenta não cobre, e segue sem número: a RAM do Ollama com o modelo carregado (meta de 2 GB para o conjunto local),
a memória com o histórico real, a janela de verdade em uso, a energia e o app no Android.
O comando ainda não foi rodado no Windows.
