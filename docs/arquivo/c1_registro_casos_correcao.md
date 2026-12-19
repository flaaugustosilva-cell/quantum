# C1 — Casos de rota com desfecho e correção

**Estado:** desenho aprovado pelo Flavio (SIM, 28/10/2026); implementação no ramo `c1-registro-rotas`.
**Data:** 28/10/2026.
**Base observada:** `main`, v1.39.2, HEAD `3dde6d9`, árvore limpa. O estado informado pelo Flavio foi `89c3cf9`; esse commit é ancestral do HEAD atual e, entre eles, há apenas uma atualização de backlog.

## Objetivo e limite

Acrescentar à P5 um registro local de casos de conversa que una a rota usada, o estado da verificação e uma correção de rota digitada pelo Flavio. A C1 só observa e grava. Ela não muda a seleção de modelo, não envia contexto a nenhum modelo e não toma decisões a partir dos casos.

A P5 atual continua dedicada a eventos de pesquisa, análise e síntese em `quantum_casos.jsonl`. A C1 usaria um arquivo separado para preservar o esquema e o histórico da P5.

## Decisões propostas

### D1 — Arquivo separado, somente acréscimo

- **Arquivo:** `dados/quantum_casos_rotas.jsonl`, na pasta do programa, resolvido por `caminhos_dados.py`.
- Cada linha é um evento JSON com esquema fechado. Não ler, reescrever, migrar, copiar, rotacionar nem apagar esse arquivo; antes de acrescentar, consultar apenas o tamanho, como na P5.
- Limites: 2 MiB para o arquivo e 1 KiB por linha. Ao atingir o limite, pausar o registro sem apagar dados. Uma falha de gravação mostra aviso genérico e não muda a resposta do QUANTUM.
- O diretório `dados/` já é ignorado pelo Git; a auditoria R3 já exclui nomes `quantum_casos*`. A implementação ainda deve provar essas duas propriedades em testes e autorizar na R4 somente a função de gravação da C1.

**Por quê:** separar a C1 evita misturar o esquema de conversa com os eventos da P5. O nome continua coberto pelas proteções existentes para `quantum_casos*`.

### D2 — Identificador para ligar a correção à conversa existente

Gerar um UUID aleatório por resposta elegível e acrescentar esse `caso_id` aos registros de usuário e QUANTUM que já são escritos na memória da conversa. A C1 não copia pergunta, resposta, texto do verificador, diagnóstico, motivo, provedor, modelo ou hash para o arquivo novo.

Isso permite que uma C2 futura encontre a pergunta já guardada na memória usando o UUID e associe a correção, sem duplicar texto no novo arquivo. A C2 ainda precisará de desenho próprio para definir busca, uso de contexto e privacidade; a C1 não lerá o histórico nem fornecerá exemplos a modelos.

Se as linhas correspondentes da memória não existirem mais, o caso de metadados continuará íntegro, mas não servirá à recuperação por similaridade da C2.

### D3 — Casos e rótulos fechados

Registrar somente respostas concluídas que passaram pelo roteador determinístico `decidir_rota`. Não criar casos para comandos, ferramentas, calculadora, recusas, falha sem resposta, nem modos de provedor escolhidos diretamente pelo usuário, nos quais o QUANTUM não escolheu uma rota.

O evento `desfecho` contém apenas:

| Campo | Valores ou regra |
|---|---|
| `versao` | Inteiro fixo do esquema |
| `caso_id` | UUID aleatório, sem derivação da pergunta |
| `data_utc` | Dia UTC em `AAAA-MM-DD` |
| `evento` | `desfecho` |
| `rota_proposta` | `local_rapido`, `local_inteligente` ou `nuvem_automatica` |
| `rota_usada` | Uma das mesmas rotas; registra a rota que efetivamente produziu a resposta, inclusive a descida para o local se a nuvem não foi usada |
| `verificacao` | `ok`, `problemas`, `inconclusivo`, `indisponivel`, `resposta_invalida` ou `nao_verificada` |

Gravar `nao_verificada` quando a verificação não aconteceu; nunca interpretar ausência de verificação como aprovação. Não incluir trechos ou motivos do verificador.

### D4 — Correção manual explícita, sem efeito operacional

Proponho os comandos fechados `corrigir rota rapido`, `corrigir rota inteligente` e `corrigir rota nuvem`. O comando vale somente para a resposta elegível imediatamente anterior, nesta sessão. Qualquer outra entrada encerra essa janela de correção; depois de reiniciar, não há resposta pendente.

O evento `correcao` acrescenta o mesmo `caso_id`, a data UTC, `evento: "correcao"` e `rota_corrigida` com um dos três rótulos permitidos. Não há justificativa em texto livre. Outra correção explícita para a mesma resposta acrescenta outra linha; a última correção é o rótulo vigente, sem apagar as anteriores.

O comando apenas registra o rótulo. Ele nunca troca o modelo, altera a resposta, liga o modo automático, confirma uma subida à nuvem nem contorna o portão. Uma correção para `nuvem` é só uma anotação humana.

### D5 — Gravação isolada e falha sem impacto

Criar um módulo pequeno, `registro_rotas.py`, com validação estrita e uma função autorizada de acréscimo, sem import de modelo ou rede e sem argumento de caminho em produção. A integração fica em `main.py`, no ponto em que a resposta e a verificação já estão concluídas, e no comando de correção.

O UUID é anexado às linhas de memória antes do registro dos metadados. A correção só é gravada quando há um `caso_id` pendente. Se uma das gravações falhar, a conversa continua; o caso que não tenha ambos os metadados e a linha correspondente da memória será ignorado pela C2.

## Testes previstos para a implementação

1. Validar cada esquema e enum; recusar campos adicionais, texto livre, UUID ou data inválidos e combinações impossíveis.
2. Provar acréscimo sem alteração de linhas anteriores, UUID compartilhado entre pergunta/resposta e evento, limites de tamanho e falha de disco sem interromper a resposta.
3. Usar sentinelas para provar que pergunta, resposta, texto do verificador, diagnóstico, motivo, provedor, modelo e hash não aparecem no arquivo C1.
4. Cobrir rotas rápida, inteligente, nuvem aprovada, descida para local, estados do verificador e a distinção entre `rota_proposta` e `rota_usada`.
5. Provar que a correção só vale para a resposta elegível anterior, que entrada posterior a encerra e que registrar `nuvem` não chama rede nem muda o estado do portão.
6. Exercitar gravações somente em diretório temporário; testar as proteções R3, R4 e Git para o novo arquivo e módulo.

## Fora da C1

- A busca e apresentação de casos parecidos da C2, a medição da habilidade 18 e qualquer uso de casos como contexto de modelo.
- Treino ou ajuste de pesos, mudança automática de rota e qualquer ação sem confirmação.
- Os achados anotados em “Depois” sobre a contagem `2803 de 2799` no `analisar` e os 54,1 s do planejador; ficam fora deste escopo.

## Resultado da implementação

O Flavio aprovou a gravação nova em `dados/` antes da implementação. O código cria `registro_rotas.py`, liga o UUID às mensagens existentes em `memory.py`, integra o registro e o comando fechado em `main.py`, e libera somente `registrar_evento` na R4. Os eventos não incluem texto da conversa e a correção não muda nenhuma rota.

O modelo pedido para o código foi Sonnet, esforço médio; esta implementação foi feita pelo Codex/GPT-6 porque o chat não permite trocar de modelo. A revisão independente (Opus, esforço alto, uma rodada, 28/10/2026) foi feita pelo Claude Code: **0 crítico, 0 alto, 1 médio, 7 baixos**. Corrigidos: "Você quis dizer…?" deixou de sugerir `corrigir` para frases como "Corrigiu tudo."; a montagem do evento de desfecho ficou protegida (evento inválido nunca impede guardar a conversa, D5); testes novos para variações de acento e pontuação, `corrigir rota nuvem` com o modo automático ligado (sem nuvem e sem portão) e evento inválido. Suíte completa: 2.341 testes, 0 falhas, 2 ignorados.

### Limites conhecidos (para a C2 e a habilidade 18)

- **Médio — `verificacao` sai sempre `nao_verificada` hoje.** As respostas roteadas usam o provedor local, que não tem verificador, e a subida à nuvem do modo automático é sem verificador. O campo fica pronto para quando houver verificação nessas rotas, mas a C2 **não pode contar com esse sinal**; o rótulo útil hoje é a correção do Flavio.
- Com o planejador ligado, `rota_proposta` registra `local_inteligente` (a troca feita para usar um só modelo local), não o que `decidir_rota` propôs.
- Falha do modelo dentro do roteador seguida de plano B não gera caso (coerente com a D3).
- O prefixo `corrigir rota` é reservado: qualquer frase que comece assim vira o comando ou a mensagem de uso, nunca pergunta ao modelo (escolha segura, como a D8 da biblioteca).
- Exceção à D4: a linha vazia e um `corrigir rota <inválido>` não fecham a janela de correção, para o Flavio poder corrigir um erro de digitação logo em seguida.
