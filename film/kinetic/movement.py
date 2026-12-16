"""Blocking, articulated flight and responses to the music box."""

from math import cos, sin

import numpy as np

from assets import rotate

from ..handwriting import fingertip
from .aviary import BEAK, EYE, LEGS, PERCH, pose
from .instruments import PEARL, shell_pose
from .optics import Light, Scene, smooth, vector


def shore(cam, sky, at=(0.0, 0.54, 0.0), extent=3.4, brightness=1.0, sea=0.21, beach=True, tide=False):
    scene = Scene(cam, sky.key(at, extent, 0.004, brightness), "coast", sky)
    scene.parameters["seaState"] = (float(beach), float(tide), sea, 0.0)
    return scene


def chamber(
    cam, center=(0.0, 0.0, 0.0), direct=(0.63, 0.56, -0.58), warm=False, extent=3.0, exposure=1.0
):
    if warm:
        light = Light(direct, (4.867, 2.366, 0.719), (0.31, 0.231, 0.29), (0.154, 0.048, 0.036))
    else:
        light = Light(direct, (2.27, 3.38, 4.74), (0.126, 0.236, 0.417), (0.149, 0.067, 0.047))
    light.center = center
    light.extent = extent
    light.exposure = exposure
    scene = Scene(cam, light, "space", maps=("stars",))
    scene.parameters.update(milky=(0.64, 0.486, 0.111 if warm else 0.0), flare=(0.0, 0.0, 0.0))
    dust(scene, center, extent, 1.13)
    return scene


def dust(scene, center, extent, energy=0.73, count=859, kind=0, drift=(0.0, 0.0, 0.0)):
    scene.clouds.append((kind, count, (*center, extent), (*drift, energy)))


def spark(scene, point, radius, strength, palette=0.0):
    scene.glints.append((*point, radius, strength, palette))


def lamp(scene, point, radius, energy, warm):
    cool = vector(0.111, 0.732, 1.59)
    amber = vector(1.711, 0.421, 0.074)
    color = energy * (cool * (1.0 - warm) + amber * warm)
    scene.lamps.append(((*point, radius), (*color, 0.0)))


def shell(scene, at, opening, time, energy, warm=0.0, turn=None):
    shell = scene.place("shell", at, turn, shell_pose(opening, time * 0.838), warm, energy)
    spark(scene, shell.point(PEARL), 0.129, 0.371 * energy, warm)
    lamp(scene, shell.point(PEARL), 0.129, 1.314 * energy, warm)
    return shell


def blink(time, warm):
    # Start, full closure, release, full aperture. The two birds take
    # turns answering the other. Their shutters settle a beat apart.
    timings = AMBER if warm else INDIGO
    for start, down, up, end in timings:
        if start <= time < end:
            return smooth(start, down, time) - smooth(up, end, time)
    return 0.0


INDIGO = (
    (-0.5, -0.1, 6.791, 7.136),
    (26.52, 26.661, 26.694, 26.886),
    (36.13, 36.581, 41.579, 41.851),
    (122.31, 122.697, 127.611, 128.116),
    (143.37, 143.628, 143.724, 144.036),
    (237.02, 237.16, 237.21, 237.414),
    (322.56, 322.746, 322.891, 323.16),
    (334.26, 334.891, 340.24, 341.42),
)
AMBER = (
    (44.37, 44.64, 44.756, 45.036),
    (145.33, 145.761, 145.823, 146.144),
    (164.89, 165.37, 167.963, 168.41),
    (179.316, 179.543, 179.57, 179.798),
    (239.71, 239.893, 240.016, 240.22),
    (326.079, 326.46, 326.917, 327.35),
    (334.871, 335.247, 340.426, 341.811),
)


def swallow(
    scene,
    position,
    time,
    warm=0.0,
    azimuth=0.0,
    pitch=0.0,
    roll=0.0,
    wing=0.0,
    phase=None,
    effort=0.0,
    gaze=0.0,
    tilt=0.0,
    call=0.0,
    power=0.5,
    tail=0.0,
    size=1.0,
    tuck=None,
    eyelids=None,
):
    cycle = time * 1.46 if phase is None else phase
    if tuck is None:
        tuck = wing
    # Counter-roll the head to steady the gaze in turns. Perched birds
    # listen with opposite ears, then level their heads before contact.
    rest = (1.0 - wing) * (1.0 - smooth(328.58, 333.71, time))
    listen = smooth(32.9, 35.87, time) - smooth(41.47, 42.64, time)
    reply = smooth(43.79, 44.62, time) - smooth(45.84, 46.76, time)
    start = 325.2 if warm else 321.9
    greeting = smooth(start, start + 0.61, time) - smooth(start + 1.32, start + 2.36, time)
    cant = rest * (0.137 * listen - 0.162 * reply + 0.121 * greeting) - 0.56 * roll
    cant += rest * 0.021 * sin(time * 1.87 + warm * 2.1)
    tail += rest * (0.27 * sin(2.11 * time + warm) + 0.36 * greeting)
    if eyelids is None:
        eyelids = blink(time, warm)
    pins = pose(wing, cycle, gaze, tilt, call, tail, effort, tuck, eyelids, roll, cant)
    # The toe stays fixed while the upper assembly rocks on the ankle.
    fixed = rotate(y=azimuth)
    pivot = (0.06 * (1.0 - tuck), -PERCH * (1.0 - tuck), 0.0)
    sway = rotate(x=roll, z=pitch, pivot=pivot)
    if tuck < 1.0:
        stance = np.linalg.inv(sway) @ rotate(x=roll * tuck, z=pitch * tuck, pivot=pivot)
        pins[3] = stance @ pins[3]
        pins[LEGS:] = stance @ pins[LEGS:]
    bird = scene.place("swallow", position, fixed @ sway, pins, warm, power, size)
    return bird


def glide(
    scene,
    position,
    time,
    warm=0.0,
    yaw=0.0,
    phase=0.0,
    power=0.43,
    effort=0.94,
    bank=0.0,
    pitch=0.0,
    look=0.0,
    gaze=0.0,
    size=1.0,
):
    # Short glides between groups of wingbeats. The centre of mass leads
    # the wrist and the forked tail trails each change of heading.
    glide_phase = sin(1.391 * time + warm * 2.67)
    effort *= 1.0 - 0.773 * smooth(0.38, 0.974, glide_phase)
    phase += 0.247 * sin(1.76 * time + warm)
    crest = -sin(phase - 0.628) + 0.119 * sin(2.0 * phase)
    center = np.asarray(position) + (0.0, 0.083 * size * effort * crest, 0.0)
    angle = pitch - 0.063 * cos(phase - 0.38) * effort
    bank += 0.046 * sin(2.141 * time + warm)
    return swallow(
        scene,
        center,
        time,
        warm,
        yaw,
        angle,
        bank,
        1.0,
        phase,
        effort,
        gaze,
        look - 0.59 * angle,
        0.0,
        power,
        0.417 * effort * sin(phase - 0.79),
        size,
    )


def eye(bird):
    return bird.point(EYE * np.array([1.0, 1.0, 1.0 if bird.palette == 0.0 else -1.0]), 1)


def bill(bird):
    return bird.point(BEAK, 1)


def echo(scene, a, b, age, warm, strength=1.0):
    """A single drifting ember carries one note. It dissolves before contact."""
    u = smooth(0.0, 1.0, age)
    energy = smooth(0.02, 0.21, u) * smooth(0.98, 0.72, u) * strength
    if energy <= 0.0:
        return
    p = (1.0 - u) * np.asarray(a) + u * np.asarray(b)
    p += 4.0 * u * (1.0 - u) * vector(0.0, 0.134, 0.119)
    spark(scene, p, 0.023, 0.691 * energy, warm)
    dust(scene, p - (0.0, 0.043, 0.0), 0.093, 1.314 * energy, 69, 4)


def pen(t):
    path = fingertip()
    index = (len(path) - 1) * min(1.0, max(0.0, (t - 57.42) / 4.21))
    k = min(int(index), len(path) - 2)
    u, v, lift = path[k] + (index - k) * (path[k + 1] - path[k])
    return vector((u - 0.5) * 4.62, 0.016 + 0.086 * lift, (v - 0.5) * 1.54)
