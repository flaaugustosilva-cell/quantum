# Quantum no PC • MLT 1.0

Na janela normal do Quantum, clique em **MLT 1.0**. Use o mesmo campo de mensagem e a tecla Enter. O assistente mantém a conversa anterior fora da área de estudo. Para voltar, esvazie o campo e clique em **Voltar ao assistente**. A troca encerra a sessão de estudo. O diário local da edição anterior continua disponível.

Durante uma tarefa, montagem de comando, captura ou autorização, termine ou cancele a operação antes de mudar de modo. Em estudo, os menus de ação e a captura ficam desabilitados. O botão **Parar** conserva o freio geral e também interrompe a coleta. A pergunta digitada segue somente para o leitor local, mesmo quando o texto coincide com um comando.

## Atualizações

O MLT acompanha o Quantum na atualização do projeto privado. Não execute os iniciadores do antigo pacote portátil. O catálogo local identifica v134 e v133, com comparação opcional. A verificação dos recursos detecta inconsistências. Sem os recursos corretos, a interface informa a indisponibilidade. O MLT não baixa programas nem consulta serviços externos.

## Primeira sessão

1. M01.U01 começa pela diferença entre perceber e interpretar. Pense no que você vê ao pôr do sol. Clique na primeira pergunta e em Perguntar. Compare com Ler aula. O leitor consulta 30 trechos do caderno, sem contexto entre perguntas. Uma ausência de resposta também é um resultado.
2. A coleta começa desligada em cada janela. Para registrar as próximas perguntas, clique em Coleta desligada e confirme a abertura do diário e a coleta. Só ligue em perfil privado. A coleta inclui as duas respostas se comparar versões. Parar interrompe novas gravações, inclusive edições de turnos antigos. Limpar descarta a conversa da tela e para a coleta. Para apagar um registro persistente, use Histórico e treino e Excluir turno.
3. Avalie as respostas e registre uma correção se necessário. Em Histórico e treino, selecione uma pergunta e clique em Revisar pergunta. Reformule sem conteúdo pessoal. Escolha a linha correta da aula e confira a prévia antes de aprovar. O exemplo de treino contém a pergunta revisada e a linha, sem o histórico ou a correção livre.
4. Escreva outra pergunta inédita no campo de revisão e escolha a linha esperada. Clique em Reservar para prova. Exemplo de treino para a linha 21 — “O que é percepção?”. Exemplo didático de prova — “O que é percepção humana?”. Para uma avaliação séria use perguntas independentes, com outras formulações, e guarde casos novos para depois. A verificação de duplicatas não detecta paráfrases.
5. Treinar e testar monta um classificador por vizinho mais próximo. Ele compara conjuntos de palavras, exige semelhança de Jaccard de pelo menos 0,5 e se abstém no empate. Mostra acertos sobre a prova reservada. Com algum acerto você pode ativar a sugestão na sessão. Compare-a com a resposta original. Desative a sugestão para voltar ao resultado puro. Retirar exemplo remove o par e invalida o classificador de treino na próxima consulta. Nenhum peso da Teia é alterado. O treino é local e deve ser refeito após fechar.
6. Exportar treino grava apenas pares aprovados em JSONL. Exportar avaliações mostra uma prévia de turnos avaliados desta sessão, inclusive quando a coleta está desligada. Nada é transferido automaticamente. As cópias são criadas na pasta privada do diário, com nomes exclusivos. Remover um registro não apaga cópias exportadas ou pares aprovados separadamente.

## Privacidade

O diário fica em .quantum-mlt/estudo.sqlite3 na pasta do usuário. É um banco local legível, sem criptografia adicional, sujeito às permissões e cópias do sistema. Evite perfis sincronizados ou compartilhados. Não digite dados sensíveis. O filtro pode deixar passar nomes e segredos e recusar frases legítimas. Cada janela controla sua própria coleta. O diário, a aula, os exemplos e as provas têm usos separados. A memória do assistente pessoal fica fora do laboratório.

## Manutenção privada

O pacote mlt/ é parte da interface do PC. Os leitores locais correspondem aos arquivos teia1310 a teia1340 da pesquisa, com imports relativos e sem o método de gravação do leitor v131. Os pesos originais são recursos locais de leitura. As 30 passagens vêm da M01.U01 do caderno. Novas versões entram por revisão do código, catálogo e testes, preservando o identificador científico e a versão de distribuição.

Na raiz, use `python -m unittest tests.test_chat_mlt -v` com Tk disponível. A validação de respostas reais no PC continua separada dos testes simulados.
