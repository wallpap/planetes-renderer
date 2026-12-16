from math import cos, pi, sin, tanh

import numpy as np


def unit(v):
    return v / np.maximum(1e-10, np.linalg.norm(v, axis=-1, keepdims=True))


def xyz(x, y, z):
    return np.stack(np.broadcast_arrays(x, y, z), axis=-1)


def soft_corner(x, exponent):
    return x * (x * x + 1e-9) ** ((exponent - 1) / 2)


def rotate(x=0., y=0., z=0., pivot=(0, 0, 0)):
    """Rotation about a joint in the rest pose, in X, Z, Y order."""
    a, b, c = cos(x), cos(y), cos(z)
    d, e, f = sin(x), sin(y), sin(z)
    m = np.eye(4)
    m[:3, :3] = [
        [b*c, -a*b*f+d*e, b*d*f+a*e],
        [f, a*c, -d*c],
        [-c*e, a*e*f+b*d, a*b-d*e*f],
    ]
    m[:3, 3] = pivot - m[:3, :3] @ pivot
    return m


class Mesh:
    def __init__(self):
        self.patches = []
        self.indices = []
        self.count = 0
        self.joint = 0

    def surface(self, p, material, uv=None, normal=None, closed=False):
        rows, cols, _ = p.shape
        if normal is None:
            dv, du = np.gradient(p, axis=(0, 1))
            if closed:
                du[:, 0] = du[:, -1] = (p[:, 1] - p[:, -2]) * .5
            normal = unit(np.cross(du, dv))
        if uv is None:
            uv = np.stack(np.meshgrid(np.linspace(0, 1, cols), np.linspace(0, 1, rows)), -1)
        data = np.empty((rows, cols, 10), np.float32)
        data[..., :3] = p
        data[..., 3:6] = normal
        data[..., 6:8] = uv
        data[..., 8:] = material, self.joint
        self.patches.append(data.reshape(-1, 10))
        cells = np.arange(rows * cols, dtype=np.int32).reshape(rows, cols)
        offsets = np.array([0, 1, cols, cols, 1, cols+1], np.int32)
        self.indices.append((cells[:-1, :-1, None] + offsets + self.count).ravel())
        self.count += rows * cols

    def solid(self, center, radii, material, exponent=.32, steps=24):
        # A superellipsoid with analytic normals keeps the bevels smooth on small fittings.
        u, v = np.meshgrid(np.linspace(-pi, pi, steps+1), np.linspace(-pi/2, pi/2, steps//2+1))
        sphere = xyz(np.cos(v) * np.sin(u), np.sin(v), np.cos(v) * np.cos(u))
        p = center + soft_corner(sphere, exponent) * radii
        n = unit(soft_corner(sphere, 2-exponent) / radii)
        self.surface(p, material, normal=n)

    def tailor(self, center, profile, material=0, folds=0., straight=.86):
        # Variable cross sections, helical creases, rippled compression at the joints.
        height, rx, rz = np.transpose(profile)
        h = np.linspace(height[0], height[-1], 66 if folds else len(height)*3)
        a, y = np.meshgrid(np.linspace(-pi, pi, 57), h)
        x = np.interp(y, height, rx)
        z = np.interp(y, height, rz)
        if folds:
            phase = y * 256 + 1.6*np.sin(3*a + 47*y) + .64*np.sin(7*a - y*33)
            depth = folds * (.46 + .28*np.sin(2*a+y*71) + .26*np.sin(5*a+y*17))
            crease = depth * (np.sin(phase) + .32*np.cos(phase*2) + .48*np.sin(97*y+a))
            x += crease
            z += crease
        p = xyz(soft_corner(np.sin(a), straight)*x, y, soft_corner(np.cos(a), straight)*z)
        self.surface(p + center, material, closed=True)

    def fitting(self, center, radius, half, material, axis=1, steps=32):
        b = min(radius*.17, half*.48)
        rings = [(.001, -half), (radius-b, -half), (radius, -half+b),
                 (radius, half-b), (radius-b, half), (.001, half)]
        u = np.linspace(-pi, pi, steps+1)[None, :]
        r, y = np.array(rings).T[:, :, None]
        p = xyz(r*np.sin(u), y, r*np.cos(u))
        self.surface(np.roll(p, axis-1, axis=2)+center, material, closed=True)

    def tube(self, points, r, material, ribs=0, steps=28):
        # Cubic Bezier with a parallel-transported frame, including vertical tangents.
        a, b, c, d = np.array(points)
        v = np.linspace(0, 1, steps)[:, None]
        path = (1-v)**3*a + 3*v*(1-v)**2*b + 3*v*v*(1-v)*c + v**3*d
        tangent = unit(np.gradient(path, axis=0))
        axis = np.eye(3)[np.argmin(abs(tangent[0]))]
        cross_sections = []
        for direction in tangent:
            axis = unit(axis - direction * np.dot(axis, direction))
            cross_sections.append(axis)
        x = np.array(cross_sections)
        z = np.cross(tangent, x)
        u = np.linspace(0, pi*2, 15)[None, :, None]
        normals = np.sin(u)*x[:, None] + np.cos(u)*z[:, None]
        radius = r * (1 + .105*np.cos(v*2*pi*ribs))
        self.surface(path[:, None]+radius[:, None]*normals, material, closed=True)

    def upload(self, gl, program):
        vertices = gl.buffer(np.concatenate(self.patches))
        elements = gl.buffer(np.concatenate(self.indices))
        layout = (vertices, "3f 3f 2f 2f", "vertex", "normal", "texcoord", "part")
        return gl.vertex_array(program, [layout], elements)
