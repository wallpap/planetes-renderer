"""The edit. The vertical angle of view belongs to the take, never to a keyframe."""

from bisect import bisect_right
from dataclasses import dataclass

import numpy as np

from .optics import Camera, orbit, smooth


@dataclass(frozen=True)
class Shot:
    start: float
    name: str
    angle: float
    shutter: int = 1
    dissolve: float = 0.0


CUTS = [
    Shot(0.0, "pins", 26, 3),
    Shot(3.37, "key", 29),
    Shot(6.24, "iris", 23, 3),
    Shot(9.71, "title", 32, dissolve=0.614),
    Shot(19.48, "beacons", 33),
    Shot(23.42, "alone", 29),
    Shot(28.71, "pearl", 29),
    Shot(33.02, "listen", 26, 3),
    Shot(36.88, "reverie", 23, 3),
    Shot(41.69, "answer", 24, 3),
    Shot(43.77, "ivory", 31, 3),
    Shot(47.27, "reply", 22),
    Shot(50.39, "message", 31),
    Shot(54.32, "leaving", 27),
    Shot(57.38, "writing", 31, 5),
    Shot(62.19, "foam", 32),
    Shot(67.42, "plankton", 26, dissolve=0.39),
    Shot(71.6, "unfold", 29),
    Shot(75.01, "launch", 31, 3),
    Shot(78.21, "hello", 31, 3),
    Shot(81.45, "skimming", 32, 3),
    Shot(84.7, "touch", 28, 3),
    Shot(87.97, "climb", 36, 3),
    Shot(91.75, "limb", 43, dissolve=0.461),
    Shot(98.31, "curtain", 47, 3),
    Shot(102.86, "polar", 42),
    Shot(108.13, "compass", 35, 3),
    Shot(113.41, "loose", 31),
    Shot(116.87, "fall", 32, 3),
    Shot(119.41, "sinking", 31, dissolve=0.32),
    Shot(122.84, "beneath", 39),
    Shot(126.23, "exhale", 28, 3),
    Shot(129.91, "surface", 42, 3),
    Shot(133.04, "porthole", 36, dissolve=0.53),
    Shot(138.37, "playback", 34, 3),
    Shot(141.68, "memory", 31),
    Shot(146.62, "cloudsea", 49),
    Shot(151.09, "orbit", 42, dissolve=0.686),
    Shot(158.26, "sundown", 27, dissolve=0.872),
    Shot(162.81, "listenback", 28),
    Shot(167.86, "occultation", 34),
    Shot(174.23, "ringrise", 43, 1, 0.166),
    Shot(177.41, "ringsong", 37, 3),
    Shot(180.47, "atlas", 46),
    Shot(184.08, "lane", 36, 3),
    Shot(187.71, "escapement", 26, 3),
    Shot(191.21, "hours", 32, 5),
    Shot(194.14, "meridian", 32),
    Shot(197.54, "globes", 41, 3),
    Shot(201.73, "flyby", 45, 3),
    Shot(205.17, "ice", 49, 5),
    Shot(208.57, "brass", 29, 3),
    Shot(212.02, "pendulum", 30),
    Shot(215.42, "summer", 32, 3),
    Shot(218.87, "race", 35, 3),
    Shot(222.13, "reflection", 32, 3),
    Shot(225.53, "twilight", 44, dissolve=0.417),
    Shot(228.89, "twin", 43),
    Shot(235.81, "left", 28, 3),
    Shot(238.97, "right", 28, 3),
    Shot(241.84, "gravity", 39, 3),
    Shot(246.08, "signal", 31),
    Shot(251.44, "promise", 26),
    Shot(255.41, "ignition", 36, dissolve=0.192),
    Shot(259.78, "sing", 32, 3),
    Shot(262.84, "electron", 44, 3),
    Shot(266.14, "spiral", 42, 3),
    Shot(270.08, "duet", 37, 3),
    Shot(273.73, "answering", 31, 3),
    Shot(276.42, "cloud", 46),
    Shot(280.01, "streak", 39, 3),
    Shot(284.01, "blue", 46),
    Shot(287.45, "descent", 45, 3, 0.364),
    Shot(290.30, "entry", 40, 3),
    Shot(293.54, "vapor", 39, 3),
    Shot(297.54, "passage", 53, 3, 0.346),
    Shot(301.16, "haven", 43, 3),
    Shot(304.36, "homebound", 36, 3),
    Shot(308.02, "waiting", 31),
    Shot(312.57, "arrival", 32, 3),
    Shot(315.91, "land", 28, 3),
    Shot(318.28, "shore", 34),
    Shot(321.73, "welcome", 25, 3),
    Shot(325.15, "recognition", 25, 3),
    Shot(328.58, "bow", 31),
    Shot(332.02, "pair", 31, 3),
    Shot(335.15, "contact", 24),
    Shot(338.87, "lastnote", 26),
    Shot(342.30, "still", 31),
    Shot(345.68, "shells", 32, dissolve=0.811),
    Shot(353.26, "distant", 33, dissolve=1.344),
]
STOPS = [c.start for c in CUTS]
LAMP_RESPONSE = np.hanning(25)
LAMP_RESPONSE /= LAMP_RESPONSE.sum()


@dataclass
class Moment:
    shot: Shot
    end: float
    t: float
    sound: tuple
    radio: object

    @property
    def age(self):
        return self.t - self.shot.start

    @property
    def u(self):
        return self.age / (self.end - self.shot.start)

    @property
    def k(self):
        return 0.56 * self.u + 0.44 * smooth(0.0, 1.0, self.u)

    def pulse(self, seconds):
        # A short, symmetric afterglow keeps the signal centred on the
        # corresponding radio key while softening the onset of the flash.
        index = round(seconds * 240)
        samples = np.clip(index + np.arange(-12, 13), 0, len(self.radio) - 1)
        carrier, attack, _ = LAMP_RESPONSE @ self.radio[samples]
        return float(0.431 * carrier + 0.569 * attack)

    def camera(self, aim, distance, yaw, pitch, stop=0.0, roll=0.0):
        return Camera(orbit(aim, distance, yaw, pitch), aim, self.shot.angle, roll, aperture=stop)


def scene_at(m):
    if m.shot.start < 91.75:
        from .prologue import block
    elif m.shot.start < 228.89:
        from .passage import block
    elif m.shot.start < 304.36:
        from .confluence import block
    else:
        from .landfall import block
    return block(m)


def exposures(t, sound, radio, quality=True):
    index = max(0, bisect_right(STOPS, t) - 1)
    if index + 1 < len(CUTS) and t >= CUTS[index + 1].start - 0.5 * CUTS[index + 1].dissolve:
        index += 1
    track = CUTS[index]
    fade = smooth(-0.5, 0.5, (t - track.start) / track.dissolve) if track.dissolve else 1.0
    for j, alpha in ((index - 1, 1.0 - fade), (index, fade)):
        if alpha <= 0.000001:
            continue
        cut = CUTS[j]
        end = STOPS[j + 1] if j + 1 < len(STOPS) else 364.25
        samples = cut.shutter if quality else 1
        for sample in range(samples):
            # A 144 degree shutter samples only the camera active in this take.
            instant = t + ((sample + 0.5) / samples - 0.5) / 150.0
            m = Moment(cut, end, instant, sound, radio)
            scene = scene_at(m)
            scene.time = instant
            yield scene, m.age, m.u, alpha / samples
