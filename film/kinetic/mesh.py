"""Small turned and hand-fitted parts. Model units are shared by the whole set."""

from enum import IntEnum
from math import cos, pi, sin

import numpy as np

from assets import Mesh, unit


class Material(IntEnum):
    GOLD = 1
    BRONZE = 2
    CHROME = 3
    EBONY = 4
    PEARL = 5
    ENAMEL = 6
    PLUME = 7
    DOWN = 8
    EYE = 9
    SILK = 10
    FIREFLY = 11
    DIAL = 12
    GEM = 13
    NACRE = 14
    SHELL = 15
    CRYSTAL = 16
    RUBY = 17
    LAMP = 18
    CROWN = 19
    COVERT = 20
    SCAPULAR = 21
    MANTLE = 22
    GORGET = 23


def translate(offset):
    result = np.eye(4)
    result[:3, 3] = offset
    return result


def location(matrix, point):
    return matrix[:3, :3] @ point + matrix[:3, 3]


def basis(axis):
    up = unit(np.asarray(axis, float))
    x = unit(np.cross(np.eye(3)[np.argmin(abs(up))], up))
    y = np.cross(up, x)
    return x, y, up


def bezier(points, samples):
    start, a, b, end = np.asarray(points, float)
    u = np.linspace(0, 1, samples)[:, None]
    return (1 - u) ** 3 * start + 3 * u * (1 - u) ** 2 * a + 3 * u**2 * (1 - u) * b + u**3 * end


class Workshop(Mesh):
    """Assemble a vertex/index buffer. Each piece has a single rigid parent."""

    def lathe(self, center, axis, profile, metal, steps=80, flutes=None):
        x, y, z = basis(axis)
        angle = np.linspace(0.0, 2 * pi, steps + 1)[None, :, None]
        rings = np.asarray(profile, float)
        r, height = rings.T
        radial = np.cos(angle) * x + np.sin(angle) * y
        radius = r[:, None, None]
        if flutes is not None:
            radius = radius * flutes(angle)
        p = np.asarray(center) + radial * radius + z * height[:, None, None]
        self.surface(p, metal, closed=True)

    def wheel(self, center, axis, radius, thickness, metal, hole=0.0, steps=64, bevel=None):
        h = thickness * 0.5
        b = min(h * 0.38, 0.049 * radius, 0.18 * (radius - hole)) if bevel is None else bevel
        # The two sides of the small bevel catch different light cards.
        r = radius
        profile = [
            (hole, -h + b),
            (hole + b, -h),
            (r - b * 1.85, -h),
            (r - b, -h),
            (r - 0.26 * b, -h + 0.29 * b),
            (r, -h + b),
            (r, h - b),
            (r - 0.26 * b, h - 0.29 * b),
            (r - b, h),
            (r - 1.85 * b, h),
            (hole + b, h),
            (hole, h - b),
        ]
        if hole > 0:
            profile.append(profile[0])
        self.lathe(center, axis, profile, metal, steps)

    def ring(self, center, axis, radius, thick, metal, steps=80, cross=8):
        profile = [
            (radius + thick * cos(t), thick * sin(t)) for t in np.linspace(0, 2 * pi, cross + 1)
        ]
        self.lathe(center, axis, profile, metal, steps)

    def wire(self, points, radius, metal, sides=8):
        points = np.asarray(points, float)
        tangent = unit(np.gradient(points, axis=0))
        # Parallel transport keeps the seam in a smooth place on a curved wire.
        cross = np.empty_like(tangent)
        cross[0] = basis(tangent[0])[0]
        for i in range(1, len(points)):
            cross[i] = cross[i - 1] - tangent[i] * np.dot(tangent[i], cross[i - 1])
        cross = unit(cross)
        transverse = np.cross(tangent, cross)
        angle = np.linspace(0.0, 2 * pi, sides + 1)[None, :, None]
        normal = np.cos(angle) * cross[:, None] + np.sin(angle) * transverse[:, None]
        width = np.broadcast_to(radius, (len(points),))
        p = points[:, None] + normal * width[:, None, None]
        self.surface(p, metal, normal=normal, closed=True)

    def curve(self, points, radius, metal, samples=24, sides=8):
        self.wire(bezier(points, samples), radius, metal, sides)

    def rod(self, a, b, radius, metal, sides=12):
        a, b = np.asarray(a), np.asarray(b)
        self.wheel((a + b) * 0.5, b - a, radius, np.linalg.norm(a - b), metal, steps=sides)

    def pearl(self, center, radius, metal, steps=18):
        self.solid(center, (radius,) * 3, metal, 1.0, steps)

    def gear(self, center, axis, radius, teeth, thick, metal, hole):
        """Cut matching flanks on an annular blank. Radius is the pitch radius."""
        half = 0.5 * thick
        amplitude = 1.71 / teeth
        h = [0.0, 0.0, 0.13, 0.65, 0.986, 1.0, 0.986, 0.65, 0.13, 0.0]
        sample = np.linspace(0.0, 1.0, len(h))
        a = np.linspace(0.0, 2 * pi, 12 * teeth + 1)
        ridge = radius * (
            1.0 + amplitude * (np.interp((a * teeth / (2 * pi)) % 1.0, sample, h) - 0.51)
        )
        x, y, z = basis(axis)
        radial = np.cos(a[:, None]) * x + np.sin(a[:, None]) * y
        lip = min(thick * 0.14, radius / teeth * 0.267)
        profile = [
            (hole, -half + lip),
            (hole + lip, -half),
            (ridge - lip * 2, -half),
            (ridge - lip, -half),
            (ridge, -half + lip),
            (ridge, half - lip),
            (ridge - lip, half),
            (ridge - lip * 2, half),
            (hole + lip, half),
            (hole, half - lip),
            (hole, -half + lip),
        ]
        p = np.stack([center + radial * np.asarray(r)[..., None] + z * l for r, l in profile])
        self.surface(p, metal, closed=True)

    def array(self, count, center, axis, radius, length, width, depth, metal, start=0.0, sweep=2 * pi):
        """A circular row of radial inlays with bevelled edges."""
        x, y, z = basis(axis)
        mark = np.linspace(start, start + sweep, count, endpoint=False)
        a = np.cos(mark[:, None]) * x + np.sin(mark[:, None]) * y
        b = np.cross(z, a)
        long = np.broadcast_to(length, (count,))
        wide = np.broadcast_to(width, (count,))
        for i in range(count):
            p = np.asarray(center) + a[i] * (radius - 0.5 * long[i])
            u, v = np.meshgrid(np.linspace(0, 2 * pi, 9), [-0.5, -0.376, 0.376, 0.5])
            cross = np.cos(u)[..., None] * b[i] * wide[i] + np.sin(u)[..., None] * z * depth
            mask = np.array([0.0, 0.5, 0.5, 0.0])[:, None, None]
            self.surface(p + v[..., None] * long[i] * a[i] + mask * cross, metal, closed=True)
