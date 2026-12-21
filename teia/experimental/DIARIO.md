# Diário experimental

Base validada em Linux no commit `91b046f7fe74b1ef3e47dc7f27d1db3729601aa9`. O checkout tinha 142 arquivos rastreados e estava limpo. A descoberta inicial executou 205 testes, com seis saltos sem C. A execução com os três motores GCC/OpenMP passou nos 205 testes. O trabalho segue num clone local sem remoto.

## v51

Hipótese de que lotes indexados bastam para selecionar evidências locais com custo dependente da vizinhança. As somas de cada rodada leem o mesmo estado anterior. O teste verificou convergência, inibição e orçamento. A fronteira é limitada a 128 nós e o método interrompe quando o orçamento impedir uma rodada completa. A ordenação usa ativação, peso e IDs para desempate. A consulta da v50 permanece disponível. Hubs podem provocar truncamento antes de qualquer seleção útil.

## v52

Alinhamento por pares de entidades em fontes distintas dispensa referências anotadas frase a frase. O teste confirmou que repetição, mesma fonte e contradições não produzem evidência suficiente. As propostas são efêmeras. Nomes de fontes distintos não demonstram independência e o alinhamento admite correlações espúrias.

## v53

Pares recorrentes de atributos positivos geram assinaturas com exemplos e suporte, sem rótulos de classe. O teste recuperou o par comum e excluiu a entidade com conflito. A regra binária perde estruturas de ordem superior. Perfis com mais de 16 atributos são omitidos e sinalizados.

## v54

Equações booleanas fornecidas pelo usuário definem mecanismos determinísticos. A intervenção substitui equações e conserva o contexto exógeno observado. O teste distingue intervenção de reversão causal e rejeita ciclos e observações incompatíveis. A semântica depende do modelo informado. Causas latentes, propagação probabilística e descoberta causal estão fora deste ensaio.

## v55

O refinamento síncrono de papéis de entrada e saída alinha vértices de domínios indicados pelo usuário. Os tipos de relação usados para alinhamento ficam fora das relações propostas. O teste transferiu uma relação ausente e verificou a proteção de uma negativa local. Papéis repetidos levam a abstenção, e estruturas parecidas podem ter mecanismos diferentes.

## v56

O leitor contextual reconhece conectivos discursivos e usa marcas de gênero e número da oração anterior. O teste reconheceu uma correferência negativa e recusou dois casos de ambiguidade. Uma frase rejeitada encerra o contexto. A cobertura depende da gramática da v50 e da presença de marcas explícitas. A extensão é optativa e registra alegações com fonte.

## v57

Uma avaliação pode ser apresentada em resposta breve, explicação detalhada ou estrutura serializável. O teste verifica que o caráter condicional e a estrutura OU sobrevivem à apresentação. A resposta breve omite evidência individual por definição. Geração de paráfrases livres permanece fora da gramática.

## v58

A avaliação identifica lacunas por proposição e reduz por inclusão as combinações de perguntas que poderiam confirmar uma disjunção indeterminada. O teste detectou um ramo refutado e uma rota redundante. As rotas pressupõem respostas favoráveis coerentes e não estimam probabilidade ou custo.

## v59

O ajuste avalia até oito profundidades com F1 de relevância anotada. A seleção usa o treino e a adoção exige ganho na validação, sem perda em nenhum caso. A validação exige sementes distintas por ID, inclusive aliases. O teste observou uma rejeição, uma adoção e a restauração da configuração anterior. O ajuste atua em memória, sem gravar fatos nem modificar código. Sementes distintas podem compartilhar vizinhanças. A reutilização da validação pode levar a sobreajuste.

## v60

A interface experimental reúne semântica, seleção associativa, apresentação e diagnóstico numa mesma fotografia SQLite. O teste abriu um banco da v50, comparou valores proposicionais e exercitou a abstenção. A v60 corrige o diagnóstico de conjunções que contêm uma proposição e sua negação, além de normalizar aliases de alvos no ajuste. O relatório consolidado registra o custo da consulta em escala e os controles negativos dos ensaios semânticos. O caminho esparso abandona o contexto acumulado entre turnos e a classificação global de vizinhanças em troca de menor custo. O ciclo original segue acessível para consultas com esses recursos.
