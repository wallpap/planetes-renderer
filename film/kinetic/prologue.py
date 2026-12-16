"""Act I. A signal in a music box, the listening shore and the first flight."""

from math import pi, sin

from assets import rotate

from .aviary import PERCH
from .environments import BLUE, DAWN, DAY
from .instruments import PAD_HEIGHT, PEARL, astrolabe_pose, cylinder_pose
from .movement import (
    bill,
    chamber,
    dust,
    echo,
    eye,
    lamp,
    pen,
    shell,
    shore,
    spark,
    swallow,
)
from .optics import Camera, mix, smooth, vector

FIRST = vector(-1.246, PERCH, 0.13)
BOX = vector(0.591, 0.002, 0.208)


def receiver(m):
    t, k = m.t, m.k
    pulse = m.pulse(t)
    if m.shot.name == "pins":
        target = vector(-0.231 + 0.438 * k, -0.049, 0.465)
        cam = m.camera(target, 1.207, 0.512 - 0.251 * k, 0.501, 0.026, -0.11)
        cam.focus += 0.227 * (1.0 - smooth(0.327, 1.321, t))
        scene = chamber(cam, target, (-0.561, 0.76, 0.379), extent=1.7, exposure=0.741)
        scene.place("cylinder", joints=cylinder_pose(0.773 * t), energy=0.117 + 0.947 * pulse)
        spark(scene, (0.0, -0.064, 0.497), 0.035, 0.073 + 0.717 * pulse)
    elif m.shot.name == "key":
        aim = BOX + PEARL
        cam = m.camera(aim, 1.413, -0.64 + 0.467 * k, 0.543, 0.027, -0.074)
        scene = shore(cam, BLUE, BOX, brightness=0.784)
        item = shell(scene, BOX, 0.846 + 0.037 * k, t, 0.083 + 0.922 * pulse)
        cam.focus_at(item.point(PEARL) + (0.0, 0.041, 0.108))
        dust(scene, aim, 0.97, 0.657)
    else:
        target = FIRST + (0.471, 0.265, 0.211)
        cam = m.camera(target, 1.193, 0.149, 0.076, 0.023, -0.062)
        scene = shore(cam, BLUE, FIRST, brightness=0.871)
        bird = swallow(
            scene,
            FIRST,
            t,
            tilt=0.076 * smooth(6.74, 7.94, t),
            gaze=-0.041 + 0.113 * smooth(7.18, 8.44, t),
            power=0.24 + 0.77 * pulse,
        )
        cam.focus_at(eye(bird))
        cam.focus += 0.141 * (1.0 - smooth(0.11, 1.21, m.age))
        spark(
            scene,
            eye(bird) + (0.014, 0.024, 0.102),
            0.021,
            (0.066 + 0.413 * pulse) * smooth(6.929, 7.113, t),
        )
        dust(scene, target, 1.44, 0.531)
    return scene


def establishing(m):
    t, k = m.t, m.k
    if m.shot.name == "title":
        # The moon and the first call set the spacing of the title.
        target = vector(-0.58 + 0.851 * k, 1.758, 0.12)
        cam = m.camera(target, 8.43, -0.118, -0.129, 0.00031)
        scene = shore(cam, BLUE, (0.0, 0.0, 0.0), 9.4, 0.676, 0.327, False)
        dust(scene, (0.0, 0.62, 1.0), 4.6, 1.18, 1733, 4)
        return scene
    if m.shot.name == "beacons":
        eye_point = vector(-1.36 + 2.74 * k, 0.317 + 0.42 * k, 4.0 - 4.21 * k)
        direction = vector(0.117 - 0.182 * k, 0.113 - 0.19 * k, -1.0)
        cam = Camera(eye_point, eye_point + direction, m.shot.angle, -0.049 + 0.071 * k)
        scene = shore(cam, BLUE, (0.,0.,-3.), 5.34, 0.764, 0.462, False)
        for i in range(2):
            q = vector(1.37 - 2.671 * k + 0.641 * i, 0.231 + 0.417 * sin(pi * k + i * 0.581), -3.82 + 1.581 * k - 0.631 * i)
            energy = smooth(0., 0.17, k) * smooth(1., 0.79, k)
            spark(scene, q, 0.106, (0.694 + 0.636 * m.pulse(m.age - i * 0.419)) * energy, i)
            dust(scene, q, 0.37, 1.831 * energy, 213, 4)
        return scene
    aim = vector(-1.146 + 0.434 * k, 0.824, 0.0)
    cam = m.camera(aim, 8.39, 0.167 - 0.269 * k, -0.019, 0.0023)
    scene = shore(cam, BLUE, aim, 7.1, 0.727)
    glance = smooth(24.03, 24.92, t)
    bird = swallow(
        scene,
        FIRST,
        t,
        gaze=-0.536 + 0.569 * glance,
        tilt=0.102 - 0.311 * smooth(26.92, 27.64, t),
        pitch=-0.043 * glance,
        power=0.287,
    )
    cam.focus_at(eye(bird))
    shell(scene, BOX, 0.181, t, 0.114)
    dust(scene, aim, 3.67, 0.868)
    return scene


def listen(m):
    t, k = m.t, m.k
    which = m.shot.name
    light = m.pulse(t - 29.526)
    lid = 0.181 + 0.997 * smooth(30.077, 33.46, t)
    if which == "pearl":
        cam = m.camera(BOX + (0.19, 0.362, 0.041), 2.814, -0.513 + 0.508 * k, 0.422, 0.017)
    elif which == "listen":
        cam = m.camera(vector(-0.332, 0.642, 0.14), 3.893, 0.314, 0.063, 0.0094)
    elif which == "reverie":
        target = FIRST + (0.538 + 0.138 * k, 0.176 - 0.137 * k, 0.282)
        cam = m.camera(target, 1.318, 0.383 + 0.311 * k, 0.053 - 0.109 * k, 0.021, -0.127)
    elif which == "answer":
        cam = m.camera(FIRST + (0.572, 0.144, 0.11), 2.317, -0.09 + 0.216 * k, 0.116, 0.014)
    elif which == "reply":
        cam = m.camera(FIRST + (0.317, 0.233, 0.091), 2.683, -0.296 + 0.151 * k, -0.066, 0.011)
    else:
        cam = m.camera(
            vector(-0.577 + 0.564 * k, 0.526, 0.217), 5.411, 0.743 - 0.135 * k, 0.546, 0.005
        )
    scene = shore(cam, BLUE, (-0.476, 0.45, 0.0), 3.27, 0.891)
    lean = smooth(32.814, 36.213, t) - smooth(41.462, 42.263, t)
    lift = smooth(41.609, 42.47, t) - smooth(49.347, 50.846, t)
    nod = smooth(51.421, 53.591, t)
    bird = swallow(
        scene,
        FIRST,
        t,
        azimuth=-0.083,
        pitch=-0.038 - 0.106 * lean + 0.041 * lift,
        gaze=0.031 + 0.167 * lean - 0.197 * lift,
        tilt=-0.206 - 0.315 * lean + 0.471 * lift - 0.182 * nod + 0.015 * sin(t * 2.44),
        call=smooth(41.57, 41.84, t) - smooth(42.137, 42.391, t),
        power=0.121 + 0.456 * light + 0.27 * lift,
    )
    jewel = shell(scene, BOX, lid, t, 0.035 + 0.397 * smooth(29.876, 32.019, t) + 0.453 * light)
    if which == "pearl":
        cam.focus_at(jewel.point(PEARL))
    elif which == "reverie":
        # A remembered note is reflected on the closed lid. Let the focus
        # travel down to the waiting beak just before it opens.
        glint = eye(bird) + (0.037, 0.016, 0.094)
        cam.focus_at(mix(glint, bill(bird), smooth(0.52, 0.974, k)))
        energy = 0.153 + 0.571 * m.pulse(m.age + 0.57)
        lamp(scene, glint + (0.129, 0.046, 0.028), 0.093, energy, 0.71)
        spark(scene, glint, 0.028, 0.37 * energy, 0.78)
    else:
        cam.focus_at(eye(bird))
    if t >= 33.02:
        echo(scene, jewel.point(PEARL), bill(bird), (t - 33.16) / 2.891, 0.0)
        if t >= 50.39:
            spark(scene, bill(bird), 0.019, 0.216 + 0.46 * nod)
        spark(scene, eye(bird) + (0.012, 0.008, 0.097), 0.029, 0.087 + 0.116 * lift)
    dust(scene, (-0.576, 0.811, 0.0), 2.11, 0.598, 926)
    return scene


def ivory(m):
    k, t = m.k, m.t
    aim = vector(0.441, 0.13, 0.08)
    cam = m.camera(aim, 3.419, -0.462 + 0.398 * k, -0.09, 0.0041, 0.139 - 0.1 * k)
    scene = chamber(cam, aim, (-0.61, 0.39, -0.86), True, 3.9)
    scene.place(
        "astrolabe", (0.55, -0.32, -3.411), rotate(z=0.44), astrolabe_pose(1.241 + 0.53 * k), 1.0, 0.53
    )
    scene.place("mooring", (0.34, -PERCH - PAD_HEIGHT, 0.0))
    bird = swallow(
        scene,
        (0.34, 0.0, 0.0),
        t,
        1.0,
        pi,
        0.076 * smooth(43.94, 44.84, t),
        gaze=0.261 - 0.508 * smooth(44.66, 45.71, t),
        tilt=-0.219 + 0.37 * smooth(44.024, 44.793, t) - 0.107 * smooth(46.0, 46.87, t),
        call=smooth(44.41, 45.31, t) - smooth(45.98, 46.76, t),
        power=0.712,
    )
    cam.focus_at(eye(bird))
    echo(scene, bill(bird), (-1.78, -0.024, 0.54), (t - 45.12) / 2.24, 1.0)
    return scene


def script(m):
    t, k = m.t, m.k
    point = pen(t)
    lift = smooth(54.46, 57.36, t)
    if m.shot.name == "leaving":
        start = vector(-0.61, 1.117, -0.912)
        point = mix(start, point, lift) + (0.0, 0.347 * sin(pi * lift), 0.0)
        aim = mix(start, point, 0.824) + (0.063, 0.0, 0.0)
        cam = m.camera(aim, 1.857, -0.453 + 0.396 * k, 0.233 + 0.29 * k, 0.024, -0.089)
    elif m.shot.name == "writing":
        cam = m.camera((0.0, 0.0, 0.0), 4.934, 0.049, 1.161, 0.0024, -0.116)
    elif m.shot.name == "foam":
        cam = m.camera((0.096 - 0.277 * k, 0.0, 0.061), 4.621, -0.193, 0.827, 0.007, -0.113)
    else:
        cam = m.camera(
            (0.281 - 0.636 * k, 0.081, -0.164), 1.661, 0.743, 0.403 - 0.217 * k, 0.022, 0.081
        )
    scene = shore(cam, DAWN, brightness=0.803, sea=0.572, tide=m.shot.name != "leaving")
    if t < 62.19:
        active = 1.0 - smooth(61.65, 62.191, t)
        cam.focus_at(point)
        lamp(scene, point, 0.048, 1.86 * active, 1.0)
        spark(scene, point, 0.012, 0.788 * active, 1.0)
        for i in range(1, 8):
            p = pen(t - 0.019 * i)
            if t < 57.38:
                p = point + vector(-0.037 * i, 0.021 * i, 0.0)
            spark(scene, p, 0.009, 0.141 * active * (1.0 - i / 9.0), float(i % 2))
        dust(scene, point, 0.226, 0.84 * active, 164, 4)
    if 62.2 < t < 67.92:
        dust(scene, (0.0, 0.0, 0.0), 2.17, 3.16, 45797, 2)
    if t > 65.1:
        dust(scene, (0.0, 0.037, -0.231), 1.9, 1.771 * smooth(65.1, 69.72, t), 1674, 4)
    return scene


def first_flight(m):
    t, k = m.t, m.k
    name = m.shot.name
    now = t - 75.811
    duration = max(0.0, now)
    leap = smooth(75.418, 77.193, t)
    phase = (t - 75.17) * 7.134 + 1.073
    open_wing = smooth(72.618, 75.261, t)
    rest = smooth(79.371, 80.88, t) - smooth(81.93, 82.96, t)
    rest += smooth(84.836, 85.785, t) - smooth(86.289, 87.37, t)
    effort = (0.041 + 0.942 * smooth(74.716, 76.353, t)) * (1.0 - 0.91 * rest)
    origin = FIRST + vector(
        1.042 * duration * duration / (1.0 + 0.276 * duration),
        1.197 * leap - 0.091 * sin(phase - 0.621) * leap * effort,
        -0.693 * duration,
    )
    origin[1] += 0.334 * max(0.0, t - 87.241) ** 1.62
    if name == "unfold":
        aim = FIRST + (-0.041, 0.076 + 0.062 * k, 0.184)
        cam = m.camera(aim, 3.413, 0.937 - 0.357 * k, 0.281 + 0.574 * k, 0.008, 0.081)
    elif name == "launch":
        cam = m.camera(origin + (0.062, 0.162, 0.0), 8.156, -0.727 + 0.382 * k, 0.038, 0.002)
    elif name == "hello":
        cam = m.camera(
            origin + (-0.347, -0.241, 0.0), 8.279, -0.462 + 0.423 * k, -0.143, 0.001, 0.053 - 0.107 * k
        )
    elif name == "skimming":
        cam = m.camera(
            origin + (-0.224, 0.011, 0.0), 5.956, 0.879 + 0.388 * k, 0.15 + 0.161 * k, 0.004, -0.137
        )
    elif name == "touch":
        cam = m.camera(
            origin + (-0.361, -0.318, 0.04), 8.351, -0.999 - 0.367 * k, 0.394, 0.0012, 0.079
        )
    else:
        cam = m.camera(
            origin + (-0.154, 0.081, 0.0),
            7.39,
            -1.323 - 0.216 * k,
            -0.179 - 0.357 * k,
            0.002,
            0.097 - 0.226 * k,
        )
    sky = DAWN if t < 81.45 else DAY
    scene = shore(cam, sky, origin, 4.1, 0.798, 0.713, t < 78.21)
    if t < 78.21:
        closing = smooth(72.723, 75.149, t)
        shell(scene, BOX, 1.137 - 0.956 * closing, t, 0.497 - 0.38 * closing)
    bank = 0.157 * sin(0.914 * now) * leap
    brace = smooth(74.57, 75.427, t) - smooth(75.427, 75.96, t)
    rock = 0.097 - 0.116 * brace + 0.21 * leap - 0.241 * smooth(77.343, 78.471, t) + 0.498 * smooth(87.436, 90.479, t)
    bird = swallow(
        scene,
        origin,
        t,
        0.0,
        0.216 * leap,
        rock,
        bank,
        open_wing,
        phase,
        effort,
        -0.129 * sin(t * 1.147),
        0.119 - 0.33 * rock,
        0.261 * smooth(76.5, 78.24, t),
        0.571,
        tail=-0.41 * brace + 0.377 * sin(phase - 0.79) * effort,
        tuck=smooth(75.84, 76.493, t),
    )
    cam.focus_at(eye(bird))
    dust(scene, origin - (0.0, 1.391, 0.0), 2.693, 0.914, 641, 4)
    if t > 75.77:
        center = origin + (-0.793, -origin[1], -0.317)
        spray = (0.284 + 0.415 * (1.0 - sin(phase))) * smooth(88.32, 87.17, t)
        dust(scene, center, 1.14, spray, 594, 3)
    return scene


def block(m):
    t = m.shot.start
    if t < 9.71:
        return receiver(m)
    if t < 28.71:
        return establishing(m)
    if t == 43.77:
        return ivory(m)
    if t < 54.32:
        return listen(m)
    if t < 71.60:
        return script(m)
    return first_flight(m)
