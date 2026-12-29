"""Confere a assinatura do celular (ECDSA, curva P-256, SHA-256). Etapa 22i, 24/12/2026.

Só CONFERE: não cria chave, não assina e não guarda segredo. Tudo aqui é público (chave pública, texto e assinatura), então
o tempo que a conta leva não revela nada. Por isso o guardião não precisa levar uma biblioteca inteira de fora para
`C:\\QuantumExec`. Os testes comparam o resultado com o do pacote `cryptography`, inclusive em entradas erradas.

Só biblioteca padrão; não lê nem grava arquivo; não executa nada.
"""

import hashlib

_P = 0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff
_N = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551
_B = 0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b
_G = (0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296,
      0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5)


def _dobro(p):
    """Coordenadas jacobianas (X, Y, Z); Z = 0 é o ponto no infinito."""
    x, y, z = p
    if z == 0 or y == 0:
        return 0, 1, 0
    delta, gama = z * z % _P, y * y % _P
    beta = x * gama % _P
    alfa = 3 * (x - delta) * (x + delta) % _P
    x3 = (alfa * alfa - 8 * beta) % _P
    return x3, (alfa * (4 * beta - x3) - 8 * gama * gama) % _P, 2 * y * z % _P


def _soma(p, q):
    if p[2] == 0:
        return q
    if q[2] == 0:
        return p
    x1, y1, z1 = p
    x2, y2, z2 = q
    z1z1, z2z2 = z1 * z1 % _P, z2 * z2 % _P
    u1, u2 = x1 * z2z2 % _P, x2 * z1z1 % _P
    s1, s2 = y1 * z2 * z2z2 % _P, y2 * z1 * z1z1 % _P
    if u1 == u2:
        return _dobro(p) if s1 == s2 else (0, 1, 0)
    h, r = u2 - u1, s2 - s1
    h2 = h * h % _P
    h3, v = h * h2 % _P, u1 * h2 % _P
    x3 = (r * r - h3 - 2 * v) % _P
    return x3, (r * (v - x3) - s1 * h3) % _P, h * z1 * z2 % _P


def _combinacao(a, p, b, q):
    """a*P + b*Q, bit a bit."""
    pj, qj = (p[0], p[1], 1), (q[0], q[1], 1)
    ambos = _soma(pj, qj)
    r = (0, 1, 0)
    for i in range(255, -1, -1):
        r = _dobro(r)
        bits = (a >> i & 1, b >> i & 1)
        if bits == (1, 1):
            r = _soma(r, ambos)
        elif bits[0]:
            r = _soma(r, pj)
        elif bits[1]:
            r = _soma(r, qj)
    return r


def ler_publica(crua):
    """(x, y) da chave no formato 04 + X + Y (65 bytes), ou None se não for um ponto da curva."""
    if not isinstance(crua, bytes) or len(crua) != 65 or crua[0] != 4:
        return None
    x, y = int.from_bytes(crua[1:33], "big"), int.from_bytes(crua[33:], "big")
    if x >= _P or y >= _P or (y * y - (x * x * x - 3 * x + _B)) % _P:
        return None
    return x, y


def confere(publica_crua, mensagem, assinatura):
    """True só se `assinatura` (r + s, 64 bytes) é da chave `publica_crua` sobre `mensagem` (bytes)."""
    ponto = ler_publica(publica_crua)
    if ponto is None or not isinstance(mensagem, bytes) or not isinstance(assinatura, bytes) or len(assinatura) != 64:
        return False
    r, s = int.from_bytes(assinatura[:32], "big"), int.from_bytes(assinatura[32:], "big")
    if not (0 < r < _N and 0 < s < _N):
        return False
    e = int.from_bytes(hashlib.sha256(mensagem).digest(), "big")
    w = pow(s, -1, _N)
    x, _y, z = _combinacao(e * w % _N, _G, r * w % _N, ponto)
    if z == 0:
        return False
    inverso = pow(z, -1, _P)
    return x * inverso * inverso % _P % _N == r
