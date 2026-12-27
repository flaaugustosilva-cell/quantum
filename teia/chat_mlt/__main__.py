import sys
from pathlib import Path
from catalogo import verificar

verificar()
if not hasattr(__loader__, 'archive'):
    sys.path.insert(1, str(Path(__file__).resolve().parents[1]))
from interface import iniciar

iniciar()
