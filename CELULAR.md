# QUANTUM no Android

Esta versão reúne o núcleo Python e a [Universidade Pessoal](universidade/) no mesmo projeto privado. A base da Universidade é o commit 6113692b3784cb176dac12e6d5217c19a3d7ede4. O PR 12 e a etapa 02.1 seguem separados.

## Estudar

Baixe QUANTUM-Estudos.html na conversa e abra pelo Chrome. O botão Q consulta três unidades, mostra resumos e propõe perguntas. A atividade fica no navegador onde foi feita. Se o visualizador bloquear o armazenamento, registre suas respostas também em um caderno. Evite substituir seus estudos por uma cópia do outro aparelho.

## Programar e conversar com IA

1. Entre no GitHub e [abra o ambiente privado](https://codespaces.new/flaaugustosilva-cell/quantum/tree/universidade-android). Confira o ramo universidade-android e sua cota. Escolha a menor máquina disponível. A criação pode consumir armazenamento e processamento. Se surgir cobrança, pare e confira.
2. Depois da instalação, abra Terminal → Novo terminal. Rode `bash celular.sh`. Na primeira vez o ambiente remoto baixa o modelo Gemma 3 1B. Se o menu estiver escondido, use a versão para computador do navegador.
3. No QUANTUM, digite `usar modelo gemma3:1b`. Comece com uma pergunta curta. A IA roda dentro do ambiente GitHub, sem usar o notebook. O modelo leve pode errar. Recursos que exigem Windows, outros modelos, credenciais ou arquivos locais ficam de fora.
4. Use o editor para mudar o código em um ramo próprio. Faça commit e envie suas mudanças antes de encerrar. Digite `sair` e [pare o Codespace](https://github.com/codespaces). O armazenamento pode continuar contando até a exclusão. Retome o mesmo ambiente para evitar duplicação.

Não publique portas ou chaves. As mensagens do terminal são processadas no ambiente remoto. O botão Q não envia textos ao terminal. Para uma dúvida contextual, escolha você mesmo o trecho a copiar. Evite dados sensíveis.

## Desenvolvimento

Os antigos geradores fonte/build.py e fonte/build_caderno.py continuam no projeto de origem por usarem subprocessos. O caderno já gerado está incluído. A auditoria Python não cobre o comportamento de JavaScript, Bash ou Docker. A interface e o terminal compartilham o projeto, mas ainda não trocam mensagens diretamente.

Com Python no diretório principal, execute `python universidade/portatil.py` para regenerar a página. O pacote é separado do site publicado. Mantenha as mudanças da Universidade dentro de universidade/ e preserve os IDs. Os testes do site ficam em universidade/testes/. O fluxo do antigo repositório em universidade/.github não é executado automaticamente aqui. Valide o ambiente remoto antes de adotar esta versão no dia a dia.
