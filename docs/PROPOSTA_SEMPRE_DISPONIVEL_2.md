# Proposta: QUANTUM e guardião prontos ao ligar o PC

Data: 21/12/2026. Estado: **aprovada pelo Flavio em 21/12/2026; parte A feita, parte B no ramo `claude/aviso-guardiao`, não juntada**. Base: `main` `0d75295`, T32 e etapa 02.2.

## Problema
- O QUANTUM abre com o Windows (T32), mas o guardião não. Até ele ser aberto à mão, todo pedido de aprovação é recusado.
- O aviso "o guardião não está aberto" só é escrito na abertura (`main.py:1880`) e fica na tela mesmo depois que ele abre.
- O aviso manda rodar `python iniciar_guardiao.py`. O caminho isolado é `ferramentas\guardiao-isolado.cmd`.
- O canal já é aberto de novo a cada pedido (`PortaGuardiao._conectar`): não é preciso reiniciar o QUANTUM.

## Proposta
| Parte | O que muda | Quem faz |
|---|---|---|
| A | Um atalho para `ferramentas\guardiao-isolado.cmd` na pasta Inicializar. A cada entrada no Windows, aparece o pedido da senha de `quantum-exec` | Flavio, à mão; nenhum código |
| B | A janela mostra "Guardião: aberto" ou "Guardião: fechado". Confere na abertura, quando a janela volta à tela e a cada pedido, nunca por relógio. O aviso passa a indicar o caminho isolado | Código em ramo próprio, com testes |

## Limites
- Não guardar a senha (`runas /savecred`): qualquer programa da conta do Flavio poderia usar a credencial guardada, e o isolamento da 02.3 perderia o sentido.
- O guardião aberto não aprova nada sozinho. Nenhuma delegação nova.
- Continuam valendo as regras da T32: nada roda sozinho, nenhuma porta de rede, só o ramo `main` inicia.
- Fora: observação contínua, voz, ícone na bandeja, tecla global e início do Ollama. Cada um exige desenho próprio.

## Aprovações necessárias
- A: a decisão D1 da etapa 02.2 reserva o início automático do guardião a uma autorização própria do Flavio.
- B: toca arquivos governados (`janela.py`, `main.py`, `porta_guardiao.py`). Exige ramo, revisão independente, hash no manifesto e a frase digitada por ele. Juntar na `main` é decisão à parte.

## Pronto quando
1. Após reiniciar, o pedido de senha aparece e, digitada a senha, o guardião abre.
2. A janela mostra "fechado" antes e "aberto" depois, sem reiniciar o QUANTUM; fechar o guardião volta a mostrar "fechado".
3. Com o guardião fechado, um pedido continua recusado.
4. A suíte inteira passa e a revisão independente não deixa achado crítico ou alto.
