"""One signature, drawn first in the wet sand and sung back across the sky."""
from functools import lru_cache

import numpy as np


@lru_cache
def signature():
    # Coordinates are pen positions on a 768 by 256 sheet. The rests
    # between marks belong to the hand, never to the written line.
    strokes = [
        [(155, 42), (150, 76), (137, 158), (132, 204)],
        [(254, 37), (249, 76), (226, 163), (229, 199)],
        [(108, 125), (145, 121), (233, 118), (270, 111)],
        [(264, 164), (303, 158), (360, 115), (324, 109),
         (288, 102), (236, 201), (291, 196), (320, 193), (352, 171), (377, 153),
         (438, 109), (458, 28), (428, 38), (391, 52), (356, 210), (399, 194),
         (431, 184), (454, 158), (477, 132), (517, 87), (536, 22), (507, 39),
         (477, 58), (437, 205), (486, 192), (502, 188), (517, 167), (531, 145)],
        [(590, 111), (550, 83), (482, 200), (555, 195),
         (603, 192), (632, 94), (586, 110), (557, 119), (596, 163), (660, 123)],
    ]
    intervals = [(0., .102), (.163, .261), (.312, .393), (.431, .815), (.843, 1.)]
    u = np.linspace(0, 1, 100)[:, None]
    paths = []
    for stroke, (start, end) in zip(strokes, intervals):
        points = []
        for first in range(0, len(stroke)-1, 3):
            a, b, c, d = np.array(stroke[first:first+4])
            points.extend((1-u)**3*a + 3*(1-u)**2*u*b + 3*(1-u)*u**2*c + u**3*d)
        path = np.array(points)
        # Slow at the tips of the loops and on either side of each lift.
        lengths = np.linalg.norm(np.diff(path, axis=0, prepend=path[:1]), axis=1)
        distance = np.cumsum(.22*lengths.mean() + .78*lengths)
        s = (distance-distance[0])/(distance[-1]-distance[0])
        times = start + (end-start)*(.68*s + .32*np.arccos(1.-2.*s)/np.pi)
        paths.append((path, times))
    return paths


@lru_cache(maxsize=1)
def fingertip():
    """Resample the pen at a finer interval than the camera shutter."""
    clock = np.linspace(0., 1., 2049)
    track = np.zeros((len(clock), 3))
    last, stop = None, 0.
    for path, times in signature():
        write = (clock >= times[0]) & (clock <= times[-1])
        for axis in (0, 1):
            track[write, axis] = np.interp(clock[write], times, path[:, axis])
        if last is not None:
            move = (clock > stop) & (clock < times[0])
            u = (clock[move]-stop)/(times[0]-stop)
            lift = np.sin(np.pi*u)**2
            track[move, :2] = last + (path[0]-last)*(.5-.5*np.cos(np.pi*u[:, None]))
            track[move, 1] -= 18.*lift
            track[move, 2] = lift
        last, stop = path[-1], times[-1]
    track[:, :2] /= (768., 256.)
    return track
