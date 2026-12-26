# QUANTUM no Android

Assistente do celular do Flavio. Java puro. Uma só biblioteca de terceiros, para reconhecer no aparelho a palavra que chama o QUANTUM: sherpa-onnx (Apache-2.0),
baixada e conferida por `preparar-voz.sh` antes de compilar (não vai ao Git). Desenho, permissões e decisões:
`docs/quantum_android.md`.

- `Interprete.java`: frase vira pedido, por regras fixas e sem internet.
- `Aparelho.java`: monta e executa a ação. Só executa depois do toque em "Fazer".
- `Ponte.java`: fala só com a ponte privada (`ponte/worker.js`, protocolo `qp/1`).
- `Atualizador.java`: busca, confere e instala a versão nova. Os dois são os únicos arquivos que usam a rede.
- `ServicoSessao.java` e `TextoDaTela.java`: recebem o texto da tela quando o assistente é chamado; só na memória.
- `Notificacoes.java` e `Aviso.java`: leem as notificações abertas, só quando pedido; só na memória.
- `Mexer.java` e `Mao.java`: tocam e digitam nos apps liberados, um "Fazer" por passo. Regras em `docs/quantum_agir_android.md`.
- `SemBarra.java`: pede ao Chrome a Universidade em tela cheia.
- `Protocolo.java`, `Privacidade.java`, `Conversa.java`: partes puras, cobertas pelos testes.

Gerar e testar (precisa do Android SDK 35 e do Java 17 ou mais novo):

    gradle testDebugUnitTest lintDebug assembleRelease

A chave de assinatura do instalador nunca vai para o Git.
