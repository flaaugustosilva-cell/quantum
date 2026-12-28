# Junção das duas janelas do PC

**27/12/2026 · QUANTUM 1.3 · ramo `claude/rodada-004-janela-unica` · em revisão. Não instalado e fora da `main`.**

O Flavio autorizou juntar as duas janelas num ramo de trabalho, sem ligar a digital. A união tem a ponta da 004 (`6b1ebcf`) e a versão
instalada (`dc2bf25`, PR 36).

![Janela unida, com um pedido esperando. Dados fictícios](imagens/janela-unida-pedido.png)

[Tema claro](imagens/janela-unida-claro.png).

## O que veio de cada uma

| Da janela única | Da 004 |
|---|---|
| Guardião escondido e autorização no cartão dele | Letra nítida, temas claro e escuro, A− e A+ |
| Faixa do pedido e "Autorizar neste PC" (só chama o cartão) | Janela antes do núcleo |
| Botão Estudar, saudação e abertura limpa | Sugestões e pedidos anteriores |
| Textos simples e ícone que traz a janela de volta | Proposta de pesquisa, Universidade 1.1 e Skills |

`visual_janela.py` entrou em `aparencia.py`. A janela segue o tema do Windows; neste PC, abre escura, como a instalada. Os dois
conferidores ficaram: `conferir-tudo.ps1` testa a pasta aberta e `testar-tudo.ps1`, uma cópia limpa do GitHub. A falha da TEIA no
Python 3.14 sumiu: o ramo instalado já comparava o conteúdo, não os bytes comprimidos.

## A digital está desligada

O código dela veio junto, porque o guardião novo depende dele. Sem o cadastro, que um administrador grava em `C:\QuantumExec`, nenhum
pedido vai ao celular nem à rede. Não cadastrei nada e, por regra, não olhei a pasta de dados do guardião. **O Flavio confirma que nunca
cadastrou.**

## Revisão independente

Subagente Claude Opus, só de leitura: 0 crítico, 0 alto, 2 médios e 7 baixos. Nenhuma trava perdida.

- Médios corrigidos: a prova da menor janela não media o tamanho mínimo real nem os menus; documentos ainda diziam que a junção faltava.
- Baixos corrigidos: seis. O último, já existente na versão instalada, é que o carteiro do celular aceita um cadastro fora da pasta
  isolada. Não autoriza nada. **Corrigir antes de ligar a digital.**
- As correções não tiveram segunda revisão.

## Testes no Windows

| Suíte | Resultado |
|---|---|
| QUANTUM | 4.011 testes, 0 falhas, 10 pulados |
| TEIA | 505 testes, 0 falhas, 6 pulados |
| Universidade | 228 de 228 |
| Ponte | 82 de 82, com serviços simulados |
| Espelho | Sem problemas, 71 arquivos esperando publicação |

A suíte do QUANTUM foi repetida depois das correções da revisão. As outras não mudaram depois da execução.

Não testado: uso com o guardião real, ícone, modelos, celular e rede.

## Antes de instalar

1. Integrar 001 a 004 e depois este ramo, com a frase do Flavio. Ele já contém o PR 36.
2. O ícone só abre o que está na `main`. Até lá, o QUANTUM instalado continua igual.
3. Os arquivos do guardião são os mesmos de `dc2bf25`.
