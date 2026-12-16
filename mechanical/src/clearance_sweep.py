import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from robots import *
Q = Quad()
print('fwd', {n: Q.fwd_sign(n) for n, _, _ in Q.LEGS})
for ah, ak in itertools.product([-90, -75, -60, 60, 75, 90], [-135, -90, 0, 90, 135]):
    P = Q.assembly(ah, ak, legs_only=False)
    h = clash([(n, s) for n, s, g, j in P], Q.ignore())
    if h: print('hip', ah, 'knee', ak, h)
print('sweep done')
