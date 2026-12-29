# QUANTUM no Android

Assistente do celular do Flavio. Java puro. Bibliotecas de terceiros, só para reconhecer no aparelho a chamada "Quantum": onnxruntime (MIT), Vosk (Apache-2.0) e a
JNA que o Vosk usa (Apache-2.0). O detector fica em `recursos/voz/`: duas redes prontas do Google (speech_embedding, pelo openWakeWord
0.5.1, Apache-2.0) e uma treinada pela conversa do PC com vozes Kokoro (Apache-2.0), Piper cadu e jeff (CC0) e edresson (CC BY 4.0), e
fala do FLEURS (CC BY 4.0). O modelo que confere a chamada (vosk-model-small-pt-0.3, Apache-2.0) é baixado e conferido por
`preparar-voz.sh`: rode antes de compilar. Desenho, permissões e decisões:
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

## Permissões antes de testar a versão 0.30

Você pode usar Estudar e os recursos locais básicos sem liberar microfone, agenda,
acessibilidade ou leitura de notificações. O app solicita os acessos conforme a função usada.

| Permissão ou acesso | Por que existe e quando usar |
|---|---|
| Internet | O Android concede ao instalar. A Universidade busca a versão web, o atualizador consulta a página e os recursos de IA e autorização usam a ponte quando configurados. |
| Alarme do sistema | O Android concede SET_ALARM ao instalar. Só entra em uso ao criar um alarme pelo app de relógio. |
| Notificações próprias | Opcional. Pedido ao usar lembretes, chamada por voz ou vigia do PC. Sem ele, os avisos e os recursos que exigem aviso fixo ficam indisponíveis. |
| Alarme exato | Lembretes na hora marcada. Android 12/12L usa acesso especial SCHEDULE_EXACT_ALARM. A partir do 13, o manifesto declara USE_EXACT_ALARM, concedido pelo sistema. |
| Reinicialização do aparelho | Concedido pelo Android. Remarca lembretes existentes e religa a vigia do PC se ela tiver sido habilitada. |
| Agenda | Opcional e só de leitura. O pedido aparece ao consultar a agenda. |
| Microfone | Opcional. Pedido ao iniciar conversa por voz ou ativar a chamada por voz. O reconhecedor do aparelho pode processar o som fora do celular. |
| Serviço em primeiro plano, microfone e uso especial | Permissões técnicas do Android para a chamada por voz e a vigia do PC, com aviso fixo. Dependem de você ligar o recurso correspondente. |
| Biometria | Permissão técnica. Usa a tela do sistema ao aprovar pedido do PC. O app recebe o resultado, sem receber a digital. |
| Acesso às notificações de outros apps | Opcional, nas configurações. Permite ler notificações e oferecer resposta, conforme a função que você usar. É diferente de receber avisos próprios. |
| Acessibilidade | Opcional, nas configurações. Permite ler telas e agir nos apps que você liberar. Use apenas se precisar desse recurso. |
| Assistente digital padrão | Opcional nas configurações. Permite chamar o QUANTUM como assistente do aparelho. |
| Permitir desta fonte | Opcional, para instalar atualização pelo próprio app. Abra Mais → Ajustes → Procurar atualização, toque em Atualizar e confirme na tela do Android. |

A atualização substitui o mesmo pacote e preserva os dados do app quando o APK tem a
mesma assinatura e um código de versão maior. Adiar ou sair mantém a versão instalada.
Uma assinatura diferente exige uma decisão de migração. Preserve a instalação atual até
a confirmação de quem vai assinar as próximas versões.
