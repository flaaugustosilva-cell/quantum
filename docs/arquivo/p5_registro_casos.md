# P5 — registro automático de casos, só metadados

**Estado:** implementado no ramo `p5-registro-casos`; testes gravam somente em pastas temporárias, e nenhum arquivo de `dados/` foi lido ou aberto durante esta tarefa.
**Data:** 26/10/2026.
**Modelo:** Codex (GPT-6), esforço máximo disponível. O Flavio autorizou seguir com o modelo desta sessão.

## Objetivo e limite

A P5 deve registrar automaticamente os aspectos que o `BACKLOG-REFERENCIA.md` enumera — problema, hipótese, teste, resultado, verificação e efeito — para servir de evidência à futura T28. O módulo de registro grava somente metadados locais e não chama modelo nem rede. Esta tarefa não lê o histórico para propor melhorias nem altera código por conta própria. A T28 continua sendo uma tarefa separada, sujeita à sua própria aprovação.

O QUANTUM já mantém em memória um `Caso` com consulta, motivo, domínios e SHA da fonte. Esses campos não podem ser serializados: alguns contêm texto digitado ou externo, e o hash permitiria correlacionar uma fonte. A gravação deve montar um objeto novo por lista explícita de campos permitidos; nunca usar `asdict`, `__dict__` ou serializar o `Caso` inteiro.

## Decisões recomendadas

### D1 — Um arquivo JSONL local, de acréscimo

- **Escolha:** `dados/quantum_casos.jsonl`, ancorado na pasta do programa por `caminhos_dados.py`, com uma linha JSON por evento concluído.
- **Por quê:** segue o padrão de armazenamento local já usado pelo projeto e deixa o arquivo fora do Git. O registro é uma trilha de eventos: uma consulta e uma análise posterior podem gerar linhas diferentes, ligadas por um identificador aleatório do caso.
- **Limite:** não migrar, copiar, mover, ler nem apagar arquivos existentes. Não criar uma função de leitura para a T28 nesta tarefa.

### D2 — Gravar apenas campos categóricos e contagens

Cada linha contém uma versão do esquema, um `caso_id` UUID aleatório (nunca derivado do texto), a data UTC (`AAAA-MM-DD`) e campos de enumeração validados pelo código:

| Campo | Conteúdo permitido |
|---|---|
| `etapa` | `consulta`, `analise` ou `sintese` |
| `teste` | operação da lista fechada `pesquisar`, `wikipedia`, `artigos`, `ler`, `analisar_fonte` ou `sintese` |
| `problema` | `nenhum`, `falha_consulta`, `resultado_irrelevante`, `analise_bloqueada` ou `sem_evidencia` |
| `hipotese` | `pendente`, `nenhuma_conferida`, `presente` ou `nao_aplicavel` |
| `resultado` | `ok`, `irrelevante`, `falhou`, `bloqueado` ou `sem_itens_conferidos` |
| `verificacao` | `aprovada`, `reprovada`, `bloqueada` ou `nao_aplicavel` |
| `efeito` | `fontes_disponiveis`, `analise_exibida`, `sintese_exibida` ou `nenhum` |

Podem acompanhar os enums somente contagens inteiras entre 0 e 10.000: domínios distintos (no máximo 5), afirmações com trecho conferido, hipóteses com trecho conferido e cenários. `hipotese` descreve a contagem verificada, não o conteúdo nem a verdade de uma hipótese. `verificacao: aprovada` significa apenas que a checagem de código correspondente terminou; não atesta que a fonte ou a conclusão são verdadeiras.

Não gravar consulta, pergunta, resposta, texto de página, título, URL, domínio, motivo de erro, saída de modelo, caminho local, nome/fato pessoal, provedor, modelo ou hash de conteúdo. Rejeitar campos extras, texto livre e valores fora dos enums; não tentar mascarar texto para depois gravá-lo.

Exemplo ilustrativo (valores fictícios):

```json
{"versao":1,"caso_id":"2d83ee62-8d3a-4d85-9b27-1069362ddcf4","data_utc":"2026-10-26","etapa":"consulta","teste":"pesquisar","problema":"nenhum","hipotese":"pendente","resultado":"ok","verificacao":"aprovada","efeito":"fontes_disponiveis","dominios_distintos":3,"afirmacoes_conferidas":0,"hipoteses_conferidas":0,"cenarios":0}
```

### D3 — Registrar apenas etapas que o programa já consegue classificar

- **Consulta:** após cada chamada existente a `_registrar_caso`, usando a operação e a situação categorizadas pelo código. Recusa antes da execução e confirmação negada não geram caso.
- **Análise:** após `_registrar_analise`, usando a situação e as contagens que o código já validou. O identificador é o mesmo da consulta que criou a fonte.
- **Síntese:** após a síntese ser validada e mostrada, usando apenas as contagens de fatos e cenários já calculadas.
- **Por quê:** esses pontos têm estados estruturados e verificáveis. Não inferir problema, hipótese ou efeito lendo texto livre.

O UUID nasce quando o caso é criado em memória e é preservado nas atualizações do mesmo caso. A consulta e a análise da mesma fonte compartilham o ID; a síntese é um caso próprio, com outro ID. A cada etapa concluída, grava-se um evento; assim não é necessário reescrever linhas anteriores nem inferir que uma consulta foi analisada quando isso ainda não ocorreu. O primeiro escopo fica nos eventos que já passam por `Caso`; operações sem esse registro estruturado não são inferidas nem adicionadas automaticamente nesta P5.

### D4 — Limitar crescimento sem apagar dados automaticamente

- **Escolha:** limite fixo de 2 MiB para o arquivo e de 1 KiB por linha serializada. Antes do acréscimo, conferir o tamanho do arquivo sem ler seu conteúdo. Se a próxima linha exceder o limite, não gravar, não rotacionar nem apagar; mostrar um aviso fixo de que o registro atingiu o limite.
- **Por quê:** o notebook tem pouco espaço, e apagar ou rotacionar dados entraria em outra decisão da lista de parada. Atingir o limite deixa o registro pausado até decisão explícita do Flavio.
- **Falha de disco:** a gravação é auxiliar e ocorre depois do resultado; uma falha não cancela pesquisa, análise ou resposta. Mostrar só um aviso genérico, sem caminho nem mensagem de exceção.

### D5 — Isolar a gravação e manter a regra R4 fechada

- **Escolha:** criar `registro_casos.py`, sem imports de modelo, rede ou memória, com uma única função de módulo `registrar_evento` responsável pela escrita e sem argumento de caminho. Usar `caminhos_dados.caminho_dados`, `ancorar` e `garantir_pasta`; nos testes, substituir a constante do destino por um caminho temporário.
- **Por quê:** concentra a escrita e evita que uma chamada de produção escolha outro destino. Permite adicionar `registro_casos.py` à lista `GRAVACAO_PERMITIDA` da R4 somente para `registrar_evento`. `PROJETO.md` deve nomear o arquivo, os campos e a regra de acréscimo como gravação aceita. A auditoria do próprio código continua a detectar qualquer outro escritor.

## Testes previstos para a implementação

1. Validação estrita do esquema: enums e contagens aceitos; campo extra, texto livre, valor inválido e contagem negativa recusados.
2. Escrita de várias linhas JSONL em caminho temporário, sem alterar linhas anteriores; caso e análise preservam o mesmo UUID, e a síntese recebe um ID próprio.
3. Testes com sentinelas em consulta, erro, URL e texto de fonte provam que nenhum desses valores aparece no arquivo gravado.
4. Limite de tamanho impede escrita acima de 2 MiB, sem truncar nem apagar o arquivo; linha acima de 1 KiB é recusada.
5. Falha de escrita produz aviso genérico e não interrompe o resultado ao usuário.
6. R4 reconhece apenas a função autorizada no novo módulo; o teste sentinela confirma que a suíte usa caminhos temporários e nunca grava no `dados/` real.
7. Testes de integração cobrem consulta, análise bloqueada/sem evidência e síntese, sem rede nem modelo.

## Implementação

O ramo adiciona `registro_casos.py`; integra os eventos de consulta, análise e síntese em `main.py`; dá ao caso em memória um UUID estável; amplia as listas de segurança R3/R4 e seus testes; e documenta o destino em `PROJETO.md`, `ARQUITETURA.md`, `GEMINI.md` e `CLAUDE.md`. Os arquivos temporários dos testes ficam fora do projeto. A versão do ramo é v1.37.0; a T28 permanece separada.
