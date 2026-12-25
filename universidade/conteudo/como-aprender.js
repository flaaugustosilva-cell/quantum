// Universidade Pessoal — "Como aprender melhor" e as perguntas do aquecimento (25/12/2026).
// Pesquisa, limites e fontes completas: docs/universidade/pesquisa-ensino-2026-12-25.md.
// UP_AQUECIMENTO: perguntas das aulas que se entendem sozinhas, sem o texto em volta. Chave = unidade; valor = ids da etapa de aula.
window.UP_AQUECIMENTO = {
  'M01.U01': ['i1', 'i3', 'i4'],
  'M01.U02': ['i1', 'i2', 'i5', 'i6'],
  'M01.U03': ['i1', 'i2', 'i3', 'i4', 'i5', 'i6'],
  'M01.U04': ['i1', 'i2', 'i3', 'i4', 'i6'],
  'M01.U05': ['i1', 'i2', 'i4', 'i5', 'i6'],
  'M01.U06': ['i1', 'i2', 'i3', 'i6'],
  'M01.U07': ['i3', 'i4', 'i5', 'i6'],
};
window.UP_COMO_APRENDER = {
  dicas: [
    { titulo: 'Tente lembrar antes de olhar', texto: 'Feche a aula e diga o que ficou. Isso ajuda mais do que reler. Nas escolas, o ganho apareceu com fatos. Com ideias mais difíceis, ainda não está claro.', fontes: ['salas'] },
    { titulo: 'Volte outro dia', texto: 'Estudar um pouco em dias diferentes costuma durar mais do que estudar tudo de uma vez. Com palavras de outra língua, esse é um dos resultados mais firmes.', fontes: ['espaco', 'palavras'] },
    { titulo: 'Misture assuntos parecidos', texto: 'Alternar temas obriga você a notar a diferença entre eles. Parece mais difícil na hora. Há poucos estudos em sala de aula.', fontes: ['salas'] },
    { titulo: 'Ouça para distinguir sons', texto: 'Treinar o ouvido, com resposta na hora, melhora a percepção dos sons e dos tons. Várias vozes podem ajudar um pouco mais que uma, mas isso ainda se discute.', fontes: ['vozes'] },
    { titulo: 'Durma e faça pausas', texto: 'Uma noite de sono ajudou a guardar pares de palavras. Uma pausa curta e calma depois do estudo teve efeito pequeno em jovens e adultos.', fontes: ['sono', 'pausa'] },
    { titulo: 'O cérebro muda com a prática', texto: 'Aprender muda conexões no cérebro. Isso se chama neuroplasticidade. Mas os exames não medem quanto você aprendeu. Num estudo, pessoas aprenderam palavras sem mudança visível na forma do cérebro.', fontes: ['cerebro'] },
    { titulo: 'Use a IA para entender', texto: 'Num estudo recente, ainda sem revisão de outros cientistas, a vantagem ficou com quem pediu explicações. Quem pediu o texto pronto não manteve o ganho. Tente primeiro, pergunte depois.', fontes: ['ia'] },
  ],
  fontes: {
    salas: { nome: 'Ruitenburg e colegas, 2026: 53 estudos em escolas', link: 'https://doi.org/10.1007/s10648-026-10225-5' },
    espaco: { nome: 'Kim e Webb, 2022: 48 experimentos de línguas', link: 'https://eld.bl.uk/catalog/100152978253_0x000001' },
    palavras: { nome: 'Kim e Webb, 2026: 150 universitários', link: 'https://www.researchgate.net/publication/419043042' },
    vozes: { nome: 'Uchihara e colegas, 2025: 79 estudos de escuta', link: 'https://doi.org/10.1017/S0272263125100879' },
    sono: { nome: 'Guttesen e colegas, 2025: sono e pares de palavras', link: 'https://eprints.whiterose.ac.uk/id/eprint/229001/' },
    pausa: { nome: 'Parra, Zhang e Radvansky, 2026: 51 estudos de pausa', link: 'https://pmc.ncbi.nlm.nih.gov/articles/PMC12808189/' },
    cerebro: { nome: 'Alghamdi, 2026: 14 estudos de língua e cérebro', link: 'https://www.frontiersin.org/journals/human-neuroscience/articles/10.3389/fnhum.2026.1824559/full' },
    ia: { nome: 'Contractor e Reyes, 2026: 211 universitários, preprint', link: 'https://arxiv.org/abs/2607.08849' },
  },
};
