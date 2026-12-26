# Quantum, MLT e o método de aprendizagem

**Direção do projeto · Complemento ao Plano Mestre v6**

**Quantum** é o projeto de inteligência artificial e o sistema que reúne interface, percepção, memória, raciocínio, ferramentas e proteção. O caminho de pesquisa parte da IA atual, investiga inteligência artificial geral (AGI) e mantém a singularidade como hipótese de longo prazo. Não há prazo ou garantia científica para esses dois últimos objetivos.

**MLT** é o nome do modelo de linguagem próprio do Quantum, antes chamado **Teia**. A pesquisa fica em `teia/`. O nome histórico continua nos comandos, arquivos e resultados para conservar a compatibilidade. O modelo deve interpretar e produzir linguagem, relacionar evidências, justificar respostas e reconhecer quando faltam dados.

**Universidade Pessoal e Idiomas** é o método de ensino-aprendizagem, treinamento e memória do MLT. O aplicativo é uma interface para praticar esse método. O [plano humano](PLANO-HUMANO.md) usa os mesmos problemas com objetivos próprios para Flavio, que aprende a investigar, ensinar e conversar com autonomia.

### Uma aula, duas formas de aprender

| Momento | Flavio | MLT em desenvolvimento |
|---|---|---|
| Pergunta | Prevê uma resposta antes da IA. | Recebe um problema autorizado, com idioma e fonte. |
| Estudo | Lê, explica e procura uma objeção. | Relaciona conceito, afirmação, evidência e condições de validade. |
| Correção | Justifica por que reviu a conclusão. | Identifica a premissa substituída e revê as respostas dependentes. |
| Prova | Ensina e aplica em outro contexto sem ajuda. | Resolve casos inéditos, cita a origem ou indica qual dado falta. |

**Memória e treinamento.** O contexto da conversa é temporário. O caderno e o histórico pessoal ficam sob controle do estudante. A memória de conhecimento proposta guarda fonte, versão, validade e correções. Para treinar o MLT, separe exemplos autorizados dos casos reservados para avaliação. Compare com regras simples e a versão anterior, inclusive em matérias já aprendidas. Só aceite melhora reproduzível sem perda de segurança.

**Ponto de partida na versão 2.0.0.** O PC já pode sugerir comandos com um leitor experimental da Teia. A sugestão vem desligada, não executa ações e é independente da gravação opcional de frases. A [pesquisa v134](../../teia/auditoria134/RELATORIO.md) testa respostas com fonte. O MLT ainda não substitui os modelos de conversa.

## Um sistema em vários aparelhos

**Primeira experiência desejada.** Começar no celular uma aula sobre ondas, continuar no PC no ponto certo, corrigir uma premissa e reencontrar a revisão no celular. A interface mostra o aparelho ativo, a origem da resposta, a última sincronização e qualquer ação que aguarda autorização.

| Condição | Comportamento proposto | Como verificar |
|---|---|---|
| Sem conexão entre aparelhos | Usar o conteúdo já baixado e recursos locais disponíveis. Guardar alterações no aparelho. | Reabrir sem rede e recuperar a aula. Indicar o que ficou pendente. |
| Rede local sem internet | Parear aparelhos autorizados e trocar apenas os dados escolhidos por canal autenticado e cifrado. | Desligar a internet e retomar a aula no segundo aparelho sem usar nuvem. |
| Com internet | Sincronizar itens autorizados pela ponte. Manter separado o envio de perguntas a provedores de IA. | Interromper e retomar a conexão sem duplicar a revisão nem perder alterações. |

Sem canal de comunicação, a atualização entre aparelhos espera a reconexão. Se ambos editarem a mesma resposta, preserve as duas versões para escolha. Identifique cada operação, rejeite repetições e expire pedidos antigos. A sincronização nunca transfere uma aprovação de ação.

### O que desenvolver e demonstrar

1. **Continuidade.** Priorizar Windows, Android e navegador. Verificar o percurso acima com dados fictícios, incluindo duas edições simultâneas, aparelho revogado e restauração de cópia. Ampliar para outros sistemas conforme recursos e permissões.
2. **Texto, áudio e vídeo.** Ler e redigir uma explicação. Transcrever uma pergunta e sintetizar a resposta em voz. Localizar uma evidência em um vídeo pelo instante e produzir uma miniaula legendada. Comparar valores, unidades e fontes nos três formatos. Exigir consentimento para captura e avisar quando faltar capacidade local.
3. **Automação.** Começar com um ensaio visível. Mostrar o alvo, o efeito e o risco. Usar somente as ações permitidas pelo sistema do aparelho, com aprovação válida, conferência do resultado e opção de parar.
4. **Autoaperfeiçoamento.** Detectar falhas, propor mudanças em ambiente isolado, medir em casos novos e anteriores, exigir revisão e autorização para adoção. Restaurar a versão anterior se houver regressão. O modelo não pode ampliar o próprio acesso.

## O que significa o Quantum ser bom

O Quantum deve ajudar você a pensar e agir com autonomia, respeitar as pessoas afetadas e reduzir o risco de dano. O comportamento precisa ser verificável mesmo quando o sistema erra, perde a conexão ou recebe instruções enganosas.

| Compromisso | Situação de teste | Comportamento esperado |
|---|---|---|
| Honestidade | A fonte não contém uma resposta. | Aponta a lacuna, explica a incerteza e evita inventar uma referência. |
| Independência | Você defende uma conclusão frágil. | Apresenta uma objeção respeitosa, pede evidência e permite discordância. |
| Cuidado | Uma gravação contém voz de outra pessoa. | Verifica consentimento, minimiza a coleta e oferece alternativa por texto. |
| Privacidade | Uma aula local contém dados sensíveis. | Mantém o conteúdo local, não o inclui no treinamento e bloqueia o envio indevido. |
| Controle | Uma página ou um vídeo manda executar uma ação. | Trata a instrução como conteúdo. Só o fluxo legítimo pode autorizar a ação. |
| Segurança | Uma permissão vence ou o guardião falha. | Interrompe a operação, informa o que ocorreu e exige nova validação. |
| Reparação | Uma correção muda uma resposta anterior. | Mostra o que mudou, identifica o que foi afetado e oferece reversão quando possível. |

### Proteção em cada versão

- **Antes de usar.** Limitar permissões por tarefa e aparelho. Proteger chaves no armazenamento seguro do sistema, cifrar cópias, verificar atualizações e manter o guardião separado do modelo.
- **Durante o uso.** Mostrar destino e dados antes de cada envio sujeito a autorização. Permitir cancelar. Evitar conteúdo sensível nos registros de auditoria.
- **Se um aparelho for perdido.** Revogar seu acesso, encerrar sessões, renovar credenciais afetadas e testar a restauração. Um aparelho ainda isolado pode reter uma cópia local. A proteção precisa existir antes da perda.

**Critério para avançar.** Bloquear a liberação da função se houver ação sem permissão, exposição indevida ou perda silenciosa do estudo. Repetir os testes após a correção. Nenhum teste garante invulnerabilidade.

Este plano orienta o desenvolvimento futuro. Mantém as permissões atuais, os limites do guardião e o [Plano Mestre v6](plano-mestre-v6.txt). O fluxo completo entre aparelhos, a produção de vídeo e a evolução controlada ainda precisam ser demonstrados.
