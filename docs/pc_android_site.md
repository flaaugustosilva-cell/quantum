# Quantum no PC, no Android e no site

Um app só, com três jeitos de abrir. Os três usam o mesmo endereço:
https://flaaugustosilva-cell.github.io/universidade-pessoal-app/

- **Site:** abra o endereço em qualquer navegador.
- **Android:** o app instalado na tela inicial (nada muda).
- **PC (Windows):** abra o endereço no Edge ou no Chrome e clique em **Instalar app**
  (ícone na barra de endereço, ou menu ⋯ > Aplicativos > Instalar este site como aplicativo).
  Ele ganha um ícone no menu Iniciar, abre em janela própria e funciona sem internet.
  Sem instalar, dê dois cliques em `ferramentas/Quantum.cmd`.

Em tela larga (PC), a navegação fica numa barra lateral. No celular, ela continua embaixo.

Os estudos ficam guardados em cada aparelho. Para levar de um para outro, use
**Salvar cópia** num e **Restaurar** no outro.

A janela do núcleo cognitivo (`python janela.py`) continua como modo avançado no PC.

## Um ícone só no PC (22/12/2026)

`powershell -ExecutionPolicy Bypass -File ferramentas\icone-unico.ps1 -Instalar` cria um ícone **QUANTUM** na área de
trabalho e outro no início do Windows. Ele abre o App, o sistema (minimizado) e o guardião, só o que ainda não estiver
aberto; ao entrar no Windows, abre o sistema e o guardião. Os atalhos antigos vão para
`%LOCALAPPDATA%\QUANTUM\atalhos-antigos`, e `-Desfazer` os devolve. Se o App foi instalado pelo Edge ou pelo Chrome, é
esse que abre, porque os estudos ficam guardados naquele navegador.

São três janelas por trás de um ícone. O guardião fica sempre na janela e na conta dele e pede a senha: é isso que
impede outro programa de aprovar uma ação. Pôr a conversa com o sistema do PC dentro da tela do App é a etapa seguinte.
Ela pede desenho próprio, porque hoje o sistema não abre porta de rede nem recebe comandos de página web.

## Atualizações (P3, 20/12/2026)

Não há nada para fazer. Com internet, o app sempre abre a versão mais nova (rede primeiro). A cada publicação, o
app guarda no aparelho o conjunto inteiro da versão nova (`sw.js`, cache `universidade-<versão>`) e só então apaga
o antigo; sem internet, ele usa a última versão completa, nunca uma mistura. Os dados de estudo ficam fora desse
cache e não são tocados pela atualização. Se algo parecer antigo, feche e abra o app uma vez com internet.

## Publicar o App a partir do quantum (27/12/2026)

1. `bash ferramentas/publicar-app.sh preparar` monta, confere e testa, sem enviar nada.
2. `bash ferramentas/publicar-app.sh enviar` faz o mesmo e envia um ramo ao repositório público. Só vale para o que já
   está na `main` do quantum. O ramo já fica visível a todos: mostre antes ao Flavio o que muda. Juntar o PR pede o sim dele.
3. Logo depois de publicado, antes de mudar o App outra vez, `bash ferramentas/publicar-app.sh registrar` atualiza o `ESPELHO.json`; faça o commit no quantum.

Na primeira vez, use `--aceitar-publico=5408c268f7beb3f0c14d1525eec929f439a521d3`: o público recebeu mudanças avulsas em dezembro, já conferidas em 27/12/2026.
Se o público mudar de novo por fora depois disso, confira outra vez antes de usar a opção.
Para voltar atrás, reverta o PR no público: o endereço e os estudos guardados no aparelho continuam os mesmos.
Só volte para uma versão que saiba ler os registros atuais do aparelho.
