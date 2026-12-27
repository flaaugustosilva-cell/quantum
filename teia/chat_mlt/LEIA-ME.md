# Quantum • Chat experimental MLT 1.0

MLT 1.0 inicia a numeração das distribuições. Os motores mantêm seus identificadores de pesquisa v134 e v133. O diário da edição 0.2 continua no mesmo local.

Extraia o ZIP em uma pasta nova e abra Iniciar-MLT.cmd no Windows com Python 3.10+ e Tkinter. No terminal, rode python -I Quantum-MLT.pyz. Não copie arquivos para a versão 0.1. Os JSON antigos permanecem separados.

## Atualização e reversão

Na cópia privada do Quantum, abra teia/chat_mlt/Iniciar-MLT.cmd ou rode python -I -B teia/chat_mlt na raiz. A cada abertura, o chat lê o catálogo local da cópia atualizada, confere os arquivos e usa a versão aprovada mais recente. O botão v133 volta ao leitor anterior durante a sessão. Marque Comparar versões para ver as duas saídas com suas fontes e tempos. As versões compartilham o diário, mas cada turno preserva sua origem.

A edição portátil inclui o catálogo da data da montagem. Para acompanhar atualizações, use o iniciador da cópia privada depois da integração ou substitua o pacote por uma nova edição. Não há consulta ao GitHub pelo chat. Nenhum código é baixado ou instalado em segundo plano. Use apenas cópias confiáveis. A verificação detecta arquivos inconsistentes, não autentica o programa.

No Windows, Atualizar-MLT.cmd é um utilitário opcional independente. Com Git instalado e acesso privado, ele pede confirmação antes de consultar a main no GitHub, mostra o commit e as versões do catálogo e pede confirmação antes de criar um novo ZIP. Até o chat entrar na main, continue com a edição recebida. A pasta de revisão contém uma cópia Git privada parcial mesmo se você cancelar depois da consulta. Mantenha-a em local privado. Extraia o ZIP em outra pasta e abra teia/chat_mlt/Iniciar-MLT.cmd. O diário permanece no perfil. Para reverter, abra o iniciador antigo. O atualizador não abre código baixado.

## Primeira sessão

1. M01.U01 começa pela diferença entre perceber e interpretar. Pense no que você vê ao pôr do sol. Clique na primeira pergunta e em Perguntar. Compare com Ler aula. O leitor consulta 30 trechos do caderno, sem contexto entre perguntas. Uma ausência de resposta também é um resultado.
2. A coleta começa desligada em cada janela. Para registrar as próximas perguntas, clique em Coleta desligada e confirme a abertura do diário e a coleta. Só ligue em perfil privado. A coleta inclui as duas respostas se comparar versões. Parar interrompe novas gravações, inclusive edições de turnos antigos. Limpar descarta a conversa da tela e para a coleta. Para apagar um registro persistente, use Histórico e treino e Excluir turno.
3. Avalie as respostas e registre uma correção se necessário. Em Histórico e treino, selecione uma pergunta e clique em Revisar pergunta. Reformule sem conteúdo pessoal. Escolha a linha correta da aula e confira a prévia antes de aprovar. O exemplo de treino contém a pergunta revisada e a linha, sem o histórico ou a correção livre.
4. Escreva outra pergunta inédita no campo de revisão e escolha a linha esperada. Clique em Reservar para prova. Exemplo de treino para a linha 21 — “O que é percepção?”. Exemplo didático de prova — “O que é percepção humana?”. Para uma avaliação séria use perguntas independentes, com outras formulações, e guarde casos novos para depois. A verificação de duplicatas não detecta paráfrases.
5. Treinar e testar monta um classificador por vizinho mais próximo. Ele compara conjuntos de palavras, exige semelhança de Jaccard de pelo menos 0,5 e se abstém no empate. Mostra acertos sobre a prova reservada. Com algum acerto você pode ativar a sugestão na sessão. Compare-a com a resposta original. Desative a sugestão para voltar ao resultado puro. Retirar exemplo remove o par e invalida o classificador de treino na próxima consulta. Nenhum peso da Teia é alterado. O treino é local e deve ser refeito após fechar.
6. Exportar treino grava apenas pares aprovados em JSONL. Exportar avaliações mostra uma prévia de turnos avaliados desta sessão, inclusive quando a coleta está desligada. Nada é transferido automaticamente. Salve somente em uma pasta privada, fora do Git e da nuvem. Remover um registro não apaga cópias exportadas ou pares aprovados separadamente.

## Privacidade

O diário fica em .quantum-mlt/estudo.sqlite3 na pasta do usuário. É um banco local legível, sem criptografia adicional, sujeito às permissões e cópias do sistema. Evite perfis sincronizados ou compartilhados. Não digite dados sensíveis. O filtro pode deixar passar nomes e segredos e recusar frases legítimas. Cada janela controla sua própria coleta. O diário, a aula, os exemplos e as provas têm usos separados. A memória do assistente pessoal fica fora do laboratório.

## Manutenção privada

O chat vive em teia/chat_mlt, separado do processo do assistente e do app público. A aula vem de universidade/fonte/caderno/m01.md na base 431d050. Para nova versão, revisar adaptador, evidências, pesos e catálogo em conjunto, incluir testes e manter a versão anterior. O catálogo desta distribuição cobre v133 e v134. Uma versão experimental nova não é automaticamente aprovada.

Na pasta teia/chat_mlt, rode python test_chat_mlt.py -v para os testes isolados. Para produzir o pacote em uma pasta de saída vazia, execute python com o caminho absoluto de pacote_mlt.py a partir dela. Não publique os fontes nem o ZIP em repositório público.
