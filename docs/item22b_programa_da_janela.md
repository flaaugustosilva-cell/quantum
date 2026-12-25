# Item 22b — Reconhecer o programa da janela no `agir` (desenho)

Desenho de 22/12/2026, sobre `d4aca58`. Achado M4 da auditoria de marco nº 2.

**Parte 2 autorizada pelo Flavio em 22/12/2026** (cartão "Sim, as duas") e programada no mesmo dia, com D1, D2 e D3 como
recomendadas. Ela amplia a lista fechada do `ctypes` em `auditoria_codigo.py`. **Falta o teste no Windows** (item 3 do
"Pronto quando").

## Parte 1, já feita: títulos

Não precisa do `ctypes` e só recusa mais. O `agir janela` agora recusa também VS Code, Git Bash, Ubuntu, `nome@maquina: ~`,
caminhos de `.exe`/`.cmd`, a janela do guardião, gerenciadores de senha e gov.br. **Limite:** um programa pode mostrar
qualquer título. Um terminal chamado "Notas" ainda passa, e cada ação continua pedindo a frase.

## Parte 2: o programa dono

No `agir janela`, na captura e logo antes de cada ação, o QUANTUM pergunta ao Windows qual programa é o dono da janela.

**Funções novas do `ctypes`, só em `entrada_tela.py`, todas só de leitura:**

| Biblioteca | Função | Para quê |
|---|---|---|
| `user32` | `GetWindowThreadProcessId` | número do processo dono |
| `user32` | `GetClassNameW` | tipo da janela; reconhece o console clássico |
| `kernel32` | `OpenProcess`, só com `PROCESS_QUERY_LIMITED_INFORMATION` (0x1000) | consultar o processo |
| `kernel32` | `QueryFullProcessImageNameW` | caminho do programa |
| `kernel32` | `CloseHandle` | fechar a consulta |

A `kernel32` é nova em `entrada_tela.py`. Um teste confere que o único acesso pedido em `OpenProcess` é 0x1000, que não
permite ler memória, escrever nem encerrar o processo.

**Regras, na ordem:**
1. Não deu para ler o programa: recusa. Isso deve cobrir a janela do guardião, que roda em outra conta, e programas
   abertos como administrador (a confirmar no Windows).
2. Classe `ConsoleWindowClass` ou `CASCADIA_HOSTING_WINDOW_CLASS`: recusa. No console clássico, o processo informado
   pode ser o programa que roda dentro dele, e não o console; por isso a classe é conferida.
3. Nome do programa na lista proibida (terminais, editores com terminal, gerenciadores de senha, `regedit`, `taskmgr`):
   recusa.
4. O programa e o número do processo ficam guardados com a janela. Se mudarem até a ação, recusa.
5. `ApplicationFrameHost.exe` hospeda aplicativos da Loja: vale o título, como hoje.

A lista de títulos continua valendo. O caminho do programa fica no PC: na tela e na auditoria aparecem só o nome do
arquivo e o número do processo, e nada disso vai à nuvem.

**Limites:** o Explorador de Arquivos é aceito, e digitar `cmd` e Enter na barra de endereço dele abre um terminal; a frase de
cada ação é a barreira. A lista de proibidos não cobre todo programa que roda comandos (D2). Os aplicativos de agente
(Claude, Codex) e o menu Iniciar são recusados.

## Decisões

- **D1. Ampliar o `ctypes` com as cinco funções acima?** Recomendo **sim**. Sem isso o título é a única barreira.
- **D2. Lista de proibidos ou lista de permitidos?** Recomendo **proibidos**, com recusa quando não der para ler. Uma lista
  de permitidos é mais segura, mas obriga a liberar cada programa antes de usar. Pode vir depois.
- **D3. Detectar janela "sempre visível" por cima da escolhida?** Recomendo deixar **fora** desta tarefa: exige percorrer
  todas as janelas abertas, com mais funções. O aviso "sem nada por cima" já aparece no `agir`.

## Estimativa

- **Chance: 65% a 80%.** O que mais pode falhar é a regra 1 com programas comuns e os aplicativos da Loja.
- **Impacto: alto**, habilidade 10. Um caso parecido no projeto (P9, `guardiao/dacl.py`), que precisou de uma correção no
  PC. Julgamento calibrado, não estatística.

## Pronto quando

1. Os títulos da auditoria e um terminal com título inocente são recusados nos testes com entrada falsa.
2. A auditoria do código aceita só as cinco funções novas e recusa `ReadProcessMemory`, `TerminateProcess` e outro acesso.
3. No Windows: Bloco de Notas, navegador e Calculadora são aceitos; Prompt, PowerShell, Windows Terminal, VS Code e a janela
   do guardião são recusados, também com `title Notas` no Prompt.
   Digite `agir janela` e, em até 5 segundos, clique na janela a testar.
4. Revisão independente sem achado crítico ou alto em aberto.

Desenho e revisão: Opus alto. Código: Sonnet alto.
