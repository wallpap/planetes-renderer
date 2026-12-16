"""Act II. The two halves of the mechanism fall out of step."""

from math import cos, pi, sin

from assets import rotate

from .aviary import PERCH
from .cosmos import deck, earth, saturn, water
from .environments import DAWN, POLAR, ROSE
from .instruments import (
    PAD_HEIGHT,
    PEARL,
    astrolabe_pose,
    cylinder_pose,
    dial_pose,
)
from .movement import (
    bill,
    chamber,
    dust,
    echo,
    eye,
    glide,
    shell,
    shore,
    spark,
    swallow,
)
from .optics import Camera, Scene, smooth, vector


def atmosphere(m):
    k, t = m.k, m.t
    if m.shot.name == "limb":
        # The camera tracks across the sunlit limb at constant altitude.
        center = vector(0.0, -13.0, -17.0)
        aim = vector(1.741 - 2.412 * k, 0.81 - 0.321 * k, 0.0)
        cam = m.camera(aim, 7.07, -0.181 + 0.307 * k, -0.012, 0.0, -0.214 + 0.178 * k)
        scene = earth(cam, center, 13.497, (1.818 + 0.273 * k, -0.714), (0.411, 0.527, 0.46), 0.942)
        pos = vector(-3.623 + 7.273 * k, 0.336 + 0.715 * sin(pi * k), -0.743)
        glide(
            scene,
            pos,
            t,
            yaw=0.439,
            phase=5.11 * m.age,
            effort=0.554,
            bank=-0.261 + 0.654 * k,
            pitch=0.127 - 0.314 * k,
            size=0.654,
        )
        scene.light.center = pos
        dust(scene, (0.0, 0.441, 0.0), 5.3, 0.61, 753)
        return scene
    if m.shot.name == "curtain":
        center = vector(-4.71 + 9.36 * k, 2.016 + 0.279 * sin(5.0 * k), -3.0 * k)
        cam = m.camera(center + (0.291, 0.267, 0.0), 7.84, 0.762 - 0.623 * k, -0.114, 0.0, 0.023)
    else:
        center = vector(2.543 + 2.541 * k, 2.16 + 0.661 * k, -5.0 - 2.63 * k)
        cam = m.camera((2.62, 2.516, -8.31), 10.93, -0.219 + 0.261 * k, -0.071, 0.0, -0.018)
    scene = Scene(cam, POLAR.key(center, 3.2, exposure=1.094), "polar", POLAR)
    glide(
        scene,
        center,
        t,
        yaw=0.614 if m.shot.name == "curtain" else 1.18,
        phase=(t - 98.31) * 4.816,
        effort=0.51,
        bank=0.27 * sin(t * 1.083),
        pitch=0.057 + 0.16 * sin(0.681 * t),
        power=0.791,
    )
    dust(scene, center, 4.122, 0.911, 836)
    return scene


def lost(m):
    t, k = m.t, m.k
    if m.shot.name == "compass":
        center = vector(0.042, 0.0, 0.0)
        cam = m.camera(center, 5.773, 0.74 - 0.812 * k, 0.287 - 0.46 * k, 0.0023, -0.19 + 0.364 * k)
        scene = chamber(cam, center, (-0.581, 0.68, -0.673), extent=4.0)
        scene.place(
            "astrolabe", (0.0, -0.1, -3.155), rotate(y=0.13), astrolabe_pose(0.431 + m.age * 0.73)
        )
        bird = glide(
            scene,
            (-1.384 + 2.757 * k, -0.229 + 0.413 * k, 0.478),
            t,
            yaw=0.694,
            phase=4.771 * m.age,
            effort=0.537,
            pitch=0.342,
            bank=0.611 * k,
            size=0.713,
        )
        cam.focus_at(bill(bird))
        return scene
    if m.shot.name == "loose":
        c = vector(0.0, 0.12 - 0.817 * k, 0.0)
        cam = m.camera(c, 2.243, 0.13 + 0.941 * k, 0.311, 0.016, 0.187)
        scene = chamber(cam, c, (0.43, 0.696, -0.582))
        shellobj = shell(
            scene,
            c - (0.0, 0.222, 0.0),
            0.441 + 0.343 * k,
            t,
            0.714,
            turn=rotate(x=0.419 - 0.997 * k, z=0.03 - 0.597 * k),
        )
        lost = smooth(0.23, 0.62, k) * smooth(0.981, 0.713, k)
        dust(scene, shellobj.point(PEARL), 0.291, 1.77 * lost, 379, 4)
        cam.focus_at(shellobj.point(PEARL))
        return scene
    c = vector(0.048 * k, 1.126 - 2.617 * k, 0.0)
    cam = m.camera((0.0, 0.23, 0.0), 3.779, -0.622 + 0.451 * k, -0.511 + 0.763 * k, 0.003, 0.531 * k)
    scene = chamber(cam, c, (-0.41, 0.81, -0.743))
    shell(scene, c, 0.441 - 0.298 * k, t, 0.612, turn=rotate(x=-1.186 * k, z=0.73 * k))
    scene.place(
        "astrolabe",
        (0.0, 1.622, -3.611),
        rotate(x=0.59 * k, z=k),
        astrolabe_pose(0.661 * k),
        energy=0.193,
        size=1.531,
    )
    return scene


def underwater(m):
    k, t = m.k, m.t
    name = m.shot.name
    shaft = (0.317, 0.869, -0.439)
    if name == "sinking":
        c = vector(0.316 * k, 1.153 - 2.72 * k, 0.0)
        cam = m.camera(
            (0.0, 0.37 - 1.38 * k, 0.0), 4.917, -0.513 + 0.38 * k, -0.372, 0.004, -0.276 + 0.311 * k
        )
        scene = water(cam, c, shaft)
        shell(
            scene,
            c,
            0.143 + 0.374 * k,
            t,
            0.433,
            turn=rotate(x=0.086 + 2.317 * k, y=-0.763 * k, z=0.341),
        )
        dust(scene, c, 1.3, 1.44, 33, 1)
    elif name == "beneath":
        c = vector(0.047, 1.126 - 1.831 * k, -0.79 * k)
        cam = m.camera(
            c + (0.34, -0.156, 0.0), 7.285, 0.579 - 0.776 * k, -0.449, 0.003, 0.194 - 0.152 * k
        )
        scene = water(cam, c, shaft)
        bird = glide(
            scene,
            c,
            t,
            phase=0.781 + 2.31 * k,
            effort=0.46,
            bank=0.692 * k,
            pitch=-0.33 + 0.196 * k,
            yaw=0.196,
            look=0.167,
        )
        receiver = shell(
            scene,
            c + (1.534, -1.014 - 0.346 * k, -0.439),
            0.431,
            t,
            0.37,
            turn=rotate(x=0.871, y=1.422 * k),
        )
        dust(scene, receiver.point(PEARL), 0.388, 1.42, 34, 1)
    elif name == "exhale":
        c = vector(-0.51, 0.017, 0.0)
        cam = m.camera(c + (0.318, 0.259, 0.0), 2.542, 0.616 - 0.56 * k, -0.173, 0.018, -0.041)
        scene = water(cam, c, shaft, 0.934)
        rise = smooth(127.181, 129.11, t)
        bird = swallow(
            scene,
            c,
            t,
            pitch=0.079 + 0.246 * rise,
            roll=-0.113,
            wing=0.161,
            tilt=-0.227 + 0.506 * rise,
            call=sin(pi * rise),
            power=0.271 + 0.517 * rise,
            tuck=1.0,
        )
        cam.focus_at(eye(bird))
        dust(scene, bill(bird) + (0.13, 0.581, 0.0), 0.572, 1.343, 42, 1)
        spark(scene, eye(bird) + (0.016, 0.0, 0.117), 0.021, 0.361 * rise)
    else:
        c = vector(0.0, 0.0, 0.0)
        cam = m.camera(c, 5.163, 0.371 + 0.394 * k, -0.84 - 0.379 * k, 0.003, 0.071 + 0.421 * k)
        shaft = (-0.136, 0.921, -0.236)
        scene = water(cam, c, shaft, 1.221)
        scene.place(
            "astrolabe", (0.0, 0.713, 0.0), rotate(x=-1.49), astrolabe_pose(0.176 + k * 0.817, 0.626)
        )
        dust(scene, (0.0, 0.0, 0.0), 1.78, 2.249, 351, 1)
        dust(scene, (0.0, 0.0, 0.0), 1.36, 1.624, 1069, 4)
    return scene


def observatory(m):
    k, t = m.k, m.t
    name = m.shot.name
    if name == "porthole":
        cam = m.camera((0.0, 0.0, 0.0), 5.683, -0.123 + 0.237 * k, 0.034, 0.0024, -0.082 + 0.105 * k)
        scene = earth(cam, (0.0, 2.08, -39.0), 4.121, (2.083 + 0.391 * k, 0.191), (0.557, 0.76, 0.093))
        scene.place("astrolabe", (0.0, 0.0, 0.0), rotate(z=0.274), astrolabe_pose(0.681 * k, 0.748))
        scene.place(
            "astrolabe",
            (0.0, 0.0, -4.1),
            rotate(z=-0.341),
            astrolabe_pose(0.42 - 0.627 * k, 0.691),
            size=0.952,
        )
        dust(scene, (0.0, 0.0, 0.0), 2.531, 0.539, 741)
        return scene
    if name == "playback":
        cam = m.camera((-0.11 + 0.161 * k, 0.0, 0.32), 2.626, -0.831 + 0.691 * k, 0.344, 0.014, 0.099)
        scene = chamber(cam, (-0.166, 0.05, 0.439), (0.747, 0.714, 0.193), True, 2.64, 0.758)
        scene.place("cylinder", joints=cylinder_pose(0.516 + 0.943 * m.age), palette=1.0, energy=0.413)
        scene.place("dial", (-0.871, 0.411, -1.863), rotate(z=0.155), dial_pose(0.568 * t), 1.0, 0.346)
        return scene
    target = vector(0.0, 0.07, 0.096)
    cam = m.camera(target, 4.946, -0.032, 0.041, 0.007, 0.031)
    scene = chamber(cam, target, (-0.413, 0.662, -0.713), True, 3.2, 0.926)
    scene.place(
        "dial", (0.0, 0.071, -1.543), rotate(z=0.12), dial_pose(0.911 * m.age), 1.0, 0.314, size=1.754
    )
    blue = swallow(scene, (-1.136, 0.0, 0.25), t, gaze=-0.196, tilt=0.416 - 0.516 * k, power=0.239)
    ivory = swallow(
        scene, (1.136, 0.0, 0.25), t, 1.0, pi, gaze=0.296, tilt=0.027 + 0.174 * k, power=0.334
    )
    echo(scene, bill(blue), bill(ivory), (t - 142.1) / 1.81, 0.0)
    echo(scene, bill(ivory), bill(blue), (t - 144.236) / 1.91, 1.0)
    for x in (-1.136, 1.136):
        scene.place("mooring", (x, -PERCH - PAD_HEIGHT, 0.25))
    cam.focus_at(bill(blue))
    return scene


def home(m):
    k, t = m.k, m.t
    if m.shot.name == "cloudsea":
        pos = vector(-1.0 + 2.7 * k, 3.57 + 0.672 * k, -8.71 * k)
        cam = Camera(
            pos, pos + (0.254 - 0.33 * k, -0.463 + 0.231 * k, -1.0), m.shot.angle, 0.091 - 0.239 * k
        )
        return deck(cam, 0.132, 0.0, 4.48, 0.458, DAWN, 0.798)
    if m.shot.name == "orbit":
        pos = vector(5.671 * cos(0.94 + 1.1 * k), 1.892 + 2.681 * k, 5.671 * sin(0.94 + 1.1 * k))
        cam = Camera(pos, (0.84 - 1.181 * k, 0.283, 0.0), m.shot.angle, 0.224 - 0.392 * k)
        return earth(cam, (0.0, 0.0, 0.0), 2.187, (1.624 + 0.129 * k, 0.374), (0.61, 0.274, 0.015))
    if m.shot.name == "occultation":
        cam = m.camera((0.0, 0.0, 0.0), 1.0, 0.0, 0.0, 0.0, 0.143 - 0.071 * k)
        return Scene(cam, world="eclipse", maps=("stars", "moonMap"))
    sunset = m.shot.name == "sundown"
    if sunset:
        cam = m.camera((0.0, 1.512, 0.0), 9.781, -0.296, -0.082, 0.001)
    else:
        cam = m.camera((0.056, 1.414, 0.163), 2.684, -0.472 + 0.394 * k, -0.206, 0.012)
    scene = shore(cam, ROSE, (0.0, 1.421, 0.0), 4.327, 0.724, 0.314)
    scene.place("mooring")
    tilt = smooth(163.34, 164.83, t)
    ivory = swallow(
        scene,
        (0.0, PERCH + PAD_HEIGHT, 0.0),
        t,
        1.0,
        pi,
        pitch=0.053,
        gaze=0.263 - 0.346 * tilt,
        tilt=0.35 * tilt - 0.091 + 0.029 * sin(t * 2.891),
        power=0.37 + 0.56 * tilt,
    )
    cam.focus_at(eye(ivory))
    dust(scene, (0.0, 0.81, 0.0), 2.611, 0.824, 1056)
    return scene


def outer(m):
    k, t = m.k, m.t
    name = m.shot.name
    if name == "ringrise":
        pos = vector(-0.446 + 1.211 * k, 0.189 + 0.523 * k, 4.094 - 0.443 * k)
        cam = Camera(pos, (0.61 - 0.298 * k, 0.11, 0.0), m.shot.angle, -0.027 - 0.21 * k)
        return saturn(cam, (0.0, 0.0, 0.0), 1.0, 0.174, 0.22)
    if name == "ringsong":
        cam = m.camera((0.23, 0.0, 0.0), 4.139, -0.364 + 0.231 * k, -0.167, 0.002, -0.11)
        scene = saturn(cam, (4.21, -6.74, -23.0), 12.0, 0.197, 0.367)
        bird = glide(
            scene,
            (0.794 - 0.694 * k, 0.0, 0.0),
            t,
            1.0,
            pi - 0.094,
            phase=m.age * 5.176,
            effort=0.554,
            bank=0.261 - 0.427 * k,
            pitch=0.049 + 0.142 * k,
        )
        cam.focus_at(eye(bird))
        dust(scene, (0.0, 0.0, 0.0), 3.441, 0.741)
        return scene
    if name == "atlas":
        pos = vector(-1.498 + 0.881 * k, 0.028 + 0.211 * k, 2.467 - 0.329 * k)
        cam = Camera(pos, (0.237, -0.079, 0.622), m.shot.angle, 0.371 - 0.411 * k)
        return saturn(cam, (0.0, 0.0, 0.0), 1.0, 0.236, 0.096)
    if name == "lane":
        cam = m.camera((0.0, 0.0, 0.0), 6.547, -0.839 - 0.349 * k, 0.362, 0.004, -0.119 - 0.271 * k)
        scene = saturn(cam, (19.873, -6.817, -19.394), 14.35, 0.174, 0.029)
        bird = glide(
            scene,
            (-0.457 + 0.811 * k, 0.143 - 0.369 * k, -1.4 * k),
            t,
            1.0,
            pi - 0.611,
            phase=1.383 + m.age * 4.156,
            effort=0.631,
            bank=-0.836 + 0.44 * k,
        )
        cam.focus_at(eye(bird))
        return scene
    if name == "flyby":
        s = 0.73 * k + 0.27 * k * k
        pos = vector(0.611 * s * s, 0.013 + 0.995 * max(0.0, 1.0 - s) ** 1.491, 3.49 - 1.841 * s)
        target = (0.831 + 0.736 * s, -0.16 * (1.0 - s), 0.265 + 0.142 * s)
        cam = Camera(pos, target, m.shot.angle, -0.012 - 0.282 * s)
        return saturn(cam, (0.0, 0.0, 0.0), 1.0, 0.0, 0.0)
    pos = vector(0.041 * sin(4.62 * k), 0.011 * cos(3.12 * k), -m.age * (8.63 + 0.363 * m.age))
    cam = Camera(
        pos, pos + (0.061 - 0.076 * k, 0.027 - 0.051 * k, -1.0), m.shot.angle, -0.242 + 0.44 * k
    )
    scene = saturn(cam, (-157.0, -16.3, -242.0), 121.0, 0.051, 0.163, 0.964)
    scene.effect = "ice"
    return scene


def horology(m):
    k, t = m.k, m.t
    name = m.shot.name
    phase = 0.82 * (t - 187.71)
    acceleration = 2.14 * max(0.0, t - 190.177) ** 2
    if name in ("escapement", "hours"):
        if name == "escapement":
            target = vector(-0.511 + 0.667 * k, 0.144, 0.031)
            cam = m.camera(target, 1.472, 0.957 - 0.322 * k, 0.176, 0.021, -0.271)
        else:
            cam = m.camera((0.0, 0.019, 0.0), 4.51, 0.0, 0.0, 0.002)
        scene = chamber(cam, (0.0, 0.13, 0.0), (0.879, 0.293, 0.346), True, 2.17, 0.891)
        scene.place("dial", joints=dial_pose(phase + 0.467 * acceleration), palette=1.0, energy=0.351)
        return scene
    if name == "meridian":
        cam = m.camera((0.0, 0.07, 0.0), 4.77, -0.641 + 0.812 * k, -0.264, 0.0032, 0.031 + 0.241 * k)
        scene = saturn(cam, (-3.46, -1.96, -22.0), 6.806, 0.274, 0.064)
        scene.place("astrolabe", (0.0, 0.0, 0.0), rotate(z=0.11), astrolabe_pose(t * 0.882))
        dust(scene, (0.0, 0.0, 0.0), 3.642, 0.881)
        return scene
    if name == "globes":
        cam = m.camera((-0.447, 0.2, 0.0), 6.841, 0.494 - 0.631 * k, 0.231, 0.001, -0.311 + 0.334 * k)
        scene = saturn(cam, (-4.477, 1.532, -26.31), 10.176, 0.14, 0.05)
        scene.place(
            "astrolabe",
            (1.865, 0.0, -2.124),
            rotate(x=0.818, z=0.081),
            astrolabe_pose(0.453 + t * 0.816),
            1.0,
            0.67,
        )
        glide(
            scene,
            (1.294 - 2.67 * k, 0.749 - 0.331 * k, 1.637),
            t,
            1.0,
            pi + 0.339,
            phase=m.age * 5.119,
            effort=0.673,
            bank=0.463 * k,
            size=0.586,
        )
        return scene
    if name == "brass":
        cam = m.camera(
            (-0.082, 0.13, 0.107), 2.976, -0.529 + 0.611 * k, 0.293, 0.018, 0.69 - 0.521 * k
        )
        scene = chamber(cam, (0.0, 0.0, 0.0), (0.446, 0.72, 0.681), True, 2.9, 0.769)
        scene.place("dial", joints=dial_pose(15.81 + 3.183 * m.age), energy=0.634)
        scene.place(
            "astrolabe",
            (0.0, 0.0, -2.31),
            rotate(x=0.873),
            astrolabe_pose(0.11 + 0.581 * m.age, 0.643),
            size=0.962,
        )
        return scene
    cam = m.camera((0.0, 0.0, 0.0), 3.417, -0.714 + 0.919 * k, -0.218, 0.012, -0.031)
    scene = chamber(cam, (0.0, 0.0, 0.0), (-0.39, 0.43, -0.71), True)
    att = rotate(x=0.11 * sin(1.87 * m.age), y=-0.49 + 0.92 * k, z=0.106 * sin(1.73 * m.age))
    open_shell = 0.281 + 0.981 * smooth(0.12, 0.94, k)
    light = 0.231 + 0.731 * smooth(0.32, 0.81, k)
    receiver = shell(scene, (0.0, -0.39, 0.0), open_shell, t, light, 1.0, att)
    dust(scene, receiver.point(PEARL), 0.566, 1.46 * light, 361, 4)
    cam.focus_at(receiver.point(PEARL))
    return scene


def recollection(m):
    k, t = m.k, m.t
    name = m.shot.name
    f = t - 215.42
    center = vector(0.0, 2.24, -2.116 * f)
    if name == "summer":
        cam = m.camera(center + (0.22, 0.0, 0.0), 10.638, 0.18 - 0.409 * k, -0.161, 0.001, 0.047)
    elif name == "race":
        cam = m.camera(
            center + (0.291, 0.0, 0.0), 11.763, 0.673 + 0.391 * k, 0.927, 0.001, 0.113 - 0.248 * k
        )
    elif name == "reflection":
        cam = m.camera(center - (0.0, 0.634, 0.0), 10.543, -0.412 + 0.571 * k, 0.072, 0.002, 0.0)
    else:
        cam = m.camera(
            center + (0.117, 0.677, 0.0), 11.676, 0.426 - 0.673 * k, -0.077, 0.001, 0.081 - 0.127 * k
        )
    ratio = 2.365 + 0.145 * sin(1.13 * f)
    scene = shore(cam, ROSE if name == "twilight" else DAWN, center, 5.84, 0.734, 0.411, False)
    for i in range(2):
        side = 2.0 * i - 1.0
        pos = center + (side * ratio, side * 0.51 * cos(f * 1.935), side * 0.611 * sin(1.667 * f))
        glide(
            scene,
            pos,
            t,
            float(i),
            yaw=pi * 0.5 + side * 0.22 * sin(1.13 * f),
            phase=6.41 * f + i * 1.83,
            bank=side * 0.426 * sin(1.13 * f + 0.861),
            pitch=0.041,
            size=0.871,
        )
        dust(scene, pos - (0.0, pos[1], 0.0), 1.463, 0.73, 421, 3)
    return scene


def block(m):
    start = m.shot.start
    if start < 108.13:
        return atmosphere(m)
    if start < 119.41:
        return lost(m)
    if start < 133.04:
        return underwater(m)
    if start < 146.62:
        return observatory(m)
    if start < 174.23:
        return home(m)
    if start < 187.71 or 201.73 <= start < 208.57:
        return outer(m)
    if start < 215.42:
        return horology(m)
    return recollection(m)
