"""A belt of independently tumbling fragments. The camera crosses it once."""
import numpy as np


def belt(context, program):
    # Subdivide a closed octahedron, preserving shared vertices at the seams.
    unit = np.eye(3)
    signs = np.array(np.meshgrid(*[(-1., 1.)]*3)).reshape(3, -1).T
    faces = unit * signs[:, :, None]
    a, b, c = faces.transpose(1, 0, 2)
    ab, ac, bc = [(u+v)/np.sqrt(2.) for u, v in [(a, b), (a, c), (b, c)]]
    pieces = [(a, ab, ac), (b, bc, ab), (c, ac, bc), (ab, ac, bc)]
    triangles = np.vstack([np.stack(triangle, axis=1) for triangle in pieces])
    vertices, indices = np.unique(triangles.reshape(-1, 3), axis=0, return_inverse=True)
    rng = np.random.default_rng(9131)
    count = 3750
    size = .004+rng.uniform(size=count)**6*.062
    size[::29] *= 2.34
    depth = rng.uniform(.01, 54., count)
    height = rng.normal(0., 1.18, count)
    height[::7] *= 2.52
    x = rng.uniform(-11.1, 11.1, count)
    keep = np.hypot(height, x) > .363+size*2.56
    field = np.column_stack((x, height, depth, size))[keep]
    roadside = [
        (-1.39, -.671, 7.3, .174), (.724, .368, 11.4, .119),
        (-1.738, .782, 15.6, .261), (.051, -.896, 18.7, .104),
        (1.271, -.517, 23.4, .193), (-1.024, -.312, 27.71, .192),
        (-1.173, .927, 30.5, .182), (.79, .236, 34.3, .165),
    ]
    instances = np.vstack((field, roadside))
    return context.vertex_array(program, [
        (context.buffer(vertices.astype('f4')), '3f', 'unitVertex'),
        (context.buffer(instances.astype('f4')), '4f/i', 'body'),
    ], context.buffer(indices.astype('i4'))), len(instances)
