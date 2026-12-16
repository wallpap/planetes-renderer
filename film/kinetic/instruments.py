"""Shell receiver, pinned cylinder, astrolabe, and the two harbour moorings."""

from math import cos, pi, sin

import numpy as np

from assets import rotate, xyz

from .mesh import Material as M
from .mesh import Workshop

X, Y, Z = np.eye(3)
HINGE = np.array([0.0, 0.241, -0.523])
PEARL = np.array([0.0, 0.248, 0.121])
PITCH = 0.029
BAR_COUNT = 25
PAD_HEIGHT = 0.784 + 0.057 / 2.0


def shell_valve(m, upper):
    """The two lips have a common outline, meeting at the pin behind the pearl."""
    side = 1.0 if upper else -1.0
    a, v = np.meshgrid(np.linspace(-1.0, 1.0, 385), np.linspace(0.0, 1.0, 74))
    phase = pi * 19.0 * a + 0.13 * np.sin(13.0 * a + 2.131 * v)
    ribs = 0.71 * np.cos(phase) + 0.23 * np.cos(2.0 * phase) + 0.06 * np.cos(3.0 * phase)
    rim = 1.0 + 0.017 * ribs + 0.006 * np.sin(173.0 * a) + 0.0031 * np.cos(389.0 * a)
    angle = 1.263 * a
    reach = v * rim
    x = (0.071 + 0.71 * reach) * np.sin(angle)
    z = reach * (0.163 + 1.02 * np.cos(angle))
    rise = np.sin(pi * v) ** 0.807 * (1.0 - a * a) ** 0.71
    interior = 0.033 + 0.159 * rise
    ridge = (0.012 + 0.013 * v) * ribs * np.sqrt(v)
    stria = 0.00114 * np.sin(v * 218.0 + 0.481 * ribs) + 0.00109 * np.cos(811.0 * v + 5.0 * a)
    outer = xyz(x, side * (interior + 0.031 * rise + ridge + stria), z) + HINGE
    inside = xyz(x, side * (interior - 0.022 + ridge * 0.39), z) + HINGE
    m.surface(outer, M.SHELL)
    m.surface(inside, M.NACRE)
    for part in [np.s_[0, :], np.s_[-1, :], np.s_[:, 0], np.s_[:, -1]]:
        m.surface(np.stack([outer[part], inside[part]]), M.GOLD)
    m.wire(inside[-1], 0.007, M.GOLD)
    m.wire(outer[-1], 0.005, M.GOLD)
    for j in range(1, 19):
        col = round(j * 384 / 19)
        points = outer[3:, col]
        m.wire(points, np.linspace(0.001, 0.0042, len(points)), M.GOLD, 6)
        if j % 2:
            m.pearl(inside[-4, col] + (0.0, -0.004 * side, 0.0), 0.014, M.PEARL)
    if upper:
        # Bed the compass medallion below the lowest of the scalloped ribs.
        # Its back disappears into the lid and the filigree clears every rib.
        boss = inside[37, 192] - 0.019 * Y
        m.wheel(boss, Y, 0.201, 0.046, M.BRONZE, steps=96)
        m.wheel(boss - 0.023 * Y, Y, 0.191, 0.009, M.EBONY, steps=96)
        c = boss - 0.029 * Y
        m.ring(c, Y, 0.173, 0.006, M.GOLD)
        m.ring(c, Y, 0.192, 0.0031, M.GOLD)
        m.array(32, c, Y, 0.164, 0.014, 0.004, 0.004, M.PEARL)
        for a in range(8):
            theta = a * pi / 4
            direction = np.array([cos(theta), 0.0, sin(theta)])
            tangent = np.cross(Y, direction)
            tip = c + direction * (0.164 if a % 2 == 0 else 0.103)
            for sign in (-1.0, 1.0):
                foot = c + 0.039 * direction + sign * 0.018 * tangent
                m.rod(foot, tip, 0.004, M.GOLD, 9)
            if a % 2:
                m.pearl(c + 0.131 * direction, 0.008, M.PEARL, 12)
        m.ring(c, Y, 0.044, 0.006, M.GOLD)
        m.pearl(c, 0.041, M.GEM, 24)
        m.pearl(c - 0.039 * Y, 0.011, M.LAMP)


def build_shell():
    m = Workshop()
    shell_valve(m, False)
    m.wheel(HINGE, X, 0.043, 0.537, M.BRONZE, steps=40)
    for j in range(7):
        v = HINGE + X * (j - 3) * 0.077
        m.wheel(v, X, 0.058, 0.064, M.GOLD, steps=38)
        m.ring(v, X, 0.058, 0.0034, M.SILK, 36)
    # The stand is short enough to nest between both fluted valves.
    m.wheel(PEARL - 0.132 * Y, Y, 0.243, 0.054, M.BRONZE)
    m.ring(PEARL - 0.105 * Y, Y, 0.189, 0.014, M.GOLD)
    m.ring(PEARL - 0.088 * Y, Y, 0.126, 0.012, M.CHROME)
    m.pearl(PEARL, 0.129, M.CRYSTAL, 68)
    m.joint = 1
    shell_valve(m, True)
    m.joint = 2
    m.gear(PEARL - 0.095 * Y, Y, 0.206, 41, 0.017, M.GOLD, 0.156)
    m.array(24, PEARL - 0.084 * Y, Y, 0.189, 0.022, 0.006, 0.006, M.EBONY)
    for i in range(7):
        angle = i * 2 * pi / 7
        xz = np.array([cos(angle), 0.0, sin(angle)])
        m.pearl(PEARL + xz * 0.167 - 0.073 * Y, 0.016, M.RUBY if i == 0 else M.PEARL, 14)
    return m


def shell_pose(opening, phase):
    pivot = PEARL - 0.095 * Y
    return np.array([np.eye(4), rotate(x=-opening, pivot=HINGE), rotate(y=phase, pivot=pivot)])


def build_cylinder():
    m = Workshop()
    m.wheel((0, 0, 0), X, 0.449, 2.238, M.BRONZE, steps=167, bevel=0.011)
    m.wheel((0, 0, 0), X, 0.071, 3.18, M.EBONY)
    for side in (-1.0, 1.0):
        for x, r, d, metal in [
            (1.131, 0.486, 0.071, M.GOLD),
            (1.182, 0.441, 0.027, M.EBONY),
            (1.226, 0.414, 0.073, M.BRONZE),
            (1.279, 0.287, 0.047, M.GOLD),
            (1.314, 0.191, 0.111, M.CHROME),
            (1.387, 0.182, 0.033, M.BRONZE),
        ]:
            m.wheel((x * side, 0, 0), X, r, d, metal, steps=96, bevel=0.004)
        m.gear((1.218 * side, 0, 0), X, 0.445, 53, 0.047, M.GOLD, 0.337)
        for i in range(16):
            angle = i * pi / 8
            y, z = 0.39 * cos(angle), 0.39 * sin(angle)
            m.wheel((side * 1.17, y, z), X, 0.021, 0.017, M.EBONY, steps=12)
    # Thirty-two stations per revolution. A real protruding stud plucks
    # each tooth as it passes the contact line.
    for j in range(BAR_COUNT):
        x = (j - 12) * 0.084
        m.ring((x - 0.042, 0.0, 0.0), X, 0.449, 0.0034, M.GOLD, 76, 6)
        for i in range(32):
            if not stud(j, i):
                continue
            angle = i * pi / 16.0
            d = Y * cos(angle) + Z * sin(angle)
            m.wheel(X * x + 0.469 * d, d, 0.021, 0.058, M.GOLD, steps=10)
            m.pearl(X * x + 0.495 * d, 0.019, M.LAMP if j == 12 else M.GOLD, 10)
    m.joint = 1
    m.solid((0.0, -0.328, 0.994), (1.54, 0.153, 0.276), M.EBONY, 0.152, 40)
    m.solid((0.0, -0.163, 0.897), (1.491, 0.022, 0.126), M.BRONZE, 0.13, 28)
    for side in (-1.0, 1.0):
        m.solid((side * 1.43, -0.091, 0.0), (0.079, 0.421, 0.571), M.BRONZE, 0.169, 24)
        m.wheel((side * 1.47, 0.0, 0.0), X, 0.231, 0.159, M.GOLD, steps=52)
        m.curve(
            [
                (side * 1.43, 0.273, -0.35),
                (side * 1.29, 0.551, -0.27),
                (side * 1.42, 0.687, 0.727),
                (side * 1.437, -0.139, 0.961),
            ],
            0.037,
            M.GOLD,
        )
    for j in range(BAR_COUNT):
        x = (j - 12) * 0.084
        m.joint = j + 2
        length = 0.73 - 0.011 * j
        z = 0.486 + length * 0.5
        m.solid((x, -0.098, z), (0.036, 0.012, length * 0.5), M.CHROME, 0.137, 16)
        m.solid((x, -0.087, 0.527), (0.031, 0.014, 0.041), M.GOLD, 0.314, 12)
        m.solid(
            (x, -0.086, 0.49), (0.023, 0.018, 0.012), M.FIREFLY if j == 12 else M.BRONZE, 0.367, 10
        )
        m.joint = 1
        m.wheel((x, -0.123, 1.007), Y, 0.023, 0.054, M.GOLD, steps=10)
        m.rod((x - 0.011, -0.095, 1.007), (x + 0.011, -0.095, 1.007), 0.003, M.EBONY, 6)
    return m


def stud(row, station):
    k = (station + 3 * row) % 32
    return (
        (k % 8 == 0)
        or (k % 5 == 0 and (3 * row + station) % 4 == 2)
        or (station % 4 == 0 and row == 12)
    )


def cylinder_pose(angle):
    joints = [rotate(x=angle), np.eye(4)]
    tick = (pi * 0.552 - angle) * 16.0 / pi
    station = round(tick)
    for j in range(BAR_COUNT):
        lift = 0.0
        if stud(j, station):
            f = station - tick
            lift = 0.039 * np.exp(-140.0 * f * f)
            if f > 0.0:
                lift += 0.021 * sin(f * 61.0) * np.exp(-7.0 * f)
        joints.append(rotate(x=lift, pivot=(0.0, -0.098, 1.053)))
    return np.asarray(joints)


def gear_set(m, center, radius, count, axis, metal):
    r = radius
    m.gear(center, axis, r, count, 0.052, metal, r * 0.761)
    m.ring(center + 0.023 * axis, axis, r * 0.817, 0.006, M.GOLD, 64)
    m.wheel(center, axis, 0.076, 0.103, M.BRONZE, steps=32)
    m.wheel(center + 0.053 * axis, axis, 0.048, 0.021, M.GOLD, steps=28)
    m.pearl(center + 0.063 * axis, 0.029, M.RUBY, 16)
    for i in range(6):
        direction = X * cos(i * pi / 3) + Y * sin(i * pi / 3)
        m.rod(center + direction * 0.05, center + direction * (radius * 0.799), 0.018, metal, 10)


def build_dial():
    m = Workshop()
    m.wheel((0.0, 0.0, -0.108), Z, 1.187, 0.086, M.EBONY, 0.871, 144)
    m.wheel((0.0, 0.0, -0.118), Z, 0.948, 0.071, M.DIAL, steps=144)
    for r, wire, finish in [
        (1.187, 0.036, M.BRONZE),
        (1.163, 0.009, M.GOLD),
        (1.098, 0.006, M.GOLD),
        (0.989, 0.011, M.GOLD),
        (0.939, 0.009, M.CHROME),
        (0.903, 0.021, M.BRONZE),
        (0.858, 0.006, M.GOLD),
        (0.531, 0.004, M.GOLD),
        (0.179, 0.004, M.GOLD),
    ]:
        m.ring((0.0, 0.0, -0.034), Z, r, wire, finish, 164)
    # The scales are actual radial inlays, visible edge-on.
    big = np.arange(240) % 20 == 0
    little = np.arange(240) % 4 == 0
    length = np.where(big, 0.103, np.where(little, 0.062, 0.029))
    width = np.where(big, 0.014, np.where(little, 0.0068, 0.0047))
    m.array(240, (0.0, 0.0, -0.041), Z, 1.142, length, width, 0.021, M.GOLD)
    m.array(60, (0.0, 0.0, -0.032), Z, 0.978, 0.029, 0.005, 0.008, M.PEARL)
    for i in range(12):
        ang = i * pi / 6.0
        center = 1.033 * xyz(cos(ang), sin(ang), 0.0)
        m.pearl(center - 0.031 * Z, 0.021, M.GEM if i % 3 else M.LAMP)
    m.joint = 1
    gear_set(m, np.zeros(3), 24 * PITCH / 2.0, 24, Z, M.GOLD)
    for j in range(6):
        m.joint = j + 2
        center = xyz(cos(j * pi / 3.0), sin(j * pi / 3.0), 0.0) * (24 + 15) * PITCH / 2.0
        gear_set(m, center, 15 * PITCH / 2.0, 15, Z, M.GOLD if j % 2 else M.BRONZE)
    # Hour, minute and seconds hands with a hollow leaf and a counterweight.
    for i, (length, width) in enumerate([(0.617, 0.063), (0.892, 0.033), (1.018, 0.012)]):
        m.joint = 8 + i
        z = 0.109 + i * 0.041
        metal = M.SILK if i == 2 else M.GOLD
        m.rod((-0.12, 0.0, z), (0.37 * length, 0.0, z), width * 0.37, metal)
        for side in (-1.0, 1.0):
            m.curve(
                [
                    (0.18 * length, 0.0, z),
                    (0.57 * length, width * side * 0.49, z),
                    (0.47 * length, side * 2.23 * width, z),
                    (length, 0.0, z),
                ],
                width * 0.196,
                metal,
            )
        m.pearl((-0.117, 0.0, z), 0.021, M.LAMP)
        m.wheel((0.0, 0.0, z), Z, 0.067 - i * 0.009, 0.049, M.GOLD, steps=32)
    m.pearl((0.0, 0.0, 0.215), 0.041, M.GEM, 32)
    return m


def dial_pose(angle):
    gears = [np.eye(4), rotate(z=angle)]
    for i in range(6):
        polar = i * pi / 3.0
        center = xyz(cos(polar), sin(polar), 0.0) * (24 + 15) * PITCH / 2.0
        offset = polar + 1.5 * pi - pi / 15.0
        gears.append(rotate(z=offset - angle * 24.0 / 15.0, pivot=center))
    hands = [rotate(z=2.439 - angle / 12.0), rotate(z=0.873 - angle), rotate(z=4.722 - angle * 2.35)]
    return np.array(gears + hands)


def build_astrolabe():
    m = Workshop()
    for r, b, metal in [
        (2.346, 0.031, M.GOLD),
        (2.283, 0.014, M.BRONZE),
        (2.116, 0.021, M.GOLD),
        (2.06, 0.008, M.CHROME),
    ]:
        m.ring((0.0, 0.0, 0.0), Z, r, b, metal, 256)
    m.wheel((0.0, 0.0, -0.011), Z, 2.335, 0.015, M.EBONY, 2.126, 240)
    m.array(
        360,
        (0.0, 0.0, 0.009),
        Z,
        2.29,
        np.where(np.arange(360) % 15 == 0, 0.183, np.where(np.arange(360) % 5 == 0, 0.11, 0.063)),
        0.009,
        0.018,
        M.GOLD,
    )
    for i in range(24):
        theta = i * pi / 12
        d = xyz(sin(theta), cos(theta), 0.0)
        m.pearl(d * 2.155 + 0.028 * Z, 0.031, M.FIREFLY if i % 6 == 0 else M.PEARL)
        if i % 6 == 0:
            m.wheel(d * 2.357, d, 0.103, 0.151, M.BRONZE, steps=24)
            m.wheel(d * 2.441, d, 0.079, 0.044, M.GOLD, steps=20)
    for i, r in enumerate([1.986, 1.796, 1.594]):
        m.joint = 1 + i
        m.ring((0.0, 0.0, 0.0), Z, r, 0.021, M.GOLD, 212)
        m.wheel((0.0, 0.0, 0.0), Z, r + 0.019, 0.042, M.BRONZE, r - 0.051, 184)
        m.ring((0.0, 0.0, 0.0), Z, r - 0.049, 0.007, M.GOLD, 164)
        m.array(84, (0.0, 0.0, 0.021), Z, r, 0.037, 0.011, 0.008, M.PEARL)
        # Bearings bridge the radial gap along the actual axis of each gimbal.
        axis = Y if i != 1 else X
        for sign in (-1.0, 1.0):
            side = sign * axis
            m.pearl(r * side, 0.067, M.CHROME)
            m.wheel((r + 0.068) * side, axis, 0.044, 0.181, M.GOLD, steps=24)
            m.wheel((r + 0.116) * side, axis, 0.062, 0.039, M.BRONZE, steps=24)
        # Recessed enamel indexes sit on the annulus. Each fits within
        # its own gimbal's radial allowance through the entire revolution.
        for j in range(4):
            angle = pi * (0.25 + 0.5 * j)
            marker = (r - 0.021) * xyz(cos(angle), sin(angle), 0.0) + 0.026 * Z
            m.wheel(marker, Z, 0.027, 0.014, M.GOLD, steps=24)
            m.pearl(marker + 0.008 * Z, 0.018, M.FIREFLY if j == 0 else M.GEM, 16)
    return m


def astrolabe_pose(phase, opening=1.0):
    outside = rotate(y=0.874 * sin(phase + 0.32) * opening)
    inside = outside @ rotate(x=0.96 * cos(0.78 * phase - 0.33) * opening)
    centre = inside @ rotate(y=-1.13 * cos(0.473 * phase + 0.72) * opening)
    return np.array([np.eye(4), outside, inside, centre])


def build_mooring():
    m = Workshop()
    profile = [
        (0.001, -0.11),
        (0.52, -0.11),
        (0.516, 0.025),
        (0.441, 0.081),
        (0.339, 0.093),
        (0.316, 0.147),
        (0.236, 0.186),
        (0.161, 0.291),
        (0.124, 0.442),
        (0.129, 0.603),
        (0.176, 0.685),
        (0.239, 0.716),
        (0.241, 0.76),
        (0.001, 0.76),
    ]
    m.lathe((0.0, 0.0, 0.0), Y, profile, M.BRONZE, 96)
    for y, r, w in [
        (0.041, 0.49, 0.014),
        (0.081, 0.446, 0.011),
        (0.151, 0.307, 0.017),
        (0.287, 0.166, 0.011),
        (0.599, 0.131, 0.011),
        (0.723, 0.241, 0.008),
    ]:
        m.ring((0.0, y, 0.0), Y, r, w, M.GOLD)
    m.wheel((0.0, 0.469, 0.0), Y, 0.131, 0.201, M.DIAL, steps=80)
    m.wheel((0.0, 0.784, 0.0), Y, 0.406, 0.057, M.EBONY, steps=84)
    m.ring((0.0, 0.811, 0.0), Y, 0.396, 0.009, M.GOLD)
    m.array(72, (0.0, 0.815, 0.0), Y, 0.367, 0.093, 0.011, 0.006, M.GOLD)
    for i in range(12):
        angle = i * pi / 6.0
        offset = xyz(sin(angle), 0.0, cos(angle))
        m.rod(0.365 * offset + 0.103 * Y, 0.121 * offset + 0.35 * Y, 0.013, M.GOLD)
    return m
