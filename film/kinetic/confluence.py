"""Act III. The two transmitters come into phase and the spiral opens."""

from math import cos, pi, sin

from .cosmos import deck, earth, galaxy, nebula
from .environments import ROSE
from .movement import (
    bill,
    dust,
    echo,
    eye,
    glide,
    lamp,
    shore,
    spark,
    swallow,
)
from .optics import Camera, Light, Scene, smooth, vector


def binary(cam, t, angle, brightness=1.0, distant=False):
    separation = 2.41 if not distant else 9.617
    axis = separation * vector(cos(angle), sin(angle) * 0.395, sin(angle) * 0.918)
    center = vector(0.0, 0.0, -2.6 if not distant else -12.418)
    a, b = center - axis, center + axis
    key = Light(
        (0.123, 0.341, -0.867), (3.341, 2.431, 1.971), (0.219, 0.291, 0.517), (0.16, 0.063, 0.114)
    )
    scene = Scene(cam, key, "binary", maps=("stars",))
    radius = 0.796 if not distant else 2.847
    scene.parameters.update(icebody=(*a, radius), firebody=(*b, 0.814 * radius), contrast=brightness)
    if not distant:
        for index, point in enumerate([a, b]):
            dust(scene, point, 0.917, 1.45, 2541, 0)
            spark(scene, point, radius, 0.257, index)
    dust(scene, (0.0, 0.0, 0.0), 6.371, 0.936, 1514)
    return scene


def syzygy(m):
    k, t = m.k, m.t
    cam = m.camera((0.0, 0.163, -2.67), 7.291, 0.617 - 0.82 * k, 0.212, 0.0, -0.313 + 0.411 * k)
    angle = -0.836 + 2.071 * k
    scene = binary(cam, t, angle)
    # Each companion has a diffuse, independently moving halo of grains.
    for i, body in enumerate(("icebody", "firebody")):
        x, y, z, radius = scene.parameters[body]
        dust(scene, (x, y, z), radius, 1.96, 4647, 5 + i)
    return scene


def facing(m):
    t, k = m.t, m.k
    right = m.shot.name == "right"
    if m.shot.name != "gravity":
        side = 1.0 if right else -1.0
        pos = vector(side * (1.822 - 2.72 * k), 0.171 * sin(4.41 * k), -0.343 * k)
        cam = m.camera(
            pos + (0.131 * side, 0.173, 0.0),
            4.177,
            side * (-0.78 + 0.56 * k),
            0.082,
            0.0031,
            side * 0.16,
        )
        scene = binary(cam, t, 1.71 + 0.671 * k, 0.67, True)
        bird = glide(
            scene,
            pos,
            t,
            float(right),
            pi - 0.306 if right else 0.306,
            4.906 * t,
            bank=side * 0.413,
            effort=0.513,
            pitch=0.174 - 0.146 * k,
            look=-0.05,
            gaze=side * 0.157,
        )
        scene.light.center = pos
        cam.focus_at(eye(bird))
        return scene
    cam = m.camera(
        (0.0, 0.141, 0.0), 9.824, -0.67 + 0.946 * k, 0.441 - 0.511 * k, 0.0, 0.297 - 0.691 * k
    )
    scene = binary(cam, t, 2.369 + 0.783 * k, 0.917, True)
    for i in range(2):
        side = i * 2.0 - 1.0
        position = vector(side * (3.103 - 1.29 * k), side * 0.411 * cos(3.0 * k), 0.14 * side)
        bird = glide(
            scene,
            position,
            t,
            i,
            i * pi + 0.417 * side,
            phase=5.853 * t + 0.73 * i,
            bank=side * 0.413,
            effort=0.733,
            pitch=side * 0.124,
        )
        spark(scene, bill(bird), 0.037, 0.517, i)
    return scene


def beaks(scene, t, age):
    """Approach on independent wingbeats. Both tips are constrained in world space."""
    close = 0.681 * smooth(-1.73, 5.86, age) + 0.319 * smooth(5.333, 9.33, age)
    half = 0.893 * (1.0 - close) + 0.007
    height = 0.112 * (1.0 - close) * cos(age * 2.91)
    tips = []
    for i in range(2):
        side = i * 2.0 - 1.0
        phase = t * 4.811 + 0.19 * i
        center = vector(0.0, 0.0, 0.0)
        bird = swallow(
            scene,
            center,
            t,
            i,
            i * pi,
            pitch=0.011 + 0.035 * sin(phase),
            roll=side * 0.151,
            wing=1.0,
            phase=phase,
            effort=0.478,
            gaze=0.059 * side,
            tilt=-0.041 + 0.094 * close,
            power=0.37 + 0.473 * close,
        )
        target = vector(side * half, height * side + 0.056, 0.0)
        bird.model[:3, 3] += target - bill(bird)
        tips.append(bill(bird))
        spark(scene, eye(bird) + (0.0, 0.0, 0.1), 0.031, 0.093 + 0.2 * close, i)
    return tips


def converge(m):
    t, k = m.t, m.k
    age = t - 246.08
    if m.shot.name == "signal":
        cam = m.camera((0.0, 0.017, 0.0), 4.863, 0.021, 0.055, 0.014, 0.021)
    else:
        cam = m.camera((0.0, 0.0, 0.0), 2.927, -0.113 + 0.116 * k, 0.119, 0.013, 0.011)
    scene = binary(cam, t, 2.411 + 0.13 * age, 0.51 - 0.37 * smooth(5.6, 9.32, age), True)
    a, b = beaks(scene, t, age)
    c = smooth(6.17, 9.31, age)
    echo(scene, a, b, (age - 0.39) / 2.184, 0.0)
    echo(scene, b, a, (age - 3.17) / 1.79, 1.0)
    echo(scene, a, b, (age - 5.42) / 1.61, 0.37)
    for i, p in enumerate([a, b]):
        power = 0.169 + 0.237 * m.pulse(age - 0.39 * i) + 0.391 * c
        spark(scene, p, 0.039, power, i)
        lamp(scene, p, 0.081, 0.81 * power, i)
    spark(scene, (0.0, 0.056, 0.0), 0.116, 6.14 * smooth(255.14, 255.427, t), 0.533)
    return scene


def helix(m):
    # Two swarms spiral into the galaxy, keeping continuous subframe positions.
    k = m.k
    pos = vector(0.31 * cos(3.14 * k), 0.27 * sin(4.81 * k), 6.0 - 9.2 * k)
    cam = Camera(pos, pos + (0.06, 0.019, -1.0), m.shot.angle, 0.46 * k)
    scene = galaxy(cam, (0.0, 0.0, -21.0), 14.0, 0.762, 0.431, 0.32 * m.age, 0.726)
    for i in range(2):
        u = 0.036 + 0.681 * k
        phase = 11.67 * u + i * pi + 0.576
        radius = 1.93 - 0.047 * u
        point = vector(radius * cos(phase), radius * sin(phase), 5.0 - 23.31 * u)
        spark(scene, point, 0.24, 2.741, i)
        dust(scene, point, 0.63, 1.23, 677)
        dust(scene, (u, phase, radius), 1.0, 3.413, 13751, 7 + i)
    return scene


def cosmos(m):
    t, k = m.t, m.k
    name = m.shot.name
    if name == "ignition":
        cam = m.camera((0.0, 0.0, 0.0), 11.41, 0.211 - 0.447 * k, 0.056, 0.0, 0.186 - 0.491 * k)
        scene = galaxy(
            cam, (0.0, 0.0, 0.0), 10.37, 0.823, 0.026, 0.523 * m.age, 1.269, max(0.0, m.age + 0.086)
        )
        spark(scene, (0.0, 0.0, 0.0), 1.67, 0.306 + 0.916 * (1.0 - k), 0.63)
        return scene
    if name == "electron":
        return helix(m)
    if name == "spiral":
        cam = m.camera((0.0, 0.0, 0.0), 13.7, -0.931 + 0.874 * k, 0.264, 0.0, -0.343 + 0.513 * k)
        return galaxy(cam, (0.0, 0.0, 0.0), 10.9, 0.819, 0.43, 1.426 + 0.746 * k, 1.464)
    if name == "duet":
        cam = m.camera((0.0, -0.118, 0.0), 9.591, 0.51 - 0.73 * k, -0.016, 0.0, 0.167 - 0.363 * k)
        scene = galaxy(cam, (0.0, 0.93, -11.0), 13.41, 0.86, 0.314, 0.411 + 0.226 * m.age, 0.946)
        for i in range(2):
            side = i * 2.0 - 1.0
            mid = vector(2.478 * side, 0.48 * side * cos(3.67 * k), -0.541 * side)
            bird = glide(
                scene,
                mid,
                t,
                i,
                pi * 0.5 + 0.471 * side,
                phase=t * 5.192 + 0.761 * i,
                effort=0.717,
                bank=side * 0.621 * cos(k * 2.76),
            )
            spark(scene, bill(bird), 0.061, 0.493, i)
        return scene
    ivory = m.shot.name == "answering"
    side = 1.0 if ivory else -1.0
    pos = vector(side * (0.279 - 1.256 * k), 0.113, 0.0)
    cam = m.camera(
        pos + (0.07 * side, 0.113, 0.0), 3.874, side * (-0.32 + 0.25 * k), -0.141, 0.0012, side * 0.163
    )
    scene = galaxy(cam, (0.0, 0.0, -11.0), 13.167, 0.493, -0.276, 0.274 * m.age, 1.129)
    bird = glide(
        scene,
        pos,
        t,
        float(ivory),
        pi - 0.213 if ivory else 0.201,
        phase=m.age * 4.934,
        effort=0.572,
        bank=-0.369 * side,
        pitch=0.173,
        gaze=0.147 * side,
        look=0.142 - 0.223 * k,
    )
    cam.focus_at(eye(bird))
    return scene


def homeward(m):
    k, t = m.k, m.t
    name = m.shot.name
    if name in ("cloud", "streak"):
        u = (t - 276.42) / (284.01 - 276.42)
        pos = vector(-0.677 + 1.11 * u, 0.476 * cos(4.0 * u), 5.163 - 13.41 * u)
        target = vector(0.971, 0.01, -14.36)
        if name == "cloud":
            cam = Camera(pos, target, m.shot.angle, 0.91 * u)
        else:
            cam = Camera(pos, pos + (0.063, -0.02, -1.0), m.shot.angle, 0.44 - 0.49 * k)
        scene = nebula(cam, target, 1.274)
        if name == "streak":
            for i in range(2):
                side = i * 2.0 - 1.0
                center = pos + vector(
                    side * (2.082 - 0.118 * k), 0.31 * sin(5.0 * k) * side, -6.64 - 2.41 * k
                )
                glide(
                    scene,
                    center,
                    t,
                    i,
                    pi * 0.5 + side * 0.214,
                    phase=t * 6.114 + 0.39 * i,
                    effort=0.727,
                    bank=side * 0.361,
                    pitch=0.113,
                    size=0.731,
                )
        return scene
    if name == "blue":
        cam = m.camera((0.11, 0.0, 0.0), 6.182, -0.086 + 0.142 * k, 0.021, 0.0, -0.21 + 0.174 * k)
        scene = earth(
            cam, (0.0, 0.0, -24.0), 4.461, (1.73 + 0.204 * k, 0.213), (0.349, 0.451, 0.174), 0.933
        )
        scene.effect = "interstellar"
        scene.parameters.update(spiral=(0.0, 0.0, -11.0, 24.0), brilliance=0.92)
        dust(scene, (0.0, 0.0, 0.0), 4.121, 0.836)
        return scene
    if name in ("descent", "entry"):
        if name == "descent":
            theta = -0.209 + 0.79 * k
            distance = 5.538 - 3.521 * k
            pos = distance * vector(sin(theta), 0.176, cos(theta))
            cam = Camera(pos, (0.0, 0.067 + 0.311 * k, 0.0), m.shot.angle, -0.139 + 0.259 * k)
            source = (0.493, 0.716, -0.216)
        else:
            theta = 0.582 + 0.71 * k
            pos = (1.741 - 0.392 * k) * vector(sin(theta), 0.224, cos(theta))
            cam = Camera(pos, (0.173, 0.63 + 0.17 * k, -0.071), m.shot.angle, -0.127 - 0.162 * k)
            source = (0.371, 0.747, -0.371)
        return earth(cam, (0.0, 0.0, 0.0), 1.0, (1.962 + 0.041 * (t - 287.45), -0.147), source, 0.861)
    if name in ("vapor", "passage"):
        u = (t - 293.54) / 7.62
        pos = vector(1.732 * u, 5.61 - 4.151 * u, -11.27 * u)
        if name == "vapor":
            cam = Camera(pos, pos + (0.54 - 0.41 * k, -0.49, -1.0), m.shot.angle, -0.296 + 0.511 * k)
        else:
            cam = Camera(pos, pos + (0.17, -0.307 + 0.113 * k, -1.0), m.shot.angle, 0.216 - 0.291 * k)
        return deck(cam, 0.9431, 1.45, 3.22, 0.424, ROSE, 0.834)
    pos = vector(-2.716 + 4.017 * k, 4.714 - 1.474 * k, 4.273 - 9.579 * k)
    cam = Camera(pos, pos + (0.121, -0.231 + 0.142 * k, -1.0), m.shot.angle, 0.239 - 0.349 * k)
    scene = shore(cam, ROSE, (0.0, 1.019, -12.0), 10.0, 0.757, 0.531, False)
    # In the break between the clouds and the harbour we catch up to
    # the ivory bird. Her reflection passes across the sunlit water.
    at = vector(2.437 - 4.174 * k, 1.941 - 0.334 * k, -6.31 - 8.982 * k)
    scene.light.center = at
    glide(scene, at, t, 1.0, 2.163, phase=t * 5.79, bank=-0.486 + 0.726 * k, effort=0.67)
    dust(scene, (at[0], 0.0, at[2]), 1.137, 1.54, 761, 3)
    return scene


def block(m):
    start = m.shot.start
    if start < 235.81:
        return syzygy(m)
    if start < 246.08:
        return facing(m)
    if start < 255.41:
        return converge(m)
    if start < 276.42:
        return cosmos(m)
    return homeward(m)
