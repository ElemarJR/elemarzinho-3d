"""eyelid opening traced on the sheet; u = outward distance from the eye centre, value = row offset from 220.5"""
import numpy as np
from scipy.interpolate import PchipInterpolator as _P
_t=np.array([(17.1,222.3),(13.3,216.4),(9.2,213.9),(5,212.7),(1.7,212.4),(-2.5,213.0),(-6.7,214.9),(-10.8,218.3),(-14,222.0),(-16.5,225.3)])[::-1]
_b=np.array([(17.1,222.3),(13.3,225.3),(9.2,227.2),(5,228.7),(1,229.3),(-3,229.1),(-7.5,228.1),(-12,226.8),(-16.5,225.3)])[::-1]
_T=_P(_t[:,0],_t[:,1]-220.5);_B=_P(_b[:,0],_b[:,1]-220.5)
K=1.05
def _k(u): u=np.asarray(u,float); return np.where(u>0,.94,1.05)
UI,UO=-16.5,17.1
def top(u): return _T(np.clip(np.asarray(u)/_k(u),UI,UO)).astype(np.float32)
def bot(u): return _B(np.clip(np.asarray(u)/_k(u),UI,UO)).astype(np.float32)
