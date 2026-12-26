# Testes instáveis do guardião e da busca

## Resumo

**Nenhuma das 120 execuções normais falhou.** Foram 4.140 testes executados, sem erros, falhas ou pulos. Não encontrei falha crítica ou alta.

- **Guardião · gravidade média.** Reproduzi o erro de pasta não vazia no Linux em um ensaio separado, controlando a ordem das tarefas. O guardião pode anunciar o fim e ainda gravar na auditoria. Em 10 de 30 rodadas normais com carga havia uma tarefa de conexão viva ao fim do módulo.
- **Busca · gravidade baixa.** A chamada mais lenta levou **1,2162 s** com carga. Não reproduzi os 3,23 s relatados no Windows. No Linux, a disputa pelo processador quadruplicou o tempo mediano. Limpar o texto e contar palavras consumiram cerca de 83% do tempo com carga.

Só este relatório foi acrescentado. Os trechos de correção são propostas, sem aplicação no código.

| Medição | Falhas sem carga | Falhas com carga | Mediana sem carga | Mediana com carga | Máximo com carga |
|---|---:|---:|---:|---:|---:|
| `tests/test_022c_servidor.py` · 29 testes | 0/30 | 0/30 | 0,7881 s | 1,6759 s | 1,7665 s |
| `tests/test_item18_busca.py` · 40 testes | 0/30 | 0/30 | 0,4415 s | 1,9151 s | 2,2150 s |
| Só `biblioteca.buscar` dentro do teste de 3 s | 0/30 | 0/30 | 0,2642 s | 1,1043 s | 1,2162 s |

A última linha faz parte da segunda. Os tempos de cada rodada estão no fim.

## 1. O guardião ainda pode gravar depois de parar

**Gravidade média. Reproduzido com ordem controlada no Linux.** A limpeza imediata expõe uma falha na parada do próprio servidor. Em uso normal, `iniciar_guardiao.py:227–231` também anuncia que o guardião encerrou assim que `parar()` volta.

### Como acontece

1. Em `tests/test_022c_servidor.py:128–138`, o agente recebe o resultado e fecha a conexão. O servidor ainda precisa registrar a desconexão. Em `guardiao/servidor.py:297–304`, ele limpa `_ativa` **antes** de fazer essa gravação. Esperar só por `_ativa is None` seria insuficiente.
2. O teste libera a execução simulada, chama `parar()` e apaga a pasta em seguida (`tests/test_022c_servidor.py:84–88`). O servidor pede cancelamento e espera até dois segundos apenas pela tarefa que aceita conexões, sem conferir se ela terminou. As tarefas de conexão e execução são iniciadas à parte, sem guardar uma referência para esperá-las (`guardiao/servidor.py:185–209, 255–259, 417–424`).
3. A limpeza apaga a auditoria. Se a tarefa de conexão registrar `desconexao` antes da remoção da pasta, `os.open` com `O_CREAT` cria o arquivo de novo. Cada gravação abre e fecha o arquivo dentro de um `with` (`guardiao/auditoria.py:346–369`).
4. O Linux encontra a pasta com um arquivo novo e devolve `OSError 39 (ENOTEMPTY)` em `tests/test_022c_servidor.py:88`.

### O que observei

- Nas rodadas com carga 4, 10, 12, 13, 15, 19, 25, 26, 27 e 28, `threading.enumerate()` ainda mostrava `guardiao-conexao` logo depois de o módulo terminar. Sem carga foram 0/30. A medição registra aquele instante e não indica quanto tempo a tarefa ficou viva.
- Em um ensaio com o agente conectado e ocioso, `parar()` voltou com a tarefa presa na leitura de `recv_bytes` (`guardiao/servidor.py:317–325, 352–354`). Ao fechar o agente, vi `desconexao` depois de `guardiao_fim`. Em outro ensaio, mantive a função fictícia de `tests/test_022c_servidor.py:90–95` aguardando. O cancelamento estava sinalizado, mas a execução continuava viva. Quando a liberei, ela gravou `resultado` depois de `guardiao_fim` (`guardiao/servidor.py:446–466`). Uma ação já iniciada pode terminar por desenho, conforme a linha 19.
- Nos dois ensaios, ao voltar de `parar()`, contei **zero descritores abertos para o arquivo da auditoria** em `/proc/self/fd`, comparando dispositivo e número do arquivo. O que ficou foi trabalho pendente capaz de reabrir o arquivo.
- Para confirmar o erro mesmo com o cliente já fechado, executei à parte `test_ola_pronto_e_execucao` com seu `setUp` e seu `tearDown`. Usei `sys.monitoring` para segurar a tarefa na entrada de `_registrar("desconexao")`. No evento `os.rmdir` de `sys.addaudithook`, conferi que o arquivo já tinha sumido, liberei a tarefa e esperei seu fim. O arquivo reapareceu só com `desconexao` e a limpeza falhou na linha 88. Esse ensaio força a ordem dos acontecimentos e fica fora da contagem das rodadas normais.

### Menor correção proposta

Fazer `parar()` esperar as tarefas desta instância antes de registrar o fim. Mesmo que o teste feche o cliente, a última gravação ainda pode ficar pendente. Manter a reação imediata do freio e a regra para a ação já iniciada.

Em `guardiao/servidor.py`, inicializar `self._tarefas = set()` junto de `_fio` na linha 165. Usar o mesmo auxiliar nos dois pontos de criação, dentro dos blocos `try` existentes.

```python
def _iniciar_tarefa(self, nome, alvo, *args):
    with self._trava:
        if self._parando.is_set():
            raise RuntimeError("guardião em parada")
        self._tarefas = {t for t in self._tarefas if t.is_alive()}
        fio = threading.Thread(name=nome, target=alvo, args=args, daemon=True)
        fio.start()
        self._tarefas.add(fio)

# Linha 256
self._iniciar_tarefa("guardiao-conexao", self._atender, bruta)
# Linhas 419–420
self._iniciar_tarefa("guardiao-execucao", alvo, con, msg, cancelado)
```

Na leitura sem prazo, consultar a parada enquanto o cliente está ocioso. Inserir dentro do `try` de `_receber`, antes da linha 320, preservando a verificação de prazo da saudação e a leitura original.

```python
if tempo is None:
    while not self._parando.is_set():
        if con.bruta.poll(0.05):
            break
    if self._parando.is_set():
        return None
```

Em `parar()`, marcar a parada e copiar as tarefas sob a mesma trava. Fazer as esperas fora dela, pois as tarefas precisam da trava para terminar. Usar um prazo único de dois segundos para as esperas, incluindo a da linha 204.

```python
# Linhas 191–195
with self._trava:
    self._parando.set()
    tarefas = tuple(self._tarefas)
    ativa = self._ativa
    if self._em_curso:
        self._em_curso[1].set()

# Manter o fechamento da conexão e o despertar de accept das linhas 196–203.
# No lugar da espera da linha 204, fora do if da linha 199
fim = time.monotonic() + 2
if self._fio is not None:
    tarefas = (self._fio, *tarefas)
for fio in tarefas:
    fio.join(max(0, fim - time.monotonic()))

# Manter o fechamento do listener das linhas 205–208.
# Antes de gravar guardiao_fim na linha 209
if any(fio.is_alive() for fio in tarefas):
    raise TimeoutError("a parada do guardião ainda não terminou")
```

Uma mensagem parcial ou uma ação demorada ainda pode ultrapassar o prazo. Nesse caso, a parada deve informar a pendência e impedir que o chamador anuncie sucesso ou reutilize a pasta. Não esconder o erro de limpeza nem acrescentar uma pausa fixa ao teste.

## 2. A busca disputa tempo de processador com outros programas

**Gravidade baixa. Medi a lentidão sob carga no Linux.** A explicação para os 3,23 s no Windows é provável e não foi confirmada nessa máquina.

### Como acontece

1. Em `tests/test_item18_busca.py:291–299`, o teste `test_30_arquivos_de_30_kb_em_ate_3_segundos` cria 30 arquivos com 500 linhas cada e mais `chuva.md`. O preparo já criou `ok.md` (`tests/test_item10_biblioteca.py:70–83`). São **32 arquivos**.
2. O relógio começa depois da criação. A consulta é `chuvas na cidade`. O teste exige **menos de 3 s** para a chamada e confere os 32 arquivos lidos. `perf_counter()` inclui o tempo em que outros programas usam o processador.
3. A cada busca, `biblioteca.py:481–510` verifica os arquivos, chama `_ler_arquivo` para cada um, resume cada parte e ordena os resultados uma vez. A leitura chama a limpeza e a divisão em partes (`biblioteca.py:428–452`). São várias passagens sobre 958.528 caracteres de texto limpo neste caso.
4. Para separar trabalho de espera, medi também o **caso inteiro**, incluindo preparo e limpeza. A mediana de tempo de processador do caso passou de 0,2691 s para 0,2819 s. No relógio, o mesmo caso passou de 0,2692 s para 1,1338 s. O aumento veio principalmente do tempo sem executar. Isso explica a sensibilidade à carga nesta máquina.

### Onde a busca gastou tempo

Médias por consulta, em milissegundos, em dez chamadas adicionais por condição com os mesmos textos fictícios. Medi a entrada e a saída das funções com `sys.monitoring`. Descontei a limpeza interna da externa para evitar contar o mesmo tempo duas vezes. Os valores incluem o custo de observar as funções e as esperas pelo processador. Arredondei as linhas e o total separadamente.

| Etapa | Sem carga (ms) | Com carga (ms) | Parcela com carga |
|---|---:|---:|---:|
| Normalizar e filtrar caracteres, `limpeza_texto.py:125–151` | 99,48 | 392,33 | 36,3% |
| Restante da limpeza, incluindo controles, `biblioteca.py:355–382` | 45,35 | 185,52 | 17,2% |
| Contar palavras e extrair trechos, `busca_texto.py:116–135` | 75,96 | 315,54 | 29,2% |
| Dividir em partes, `biblioteca.py:385–404` | 40,85 | 172,38 | 16,0% |
| Classificar, abrir e ler, `biblioteca.py:250–265, 285–328` | 0,92 | 6,44 | 0,6% |
| Ordenar, `busca_texto.py:138–162` | 0,29 | 2,32 | 0,2% |
| Demais operações | 1,47 | 5,50 | 0,5% |
| **Total medido em `buscar`** | **264,32** | **1.080,02** | **100%** |

### Menor correção proposta

Em `biblioteca.py:391–398`, verificar o tamanho do bloco em UTF-8 de uma vez. Hoje o código codifica cada caractere separadamente para descobrir se precisa cortar. Em uma conferência adicional dos **262 blocos candidatos**, o maior tinha **4.066 bytes**. Todos cabiam nos 6.000 bytes permitidos.

Substituir só as linhas 392–397 pelo trecho abaixo. O limite de 4.000 caracteres continua na linha 391. O ajuste para o fim da linha continua nas linhas 398–401.

```python
if len(texto[posicao:fim].encode("utf-8")) > LIMITE_PARTE_BYTES:
    usados = 0
    for indice in range(posicao, fim):
        usados += len(texto[indice].encode("utf-8"))
        if usados > LIMITE_PARTE_BYTES:
            fim = indice
            break
```

Se o bloco exceder o limite, o cálculo original ainda encontra o último caractere inteiro que cabe. Escolhi essa mudança porque evita o laço nos 262 blocos e mantém a limpeza de segurança, a numeração das partes e a verificação de 3 s. Os 16% medidos são o custo da etapa inteira. A economia efetiva precisa ser medida com a correção aplicada.

## O que não consegui testar

- Não havia Windows disponível. Não medi o canal local do Windows nem a carga, o disco ou o antivírus do PC onde a busca levou 3,23 s. Para passar naquele caso seria preciso economizar mais de 0,23 s. O ganho naquele PC continua incerto.
- Sem a sequência original do erro no Linux, não posso confirmar qual tarefa gravou naquela ocasião. Reproduzi uma sequência suficiente para causar a mesma falha.
- Não apliquei nem rodei as correções. Os números abaixo são da versão original.

## Como medi e tempos de cada rodada

Usei o commit `ac5d98b66bf6cd19baf6d65774e27aff58c81c8b` de `claude/project-thread-fpz6s6`, conferido com `git rev-parse HEAD` depois de `git checkout --detach`. Rodei em uma cópia isolada, com arquivos de teste inventados e conexões locais, no Linux 6.18.64 x86-64, Python 3.14.10.

- Um processo Python novo por rodada, um módulo por vez com `unittest`. Primeiro 30 rodadas do servidor e 30 da busca sem carga adicional. Depois os mesmos dois grupos com carga. Nenhuma tentativa foi descartada ou repetida por causa do resultado.
- Nas duas condições os testes usaram os processadores lógicos 0 e 1. Com carga, seis processos extras faziam somas de quadrados continuamente, três por processador. Começaram um segundo antes dos testes. A máquina tinha cota equivalente a dois processadores.
- Cronometrei `runner.run(suite)` com `perf_counter()`, excluindo a abertura do Python e a importação do módulo. Para as últimas duas colunas, registrei com `sys.monitoring` o valor que o próprio teste passou a `assertLess`, depois de parar o relógio. O limite original ficou intacto.

**Tempos em segundos**, arredondados a quatro casas. Cada número de rodada indica a posição dentro de cada grupo independente. As duas últimas colunas são as únicas sujeitas ao limite de 3 s.

| Nº | Servidor sem carga | Servidor com carga | Módulo da busca sem carga | Módulo da busca com carga | `buscar` sem carga | `buscar` com carga |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0,7959 | 1,7074 | 0,4729 | 2,2012 | 0,2792 | 1,1363 |
| 2 | 0,7964 | 1,7210 | 0,4439 | 1,9476 | 0,2637 | 1,1087 |
| 3 | 0,7858 | 1,7608 | 0,4484 | 2,1123 | 0,2703 | 1,1451 |
| 4 | 0,7959 | 1,7627 | 0,4491 | 2,0597 | 0,2741 | 1,1247 |
| 5 | 0,8119 | 1,7549 | 0,4413 | 1,9778 | 0,2599 | 1,1606 |
| 6 | 0,7901 | 1,7269 | 0,4399 | 1,9105 | 0,2648 | 1,1190 |
| 7 | 0,7830 | 1,6114 | 0,4350 | 1,7979 | 0,2586 | 1,0764 |
| 8 | 0,8090 | 1,6563 | 0,4499 | 1,8011 | 0,2770 | 1,0444 |
| 9 | 0,7915 | 1,6305 | 0,4474 | 1,8432 | 0,2664 | 1,0989 |
| 10 | 0,7917 | 1,7213 | 0,4620 | 1,9163 | 0,2703 | 1,0479 |
| 11 | 0,7847 | 1,5934 | 0,4206 | 1,9543 | 0,2538 | 1,1221 |
| 12 | 0,7981 | 1,6443 | 0,4555 | 1,8652 | 0,2724 | 1,0922 |
| 13 | 0,7826 | 1,7397 | 0,4437 | 1,8750 | 0,2652 | 1,0545 |
| 14 | 0,7895 | 1,6826 | 0,4454 | 2,2150 | 0,2675 | 1,1224 |
| 15 | 0,7885 | 1,6050 | 0,4304 | 1,9954 | 0,2627 | 1,0723 |
| 16 | 0,7975 | 1,6243 | 0,4563 | 1,9138 | 0,2625 | 1,1298 |
| 17 | 0,7860 | 1,7010 | 0,4546 | 1,8070 | 0,2577 | 1,0865 |
| 18 | 0,7800 | 1,6451 | 0,4322 | 1,9535 | 0,2667 | 1,1058 |
| 19 | 0,8204 | 1,6475 | 0,4270 | 1,9493 | 0,2544 | 1,1524 |
| 20 | 0,7840 | 1,6518 | 0,4220 | 2,0714 | 0,2598 | 1,2162 |
| 21 | 0,8070 | 1,6925 | 0,4194 | 1,9263 | 0,2535 | 1,1215 |
| 22 | 0,7800 | 1,6439 | 0,4283 | 1,9415 | 0,2578 | 1,0916 |
| 23 | 0,7862 | 1,7124 | 0,4369 | 1,8983 | 0,2686 | 1,1188 |
| 24 | 0,7877 | 1,7341 | 0,4417 | 1,8790 | 0,2717 | 1,0621 |
| 25 | 0,7732 | 1,6110 | 0,4315 | 1,8926 | 0,2576 | 1,0740 |
| 26 | 0,7736 | 1,6612 | 0,4420 | 1,8759 | 0,2631 | 1,1028 |
| 27 | 0,7861 | 1,7665 | 0,4378 | 1,8020 | 0,2597 | 1,0525 |
| 28 | 0,7812 | 1,6352 | 0,4404 | 1,8992 | 0,2681 | 1,0663 |
| 29 | 0,7867 | 1,6796 | 0,4276 | 1,9085 | 0,2574 | 1,1401 |
| 30 | 0,7968 | 1,6721 | 0,4872 | 1,9232 | 0,2836 | 1,0839 |
