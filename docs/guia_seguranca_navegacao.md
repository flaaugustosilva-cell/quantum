# Guia curto de segurança para navegar e baixar (T31, Leva 3)

Documento do Flavio. Não governa nada no QUANTUM. Nenhum programa protege contra "qualquer" malware:
estes hábitos reduzem o risco, e o QUANTUM só ajuda a olhar (nunca diz que algo "é seguro").

## Antes de clicar
1. **Mantenha o Windows e o navegador atualizados.** Atualização fecha falhas que o malware usa.
2. **Poucas extensões, só da loja oficial do navegador.** Extensão tem acesso ao que você vê e digita.
3. **Digite o endereço oficial; desconfie de anúncio patrocinado na busca.** Sites falsos pagam para aparecer primeiro.
4. **Desconfie de encurtador (bit.ly...) e de botão "baixe agora".** Você não vê o destino antes de abrir.
   No QUANTUM: `checar link <link>` mostra alertas pelo texto do link (não conhece a reputação do site).

## Antes de abrir um download
5. **Rode `conferir arquivo <nome>`** (o arquivo precisa estar em Downloads). Ele mostra tipo, tamanho e SHA-256, e avisa
   se o nome engana (ex.: `.pdf` que é programa). Compare o SHA-256 com o do site oficial, se houver.
6. **Botão direito no arquivo > (Mostrar mais opções >) Verificar com o Microsoft Defender.** É uma segunda opinião, de graça.
7. **Nunca habilite macro** em documento do Office recebido. Macro é um programa escondido no documento.
8. **Compactado com senha vindo de desconhecido: não abra.** A senha serve para o antivírus não ver o conteúdo.

## Contas
9. **Senha diferente em cada site** (use um gerenciador de senhas) e **verificação em duas etapas** onde houver.
   Assim, uma senha vazada não abre as outras contas.

## Se clicou ou abriu algo estranho
10. **Desconecte da rede** (Wi-Fi ou cabo) para o programa não enviar nem receber mais nada.
11. **Rode a verificação completa** em Segurança do Windows > Proteção contra vírus e ameaças > Opções de verificação. A rápida
    só olha os lugares mais comuns.
12. **Troque as senhas importantes a partir de OUTRO aparelho** (celular, por exemplo): o PC pode estar vigiando o que você digita.
13. Na dúvida, não entregue dados nem pague nada: golpistas dependem da pressa; peça ajuda antes.

## Dependências do QUANTUM (opcional)
- `requirements.txt` fixa as 5 bibliotecas diretas; `requirements-lock.txt` fixa as 5 mais as que elas puxam (17 pacotes no total; lista em `docs/dependencias.md`). Instale com
  `python -m pip install -r requirements-lock.txt`.
- **Dependabot (clique seu, não é código):** no repositório do GitHub, Settings > Advanced Security / Code security (o nome muda; ligue também o gráfico de dependências) > ligar os alertas do
  Dependabot. O GitHub avisa por e-mail se uma versão fixada tiver falha conhecida.
- **Hashes (opcional, exige internet):** `python -m pip hash` calcula o hash de um pacote já baixado; para fixar todos de
  uma vez, num arquivo À PARTE: `pip-compile --generate-hashes --output-file=requirements-hashes.txt requirements.txt` (pacote
  `pip-tools`; instale-o fora do `.venv` do QUANTUM) e depois `pip install --require-hashes -r requirements-hashes.txt`.
  Isso impede que um pacote trocado no caminho seja instalado.
