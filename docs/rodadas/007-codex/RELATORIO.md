# Rodada 007 · Codex · 28/12/2026

QUANTUM 1.5 · Universidade 1.4 · TEIA 1.0. Configuração pedida de maior capacidade e esforço máximo, sem seletor verificável nesta sessão. Código 07b90fd em codex/rodada-007. Após os testes, o criador autorizou o envio desta rodada ao repositório público e pediu instalação a cada atualização. O pedido não inclui merge, mudança de contas ou permissões.

## Auditoria das atualizações

* PRs 43–49 abertos em rascunho, em sequência a partir de 431d050. Pontas e2f5122, 150c6bd, 4129e39, 6b1ebcf, 10b6cf0, 4ca373b e d69e784. CI de PR concluído com sucesso em 318972d e d69e784. Conferir o CI da ponta da 007 no PR. PR 50 Android 0.27 em 3da71e1 diverge em 70dd357. Ficou fora.
* 006, 4ca373b..d69e784, 33 arquivos. Inspeção dirigida do SDK, contexto, conta, atalhos, conferidor, testes e efeitos diretos. 007, d69e784..HEAD, incluindo manifesto e provas. Listagem reproduzível com git diff --stat para cada intervalo.
* Alto, preexistente. Em celular_guardiao.py a pasta padrão podia cair na cópia comum. Agora, fora do ensaio com ponte injetada, ausência do isolamento interrompe antes da leitura e da cifra. O guardião preserva a decisão. A digital não foi ativada.
* Alto, preexistente. Em ai_engine.py o SDK lia a variável de nuvem até com trust_env=False. A transcrição 1.4 confirma seis pedidos fictícios locais com Authorization. A 1.5 remove esse cabeçalho na criação dos clientes de conversa, status e plano, antes do primeiro pedido. Depende da estrutura interna do SDK travado. A comparação exata com a 1.4 só tolera essa retirada e a versão. Nuvem inalterada.
* A 006 serializa a importação. Duas threads restauraram o ambiente. Outros consumidores do processo ainda podem ver o proxy temporariamente ausente. Contexto de 9.999 e 10.000 preservado, 10.001 e 100.000 reduzidos só localmente. Prova com hashes de 4ca373b em ambas as nuvens. Um ensaio inicial omitiu a origem do histórico e a nuvem corretamente o excluiu. Corrigida a massa de teste, preservado o controle de exclusão.
* Pillow 13.0.0 segue travado. Os dois alertas moderados foram informados pelo usuário. Sem IDs confirmados ou versão corretiva posterior comprovada no [PyPI](https://pypi.org/project/pillow/), não mudei o lock. Conferir faixas dos avisos e rodas de Windows e Linux antes de atualizar. Risco aberto.

## Revisão independente

Subagente Codex somente leitura sobre o diff de trabalho, uma vez. Zero críticos ou altos. Dois médios, exclusão da Ponte real na injeção de teste e comparação da nuvem com origem correta e hashes. Dois baixos, saída completa em segunda aba e linha explícita de auditoria não executada se a cópia falhar. Corrigidos pelo autor. Falta Claude Opus. Arquivos com hash atualizado no manifesto: ai_engine.py, celular_guardiao.py, versao.py, ferramentas/conferir-tudo.ps1, tests/test_021_transcricao.py, ferramentas/navegador-teste.cjs e docs/skills/quantum-testar.md. Nenhuma aprovação presumida.

## Testes e 12 frentes

[Plano prévio](PLANO.md) · [Diretriz científica](TEIA.md) · [Prompt](PROMPT-CLAUDE.md)

| Frente | Antes e depois | Evidência e próximo passo |
|---|---|---|
| Autonomia | Auditoria separada e conferidor passaram de dois comandos a um | O portão de integração permanece separado |
| Velocidade | Preservado o corte local acima de 10.000 | Limites testados em caracteres, sem inferir tempo |
| Inteligência | Pergunta atual e papéis preservados mesmo com título falso | Testes 006 e 007, sem inferir compreensão |
| Disco e RAM | O App abria vários navegadores com pouca RAM. Abaixo de 3 GB livres executa um arquivo por vez | Mesma seleção do package.json, sem medição de consumo |
| Ferramentas | Três clientes locais sem a credencial | SDK real sem transporte, duas threads e proxy inválido |
| Teclado e mouse | A prévia abre com um toque na Trilha | Controle nativo de expansão, falta TalkBack |
| Programação | A ponte agora encontra o navegador alternativo do App | Falta simulada de navegador reprova e libera o servidor |
| Segurança | Sem cadastro alternativo, sem autorização de nuvem no cliente local | Injeção de pasta só com ponte de ensaio e modo de testes |
| TEIA | Diretriz persistente e comparação do anexo | Leitor falha, desliga e volta após reativação. Marcos preservados |
| Universidade | M01.U04 ganhou prévia com duas referências, pergunta e explicação | Sem registro de domínio. Revisar antes de integrar ao currículo |
| Interface | Cartão expansível depois da retomada | 360 × 740 com dados fictícios, ver imagens abaixo |
| Aparelhos | Quatro esperas × três mudanças de conta | GET, cifra, POST 200 e 409 × sair, trocar e sair em outra aba. As 12 pararam sem operação adicional ou sobrescrita. Um POST já enviado não pode ser recolhido |

[Antes](antes.png) · [Depois](depois.png) · [Exemplo aberto](leitura.png)

### Como reproduzir

Na pasta do ramo, com o Python da cópia principal, Node e dependências de teste existentes, executar `ferramentas\conferir-tudo.ps1`. Foco em `python -m unittest tests.test_rodada007 tests.test_rodada006 tests.test_021_transcricao tests.test_020_governanca tests.test_rodadas` e `node --test testes/navegador/celular.test.js` na cópia de testes do App com navegador disponível. Abrir Universidade → Trilha → M01.U04 → Pratique em perfil de teste vazio. O exercício não grava nada.

Na base d69e784, caminho com espaços e sem .venv próprio, Python 3.14.8 e Node 26.15.1. Sem a cópia pública por opção de ensaio, vazamento ficou NÃO RODOU. Build e espelho passaram. TEIA 505 com 6 pulados. QUANTUM 4.037 com 10 pulados e uma falha visual a 125%. App 235 com uma falha na acessibilidade clara. Ponte 82 com falha no navegador do teste e2e. O servidor ficou aberto e foi necessário encerrar o processo desse teste. O isolamento inicial do terminal também bloqueou o Git local e o CIM, e npm não constava do PATH. Usei os executáveis instalados e o cache de testes existente.

Achado médio da 006 em ferramentas/navegador-teste.cjs. O gancho procurava Playwright na pasta da ponte. A correção resolve a pasta irmã e ponte/testes/e2e.test.js fecha o servidor mesmo se a abertura falhar. Ensaio negativo sem navegador retornou falha e terminou. Na 007 o primeiro resumo de auditoria tentou converter o mapa de cobertura diretamente para inteiro e falhou. Corrigido para verificar os cinco valores. O teste de estado também detectou a data do resumo em formato diferente do JSON. Corrigida para 2026-12-28. Essas correções de execução e a serialização do App são posteriores à revisão única. Não houve nova revisão.

Na verificação dirigida, 56 testes Python passaram antes dos dois testes adicionais do conferidor. Todos os 7 testes de celular passaram em Chrome temporário, com ponte simulada. Build repetido e 72 arquivos pendentes no espelho. Nenhuma publicação.

### Resultado final local da 007

Windows, Python 3.14.8, Node 26.15.1, Chrome temporário. Após as correções, 72 testes focados passaram. A repetição integral de ferramentas\conferir-tudo.ps1 passou nas oito conferências. Só os registros de resultados foram completados depois.

| Suíte | Encontrados | Passaram | Pulados | Falhas |
|---|---:|---:|---:|---:|
| QUANTUM | 4.046 | 4.036 | 10 | 0 |
| TEIA | 505 | 499 | 6 | 0 |
| App | 237 | 237 | 0 | 0 |
| Ponte | 82 | 82 | 0 | 0 |
| Total | 4.870 | 4.854 | 16 | 0 |

Build, espelho, barreira de vazamento e auditoria R1–R5 completos, sem achado. A falha visual da base não se repetiu. A acessibilidade automática passou com a execução em série. Isso não comprova a causa das falhas anteriores. O CI remoto deve ser conferido no SHA da ponta. Nenhuma medição de qualidade.

## Instalação e atualização da passagem

Após a validação do código 07b90fd, instalação paralela no Windows com atalho próprio e ambiente Python que reaproveita as dependências da cópia principal. A instalação anterior permanece disponível. Sem migração de memória ou contas. Na cópia instalada, 36 testes de versão, rodada e governança e 3 de janela passaram. A Universidade 1.4 local abriu a prévia em perfil temporário sem acesso externo. O progresso local fica separado do site. Sem ensaio do Guardião real ou publicação no Pages.

Android 0.27 continua no PR 50. Não foram identificados aparelho conectado e instalador assinado para atualização. Verificar a versão no aparelho quando disponível. As versões futuras devem registrar instalação e reversão por destino. Esta passagem não cria um atualizador em segundo plano.

## O que ainda depende exclusivamente do Flavio

* Decidir a visibilidade futura do QUANTUM e manter o limite de gasto em US$ 0. Cota e cobrança não foram verificadas nesta rodada.
* Decidir a integração em ordem e digitar pessoalmente a frase do verificador para o commit aplicável, após CI e revisão exigida.
* Decisão A da tarefa 7, tarefa 1, Bloco G, validação do guardião isolado e revisão de M03.U08 e da prévia M01.U04.
* Android, atalhos, TalkBack, uso offline e dois aparelhos reais. A instalação foi solicitada. Pesquisa nova, ativação da digital e publicação do App continuam separadas.

## Adendo de passagem permanente

A partir da passagem 007 → 008, a entrega inclui um prompt curto no chat, em bloco separado para copiar e colar. O prompt completo continua salvo na pasta e no GitHub. A regra está em docs/regras/rodadas.md, na Skill quantum-documentar e na seção 26 do prompt da 008. Os hashes da regra, da Skill e de tests/test_rodadas.py foram atualizados no manifesto.

Revisão independente de leitura por subagente Codex sem achados críticos, altos ou médios. Um achado baixo levou a exigir que as instruções constem do mesmo parágrafo. A prova verifica os documentos. A entrega no chat continua sendo responsabilidade do agente. Revisão Opus e frase pessoal permanecem pendentes para integração.

## Passagem para o PR da 007

Base claude/rodada-006, origem codex/rodada-007. Consultar [relatório](RELATORIO.md), [prompt](PROMPT-CLAUDE.md) e [estado](../../estado/ESTADO_ATUAL.json). Confirmar visibilidade, SHA, CI e números finais antes de passar a vez. Prioridade seguinte é avaliar a [arquitetura unificada](ARQUITETURA-UNIFICADA.md), implementar a revisão de respostas a partir de fontes corrigidas, avançar TEIA e Android e verificar instalações. Conferir a prévia e os avisos Pillow. A 8b H1 espera 003 e 004 na main.

Para voltar atrás, usar a árvore original da 006 sem tocar na 007. Depois de eventual integração, reverter o commit em ramo próprio, refazer as conferências e respeitar o portão. Sem migração de dados.
