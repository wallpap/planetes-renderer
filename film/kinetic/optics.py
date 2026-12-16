"""A rectilinear camera, sunlight and opaque mesh instances."""

from dataclasses import dataclass, field
from math import cos, radians, sin, tan

import numpy as np

from assets import unit

from .mesh import location, translate


def vector(*x):
    return np.array(x, float)


def smooth(a, b, t):
    d = max(0.0, min(1.0, (t - a) / (b - a)))
    return d * d * (3.0 - 2.0 * d)


def mix(a, b, k):
    return a + (b - a) * k


def orbit(center, radius, yaw=0.0, pitch=0.0):
    return np.asarray(center) + radius * vector(
        sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch)
    )


def frame(forward, roll=0.0):
    left = unit(np.cross(forward, [0.0, 1.0, 0.0]))
    up = np.cross(left, forward)
    side = left * cos(roll) + up * sin(roll)
    down = left * sin(roll) - up * cos(roll)
    return np.array([side, down, forward])


@dataclass
class Camera:
    eye: np.ndarray
    aim: np.ndarray
    angle: float
    roll: float = 0.0
    focus: float = 0.0
    aperture: float = 0.0

    def __post_init__(self):
        self.eye = np.asarray(self.eye, float)
        self.aim = np.asarray(self.aim, float)
        self.axes = frame(unit(self.aim - self.eye), self.roll)
        self.focal = 0.5 / tan(0.5 * radians(self.angle))
        if self.focus == 0:
            self.focus = np.linalg.norm(self.aim - self.eye)

    def project(self, point):
        x, y, z = self.axes @ (point - self.eye)
        return (0.5 + self.focal * x * 9.0 / (16.0 * z), 0.5 + self.focal * y / z, z)

    def focus_at(self, point):
        self.focus = float(self.axes[2] @ (point - self.eye))
        return self

    def clip(self):
        near, far = min(0.025, self.focus * 0.146), 2400.0
        project = np.zeros((4, 4))
        # Top of frame is the first row sent to the encoder.
        project[0, 0] = 2.0 * self.focal * 9.0 / 16.0
        project[1, 1] = 2.0 * self.focal
        project[2, 2] = (far + near) / (far - near)
        project[2, 3] = -2.0 * far * near / (far - near)
        project[3, 2] = 1.0
        view = np.eye(4)
        view[:3, :3] = self.axes
        return project @ view @ translate(-self.eye)


@dataclass
class Light:
    direction: tuple = (0.46, 0.49, -0.719)
    power: tuple = (3.98, 2.49, 1.38)
    ambient: tuple = (0.193, 0.326, 0.552)
    bounce: tuple = (0.133, 0.081, 0.065)
    fog: tuple = (0.038, 0.126, 0.197)
    density: float = 0.0
    exposure: float = 1.0
    center: tuple = (0.0, 0.0, 0.0)
    extent: float = 2.5

    def shadow_view(self):
        basis = frame(-unit(np.asarray(self.direction)))
        light = np.eye(4)
        light[:3, :3] = basis / self.extent
        light[2, :3] *= 0.35
        return light @ translate(-np.asarray(self.center))


@dataclass
class Instance:
    mesh: str
    model: np.ndarray
    joints: np.ndarray
    palette: float
    energy: float
    size: float

    def point(self, local, joint=0):
        return location(self.model @ self.joints[joint], local)


@dataclass
class Scene:
    camera: Camera
    light: Light = field(default_factory=Light)
    world: str = "studio"
    sky: object = None
    maps: tuple = ()
    objects: list = field(default_factory=list)
    effect: str = ""
    parameters: dict = field(default_factory=dict)
    clouds: list = field(default_factory=list)
    glints: list = field(default_factory=list)
    lamps: list = field(default_factory=list)
    time: float = 0.0

    def place(
        self, mesh, at=(0.0, 0.0, 0.0), turn=None, joints=None, palette=0.0, energy=0.5, size=1.0
    ):
        base = translate(at)
        if turn is not None:
            base = base @ turn
        base[:3, :3] *= size
        if joints is None:
            joints = np.eye(4)[None]
        item = Instance(mesh, base, joints, palette, energy, size)
        self.objects.append(item)
        return item
