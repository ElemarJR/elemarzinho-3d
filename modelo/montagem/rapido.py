"""Compila as rotinas em C na primeira vez que são usadas."""
import ctypes, os, subprocess
AQUI = os.path.dirname(os.path.abspath(__file__))
def abrir(nome):
    c, so = f'{AQUI}/{nome}.c', f'{AQUI}/{nome}.so'
    if not os.path.exists(so):
        subprocess.run(['cc', '-O3', '-march=native', '-fPIC', '-shared', c, '-o', so, '-lm'], check=True)
    return ctypes.CDLL(so)
