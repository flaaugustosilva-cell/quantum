"""Smoke test portátil do núcleo e inventário de execução disponível."""
import json
import os
import platform
import shutil
import sqlite3
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from teia610 import Teia


def smoke(caminho):
    t = Teia(caminho)
    try:
        t.aprender('bomba influencia válvula; válvula influencia reservatório; bomba possui rotor')
        q = 'bomba possui rotor?'
        r = t.pesquisar_contexto(q)
        assert r['semantica']['valor'] == 1
        assert any(x['conceito'] == 'reservatório' for x in r['contexto'])
    finally:
        t.close()
    t = Teia(caminho)
    try:
        assert t.pesquisar_contexto(q)['semantica']['valor'] == 1
    finally:
        t.close()


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as pasta:
        smoke(str(Path(pasta) / 'espaço teia.sqlite'))
    print(json.dumps({'sistema': platform.system(), 'plataforma': platform.platform(),
                      'maquina': platform.machine(), 'python': platform.python_version(),
                      'sqlite': sqlite3.sqlite_version, 'smoke': 'passou',
                      'ferramentas': {x: shutil.which(x) for x in
                                      ('wine', 'adb', 'emulator', 'x86_64-w64-mingw32-gcc',
                                       'aarch64-linux-android-clang')},
                      'sdk_android_indicado': any(os.getenv(x) for x in
                                                  ('ANDROID_HOME', 'ANDROID_SDK_ROOT')),
                      'ndk_android_indicado': bool(os.getenv('ANDROID_NDK_HOME'))},
                     indent=2, ensure_ascii=False))
