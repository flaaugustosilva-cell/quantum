"""Acelerador opcional. Compilar localmente com GCC. Nenhuma compilação automática."""
import ctypes as ct
import sys
from pathlib import Path

class Motor:
    def __init__(self, vetor=False):
        if sys.byteorder!='little':
            raise RuntimeError('Requer little-endian.')
        nome='motor.dll' if sys.platform=='win32' else 'motor.so'
        self.lib=ct.CDLL(str(Path(__file__).resolve().with_name(nome)))
        self.f=self.lib.rodada
        self.f.argtypes=[ct.c_int,ct.c_char_p,ct.c_char_p,ct.c_void_p,ct.c_int]
        self.f.restype=ct.c_int
        self.vetor=vetor

    def preparar(self, linhas):
        n=len(linhas)
        if not 1<=n<=256 or any(len(row)!=2 for row in linhas):
            raise ValueError('Matriz incompatível.')
        largura=((n+63)//64)*8
        dados=b''.join(m.to_bytes(largura,'little') for row in linhas for m in row)
        def aplicar(x):
            if not isinstance(x,bytes) or len(x)!=n:
                raise ValueError('Estado incompatível.')
            y=ct.create_string_buffer(n)
            if self.f(n,dados,x,y,self.vetor):
                raise ValueError('Ativação fora do intervalo.')
            return y.raw
        return aplicar
