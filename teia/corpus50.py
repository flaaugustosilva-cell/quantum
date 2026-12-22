"""Corpus sintético fixo: treinamento separado das combinações de avaliação."""
TREINO = [
    ('peixe conta com escamas','peixe possui escamas'),
    ('ave conta com penas','ave possui penas'),
    ('escamas estão presentes em peixe','peixe possui escamas'),
    ('penas estão presentes em ave','ave possui penas'),
    ('pedra carece de vida','pedra não possui vida'),
    ('areia carece de pelos','areia não possui pelos'),
    ('primavera antecede verão','primavera antes de verão'),
    ('outono antecede inverno','outono antes de inverno'),
    ('raiz integra árvore','raiz faz parte de árvore'),
    ('folha integra planta','folha faz parte de planta'),
    ('salmão pertence à categoria peixe','salmão é um tipo de peixe'),
    ('pardal pertence à categoria ave','pardal é um tipo de ave'),
]
FATOS = [
    'gato possui pelos', 'cão possui patas', 'pinguim possui asas',
    'gato não possui asas', 'pinguim não possui voo', 'sol possui luz',
    'abelha possui asas', 'mosca possui asas', 'tartaruga não possui pelos',
    'semente antes de broto', 'broto antes de flor', 'flor antes de fruto',
    'capítulo antes de conclusão', 'introdução antes de capítulo',
    'núcleo faz parte de célula', 'motor faz parte de carro',
    'gato é um tipo de mamífero', 'mamífero é um tipo de animal',
    'pinguim é um tipo de ave', 'ave é um tipo de animal',
]
AVALIACAO = [
    ('gato conta com pelos?', 'Sim.'), ('cão conta com patas?', 'Sim.'),
    ('gato conta com asas?', 'Não.'), ('pinguim conta com voo?', 'Não.'),
    ('luz está presente em sol?', 'fora'), # singular não ensinado
    ('pelos estão presentes em gato?', 'Sim.'), ('asas estão presentes em mosca?', 'Sim.'),
    ('voo está presente em pinguim?', 'fora'),
    ('pinguim carece de voo?', 'Sim.'), ('gato carece de pelos?', 'Não.'),
    ('tartaruga carece de pelos?', 'Sim.'), ('abelha carece de asas?', 'Não.'),
    ('semente antecede fruto?', 'Sim.'), ('fruto antecede semente?', 'Não.'),
    ('introdução antecede conclusão?', 'Sim.'), ('capítulo antecede introdução?', 'Não.'),
    ('núcleo integra célula?', 'Sim.'), ('motor integra carro?', 'Sim.'),
    ('carro integra motor?', 'Ainda não sei.'),
    ('gato pertence à categoria animal?', 'Sim.'),
    ('pinguim pertence à categoria animal?', 'Sim.'),
    ('animal pertence à categoria gato?', 'Não.'),
    ('gato conta com voo?', 'Ainda não sei.'),
    ('pinguim conta com telepatia?', 'desconhecida'),
    ('quantas asas tem o pinguim?', 'fora'),
]
