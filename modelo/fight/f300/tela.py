"""Projeção das malhas nas quatro vistas da ficha, com mapa de profundidade em C."""

import ctypes
import subprocess
import tempfile
from pathlib import Path

import numpy as np

_so = Path(tempfile.gettempdir()) / "f300-rast.so"
subprocess.run(["cc", "-O3", "-shared", "-fPIC", str(Path(__file__).parent / "rast.c"), "-o", str(_so), "-lm"], check=True)
_L = ctypes.CDLL(str(_so))

# giro, coluna do eixo na ficha e inclinação da câmera
VISTAS = [(0, 313.3, 2.4), (-32.3, 830.8, 2.4), (-90, 1336, 0), (180, 1848.7, 0)]


def rast(v, f, W, H):
    p = lambda a, t: a.ctypes.data_as(ctypes.POINTER(t))
    v, f = np.ascontiguousarray(v, np.float64), np.ascontiguousarray(f, np.int32)
    z, i, b = np.full(W * H, -1e18), np.full(W * H, -1, np.int32), np.zeros((W * H, 3))
    _L.rast(p(v, ctypes.c_double), p(f, ctypes.c_int), len(f), W, H, p(z, ctypes.c_double), p(i, ctypes.c_int), p(b, ctypes.c_double))
    return z.reshape(H, W), i.reshape(H, W), b.reshape(H, W, 3)


def giro(i):
    g, _, e = VISTAS[i]
    a, e = np.radians(g), np.radians(e)
    Ry = np.array([[np.cos(a), 0, -np.sin(a)], [0, 1, 0], [np.sin(a), 0, np.cos(a)]])
    Rx = np.array([[1, 0, 0], [0, np.cos(e), -np.sin(e)], [0, np.sin(e), np.cos(e)]])
    return Rx @ Ry


def projetar(p, i):
    """coluna e linha na ficha, e profundidade"""
    q = p @ giro(i).T
    return np.c_[q[:, 0] + VISTAS[i][1], 150 - q[:, 1], q[:, 2]]
