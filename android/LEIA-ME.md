# QUANTUM no Android

Assistente do celular do Flavio. Java puro, sem biblioteca de terceiros. Desenho, permissões e decisões:
`docs/quantum_android.md`.

- `Interprete.java`: frase vira pedido, por regras fixas e sem internet.
- `Aparelho.java`: monta e executa a ação. Só executa depois do toque em "Fazer".
- `Ponte.java`: único arquivo que usa a rede. Fala só com a ponte privada (`ponte/worker.js`, protocolo `qp/1`).
- `ServicoSessao.java` e `TextoDaTela.java`: recebem o texto da tela quando o assistente é chamado; só na memória.
- `Notificacoes.java` e `Aviso.java`: leem as notificações abertas, só quando pedido; só na memória.
- `Protocolo.java`, `Privacidade.java`, `Conversa.java`: partes puras, cobertas pelos testes.

Gerar e testar (precisa do Android SDK 35 e do Java 17 ou mais novo):

    gradle testDebugUnitTest lintDebug assembleRelease

A chave de assinatura do instalador nunca vai para o Git.
