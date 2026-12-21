# Portões de avanço
**Técnico obrigatório:** árvore base preservada; nenhum merge, push forçado ou alterações a main; interfaces anteriores continuam disponíveis; suíte completa não pode regredir (na v66 foram 244 testes nativos, 238 aprovados + 6 skips no modo puro; utilize a versão concluída mais recente como referência). Rodar ambas as modalidades quando ferramentas estiverem disponíveis; qualquer skip novo ou ambiente indisponível deve ser explicado, não contado como aprovação. Testar limites de memória, determinismo e invariantes relevantes. Não introduzir efeitos externos, vazamento de segredos ou promoção de inferências a fatos.

**Científico:** protocolo e baseline anteriores ao candidato; logs, dimensões, dados brutos e comandos reproduzíveis; controles e números de todas as políticas. Resultados negativos são publicáveis como experimento se passam no portão técnico e permanecem isolados/opt-in, não como melhoria ou novo padrão. Só promover o caminho experimental dentro da API experimental quando os critérios pré-registrados forem satisfeitos e os custos/qualidade comparados. Se não houver evidência suficiente, rotular inconclusivo, preservar o caminho anterior e documentar a próxima pergunta.

**Operacional:** em cada fase confirmar SHA remoto e checkpoint; avançar só com commit fast-forward e comparação contra o SHA esperado. Não force push. Não publicar código que falha nos testes; guarde apenas protocolo/diagnóstico de bloqueio e mantenha a versão funcional anterior. O checkpoint registra a versão concluída, candidata, fase, resultado técnico/científico, SHA base, candidatos/artefatos e bloqueios; atualizar atomicamente com evidências. Não multiplicar tentativas para fabricar uma melhora. Se mudar o head por outro agente, parar, reler e reconciliar antes de escrever; se a divergência não for segura, pedir decisão.

## Reprodução da base v65
```sh
python -B -S -m unittest discover -q
mkdir -p build
for v in 260 270 450; do gcc -O3 -fopenmp -shared -fPIC "paralelo$v.c" -o "build/paralelo$v.so"; done
TEIA_NATIVE="$PWD/build/paralelo260.so" TEIA_NATIVE27="$PWD/build/paralelo270.so" TEIA29_LIB="$PWD/build/paralelo270.so" TEIA_NATIVE45="$PWD/build/paralelo450.so" python -B -S -m unittest discover -q
```
Se não houver checkout Git, obtenha a árvore do SHA remoto pela conexão GitHub; materialize os fontes e fixtures necessários num diretório descartável, conferindo o hash Git de cada blob antes dos testes. Arquivos UTF-8 podem ser obtidos por caminho/ref; compare `SHA1(b"blob "+str(len(bytes)).encode()+b"\\0"+bytes)`. Não declarar a reprodução de uma árvore inteira se foi verificado apenas o subconjunto de fontes. Use dados grandes somente quando necessários; reconstrua com scripts e verifique hashes quando reproduzíveis. Se não houver execução de código ou acesso ao repositório, não publique uma versão não testada.
