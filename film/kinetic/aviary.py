"""A pair of enamel swallows. Pinions, head, feet and tail are hinged rigid parts."""

from math import asin, atan2, copysign, cos, hypot, pi, sin, tanh

import numpy as np

from assets import rotate, unit, xyz

from .mesh import Material as M
from .mesh import Workshop, location, translate

HEAD = np.array([0.414, 0.263, 0.0])
HEAD_RADIUS = 0.294
NECK_AXIS = unit(np.array([0.72, 0.694, 0.0]))
EYE_AXIS = unit(np.array([0.424, 0.088, 1.0]))
EYE = HEAD + EYE_AXIS * 0.281
BEAK = np.array([0.961, 0.179, 0.0])
HIP = np.array([0.014, -0.308, 0.0])
HEEL = np.array([-0.058, -0.444, 0.0])
FOOT = np.array([0.060, -0.545, 0.0])
SHOULDER = np.array([0.015, 0.164, 0.195])
ARM = 0.319
FOREARM = 0.406
CARRIAGE = 0.079
TAIL = np.array([-0.694, 0.041, 0.0])
PERCH = 0.575
# Counts for the hand, forearm and inner wing, in order from tip to body.
TRACTS = (("hand", 10, 9), ("forearm", 8, 7), ("inner", 7, 6))
FAN = sum(long + short for _, long, short in TRACTS)


RECTRICES = 9
TAIL_BASE = 6 + FAN * 2
LIDS = TAIL_BASE + RECTRICES
ARMS = LIDS + 2
LEGS = ARMS + 2
HALLUX = LEGS + 2
JOINTS = HALLUX + 2


def quills():
    for cover in (False, True):
        for tract, long, short in TRACTS:
            count = short if cover else long
            for j in range(count):
                yield tract, cover, j / (count - 1)


def station(tract, f):
    if tract == "hand":
        return 1.0 - 0.083 * f
    if tract == "forearm":
        return 0.856 - 0.766 * f
    return 0.05 - 0.084 * f


def spacer(j):
    return -0.037 + j * 0.00224


def eye_frame(side):
    normal = EYE_AXIS * (1.0, 1.0, side)
    center = EYE * (1.0, 1.0, side)
    up = unit(np.array([0.0, 1.0, 0.0]) - normal[1] * normal)
    axes = np.stack([np.cross(up, normal), up, normal], axis=1)
    return center, axes


def eyelid(mesh, index, side):
    # A sliding half-sphere pivoted on the two outer bearings of the lens.
    # In the open position the entire cap parks behind the black glass.
    mesh.joint = LIDS + index
    center, axes = eye_frame(side)
    a, b = np.meshgrid(
        np.linspace(-pi * 0.5, pi * 0.5, 39), np.linspace(-pi * 0.496, pi * 0.496, 44)
    )
    v = xyz(np.sin(a), np.cos(a) * np.sin(b), np.cos(a) * np.cos(b)) @ axes.T
    lids = center + 0.0891 * v
    mesh.surface(lids, M.ENAMEL, normal=v)
    mesh.wire(lids[0], 0.0037, M.GOLD, 7)
    mesh.wire(lids[2], 0.0016, M.GOLD, 6)
    for j in range(7):
        mesh.pearl(lids[5, 10 + j * 3], 0.0029, M.PEARL, 8)
    # The two engraved arcs are on the moving shutter itself. A narrow glint
    # remains visible across the lid when the lens is fully covered.
    polar = np.linspace(-1.134, 1.134, 51)
    for height, wire, finish in ((-0.236, 0.0031, M.GOLD), (-0.144, 0.0013, M.PEARL)):
        latitude = height + 0.284 * polar**2
        panel = xyz(
            np.sin(polar), np.cos(polar) * np.sin(latitude), np.cos(polar) * np.cos(latitude)
        )
        arch = center + 0.0893 * panel @ axes.T
        mesh.wire(arch, wire * (1.0 - 0.46 * polar**2), finish, 8)
        if finish == M.GOLD:
            for k in (-2, -1, 0, 1, 2):
                polar_angle = 0.261 * k
                lat = height + 0.284 * polar_angle**2
                dot = xyz(
                    sin(polar_angle),
                    cos(polar_angle) * sin(lat - 0.129),
                    cos(polar_angle) * cos(lat - 0.129),
                )
                mesh.pearl(center + 0.0894 * axes @ dot, 0.0036 - 0.00053 * abs(k), M.GOLD, 10)
    mesh.joint = 1


def neckline(a):
    # The boundary is cut deeper under the cheek than at the nape.
    # Roll the cut edge back around a concentric, spherical bearing.
    along = NECK_AXIS
    radial = xyz(-along[1] * np.sin(a), along[0] * np.sin(a), np.cos(a))
    inset = 0.117 + 0.053 * np.cos(a) ** 2 - 0.014 * np.sin(a)
    return along, radial, inset


def body_surface(a, f, height=0.0):
    # Loft three sections, narrowing towards the tail and rising over the
    # breastbone. The two sides of each section share their derivatives.
    s, c = np.sin(a), np.cos(a)
    along, radial, inset = neckline(a)
    radius = np.sqrt((HEAD_RADIUS + 0.0045) ** 2 - inset**2)
    lip = HEAD - inset[..., None] * along + (radius + 0.009)[..., None] * radial
    rump = xyz(-0.299, -0.019 + 0.286 * s, 0.259 * c)
    rib = xyz(0.096 - 0.103 * s, -0.017 + 0.355 * s, 0.318 * c)
    tangent = xyz(0.177, -0.025 + 0.055 * s, 0.064 * c)
    slope = xyz(0.101 - 0.023 * s, 0.017 + 0.004 * s, -0.009 * c)

    def cubic(t, p, q, r, end):
        t = np.clip(t, 0.0, 1.0)[..., None]
        return (1 - t) ** 3 * p + 3 * t * (1 - t) ** 2 * q + 3 * t * t * (1 - t) * r + t**3 * end

    rear = cubic(
        f / 0.397,
        xyz(-0.88, 0.059, 0.0),
        xyz(-0.794, 0.054 + 0.102 * s, 0.098 * c),
        rump - tangent,
        rump,
    )
    mid = cubic((f - 0.397) / 0.296, rump, rump + tangent * 0.746, rib - slope, rib)
    throat = lip - xyz(0.061 + 0.032 * s, 0.084 - 0.043 * s, -0.043 * c)
    front = cubic((f - 0.693) / 0.307, rib, rib + slope * 1.037, throat, lip)
    skin = np.where((f < 0.397)[..., None], rear, np.where((f < 0.693)[..., None], mid, front))
    return skin + np.asarray(height)[..., None] * xyz(0.0, s, c)


def mantle(mesh):
    # Three rows of pointed scales follow the changing radius of the back.
    # Roll their free edge up just enough to catch a sliver of skylight.
    s, u = np.meshgrid(np.linspace(-1.0, 1.0, 11), np.linspace(0.0, 1.0, 24))
    # Leave an unplated socket where each upper arm sweeps past the back.
    rows = ((0, 1, 5, 6), (0, 1, 3, 4, 5, 6), range(7))
    for side in (-1.0, 1.0):
        for row, scales in enumerate(rows):
            for j in scales:
                start = 0.619 - 0.111 * row - 0.012 * j
                reach = 0.168 + 0.011 * cos(0.894 * j) - 0.022 * row
                angle = 0.133 + 0.269 * j + 0.104 * (row % 2)
                breadth = 0.158 * np.sin(pi * (u * 0.953 + 0.047)) ** 0.72
                a = pi * 0.5 + side * (angle - 0.121 * u**2 + breadth * s)
                f = start - reach * u + 0.012 * s
                thickness = (0.0092 + 0.0114 * (1.0 - s**2)) * np.sin(pi * u) ** 0.86
                cap = body_surface(a, f, thickness)
                mesh.surface(cap, M.MANTLE)
                for edge in (0, -1):
                    edge_a, edge_f = a[:, edge], f[:, edge]
                    bed = body_surface(edge_a, edge_f, -0.001)
                    mesh.surface(np.stack([bed, cap[:, edge]]), M.BRONZE)
                if j % 3 == 0:
                    spine = cap[2:-3, 5]
                    mesh.wire(spine, np.linspace(0.0021, 0.00053, len(spine)), M.GOLD, 6)
    # A tapered ridge along the centre line joins the two halves.
    f = np.linspace(0.141, 0.623, 78)
    ridge = body_surface(np.full_like(f, 0.5 * pi), f, 0.002)
    mesh.wire(ridge, 0.0058 * np.sin(pi * np.linspace(0.05, 0.95, 78)), M.GOLD, 8)


def breast(mesh):
    # The short neck belongs to the breast casting. Both ends of the band
    # are continuous loops, including the narrower facets at the nape.
    a, f = np.meshgrid(np.linspace(0.0, 2 * pi, 257), np.linspace(0.0, 1.0, 147))
    edge = 0.886 + 0.019 * np.sin(a[-1]) + 0.025 * np.cos(a[-1]) ** 2
    skin = body_surface(a, f * edge)
    mesh.surface(skin, M.DOWN, closed=True)

    along, radial, inset = neckline(a[-1])
    v = np.linspace(0.0, 1.0, 35)[:, None]
    neck = body_surface(a[: len(v)], edge + (1.0 - edge) * v)
    arch = np.sin(pi * v) ** 0.921
    lobes = 0.5 + 0.5 * np.cos(28.0 * a[-1])
    neck += (arch * (0.0064 + 0.0038 * lobes))[:, :, None] * radial
    mesh.surface(neck, M.GORGET, closed=True)
    for row, width in ((2, 0.0033), (7, 0.0012), (-2, 0.0027)):
        mesh.wire(neck[row], width, M.GOLD, 9)

    radius = HEAD_RADIUS + 0.0045
    rim = np.sqrt(radius**2 - inset**2)
    lip = []
    for angle in np.linspace(0.0, pi / 2.0, 12):
        depth = inset + 0.009 * (1.0 - cos(angle))
        r = rim + 0.009 * (1.0 - sin(angle))
        lip.append(HEAD - depth[:, None] * along + r[:, None] * radial)
    mesh.surface(np.array(lip), M.BRONZE, closed=True)
    # Continuous dark return under the rim. Its entire swept surface clears the skull.
    radius = np.hypot(rim, depth)
    start = np.arctan2(depth, rim)
    phi = start + np.linspace(0.0, 1.0, 36)[:, None] * (pi / 2.0 - start)
    seat = HEAD + radius[None, :, None] * (
        np.cos(phi)[..., None] * radial - np.sin(phi)[..., None] * along
    )
    mesh.surface(seat, M.EBONY, closed=True)
    mantle(mesh)


def skull(mesh):
    # Keep the entire back of the skull spherical. Only draw out the
    # forehead and the base of the culmen, forward of the orbital rims.
    a, b = np.meshgrid(np.linspace(-pi, pi, 289), np.linspace(-pi / 2, pi / 2, 145))
    normal = xyz(np.cos(b) * np.sin(a), np.sin(b), np.cos(b) * np.cos(a))
    point = HEAD + normal * HEAD_RADIUS
    crest = np.maximum(0.0, (normal[:, :, 0] - 0.714) / 0.286)
    point[:, :, 0] += 0.034 * crest**2 * np.exp(-(((normal[:, :, 1] + 0.125) / 0.452) ** 2))
    start = mesh.count
    mesh.surface(point, M.CROWN, closed=True)
    # Recess both lens wells. The moving eyelids sweep inside the
    # aperture, and the bezel covers the cut edge of the enamel.
    tri = mesh.indices[-1].reshape(-1, 3)
    for side in (-1.0, 1.0):
        center, axes = eye_frame(side)
        q = (point.reshape(-1, 3) - center) @ axes
        well = (np.hypot(q[:, 0], q[:, 1]) < 0.095) & (q[:, 2] > -0.1)
        tri = tri[~well[tri - start].any(axis=1)]
    mesh.indices[-1] = tri.ravel()


def head(mesh):
    mesh.joint = 1
    skull(mesh)
    for index, side in enumerate((-1.0, 1.0)):
        center, axes = eye_frame(side)
        axis = axes[:, 2]
        socket = center - axis * 0.012
        mesh.wheel(socket, axis, 0.113, 0.025, M.BRONZE, hole=0.0948, steps=96)
        mesh.ring(socket + 0.012 * axis, axis, 0.107, 0.0069, M.GOLD, 96)
        mesh.ring(socket + 0.018 * axis, axis, 0.098, 0.0027, M.CHROME, 96)
        mesh.ring(socket + 0.016 * axis, axis, 0.103, 0.0014, M.GOLD, 96)
        mesh.array(48, socket + 0.020 * axis, axis, 0.105, 0.005, 0.002, 0.0016, M.BRONZE)
        dark = np.linspace(0.0, pi / 2.0, 29)
        mesh.lathe(center, axis, [(0.096 * cos(t), -0.096 * sin(t)) for t in dark], M.EBONY)
        mesh.pearl(center, 0.078, M.EYE, 88)
        eyelid(mesh, index, side)
    # The mandibles have separate inner faces and share a recessed hinge.
    for lower in (False, True):
        mesh.joint = 2 if lower else 1
        a, v = np.meshgrid(np.linspace(0.0, pi, 41), np.linspace(0.0, 1.0, 51))
        d = (1.0 - v) ** 0.826
        length = 0.294 if lower else 0.307
        rise = -0.047 if lower else 0.089
        x = 0.654 + length * v
        seam = 0.176 + 0.003 * v + 0.009 * np.sin(pi * v)
        y = seam + d * (rise * np.sin(a) * (1.0 - 0.281 * v) + (-0.0022 if lower else 0.0022))
        z = 0.103 * d * np.cos(a)
        shape = xyz(x, y, z)
        mesh.surface(shape, M.BRONZE if lower else M.GOLD)
        mesh.surface(np.stack([shape[:, 0], shape[:, -1]]), M.EBONY)
        if not lower:
            mesh.wire(shape[:, 20], np.linspace(0.006, 0.00032, len(v)), M.GOLD)
            for k in (8, 32):
                mesh.wire(shape[8:-6, k], np.linspace(0.0017, 0.00037, len(v) - 14), M.BRONZE, 6)
            for s in (-1.0, 1.0):
                mesh.solid((0.761, 0.215, 0.056 * s), (0.019, 0.0051, 0.0058), M.EBONY, 1.0, 22)


def feet(mesh):
    for index, side in enumerate((-1.0, 1.0)):
        offset = np.array([0.0, 0.0, side * 0.116])
        hip, heel, foot = HIP + offset, HEEL + offset, FOOT + offset

        mesh.joint = LEGS
        mesh.rod(hip, heel, 0.023, M.BRONZE, 24)
        mesh.pearl(heel, 0.031, M.EBONY, 32)
        mesh.wheel(heel, (0.0, 0.0, side), 0.022, 0.067, M.GOLD, steps=32)
        mesh.pearl(heel + 0.034 * np.array([0.0, 0.0, side]), 0.010, M.GEM, 16)

        mesh.joint = LEGS + 1
        mesh.rod(heel, foot, 0.015, M.GOLD, 24)
        for i in range(7):
            band = heel + (0.231 + 0.09 * i) * (foot - heel)
            mesh.ring(band, foot - heel, 0.015, 0.0031, M.BRONZE, 24)

        mesh.joint = 3
        mesh.pearl(foot, 0.023, M.BRONZE, 24)
        for finger in (-1, 0, 1, 2):
            rear = finger == 2
            if rear:
                mesh.joint = HALLUX + index
            span = -0.099 if rear else 0.161 - 0.035 * abs(finger)
            width = 0.0 if rear else 0.063 * finger
            toe = foot + (span * 0.796, -0.004, width * 0.903)
            middle = foot + (0.445 * span, -0.008, 0.479 * width)
            mesh.curve(
                [foot, foot + (0.24 * span, -0.013, 0.09 * width), middle, toe],
                np.linspace(0.014, 0.0074, 20),
                M.BRONZE,
                20,
            )
            mesh.pearl(middle, 0.0116, M.BRONZE, 14)
            mesh.ring(toe, toe - middle, 0.007, 0.0027, M.GOLD, 20)
            end = np.array([foot[0] + span, -PERCH + 0.000048, foot[2] + width])
            nail = [toe, toe + (0.151 * span, 0.002, 0.063 * width), end + (0.0, 0.019, 0.0), end]
            mesh.curve(nail, np.linspace(0.0088, 0.00069, 16), M.GOLD, 16)


def leg_pose(tuck):
    # During take-off the hock draws up first. The toes follow a longer arc
    # behind it and fold back alongside the belly, with a separate ankle pivot.
    thigh = rotate(z=-0.536 * tuck, pivot=HIP)
    heel = location(thigh, HEEL)
    shin = translate(heel - HEEL) @ rotate(z=-2.187 * tuck, pivot=HEEL)
    foot = location(shin, FOOT)
    toes = translate(foot - FOOT) @ rotate(z=-3.192 * tuck, pivot=FOOT)
    # Move the opposing toes into the channel between the shanks while
    # the three forward toes fold astern. Each foot has a separate pivot.
    spread = 0.204 + 0.781 * (1.0 - (1.0 - tuck) ** 7)
    rear = []
    for side in (-1.0, 1.0):
        joint = FOOT + (0.0, 0.0, side * 0.116)
        swivel = rotate(y=-side * spread, pivot=joint)
        rear.append(toes @ rotate(z=0.186 * tuck, pivot=joint) @ swivel)
    return thigh, shin, toes, rear


def feather(mesh, side, length, width, finish, sweep, root=0.052):
    """A dished enamel vane. Both lips and the raised quill fit in one leaf of the fan."""
    v, u = np.meshgrid(np.linspace(-1.0, 1.0, 17), np.linspace(0.0, 1.0, 36))
    # Spoon-shaped coverts above narrower, pointed primaries. Short
    # separations at the trailing edge break up the silhouette in raking light.
    power = 0.427 if finish == M.COVERT else 0.704
    envelope = (0.114 + 0.956 * np.sin(pi * u**1.19) ** power) * (1.0 - u**7) ** 0.369
    nick = np.zeros_like(u)
    for k in range(3):
        at = 0.538 + 0.137 * k + 0.057 * sin(2.26 * mesh.joint + 4.22 * k)
        nick += np.exp(-(((u - at) / 0.013) ** 2))
    breadth = width * envelope * (1.0 - 0.19 * v) * (1.0 - 0.096 * nick * np.maximum(-v, 0.0) ** 3)
    x = breadth * v + sweep * u * u
    z = side * (root + (length - root) * u)
    shoulder = np.exp(-((v / 0.146) ** 2))
    relief = 0.00105 * shoulder + 0.00138 * (1.0 - v**2)
    y = -0.00032 + relief * envelope
    face = xyz(x, y, z)
    back = xyz(x, -0.00148 - 0.00037 * relief / 0.0025 * envelope, z)
    if root == 0.0:
        face[:, :, 1] = 3.9 * y
        back[:, :, 1] *= 4.0
    else:
        face[:, :, 1] *= 0.344
        back[:, :, 1] *= 0.344
    mesh.surface(face, finish)
    mesh.surface(back, finish)
    for j in (0, -1):
        mesh.surface(np.stack([face[:, j], back[:, j]]), M.GOLD)
    # Raised spine tapers to meet the engraved tip. No stud protrudes into
    # the swept volume of another leaf, even during a complete fold.
    quill = face[:-2, 8]
    if root == 0.0:
        mesh.wire(quill, np.linspace(0.0058, 0.0011, len(quill)), M.GOLD, 8)
        mesh.wire(face[:-2, -1], np.linspace(0.0038, 0.0011, len(quill)), M.GOLD)
    else:
        mesh.wire(quill, np.linspace(0.00053, 0.00017, len(quill)), M.GOLD, 6)


def shoulder(mesh, side, index):
    # A tapered upper arm and an aerofoil with a deep trailing edge over
    # the quills. Each is carried by its own bone about the shared elbow.
    mesh.joint = ARMS + index
    a, u = np.meshgrid(np.linspace(0.0, 2 * pi, 65), np.linspace(0.0, 1.0, 51))
    r = np.sin(pi * u) ** 0.66
    x = r * ((0.221 - 0.157 * u) * np.cos(a) - 0.014)
    y = r * (0.109 - 0.089 * u) * np.sin(a)
    z = side * (-0.047 + (ARM + 0.049) * u)
    arm = xyz(x, y, z)
    mesh.surface(arm, M.SCAPULAR, closed=True)
    # Short, overlapping enamel panels across the flight muscles.
    for j in range(4):
        u0 = 0.552 + 0.076 * j
        s, v = np.meshgrid(np.linspace(-1.0, 1.0, 11), np.linspace(0.0, 1.0, 23))
        pos = u0 + 0.108 * v + 0.046 * s * np.sin(pi * v) ** 0.661
        theta = 0.303 + 1.821 * v
        r = np.sin(pi * pos) ** 0.66
        thick = (0.0046 + 0.006 * (1.0 - s * s)) * np.sin(pi * v)
        cap = xyz(
            r * ((0.221 - 0.157 * pos) * np.cos(theta) - 0.014) + thick * np.cos(theta),
            (r * (0.109 - 0.089 * pos) + thick) * np.sin(theta),
            side * (-0.047 + (ARM + 0.049) * pos),
        )
        mesh.surface(cap, M.MANTLE)
        mesh.wire(cap[2:-2, 5], np.linspace(0.0017, 0.00043, len(cap) - 4), M.GOLD, 6)
    for k in (3, 37, 44, 51, 58):
        line = arm[6:-5, k]
        mesh.wire(line, np.linspace(0.0028, 0.0006, len(line)), M.GOLD, 7)

    mesh.pearl((0.0, 0.0, side * ARM), 0.023, M.BRONZE, 22)

    # The leading spar has an open trailing slot. The two faces sit
    # outside the entire stack, including the raised quills, even at full fold.
    mesh.joint = 4 + index
    a, u = np.meshgrid(np.linspace(-pi / 2.0, pi / 2.0, 43), np.linspace(0.0, 1.0, 49))
    bow = np.sin(pi * u) ** 0.58
    x = 0.034 + np.cos(a) * (0.009 + 0.056 * bow)
    y = 0.0145 + 0.056 * np.sin(a)
    z = side * (-0.031 + (FOREARM + 0.076) * u)
    nose = xyz(x, y, z)
    mesh.surface(nose, M.SCAPULAR)
    mesh.wire(nose[:, 21], 0.0029, M.GOLD, 9)
    for k in (7, 34):
        mesh.wire(nose[1:-1, k], 0.0013, M.GOLD, 6)
    for edge in (0, -1):
        inside = xyz(0.031, y[edge], z[edge])
        mesh.surface(np.stack([inside, nose[edge]]), M.BRONZE)

    def lip(v, u, top, bevel):
        span = np.sin(pi * u) ** 0.634
        depth = 0.028 + (0.162 if top else 0.114) * span
        x = 0.034 - depth * v
        y = 0.056 + (0.016 * span * np.sin(pi * v) ** 0.84 + 0.0027) * (1.0 - bevel)
        z = side * (-0.031 + (FOREARM + 0.076) * u)
        return xyz(x, 0.0145 + (y if top else -y), z)

    w, u = np.meshgrid(np.linspace(0.0, 1.0, 21), np.linspace(0.0, 1.0, 49))
    for top in (True, False):
        outer = lip(w, u, top, 0.0)
        seat = lip(w, u, top, 1.0)
        mesh.surface(outer, M.ENAMEL)
        mesh.surface(seat, M.BRONZE)
        for k in (0, -1):
            mesh.surface(np.stack([seat[:, k], outer[:, k]]), M.GOLD)
            mesh.surface(np.stack([seat[k], outer[k]]), M.GOLD)
        mesh.wire(outer[:, -1], 0.0018, M.GOLD)
    # A recessed elbow tongue joins the arm to the underside of the
    # spar. The tongue ends below the lowest leaf of the fan.
    a, v = np.meshgrid(np.linspace(0.0, 2 * pi, 47), np.linspace(0.0, 1.0, 23))
    r = np.sin(pi * (v * 0.615 + 0.044)) ** 0.683
    x = -0.009 + 0.041 * r * np.cos(a)
    y = -CARRIAGE - 0.019 + (CARRIAGE - 0.024) * v
    z = side * (0.031 * v + 0.031 * r * np.sin(a))
    joint = xyz(x, y, z)
    mesh.surface(joint, M.BRONZE, closed=True)
    mesh.wire(joint[12], 0.0018, M.GOLD, 6)
    # Short inserts in the channel carry the rotating quill roots.
    for j, (tract, cover, f) in enumerate(quills()):
        height = spacer(j)
        z = side * FOREARM * station(tract, f)
        mesh.rod((0.0, height, z), (0.033, height, z), 0.00064, M.BRONZE, 7)

    # A tapered end cap closes the forward edge at the wrist.
    t, v = np.meshgrid(np.linspace(-pi / 2.0, pi / 2.0, 27), np.linspace(0.0, 1.0, 18))
    r = np.cos(v * pi / 2.0)
    tip = xyz(
        0.034 + 0.009 * r * np.cos(t) - 0.049 * v * v,
        0.0145 + 0.056 * r * np.sin(t),
        side * (FOREARM + 0.045 + 0.062 * v),
    )
    mesh.surface(tip, M.SCAPULAR)
    mesh.surface(np.stack([tip[:, 0], tip[:, -1]]), M.BRONZE)
    mesh.wire(tip[:, 13], np.linspace(0.0028, 0.00043, len(v)), M.GOLD, 7)

    # Ridged lesser coverts shingle the upper surface from elbow to wrist.
    s, v = np.meshgrid(np.linspace(-1.0, 1.0, 13), np.linspace(0.0, 1.0, 28))
    for j in range(8):
        middle = 0.061 + 0.11 * j
        width = 0.061 * np.sin(pi * v) ** 0.63
        along = middle + 0.104 * v + s * width
        chord = 0.935 * v + 0.013
        shield = lip(chord, along, True, 0.0)
        shield[:, :, 1] += np.sin(pi * v) * (0.004 + 0.008 * (1.0 - s * s))
        mesh.surface(shield, M.MANTLE)
        for k in (0, -1):
            bed = lip(chord[:, k], along[:, k], True, 0.0)
            mesh.surface(np.stack([bed, shield[:, k]]), M.BRONZE)
        mesh.wire(shield[1:-1, 6], np.linspace(0.0017, 0.0004, len(shield) - 2), M.GOLD, 6)


def wing(mesh, side, index):
    shoulder(mesh, side, index)
    for j, (tract, cover, f) in enumerate(quills()):
        mesh.joint = 6 + index * FAN + j
        if tract == "hand":
            length = 1.774 - 1.041 * f**0.898
            width = 0.112 - 0.016 * f
            sweep = -0.226 + 0.173 * f
        elif tract == "forearm":
            length = 0.746 - 0.126 * f
            width = 0.093 - 0.016 * f
            sweep = -0.056 + 0.027 * f
        else:
            length = 0.616 - 0.091 * f
            width = 0.073 - 0.015 * f
            sweep = -0.029 - 0.008 * f
        if cover:
            length = 0.538 * length + 0.027
            width *= 0.799
            sweep *= 0.338
        feather(mesh, side, length, width, M.COVERT if cover else M.PLUME, sweep, root=0.0001)


def build_swallow():
    mesh = Workshop()
    breast(mesh)
    head(mesh)
    feet(mesh)
    for index, side in enumerate((1.0, -1.0)):
        wing(mesh, side, index)
    for j in range(RECTRICES):
        mesh.joint = TAIL_BASE + j
        f = (j - 4) / 4.0
        feather(mesh, 1.0, 0.673 + 0.948 * abs(f) ** 2.67, 0.101, M.PLUME, 0.071 * f, root=0.0)
    return mesh


def wing_pose(side, opening, phase, effort, steering):
    # Swing the shoulder clear before extending the folded elbow. The wrist
    # lags the shoulder at reversal and sweeps aft during recovery.
    lift = 1.0 - (1.0 - opening) ** 2.48
    drive = phase + 0.156 * sin(phase) + side * 0.093 * steering
    stroke = effort * sin(drive)
    recovery = effort * cos(drive - 0.37)
    elevation = 0.104 + lift * (0.012 + 0.491 * stroke + 0.048 * recovery + 0.078 * side * steering)
    sweep = -1.057 + lift * (0.831 - 0.151 * recovery)
    arm = (
        translate(SHOULDER * (1.0, 1.0, side))
        @ rotate(x=-side * elevation)
        @ rotate(y=side * sweep)
    )
    elbow = location(arm, (0.0, 0.0, side * ARM))
    bank = 0.141 + 0.756 * stroke - 0.262 * recovery + 0.092 * side * steering
    fold = -1.677 + lift * (bank + 1.677)
    washout = 0.038 + lift * (0.008 - 0.127 * recovery)
    fore_sweep = 1.488 + lift * (-1.073 + 0.182 * recovery)
    plane = translate(elbow) @ rotate(x=-side * fold) @ rotate(z=washout)
    forearm = plane @ translate((0.0, CARRIAGE, 0.0)) @ rotate(y=side * fore_sweep)

    leaves = []
    for tract, cover, f in quills():
        if tract == "hand":
            closed = -1.378 + 0.27 * f + 0.089 * sin(pi * f)
            delay = 0.34 * (1.0 - f)
            lead = -0.31 - 0.144 * effort * cos(drive - delay) - 0.061 * recovery
            spread = lead * (1.0 - f) - 1.351 * f + 0.069 * sin(pi * f)
        elif tract == "forearm":
            closed = -1.064 - 0.343 * f
            spread = -1.413 - 0.136 * f - 0.022 * recovery
        else:
            closed = -1.396 - 0.159 * f
            spread = -1.614 - (0.457 - 0.153 * stroke * stroke) * f - 0.055 * recovery
        if cover:
            closed += 0.041
            spread += 0.062 * (1.0 - f)
        angle = closed + opening * (spread - closed)
        # Rotation in one plane preserves the gap at any angle.
        root = translate((0.0, spacer(len(leaves)), side * FOREARM * station(tract, f)))
        leaves.append(forearm @ root @ rotate(y=side * (angle - fore_sweep)))
    return arm, forearm, leaves


def head_pose(gaze, tilt, cant):
    # The outer rims must stay in front of the neck plane. In head space
    # their worst projection onto that plane is x*eye.x + r*(eye.y*cos(d)
    # - eye.z*sin(abs(d))). Solve for the remaining roll about the bill.
    gaze = min(0.75, max(-0.75, gaze))
    tilt = min(0.63, max(-0.68, tilt))
    x, y, z = NECK_AXIS @ rotate(y=gaze, z=tilt)[:3, :3]
    target = (0.052 - x * EYE_AXIS[0]) / (hypot(y, z) * hypot(*EYE_AXIS[1:]))
    limit = atan2(EYE_AXIS[1], EYE_AXIS[2]) - asin(min(1.0, max(-1.0, target)))
    center = atan2(z, y)
    turn = cant + 0.31 * gaze - center
    # Take up the final part of the travel gradually as the bird bows.
    free = 0.734 * limit
    if abs(turn) > free:
        extra = limit - free
        turn = copysign(free + extra * tanh((abs(turn) - free) / extra), turn)
    return rotate(x=center + turn, y=gaze, z=tilt, pivot=HEAD)


def pose(
    opening,
    phase,
    gaze,
    tilt,
    call=0.0,
    trail=0.0,
    effort=1.0,
    tuck=None,
    blink=0.0,
    steering=0.0,
    cant=0.0,
):
    """All lengths are set once by the model. Animate only translations and rotations."""
    head_motion = head_pose(gaze, tilt, cant)
    bill = head_motion @ rotate(z=-0.169 * call, pivot=(0.68, 0.175, 0.0))
    thigh, shin, toes, rear = leg_pose(opening if tuck is None else tuck)
    pins = [np.eye(4), head_motion, bill, toes]
    wings = [wing_pose(side, opening, phase, effort, steering) for side in (1.0, -1.0)]
    pins.extend(forearm for _, forearm, _ in wings)
    for _, _, leaves in wings:
        pins.extend(leaves)
    rudder = (0.089 * trail + 0.158 * steering) * (0.29 + 0.71 * opening)
    rake = 0.142 * (1.0 - opening) + opening * (
        0.098 + effort * (0.114 * sin(phase) - 0.079 * cos(phase))
    )
    base = translate(TAIL) @ rotate(
        x=(-0.393 * steering + 0.107 * trail) * (0.37 + 0.63 * opening), z=rake, y=rudder
    )
    for j in range(RECTRICES):
        f = (j - 4) / 4.0
        wide = f * (0.183 + opening * (0.229 + 0.056 * effort * cos(phase - 0.42)))
        rank = 4 - 2 * abs(j - 4) + int(j > 4)
        pins.append(base @ translate((0.0, 0.024 * rank, 0.0)) @ rotate(y=wide - pi * 0.5))
    for side in (-1.0, 1.0):
        center, axes = eye_frame(side)
        # A circular shutter makes half a revolution about the local X axis.
        hinge = translate(center)
        hinge[:3, :3] = axes
        inverse = np.eye(4)
        inverse[:3, :3] = axes.T
        inverse[:3, 3] = -axes.T @ center
        cap = rotate(x=-pi + 0.056 + blink * (pi - 0.164))
        pins.append(head_motion @ hinge @ cap @ inverse)
    pins.extend(arm for arm, _, _ in wings)
    pins.extend((thigh, shin, *rear))
    return np.asarray(pins)
