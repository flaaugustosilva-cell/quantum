"""Menu e respostas por botão da janela do QUANTUM (menos digitação, pedido do Flavio de 26/12/2026).

Módulo puro: só listas e textos, sem Tk, sem rede, sem gravar. A `janela.py` desenha.

- Cada item do menu vira o MESMO comando que o Flavio digitaria: nada ganha poder novo, e o que pede
  autorização continua pedindo no guardião.
- Os botões de resposta valem só para perguntas da conversa. Pergunta do portão nunca passa por aqui.
- `parar` e `tela` já têm botão próprio, e `fila` só funciona no terminal: ficam fora do menu.
"""

import re
import unicodedata
from dataclasses import dataclass


# Tarefa 6. Fichas puras compartilhadas pelo terminal e pela janela.
@dataclass(frozen=True)
class Item:
    nome: str            # o que aparece no menu
    comando: str         # o comando de sempre
    pergunta: str = ""   # o que falta escrever ("" = nada)
    botao: str = ""      # texto do botão que envia ou confirma
    confirmar: str = ""  # aviso que pede um segundo clique ("" = roda direto)


@dataclass(frozen=True)
class Ferramenta:
    """Uma ferramenta que o plano pode pedir.

    `argumentos`: pares (nome, limite de caracteres) obrigatórios.
    `argumentos_opcionais`: pares (nome, limite de caracteres) opcionais.
    `nivel` 1 = roda no computador, sem rede; nível 2 = pode sair do computador. A confirmação é do portão.
    """

    nome: str
    descricao: str
    argumentos: tuple = ()
    argumentos_opcionais: tuple = ()
    nivel: int = 1
    destino: str = ""


@dataclass(frozen=True)
class Ficha:
    """A ordem das fichas é a da ajuda. Menu e planejador têm ordens próprias.

    Uma ação interna pode não ter comando. Uma sequência pode usar várias
    ações. O nível do plano nunca decide o risco nem autoriza execução.
    """
    comando: str = ""
    ajuda: str = ""
    acoes: tuple[tuple[str, str], ...] = ()
    compartilhadas: tuple[str, ...] = ()  # ações já declaradas por outra ficha
    secao: str = ""
    posicao: int = 0
    itens: tuple[Item, ...] = ()
    fora: str = ""
    inicio_legendas: int = 0
    ordem_plano: int = 0
    plano: Ferramenta | None = None


SECOES = ('Pesquisar', 'Notas e arquivos', 'Mexer na tela', 'Meu PC', 'Memória', 'Ajustes', 'Mais')
FICHAS = (
    Ficha(
        'sair',
        'Fecha o QUANTUM.',
        secao='Ajustes', posicao=14, itens=(
            Item('Fechar o QUANTUM', 'sair', '', 'Fechar', 'Fechar o QUANTUM?'),
        ),
    ),
    Ficha(
        'ajuda',
        'Mostra esta lista do que eu entendo.',
        secao='Mais', posicao=1, inicio_legendas=1, itens=(
            Item('Encontrar um comando…', 'ajuda buscar', 'Qual assunto? Exemplo: som. Para buscar Parar, digite freio.', 'Procurar'),
            Item('Ver tudo o que sei fazer', 'ajuda'),
        ),
    ),
    Ficha(
        'versao',
        'Diz qual versão do QUANTUM você está usando.',
        secao='Mais', posicao=3, itens=(
            Item('Ver a versão', 'versao'),
        ),
    ),
    Ficha(
        'status',
        'Mostra qual serviço e qual modelo estou usando agora, e onde ficam seus dados.',
        secao='Ajustes', posicao=13, itens=(
            Item('Como estou funcionando', 'status'),
        ),
        ordem_plano=3, plano=Ferramenta("status", "mostra o provedor e o modelo de IA ativos"),
    ),
    Ficha(
        'provedores',
        'Mostra todos os serviços que posso usar e qual deles está ativo.',
        secao='Mais', posicao=4, itens=(
            Item('Ver as IAs disponíveis', 'provedores'),
        ),
        ordem_plano=4, plano=Ferramenta("provedores", "lista os provedores de IA disponíveis"),
    ),
    Ficha(
        'fatos',
        'Mostra os fatos que guardei sobre você.',
        secao='Memória', posicao=1, itens=(
            Item('O que você sabe sobre mim', 'fatos'),
        ),
        ordem_plano=5, plano=Ferramenta("fatos", "mostra os fatos que o QUANTUM salvou sobre o usuário"),
    ),
    Ficha(
        'pesquisar <consulta>',
        'Pesquisa na web pela consulta informada, só com a sua confirmação (s/n).',
        acoes=(('pesquisar_web', 'leitura_externa'),),
        secao='Pesquisar', posicao=1, itens=(
            Item('Pesquisar na internet…', 'pesquisar', 'O que você quer pesquisar?', 'Pesquisar'),
        ),
        ordem_plano=10, plano=Ferramenta(
            "pesquisar",
            "pesquisa na web; args: consulta",
            (("consulta", 200),),
            nivel=2,
            destino="web",
        ),
    ),
    Ficha(
        'wikipedia <termo>',
        'Pesquisa um termo na Wikipédia, só com a sua confirmação (s/n).',
        acoes=(('consultar_wikipedia', 'leitura_externa'),),
        secao='Pesquisar', posicao=2, itens=(
            Item('Procurar na Wikipédia…', 'wikipedia', 'Qual assunto procurar na Wikipédia?', 'Procurar'),
        ),
        ordem_plano=11, plano=Ferramenta(
            "wikipedia",
            "consulta a Wikipédia em português; args: termo",
            (("termo", 120),),
            nivel=2,
            destino="Wikipédia",
        ),
    ),
    Ficha(
        'artigos <termo>',
        'Pesquisa artigos científicos sobre um termo, só com a sua confirmação (s/n).',
        acoes=(('buscar_artigos', 'leitura_externa'),),
        secao='Pesquisar', posicao=3, itens=(
            Item('Procurar artigos científicos…', 'artigos', 'Artigos sobre qual assunto?', 'Procurar'),
        ),
        ordem_plano=12, plano=Ferramenta(
            "artigos",
            "busca artigos científicos; args: termo",
            (("termo", 120),),
            nivel=2,
            destino="OpenAlex",
        ),
    ),
    Ficha(
        'cve <código>',
        'Consulta um CVE no NVD (ex.: cve CVE-2021-44228), só com a sua confirmação.',
        acoes=(('consultar_cve', 'leitura_externa'),),
        secao='Meu PC', posicao=5, itens=(
            Item('Procurar uma falha de segurança pelo código…', 'cve', 'Qual o código? Exemplo: CVE-2021-44228', 'Procurar'),
        ),
        ordem_plano=14, plano=Ferramenta(
            "cve",
            "consulta uma vulnerabilidade no NVD; args: codigo (CVE-AAAA-NNNN, "
            "tem de estar escrito no pedido)",
            (("codigo", 20),),
            nivel=2,
            destino="NVD",
        ),
    ),
    Ficha(
        'ler <link>',
        'Lê uma página após a autorização necessária.',
        acoes=(('ler_pagina', 'irreversivel_ou_rede'),),
        secao='Pesquisar', posicao=4, itens=(
            Item('Ler uma página…', 'ler', 'Cole o link da página.', 'Ler'),
        ),
        ordem_plano=13, plano=Ferramenta(
            "ler",
            "lê uma página da internet; args: link (tem de estar escrito no pedido)",
            (("link", 500),),
            nivel=2,
            destino="Jina Reader",
        ),
    ),
    Ficha(
        'biblioteca',
        'Lista os arquivos .txt e .md da pasta biblioteca (só leitura, só neste computador).',
        compartilhadas=('ler_biblioteca',),
        acoes=(('listar_biblioteca', 'leitura'),),
        secao='Notas e arquivos', posicao=3, itens=(
            Item('Ver minha biblioteca', 'biblioteca'),
        ),
        ordem_plano=7, plano=Ferramenta(
            "biblioteca",
            "mostra os arquivos da pasta biblioteca ou lê um arquivo; "
            "args: arquivo (opcional, só se pedir para abrir um arquivo específico; sem args para listar)",
            argumentos_opcionais=(("arquivo", 120),),
        ),
    ),
    Ficha(
        'biblioteca <nome> [parte N]',
        'Mostra uma parte do arquivo; depois, analisar usa só o modelo local gemma4:e2b.',
        acoes=(('ler_biblioteca', 'leitura'),),
        secao='Notas e arquivos', posicao=4, itens=(
            Item('Abrir um arquivo da biblioteca…', 'biblioteca', 'Qual o nome do arquivo?', 'Abrir'),
        ),
    ),
    Ficha(
        'biblioteca buscar <palavras>',
        'Procura palavras nos arquivos da biblioteca (só leitura, só neste computador).',
        acoes=(('buscar_biblioteca', 'leitura'),),
        secao='Notas e arquivos', posicao=5, itens=(
            Item('Procurar na biblioteca…', 'biblioteca buscar', 'Quais palavras procurar?', 'Procurar'),
        ),
    ),
    Ficha(
        'analisar',
        'Analisa a última fonte mostrada (Wikipédia, pesquisa ou parte da biblioteca); só no modo local.',
        secao='Pesquisar', posicao=5, itens=(
            Item('Analisar o que acabei de ler', 'analisar'),
        ),
        ordem_plano=15, plano=Ferramenta(
            "analisar",
            "analisa no modelo local a fonte mostrada pelo passo anterior "
            "(só depois de pesquisar, wikipedia ou biblioteca com arquivo, e só no fim)",
        ),
    ),
    Ficha(
        'analisar nuvem',
        'Analisa a última fonte no Ollama Cloud (nuvem), só com a sua confirmação.',
        acoes=(('analisar_nuvem', 'irreversivel_ou_rede'),),
        secao='Pesquisar', posicao=6, itens=(
            Item('Analisar com a IA da internet', 'analisar nuvem'),
        ),
        ordem_plano=16, plano=Ferramenta(
            "analisar_nuvem",
            "analisa no Ollama Cloud a fonte mostrada pelo passo anterior; sem args "
            "(só no fim, depois de pesquisar ou wikipedia, e só se o usuário pedir a nuvem)",
            nivel=2,
            destino="Ollama Cloud",
        ),
    ),
    Ficha(
        'fontes',
        'Lista as pesquisas web guardadas nesta sessão para a síntese (as 3 mais novas).',
        secao='Pesquisar', posicao=7, itens=(
            Item('Ver as pesquisas desta conversa', 'fontes'),
        ),
        ordem_plano=9, plano=Ferramenta(
            "fontes",
            "mostra as pesquisas web guardadas nesta sessão",
        ),
    ),
    Ficha(
        'limpar fontes',
        'Apaga as pesquisas guardadas para a síntese.',
        secao='Pesquisar', posicao=9, itens=(
            Item('Apagar as pesquisas desta conversa', 'limpar fontes', '', 'Apagar', 'Apagar as pesquisas guardadas nesta conversa?'),
        ),
    ),
    Ficha(
        'sintetizar nuvem <números>',
        'Síntese em cenários das pesquisas escolhidas, no Ollama Cloud, só com a sua confirmação.',
        acoes=(('sintetizar_nuvem', 'irreversivel_ou_rede'),),
        secao='Pesquisar', posicao=8, itens=(
            Item('Comparar pesquisas com a IA da internet…', 'sintetizar nuvem', 'Quais números da lista de pesquisas? Exemplo: 1 2', 'Comparar'),
        ),
        ordem_plano=17, plano=Ferramenta(
            "sintetizar",
            "síntese em cenários das pesquisas deste plano, no Ollama Cloud; "
            "sem args (só no fim, depois de 2 ou 3 pesquisar)",
            nivel=2,
            destino="Ollama Cloud",
        ),
    ),
    Ficha(
        'sistema',
        'Mostra como está o seu computador agora (processador, memória, disco e portas abertas).',
        acoes=(('estado_sistema', 'leitura'),),
        secao='Meu PC', posicao=1, itens=(
            Item('Como está o meu computador', 'sistema'),
        ),
        ordem_plano=2, plano=Ferramenta("sistema", "mostra CPU, RAM, disco e processos deste computador"),
    ),
    Ficha(
        'fila',
        'Mostra os pedidos que você mandou do celular (💻 no Q) e faz cada um só com o seu sim.',
        fora='pede o código da conta e só funciona no terminal',
    ),
    Ficha(
        'tela [pergunta]',
        'Captura a tela uma vez, pergunta s/n e só então envia ao modelo de visão pela ponte; descreve e sugere passos, nunca clica nem digita.',
        acoes=(('enviar_captura_tela', 'leitura_externa'),),
        fora='tem botão próprio (Ver a tela)',
    ),
    Ficha(
        'agir janela',
        'Guarda a janela em frente (5 s para clicar nela) como a ÚNICA onde o QUANTUM pode agir.',
        acoes=(('escolher_janela_tela', 'leitura'),),
        secao='Mexer na tela', posicao=1, itens=(
            Item('1. Escolher a janela', 'agir janela'),
        ),
    ),
    Ficha(
        'agir botoes',
        'Lista os nomes dos botões e campos da janela escolhida; só lê, não clica e nada sai do computador.',
        acoes=(('ler_botoes_tela', 'leitura'),),
        secao='Mexer na tela', posicao=4, itens=(
            Item('Ver os botões que reconheço', 'agir botoes'),
        ),
    ),
    Ficha(
        'agir programas',
        'Lista os programas da sua barra de tarefas que o QUANTUM pode abrir ou trazer para a frente; só lê, não abre nada.',
        acoes=(('ler_barra_tela', 'leitura'),),
        secao='Mexer na tela', posicao=7, itens=(
            Item('Ver os programas que posso abrir', 'agir programas'),
        ),
    ),
    Ficha(
        'agir programa <nome>',
        'Abre um programa fixado na barra de tarefas, ou traz para a frente um já aberto, e escolhe a janela dele; cada abertura pede a sua aprovação no guardião; Esc cancela.',
        compartilhadas=('ler_barra_tela',),
        acoes=(('abrir_programa_tela', 'irreversivel_ou_rede'),),
        secao='Mexer na tela', posicao=8, itens=(
            Item('Abrir um programa…', 'agir programa', 'Qual programa da sua barra de tarefas?', 'Abrir'),
        ),
    ),
    Ficha(
        'agir tarefa <objetivo>',
        'Faz uma tarefa inteira na janela escolhida, ou nos programas da barra de tarefas que você citar no pedido: envia os nomes dos botões à IA (s/n), mostra a lista de passos e executa só o que você aprovar; apagar, enviar, salvar e parecidos pedem aprovação separada; Esc para.',
        compartilhadas=('ler_botoes_tela', 'ler_barra_tela', 'abrir_programa_tela'),
        acoes=(('enviar_nomes_tela', 'leitura_externa'), ('tarefa_tela', 'irreversivel_ou_rede')),
        secao='Mexer na tela', posicao=2, itens=(
            Item('2. Pedir uma tarefa…', 'agir tarefa', 'O que devo fazer na janela escolhida?', 'Pedir'),
        ),
    ),
    Ficha(
        'agir ensaio <objetivo>',
        'Igual ao agir tarefa, mas só mostra a lista: nada é feito.',
        compartilhadas=('ler_botoes_tela', 'enviar_nomes_tela'),
        secao='Mexer na tela', posicao=3, itens=(
            Item('Só mostrar os passos, sem fazer…', 'agir ensaio', 'Qual tarefa devo planejar?', 'Mostrar'),
        ),
    ),
    Ficha(
        'agir liberar',
        'Na janela escolhida, aceita listas de até 15 passos e as janelas que ela abrir, até você fechá-la, fechar o QUANTUM ou digitar agir fim.',
        secao='Mexer na tela', posicao=5, itens=(
            Item('Liberar tarefas mais longas nesta janela', 'agir liberar', '', 'Liberar', 'Aceitar listas de até 15 passos nesta janela e nas que ela abrir?'),
        ),
    ),
    Ficha(
        'agir <objetivo>',
        'Volte à janela escolhida em 5 s: captura só ela (s/n para enviar), o modelo propõe UMA ação (clicar, digitar ou tecla) e ela só roda com a frase no guardião; Esc cancela; nada com senha, banco ou compras.',
        compartilhadas=('enviar_captura_tela',),
        acoes=(('capturar_janela_tela', 'leitura'), ('acao_tela', 'irreversivel_ou_rede')),
        fora='Digite para uma ação por vez, com captura da janela. O menu oferece uma tarefa de vários passos com os nomes dos botões.',
    ),
    Ficha(
        'agir fim',
        'Esquece a janela escolhida.',
        secao='Mexer na tela', posicao=6, itens=(
            Item('Esquecer a janela escolhida', 'agir fim'),
        ),
    ),
    Ficha(
        'audio [explicar]',
        "Mostra o diagnóstico de áudio do computador; 'audio explicar' inclui explicação local.",
        acoes=(('estado_audio', 'leitura'),),
        secao='Meu PC', posicao=3, itens=(
            Item('Conferir o som', 'audio'),
        ),
    ),
    Ficha(
        'auditar codigo',
        'Audita o próprio código por regras fixas, sem modelo (só mostra na tela).',
        acoes=(('auditar_codigo', 'leitura'),),
        secao='Mais', posicao=8, itens=(
            Item('Conferir o meu próprio código', 'auditar codigo'),
        ),
        ordem_plano=8, plano=Ferramenta(
            "auditar_codigo",
            "audita as regras de segurança do próprio código do QUANTUM",
        ),
    ),
    Ficha(
        'propor melhorias',
        'Propõe melhorias a partir dos registros de uso (só mostra na tela; o modelo local redige; nada é aplicado).',
        acoes=(('propor_melhorias', 'leitura'),),
        secao='Mais', posicao=9, itens=(
            Item('Sugerir melhorias para mim', 'propor melhorias'),
        ),
    ),
    Ficha(
        'melhorar frase <texto>',
        'O modelo local sugere uma frase mais clara, com o comando certo; só mostra na tela, nada é executado.',
        secao='Mais', posicao=6, itens=(
            Item('Melhorar uma frase…', 'melhorar frase', 'Qual frase?', 'Melhorar'),
        ),
    ),
    Ficha(
        'checar link <link>',
        'Triagem de um link por regras fixas (encurtador, http, programa para baixar…); só olha o texto, não abre nada.',
        acoes=(('triar_link', 'leitura'),),
        secao='Meu PC', posicao=4, itens=(
            Item('Conferir se um link é suspeito…', 'checar link', 'Cole o link. Ele não será aberto.', 'Conferir'),
        ),
    ),
    Ficha(
        'seguranca',
        'Mostra se a proteção do Windows (Defender, firewall, atualizações) parece ligada; só lê configurações, não muda nada.',
        acoes=(('estado_seguranca', 'leitura'),),
        secao='Meu PC', posicao=2, itens=(
            Item('Conferir a proteção do Windows', 'seguranca'),
        ),
    ),
    Ficha(
        'conferir arquivo <nome>',
        'Mostra o SHA-256, o tipo e alertas de disfarce de um arquivo da pasta Downloads; nunca mostra o conteúdo.',
        acoes=(('conferir_arquivo', 'leitura'),),
        secao='Notas e arquivos', posicao=6, itens=(
            Item('Conferir um arquivo baixado…', 'conferir arquivo', 'Qual o nome do arquivo na pasta Downloads?', 'Conferir'),
        ),
    ),
    Ficha(
        'conferir auditoria',
        'Confere se alguém mexeu no registro do guardião; só lê.',
        secao='Mais', posicao=7, itens=(
            Item('Conferir o registro do guardião', 'conferir auditoria'),
        ),
    ),
    Ficha(
        'ensaio fontes',
        'Mostra, com dados fictícios, uma resposta presa à fonte sendo refeita depois de uma correção.',
        secao='Mais', posicao=11, itens=(
            Item('Ver uma resposta se corrigir', 'ensaio fontes'),
        ),
    ),
    Ficha(
        'criar nota <nome>',
        'Cria uma nota nova em notas/ com o texto que você digitar, só com o seu sim; desfazer apaga na mesma sessão (com o guardião isolado, também depois).',
        # T29. Só o núcleo liga esta ficha à ação, fora do planejador.
        secao='Notas e arquivos', posicao=1, itens=(
            Item('Criar uma nota…', 'criar nota', 'Qual o nome da nota?', 'Continuar'),
        ),
    ),
    Ficha(
        'registrar experiencia',
        'Registra uma experiência local.',
        secao='Memória', posicao=3, itens=(
            Item('Registrar uma experiência', 'registrar experiencia'),
        ),
    ),
    Ficha(
        'buscar experiencia <palavras>',
        'Busca experiências locais.',
        secao='Memória', posicao=4, itens=(
            Item('Procurar uma experiência…', 'buscar experiencia', 'Quais palavras procurar?', 'Procurar'),
        ),
        ordem_plano=6, plano=Ferramenta(
            "buscar_experiencia",
            "busca nas experiências locais já registradas; args: termo",
            (("termo", 120),),
        ),
    ),
    Ficha(
        'parar',
        'Aciona o freio: recuso toda ação protegida até você reiniciar o QUANTUM.',
        fora='tem botão próprio',
    ),
    Ficha(
        'desfazer [código]',
        'Lista ou desfaz as alterações feitas nesta sessão (com o guardião isolado, também as de antes), só com a sua confirmação digitada.',
        secao='Notas e arquivos', posicao=2, itens=(
            Item('Ver o que dá para desfazer', 'desfazer'),
        ),
    ),
    Ficha(
        'verificar ligado',
        'Liga a verificação das respostas.',
        secao='Ajustes', posicao=7, itens=(
            Item('Conferir as respostas com outra IA da internet: ligar', 'verificar ligado'),
        ),
    ),
    Ficha(
        'verificar desligado',
        'Desliga a verificação das respostas.',
        secao='Ajustes', posicao=8, itens=(
            Item('Conferir as respostas com outra IA da internet: desligar', 'verificar desligado'),
        ),
    ),
    Ficha(
        'corrigir rota <rápido|inteligente|nuvem>',
        'Registra a rota corrigida da resposta anterior; não muda o modelo.',
        secao='Mais', posicao=10, itens=(
            Item('A última resposta pedia: IA rápida', 'corrigir rota rápido'),
            Item('A última resposta pedia: IA inteligente', 'corrigir rota inteligente'),
            Item('A última resposta pedia: IA da internet', 'corrigir rota nuvem'),
        ),
    ),
    Ficha(
        'casos semelhantes <pergunta>',
        'Busca casos anteriores semelhantes e mostra a rota sugerida pelo modelo local.',
        secao='Memória', posicao=2, itens=(
            Item('Procurar perguntas parecidas…', 'casos semelhantes', 'Parecidas com qual pergunta?', 'Procurar'),
        ),
    ),
    Ficha(
        'gravidade [mapa|calcular|constantes|<abordagem>]',
        'Estudo da gravidade RG × MQ (Habilidade 22): fichas teóricas, lacunas e grandezas de Planck.',
        secao='Mais', posicao=13, itens=(
            Item('Estudo da gravidade', 'gravidade'),
        ),
    ),
    Ficha(
        'pensar ligado',
        'Liga o pensamento do modelo local: as respostas ficam melhores, só que mais lentas.',
        secao='Ajustes', posicao=5, itens=(
            Item('Respostas melhores e mais lentas', 'pensar ligado'),
        ),
    ),
    Ficha(
        'pensar desligado',
        'Desliga o pensamento do modelo local: as respostas ficam mais rápidas.',
        secao='Ajustes', posicao=6, itens=(
            Item('Respostas mais rápidas', 'pensar desligado'),
        ),
    ),
    Ficha(
        'planejar ligado',
        'Liga o planejador: frases sem comando viram um plano de ferramentas (só nesta sessão).',
        secao='Ajustes', posicao=9, itens=(
            Item('Entender pedidos sem comando: ligar', 'planejar ligado'),
        ),
    ),
    Ficha(
        'planejar desligado',
        'Desliga o planejador de pedidos.',
        secao='Ajustes', posicao=10, itens=(
            Item('Entender pedidos sem comando: desligar', 'planejar desligado'),
        ),
    ),
    Ficha(
        'teia ligado',
        'Liga as sugestões da TEIA: digo qual comando entendi numa frase, sem executar nada (só nesta sessão).',
        secao='Ajustes', posicao=11, itens=(
            Item('Sugestões da TEIA: ligar', 'teia ligado'),
        ),
    ),
    Ficha(
        'teia desligado',
        'Desliga as sugestões da TEIA.',
        secao='Ajustes', posicao=12, itens=(
            Item('Sugestões da TEIA: desligar', 'teia desligado'),
        ),
    ),
    Ficha(
        'teia guardar ligado',
        'Passo a guardar neste PC as frases que você digita, para treinar a TEIA.',
        secao='Memória', posicao=6, itens=(
            Item('Guardar minhas frases para a TEIA', 'teia guardar ligado', '', 'Guardar', 'Passar a guardar, só neste PC, as frases que você escrever?'),
        ),
    ),
    Ficha(
        'teia guardar desligado',
        'Paro de guardar suas frases para a TEIA.',
        secao='Memória', posicao=7, itens=(
            Item('Parar de guardar minhas frases', 'teia guardar desligado'),
        ),
    ),
    Ficha(
        'teia pedidos',
        'Mostra quantas frases estão guardadas para a TEIA e as últimas dez.',
        secao='Memória', posicao=5, itens=(
            Item('Ver as frases guardadas para a TEIA', 'teia pedidos'),
        ),
    ),
    Ficha(
        'teia pedidos apagar tudo',
        'Apaga todas as frases guardadas para a TEIA.',
        secao='Memória', posicao=8, itens=(
            Item('Apagar as frases guardadas', 'teia pedidos apagar tudo', '', 'Apagar tudo', 'Apagar todas as frases guardadas para a TEIA? Não dá para desfazer.'),
        ),
    ),
    Ficha(
        'usar local',
        'Passa a usar o modelo local, no seu computador.',
        secao='Ajustes', posicao=1, itens=(
            Item('Usar a IA deste PC', 'usar local'),
        ),
    ),
    Ficha(
        'usar nuvem',
        'Passa a usar o Ollama Cloud (nuvem).',
        secao='Ajustes', posicao=3, itens=(
            Item('Usar a IA da internet (Ollama)', 'usar nuvem', '', 'Usar a internet', 'Suas próximas mensagens vão sair do computador, para o Ollama. Continuar?'),
        ),
    ),
    Ficha(
        'usar groq',
        'Passa a usar o Groq (nuvem).',
        secao='Ajustes', posicao=4, itens=(
            Item('Usar a IA da internet (Groq)', 'usar groq', '', 'Usar a internet', 'Suas próximas mensagens vão sair do computador, para o Groq. Continuar?'),
        ),
    ),
    Ficha(
        'usar automatico',
        'Liga o modo automático (escolhe o modelo sozinho).',
        acoes=(('ligar_modo_automatico', 'irreversivel_ou_rede'),),
        secao='Ajustes', posicao=2, itens=(
            Item('Escolher a IA sozinho', 'usar automatico'),
        ),
    ),
    Ficha(
        'usar modelo <nome>',
        'Escolhe qual modelo local eu uso.',
        secao='Mais', posicao=5, itens=(
            Item('Trocar o modelo da IA deste PC…', 'usar modelo', 'Qual o nome do modelo?', 'Trocar'),
        ),
    ),
    Ficha(
        ordem_plano=1, plano=Ferramenta(
            "calculadora",
            "faz uma conta; args: expressao (só números e + - * / ** e parênteses)",
            (("expressao", 100),),
        ),
    ),
    # Ações internas da conversa, sem comando nem proposta do planejador.
    Ficha(acoes=(('subir_modo_automatico', 'leitura_externa'),)),
    Ficha(acoes=(('plano_b_groq', 'leitura_externa'),)),
    Ficha(acoes=(('plano_b_ollama_nuvem', 'leitura_externa'),)),
    Ficha(acoes=(('verificacao_cruzada_groq', 'leitura_externa'),)),
    Ficha(acoes=(('verificacao_cruzada_ollama_nuvem', 'leitura_externa'),)),
)
FORA_DO_MENU = {f.comando: f.fora for f in FICHAS if f.fora}
MENU = tuple(
    (secao, tuple(item for f in sorted(FICHAS, key=lambda f: f.posicao)
                  if f.secao == secao for item in f.itens))
    for secao in SECOES
)


def _sem_acento(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")


def _ajeitar(comando, texto):
    """(texto no formato que o comando aceita, None) ou (None, o que corrigir).

    Sem isto, uma resposta fora do formato viraria conversa e, com a IA da internet ligada, sairia do PC.
    """
    if comando in ("pesquisar", "wikipedia", "artigos"):
        texto = texto.rstrip("?!. ")
        return (texto, None) if texto else (None, "Escreva o assunto.")
    if comando == "buscar experiencia" and not re.search(r"\w", texto):
        return None, "Escreva as palavras que procura."
    if comando == "criar nota":  # o nome vira nome de arquivo: "Lista de compras" -> "Lista-de-compras"
        nome = re.sub(r"[^A-Za-z0-9_]+", "-", _sem_acento(re.sub(r"\.md$", "", texto, flags=re.I))).strip("-_")
        return (nome, None) if nome else (None, "O nome precisa ter letras ou números.")
    if comando == "sintetizar nuvem":
        numeros = re.findall(r"[0-9]+", texto)
        if not numeros or re.sub(r"[0-9]+|[\s,;.]|\be\b", "", texto) or any(len(n) > 4 for n in numeros):
            return None, "Escreva só os números da lista. Exemplo: 1 2"
        return " ".join(numeros), None
    if comando == "cve":
        achado = re.fullmatch(r"(?:cve)?\W*([0-9]{4})\W+([0-9]{4,})\W*", texto, re.I)
        return (f"CVE-{achado[1]}-{achado[2]}", None) if achado else (None, "Use este formato: CVE-2021-44228")
    if comando in ("ler", "checar link", "usar modelo") and len(texto.split()) != 1:
        return None, "Cole só o link, sem outras palavras." if comando != "usar modelo" else "Escreva só o nome do modelo."
    if comando == "ler" and texto.endswith("?"):
        return None, "Tire o ponto de interrogação do fim do link."
    return texto, None


def montar(item, texto=""):
    """(a linha que o Flavio digitaria para este item, None) ou (None, o que corrigir)."""
    if not item.pergunta:
        return item.comando, None
    # O freio sempre tem prioridade. Na busca de ajuda, "sair" é um assunto.
    especial = palavra_que_vale_sempre(texto)
    if especial == "parar" or (especial == "sair" and item.comando != "ajuda buscar"):
        return especial, None
    texto, corrigir = _ajeitar(item.comando, texto.strip())
    return (None, corrigir) if corrigir else (f"{item.comando} {texto}", None)


def palavra_que_vale_sempre(texto):
    """"parar" ou "sair" se for só isso, mesmo escrito no lugar do que o menu perguntou; senão, None."""
    achado = re.fullmatch(r"(parar|sair)[\s.!]*", texto.strip().casefold())
    return achado[1] if achado else None


CANCELAR = object()  # o botão desiste da pergunta: o núcleo recebe "sem resposta", que já vale não
PROMPT_NOTA = "> "

_SIM_NAO = (("Sim", "sim"), ("Não", "nao"))

# (texto exato da pergunta, texto simples para mostrar, botões). Pergunta que não está aqui fica sem botão.
_RESPOSTAS = (
    ("Continuar mesmo assim? Digite sim: ", "Continuar mesmo assim?", (("Continuar", "sim"), ("Não continuar", "nao"))),
    ("Executar? (s/n): ", "Posso fazer isso?", _SIM_NAO),
    (PROMPT_NOTA, "Escreva a nota. Quando terminar, clique em Salvar nota.",
     (("Salvar nota", "fim"), ("Desistir da nota", CANCELAR))),
    ("Verificada? (sim/não): ", "Essa solução foi conferida?", _SIM_NAO),
    ("Gravar? (sim/não): ", "Gravar esta experiência?", (("Gravar", "sim"), ("Não gravar", "nao"))),
    ("Eficácia (resolveu/parcial/nao_resolveu/nao_verificado): ", "Resolveu o problema?",
     (("Resolveu", "resolveu"), ("Em parte", "parcial"), ("Não resolveu", "nao_resolveu"),
      ("Ainda não sei", "nao_verificado"))),
    ("Origem (flavio/sistema/modelo_local/modelo_nuvem/externo): ", "De onde veio?",
     (("De mim", "flavio"), ("Do sistema", "sistema"), ("Da IA deste PC", "modelo_local"),
      ("Da IA da internet", "modelo_nuvem"), ("De fora", "externo"))),
)
# Perguntas com um número no meio: vale o começo.
_COMECOS = (
    ("Pergunta sobre a fonte (", "O que você quer saber sobre o texto?", (("Só resumir", ""),)),
    ("Pergunta à nuvem sobre a fonte (", "O que você quer saber sobre o texto? Vai à nuvem.", (("Só resumir", ""),)),
    ("Pergunta para a síntese (", "O que você quer comparar? Vai à nuvem.", (("Comparação geral", ""),)),
)
_FALA_LIVRE = "Pergunta sobre a fonte ("  # só a pergunta que fica no computador aceita texto ditado


def respostas(prompt):
    """(texto simples, botões) para uma pergunta da conversa; (None, ()) se ela não é conhecida."""
    for exato, texto, botoes in _RESPOSTAS:
        if prompt == exato:
            return texto, botoes
    for comeco, texto, botoes in _COMECOS:
        if prompt.startswith(comeco):
            return texto, botoes
    return None, ()

# --- Respostas faladas -------------------------------------------------------
# A voz não autoriza: destas perguntas, só o "não" vale falado. O sim continua no botão.
_SIM_SO_NO_BOTAO = frozenset({"Continuar mesmo assim? Digite sim: ", "Executar? (s/n): ", "Verificada? (sim/não): ",
                              "Gravar? (sim/não): "})
_RECUSAS = frozenset({"nao", "nao quero", "nao precisa", "agora nao", "cancelar", "cancela", "cancele", "nao faca"})


def aceita_fala(prompt):
    """A pergunta da conversa pode ser respondida (ou pelo menos recusada) falando? A nota, não: cada linha vira arquivo."""
    return prompt != PROMPT_NOTA and respostas(prompt)[0] is not None


def resposta_falada(prompt, texto, modo_local):
    """O que mandar ao núcleo pela frase ouvida, `CANCELAR`, ou None se ela não responde a esta pergunta."""
    if not aceita_fala(prompt):
        return None
    simples = _sem_acento(" ".join(texto.split())).casefold().strip(" .,!;:?")
    if simples in _RECUSAS:
        return "nao" if prompt in _SIM_SO_NO_BOTAO else CANCELAR
    if prompt in _SIM_SO_NO_BOTAO:
        return None
    for nome, valor in respostas(prompt)[1]:
        if _sem_acento(nome).casefold() == simples:
            return valor
    if prompt.startswith(_FALA_LIVRE) and modo_local is True:
        return texto  # a pergunta dele sobre o texto, que fica neste computador
    return None


def pergunta_falada(prompt):
    """A pergunta e as opções, do jeito de dizer em voz alta."""
    texto, botoes = respostas(prompt)
    if texto is None or prompt == PROMPT_NOTA:
        return "Tenho uma pergunta para você na tela."
    if prompt in _SIM_SO_NO_BOTAO:
        return f"{texto} Para dizer sim, use o botão na tela. Para não, pode falar."
    nomes = [nome for nome, _ in botoes]
    return texto + (f" Pode dizer: {', '.join(nomes)}." if nomes else "")


# --- Rodada 004: menos teclado e mouse ---------------------------------------
# Sugestões são itens do próprio menu. Escolher uma é igual a clicar no menu: o aviso de segundo clique e o
# pedido no guardião continuam. Nada é executado enquanto se digita.
MAX_SUGESTOES = 4
_ITEM_POR_NOME = {item.nome: item for _, itens in MENU for item in itens}
ATALHOS = ("Pesquisar na internet…", "Como está o meu computador", "Criar uma nota…", "Ver tudo o que sei fazer")
# O que costuma vir depois de cada comando.
PROXIMOS = {
    "pesquisar": ("Analisar o que acabei de ler", "Ver as pesquisas desta conversa", "Pesquisar na internet…"),
    "wikipedia": ("Analisar o que acabei de ler", "Procurar artigos científicos…", "Procurar na Wikipédia…"),
    "artigos": ("Procurar artigos científicos…", "Procurar na Wikipédia…"),
    "biblioteca": ("Abrir um arquivo da biblioteca…", "Procurar na biblioteca…", "Analisar o que acabei de ler"),
    "sistema": ("Conferir a proteção do Windows", "Conferir o som"),
    "seguranca": ("Como está o meu computador", "Conferir se um link é suspeito…"),
    "criar nota": ("Ver o que dá para desfazer", "Criar uma nota…"),
    "agir janela": ("Ver os botões que reconheço", "Só mostrar os passos, sem fazer…", "Esquecer a janela escolhida"),
}
_VAZIAS = frozenset("a o as os um uma de da do das dos e em no na para por que com meu minha eu quero ver".split())
# Palavras do dia a dia que não estão no nome do item.
_SINONIMOS = {
    "pc": "computador", "notebook": "computador", "lento": "computador", "memoria": "computador", "ram": "computador",
    "audio": "som", "virus": "protecao", "antivirus": "protecao", "google": "internet", "buscar": "pesquisar",
    "busca": "pesquisar", "anotar": "nota", "anotacao": "nota", "site": "pagina", "ajuda": "tudo",
    "tema": "", "golpe": "suspeito", "paper": "artigos", "nuvem": "internet", "sair": "fechar",
}


def _palavras(texto):
    plano = "".join(c for c in unicodedata.normalize("NFD", str(texto).lower()) if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9]+", plano)


_BUSCA = tuple((item, frozenset(_palavras(item.nome)), frozenset(_palavras(item.comando)))
               for _, itens in MENU for item in itens)


def sugerir(texto, limite=MAX_SUGESTOES):
    """Itens do menu que combinam com o que está escrito, do melhor para o pior. Só compara palavras.

    Todas as palavras precisam combinar (a última pode estar pela metade). Frase longa é conversa: sem sugestão."""
    palavras = [p for p in _palavras(texto) if p not in _VAZIAS]
    if not palavras or len(palavras) > 4 or len(palavras[-1]) < 2:
        return ()
    achados = []
    for ordem, (item, nome, comando) in enumerate(_BUSCA):
        pontos = 0
        for palavra in palavras:
            if palavra in nome or palavra in comando:
                pontos += 3
            elif _SINONIMOS.get(palavra) and _SINONIMOS[palavra] in nome:
                pontos += 2
            elif any(p.startswith(palavra) for p in nome | comando):
                pontos += 1
            else:
                break
        else:
            achados.append((-pontos, ordem, item))
    achados.sort(key=lambda a: a[:2])
    return tuple(item for _, _, item in achados[:limite])


def proximos(ultimo_pedido=""):
    """Com o campo vazio: o que costuma vir depois do último pedido, ou os atalhos."""
    pedido = " ".join(_palavras(ultimo_pedido))
    chave = next((c for c in sorted(PROXIMOS, key=len, reverse=True)
                  if pedido == c or pedido.startswith(c + " ")), None)
    return tuple(_ITEM_POR_NOME[nome] for nome in (PROXIMOS[chave] if chave else ATALHOS))
