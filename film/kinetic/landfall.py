"""The last phrase resolves on the coast. The two pearls repeat the radio key."""

from math import cos, pi, sin

from assets import rotate

from .aviary import BEAK, HEAD, PERCH
from .environments import BLUE, DUSK, ROSE
from .instruments import PAD_HEIGHT, cylinder_pose
from .mesh import location
from .movement import (
    bill,
    blink,
    chamber,
    dust,
    eye,
    glide,
    lamp,
    shell,
    shore,
    spark,
    swallow,
)
from .optics import smooth, vector

# Solve the distance between the two mounts in the closing pose. The feet
# stay on the same pins throughout the bow. No corrections in screen space.
BOW = -0.222
HEIGHT = PERCH + PAD_HEIGHT
TILT = 0.114
NEAR = rotate(z=BOW, pivot=(0.06, -PERCH, 0.0)) @ rotate(z=TILT, pivot=HEAD)
MOUNT = location(NEAR, BEAK)[0] + 0.00064


def harbour(scene):
    for side in (-1.0, 1.0):
        scene.place("mooring", (side * MOUNT, 0.0, 0.0))


def home_position(t):
    time = max(0.0, 316.274 - t)
    braking = smooth(0.0, 1.841, time)
    x = MOUNT + 0.833 * time * time / (1.0 + 0.367 * time)
    y = HEIGHT + 1.141 * braking + 0.077 * sin(7.13 * time) * braking
    return vector(x, y, -0.096 * time * time)


def pair(scene, t):
    arrive = smooth(315.321, 316.56, t)
    settle = smooth(316.413, 318.21, t)
    bend = smooth(329.17, 335.674, t)
    return_to_rest = smooth(339.483, 343.91, t)
    closing = bend - return_to_rest
    guides = []
    for i in range(2):
        side = i * 2.0 - 1.0
        if i and t < 312.57:
            continue
        pos = home_position(t) if i else vector(-MOUNT, HEIGHT, 0.0)
        start = 325.61 if i else 322.07
        gesture = smooth(start, start + 0.827, t) - smooth(start + 1.321, start + 2.54, t)
        curious = (1.0 - smooth(310.71, 318.416, t)) * (1.0 - i)
        angle = 0.024 * cos(t * 1.581 + i) + 0.086 * gesture + 0.183 * curious
        brake = smooth(314.42, 315.715, t) - smooth(315.838, 316.736, t)
        pitch = angle * (1.0 - closing) + BOW * closing + 0.139 * brake * i
        nod = 0.092 - 0.327 * gesture + 0.257 * curious + 0.057 * sin(1.37 * t + 0.38 * i)
        tilt = nod * (1.0 - closing) + TILT * closing
        look = (0.162 * side + 0.066 * sin(1.23 * t)) * (1.0 - closing)
        opening = i * (1.0 - settle)
        tuck = i * (1.0 - smooth(315.42, 315.97, t))
        phase = 6.67 * (t - 316.274) + 3.526
        effort = (1.0 - arrive) * i
        bird = swallow(
            scene,
            pos,
            t,
            i,
            i * pi,
            pitch=pitch,
            wing=opening,
            phase=phase if i else t * 1.13,
            effort=effort,
            gaze=look,
            tail=(0.541 * brake + 0.236 * gesture) * side,
            tilt=tilt,
            power=0.413 + 0.347 * closing + 0.191 * gesture,
            tuck=tuck,
        )
        guides.append(bird)
    if t >= 318.28:
        left, right = guides
        tip = (bill(left) + bill(right)) * 0.5
        energy = smooth(334.173, 335.667, t) * (1.0 - smooth(336.14, 337.83, t))
        spark(scene, tip, 0.031, 0.921 * energy, 0.637)
        lamp(scene, tip + (0.0, 0.0, 0.034), 0.048, 0.77 * energy, 0.733)
    return guides


def final_flight(m):
    t, k = m.t, m.k
    c = home_position(t)
    cam = m.camera(c + (0.18, 0.13, 0.0), 6.524, -1.027 + 0.518 * k, -0.094, 0.002, -0.071 + 0.167 * k)
    scene = shore(cam, ROSE, c, 3.721, 0.846, 0.694, False)
    bird = glide(scene, c, t, 1.0, pi + 0.343, phase=t * 6.112, bank=-0.293 + 0.626 * k)
    cam.focus_at(eye(bird))
    dust(scene, c, 3.183, 0.631, 1372)
    return scene


def meeting(m):
    name = m.shot.name
    t, k = m.t, m.k
    if name == "waiting":
        cam = m.camera((-0.43, 1.596, 0.0), 4.836, 0.018, -0.124, 0.007, -0.068)
    elif name == "arrival":
        pos = home_position(t)
        cam = m.camera(
            pos + (-0.21, -0.051, 0.0), 7.291, -0.249 + 0.213 * k, 0.081, 0.004, 0.107 - 0.147 * k
        )
    elif name == "land":
        cam = m.camera((MOUNT + 0.037, 1.01, 0.0), 2.543, -0.403 + 0.241 * k, 0.075, 0.012, 0.024)
    elif name == "shore":
        cam = m.camera((0.0, 1.46, 0.0), 9.81, -0.214 + 0.335 * k, -0.061, 0.002)
    elif name in ("welcome", "recognition"):
        direction = 1 if name == "recognition" else -1
        aim = vector(direction * (MOUNT - 0.423), HEIGHT + 0.161, 0.21)
        cam = m.camera(
            aim, 2.166, direction * (-0.493 + 0.291 * k), 0.151 - 0.129 * k, 0.018, 0.041 * direction
        )
    elif name == "bow":
        cam = m.camera((0.0, 1.467, 0.0), 5.462, 0.593 - 0.527 * k, 0.286, 0.006, 0.131 - 0.091 * k)
    elif name == "pair":
        cam = m.camera((0.0, 1.596, 0.0), 2.96, -0.217 + 0.266 * k, -0.096, 0.013, -0.043)
    elif name == "contact":
        cam = m.camera((0.0, 1.481, 0.0), 2.337, 0.0, 0.097, 0.019, 0.0)
    else:
        cam = m.camera((0.0, 1.371, 0.0), 8.351, -0.331 + 0.641 * k, 0.09, 0.0014)
    sky = ROSE if t < 318.28 else DUSK
    scene = shore(cam, sky, (0.0, 1.411, 0.0), 5.3, 0.817, 0.43)
    harbour(scene)
    birds = pair(scene, t)
    if name in ("waiting", "welcome", "recognition", "arrival"):
        index = 1 if name in ("recognition", "arrival") else 0
        subject = birds[index]
        cam.focus_at(eye(subject))
        spark(
            scene,
            eye(subject) + (0.0, 0.0, 0.088),
            0.033,
            (0.117 + 0.147 * k) * (1.0 - blink(t, index)),
            index,
        )
    if name == "land":
        cam.focus_at(vector(MOUNT, 0.927, 0.068))
    if name in ("pair", "contact"):
        cam.focus_at(bill(birds[0]))
    dust(scene, (0.0, 1.651, 0.0), 3.14, 0.892, 1381)
    return scene


def coda(m):
    t, k = m.t, m.k
    if m.shot.name == "lastnote":
        focus = vector(0.238 - 0.454 * k, -0.071, 0.473)
        cam = m.camera(focus, 1.636, -0.563 + 0.218 * k, 0.417, 0.019, 0.117)
        scene = chamber(cam, focus, (0.341, 0.74, 0.62), True, 2.3, 0.697)
        angle = 43.67 - 0.644 * (1.0 - min(1.0, k)) ** 2
        scene.place("cylinder", joints=cylinder_pose(angle), palette=1.0, energy=1.0 - k)
        spark(scene, (0.0, -0.08, 0.496), 0.043, 0.748 * (1.0 - k), 1.0)
        return scene
    age = (t - 345.68) * 0.573
    near = m.shot.name == "shells"
    if near:
        cam = m.camera((0.0, 0.364, 0.02), 4.172, -0.56 + 0.837 * k, 0.393 + 0.083 * k, 0.0067)
    else:
        cam = m.camera((0.0, 2.49, -2.913), 15.31, -0.116 + 0.171 * k, -0.018, 0.0)
    scene = shore(cam, DUSK if near else BLUE, (0.0, 0.41, 0.0), 7.46, 0.761, 0.116)
    for i in range(2):
        side = 2.0 * i - 1.0
        light = m.pulse(age - 0.337 * i)
        roll = 1.173 - 0.796 * smooth(350.83, 354.14, t)
        shell(
            scene,
            (0.803 * side, 0.0, 0.17 * side),
            roll,
            t,
            0.077 + 0.736 * light,
            i,
            rotate(y=-side * 0.259),
        )
    if not near:
        for i in range(2):
            side = i * 2.0 - 1.0
            away = max(0.0, t - 351.948)
            pos = vector(
                2.648 * side + 0.611 * side * away, 1.873 + 0.691 * away, -6.217 - 2.673 * away
            )
            glide(
                scene, pos, t, i, pi * 0.5 - side * 0.219, phase=4.201 * t + i * 0.92, bank=side * 0.31
            )
    dust(scene, (0.0, 0.135, 0.0), 2.786, 1.173, 1789, 4)
    return scene


def block(m):
    if m.shot.start == 304.36:
        return final_flight(m)
    if m.shot.name in ("lastnote", "shells", "distant"):
        return coda(m)
    return meeting(m)
