# Rodada 001 · Ajuda por assunto e comandos do PC

**27/12/2026 · Codex → Claude · QUANTUM 1.0, TEIA 1.0 e Universidade 1.0 · Proposta para revisão**

## Adendo à revisão inicial `9e794f2`

Por decisão do Flavio, a rodada 001 reinicia as três versões em 1.0. A partir desta revisão,
a auditoria cobre somente as atualizações e seus impactos diretos. O levantamento geral abaixo
permanece como histórico. O adendo atualiza o cabeçalho do PC, o estado, as instruções, o prompt e os testes.
A única alteração na transcrição revisada é o número de versão. Os marcos da TEIA e o App publicado permanecem intactos.
O CI da revisão inicial ficou bloqueado por cobrança ou limite do GitHub. Os detalhes dos dois alertas
moderados da base ficaram indisponíveis para a integração.

A revisão independente deste ajuste identificou um comentário antigo sobre a versão e uma incorreção
gramatical no estado, ambos corrigidos. Os 42 testes de versão, rodadas, estado, governança e transcrição
passaram. A regressão com `python -m unittest discover -s tests -t . -v` encontrou 3.878 testes,
3.845 aprovados e 33 pulados (27 gráficos sem tela e seis de plataforma), sem falhas.
Para conferir, digite `versao` no QUANTUM e compare com os três campos de versão no estado do projeto.
O prompt da 002 substitui a orientação de auditoria geral da passagem inicial.

## Entrega inicial

Agora dá para procurar uma função pelo que ela faz. Na janela, escolha **Mais → Encontrar um comando…** e escreva **som**.
No terminal, digite `ajuda buscar som`. O QUANTUM mostra `audio [explicar]` e indica **Meu PC → Conferir o som**.
A busca consulta o catálogo no computador. Não inicia diagnóstico, conversa, gravação de histórico ou envio à IA.

## Objetivo e critérios

Flavio pediu rodadas maiores, alternadas, com avaliação do conjunto e passagem pronta para o próximo agente.
A primeira prioridade de código disponível era a organização dos comandos (5a e 5b). A tarefa 1 exige o PC.
O pacote reúne a mudança de processo, a separação dos comandos da conversa e uma melhoria de uso baseada no mesmo catálogo.

- **Base conferida** em `origin/main`, commit `431d050fecb0a47a756185f2d3661cecf08f1923`, PR 35.
  Ramo `codex/rodada-001-comandos`. O identificador final fica no PR e na entrega do chat. A versão instalada
  não mudou. A integração da 001 mantém a nova numeração.
- **Configuração pedida** de modelo mais capaz disponível e esforço máximo. Execução pelo Codex, sem acesso
  ao seletor de esforço desta sessão. Nenhum modelo do QUANTUM foi acionado.
- **Estimativa anterior** de 65% a 85% para a reorganização sem regressão, impacto alto na manutenção e
  na habilidade 10 (autorização). Julgamento baseado em dois precedentes, a porta de ação e os menus.
- **Critério** de manter as transcrições, o freio, as confirmações e a distinção entre texto de conversa e
  comando. Cobrir os 62 itens na ajuda, provar que a busca não executa o assunto e verificar a passagem para o Claude.

## Auditoria por componente

| Área | Evidência e resultado | Limites |
|---|---|---|
| Estado e instruções | A retomada apontava para 22/12, com integração ainda pendente. Os commits `d4aca58` e `c779124` já pertencem à base. Os guias divergiam sobre quem podia programar e o tamanho da entrega. Estado e regras alinhados. | Reconfirmar o Git em cada rodada. |
| Núcleo e janela | Antes de chegar às propostas de linguagem natural, `_processar` tinha 358 linhas. Agora são 25, com o tratamento separado em `_despachar_comando` e funções próprias. A seleção passou para tabelas e funções identificáveis. A ajuda cobre todos os itens, inclusive quatro que ficam fora dos menus. | O caminho do modelo continua em `main.py` (5c). Não foi medido tempo no notebook. |
| Privacidade e memória | Reproduzida a passagem de uma busca de experiências vazia para a conversa. A correção encerra o pedido localmente. Ajuda e versão agora também terminam antes da coleta opcional da TEIA. | Nenhum conteúdo real do usuário, provedor remoto ou medição de qualidade. |
| Portão e guardião | Testes de autorização, transcrições, janela, freio e recusas. Os módulos de autorização e do guardião e as transcrições ficaram intactos. | O isolamento do Windows e os dispositivos reais não são reproduzidos no Linux. A digital segue fora da versão de PC. |
| TEIA | 505 testes com os motores C. Pesquisa até a v134 na base. O antigo conflito do nome de arquivo da auditoria 134 já tinha sido resolvido em `6e19f4d`. | Nenhuma nova versão, coleta, treinamento ou validação de qualidade. |
| Universidade | 226 testes no Node e Chromium, inclusive acessibilidade, navegação, modo offline e cópias. Reconstrução reproduzível. Espelho sem divergência, com 71 arquivos pendentes de publicação. | Os testes automáticos não substituem TalkBack e uso em aparelho real. |
| Exportação e ponte | Cópia de teste com 129 arquivos antes da reconstrução e nenhuma ocorrência na barreira de vazamento. Ponte com 82 testes e serviços simulados. | O teste usou os dois arquivos exclusivos da fonte pública na revisão registrada `baaf598`. Não comparou a publicação mais recente, nem fez implantação ou sincronização real. |
| Android | Inspeção do manifesto e do build. Compilação de seis classes Java independentes do Android. Onze verificações locais de interpretação, privacidade, endereço da ponte, descarte da tela e limite da conversa. | JDK 21 usando `-source 17 -target 17`, sem a biblioteca de sistema específica do Java 17. Faltaram Gradle e SDK 35 para JUnit, Robolectric, lint e APK. |
| Dependências e entrega | As 17 versões Python instaladas coincidem com o arquivo de versões fixadas. GitHub privado confirmado. O envio da base não tem execução de CI registrada. | Conferência local das versões e do inventário `docs/dependencias.md`. Sem consulta externa de novas falhas. A ressalva documentada sobre Pillow e a versão de Python do PC continua para revisão. |

### Achados e tratamento

| Gravidade | Evidência | Tratamento |
|---|---|---|
| Média | Em `main.py`, `buscar experiencia ???` perdia o argumento ao retirar a pontuação e podia entrar na conversa. A reprodução usou uma interrupção simulada na entrada do fluxo conversacional. | O menu pede palavras, o terminal mostra o uso e nenhuma consulta vazia prossegue. Não foi observado envio real. |
| Média | O estado antigo orientava a confirmar outra revisão do projeto. | Substituídas as instruções antigas pela base conferida e pela passagem versionada. Mantido o histórico no Git. |
| Média | A indicação interna de `agir <objetivo>` no menu confundia a captura para ação única com a tarefa em vários passos. | Texto corrigido e teste de regressão na ajuda. |
| Média | A próxima rodada poderia começar sem a primeira passagem se a 001 ainda estivesse em revisão. | O novo ramo deve partir do commit conferido da rodada pendente e declarar a dependência. A integração continua sujeita às regras do projeto. |
| Baixa | Pontuação separada por espaços tinha tratamento diferente na janela e no terminal. | Os dois exigem pelo menos um caractere de palavra para a busca de experiências. |

O revisor independente do Codex examinou as alterações de código e de processo por leitura, em uma rodada.
Apontou os dois últimos médios e o baixo. Não apontou crítico ou alto no material examinado. Os três pontos
foram tratados sem segunda rodada de revisão. O revisor não examinou o fechamento documental, não executou
testes e não substitui a conferência específica de governança pelo Claude Opus antes da integração.

## Alterações e arquivos

- [Regra comum](../../regras/rodadas.md), `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `PROJETO.md`,
  `.claude/commands/proxima.md`, `docs/entregas.md` e as regras de ambiente, fluxo e governança.
  Cada responsável audita, implementa, testa e prepara os dois arquivos para o próximo. Nenhum chat é iniciado por conta própria.
- `main.py` extrai os comandos locais, as formas exatas, os argumentos, os ajustes e as consultas protegidas.
  Solicitações por linguagem natural e planos continuam com suas próprias permissões. Uma recusa encerra o comando.
- `comandos.py`, `botoes_janela.py` e `janela.py` usam o catálogo e os nomes reais dos menus. A busca considera
  o início das palavras, os títulos e as descrições, com ou sem acentos. Aceita até 120 caracteres. Na busca pelo menu,
  **sair** é assunto de ajuda e **parar** continua acionando o freio. Para procurar esse botão, escreva **freio**.
- `ARQUITETURA.md`, `BACKLOG.md`, `HISTORICO.md` e os dois arquivos de `docs/estado/` registram a entrega.
  O detalhe de 5a/5b não constava em `BACKLOG-REFERENCIA.md`.
- `tests/test_comandos_diretos.py` e `tests/test_rodadas.py` acrescentam 14 testes. O manifesto atualiza
  11 hashes existentes e protege quatro arquivos adicionais, a regra de rodadas, o catálogo e os dois testes.
  O mínimo de testes, as regras de auditoria, o verificador e os destinos de gravação permanecem iguais.

## Testes e reprodução

| Verificação | Resultado |
|---|---|
| Base Python em Linux, 3.14.10 | 3.863 descobertos, 33 pulados, nenhuma falha |
| QUANTUM após a atualização | 3.877 descobertos, 3.871 passaram, 6 pulados e nenhuma falha. Inclui os 27 testes gráficos e os 14 novos. |
| Janelas Tk no desktop Linux | 27 de 27 passaram, com perguntas, confirmações, freio e retorno à janela |
| Auditoria do projeto | 1.223 arquivos no escopo definido, 669 em Python. Zero achados e nenhuma regra incompleta de R1 a R5. Os 131 usos específicos da pesquisa TEIA são contados à parte pela regra existente. |
| App, Node 22.24.0 | 226 de 226 passaram. Na primeira execução faltou `axe-core`. O Flavio autorizou instalar a versão 4.14.1 em pasta temporária e a suíte inteira foi repetida. |
| Ponte e TEIA | 82 de 82 e 505 de 505, respectivamente |
| Verificações Java complementares | 11 de 11 passaram em programa temporário, sem executar o aplicativo |

As seis exceções são cinco testes do bloqueio de instância do Windows e um teste de junção de pastas não disponível neste ambiente.
A contagem gráfica é parte do resultado final. O total da base usava terminal sem tela, por isso 27 testes a mais foram pulados ali.

A primeira suíte completa com as mudanças apontou um erro de inspeção do bloco de sugestão de frases (C4).
Durante a restauração, uma execução parcial ainda sem esse bloco acusou sete falhas e um erro. Recoloquei os
tratamentos explícitos de `melhorar frase` e `propor melhorias` dentro de `_despachar_comando`, sem alterar o teste
ou as transcrições. Passaram os 206 testes direcionados e depois a suíte inteira nos casos disponíveis.
A correção é posterior à revisão por leitura.

A auditoria cobre as regras e os cenários indicados. A lista de leitura do auditor limita as extensões verificadas.
O teste da interface web e a inspeção do Android são complementares. Não houve leitura manual linha por linha dos 1.223 arquivos,
teste de produção, nem medição de qualidade de respostas dos modelos.

No ambiente de desenvolvimento com as dependências preparadas, a partir da raiz, use os comandos abaixo.
Os testes usam dados fictícios. Para os motores nativos da TEIA, siga a compilação com GCC e as variáveis
de `.github/workflows/teia.yml`. Os passos completos de exportação estão em `.github/workflows/ci.yml`.

```powershell
python -m unittest discover -s tests -t . -v
python -m unittest tests.test_comandos_diretos tests.test_rodadas tests.test_021_transcricao
python -c "import auditoria_codigo as a; r = a.auditar(); print(r['contagem'], r['incompleto'])"
python universidade/fonte/build_app.py
git diff --exit-code -- universidade/index.html universidade/sw.js universidade/conteudo/ids-publicados.json
python ferramentas/espelho_universidade.py conferir
npm --prefix universidade test
npm --prefix ponte test
git diff --check
```

## Teste no PC e reversão

1. Com a pasta de trabalho limpa e o ramo enviado, rode `git fetch origin` e `git switch codex/rodada-001-comandos`.
   Confira o commit do PR com `git rev-parse --short HEAD`. Use o ambiente virtual já configurado.
2. Abra `python janela.py`. Em **Mais → Encontrar um comando…**, procure **som** e depois **criar nota**.
   Devem aparecer instruções, sem iniciar o diagnóstico ou criar arquivo. Na busca de experiências, tente **???**.
   A janela deve pedir palavras e manter o texto para correção.
3. Feche a janela de teste. Antes de juntar, confira CI e revisão, rode
   `.\ferramentas\verificar-antes-de-juntar.ps1` no ramo e leia o resultado. A frase pessoal vale
   apenas para o commit mostrado pelo verificador. Nunca a reutilize para outro commit.
4. Para voltar à versão anterior enquanto a proposta estiver em revisão, feche a janela e use `git switch main`
   com a pasta limpa. Não há migração de dados, alteração da conta do guardião ou publicação para desfazer.

## Passagem

O pacote está em ramo próprio. A integração depende das verificações de governança, do Windows e da confirmação
do Flavio. Não houve junção na `main`, publicação no App, implantação da ponte ou instalação no PC.
O [prompt da rodada 002](PROMPT-CLAUDE.md) pede uma nova auditoria e prioriza a separação da escolha de modelos,
do plano de reserva e da verificação das respostas (5c), com provas de isolamento entre provedores.
