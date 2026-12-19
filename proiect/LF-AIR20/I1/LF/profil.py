"""LF-I1. Profilul liber și transformarea referențialului benzii A (mm)."""
from pathlib import Path
from math import atan2, cos, sin, sqrt
import numpy as np

OUT = Path(__file__).resolve().parent
BASE = OUT.parents[1] / 'mese' / 'Mese_C380.glb'
FORMATS = {500:900, 700:1400}
X0, S0, Z0, D = 700., -545., 898.71221, 30.4
A = atan2(922.8979833926453-Z0, 2161.2894424673786-S0)
C, S = cos(A), sin(A)
ORIGIN = (0., S0*(1-C)-D*S, Z0-S0*S+D*C)
GL = np.array([[1,0,0],[0,0,1],[0,-1,0]],float)  # coordonate mașină -> glTF înainte de scalare

# Lungimi proiectate s pe bandă; h normal la fața activă, nu pe verticala globală.
B, T, EDGE, TIP = 40., 2.5, 1., 8.
CENTER, ROOT = -408., -378.
START, NECK, BEND, FLAT, END = -508., -444., -358., 110., 1678.
MOUTH, FIX, RUN = 40., 28., 5.
M6 = (-21.,21.)
M4 = (-11.,11.)
PIN = 11.


def centers(w):
    assert w in FORMATS
    u = (w/3 - 10 - B)/2
    return {'S':X0-u, 'D':X0+u}


def radius(span, drop):
    return (span**2+drop**2)/(4*drop)


def ramp(u, span, drop):
    """Două arce de cerc tangente; coborârea fibrei medii."""
    r = radius(span, drop)
    if u <= span/2:
        return r - sqrt(r*r-u*u)
    return drop - (r - sqrt(r*r-(span-u)**2))


def underside(s, flat=FLAT, run=RUN):
    # Ordonata fibrei medii minus T/2; în CAD, grosime exactă normal la profil.
    if s <= NECK:
        return MOUTH-ramp(s-START,NECK-START,MOUTH-FIX)
    if s <= BEND:
        return FIX
    if s < flat:
        return FIX-ramp(s-BEND,flat-BEND,FIX-run)
    return run


def local(v):
    x,y,z=(v-np.array(ORIGIN)).T
    return np.column_stack((x,y*C+z*S,-y*S+z*C))
