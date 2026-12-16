"""Fixed astronomical skies and pressure fields for the different acts."""

from collections import OrderedDict
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image

from .optics import Light

ART = Path(__file__).resolve().parents[1] / "art"
SLOTS = {
    "stars": 5,
    "moonMap": 6,
    "billows": 7,
    "dome": 8,
    "continents": 13,
    "weather": 14,
    "bands": 15,
}
MAPS = {
    "stars": "heavens",
    "moonMap": "luna",
    "continents": "planet",
    "weather": "weather",
    "bands": "cassini",
}


@dataclass(frozen=True)
class Sky:
    sun: tuple
    power: tuple
    ambient: tuple
    ground: tuple
    zenith: tuple
    horizon: tuple
    light: tuple
    cloud: tuple
    detail: tuple
    space: tuple

    def key(self, center=(0.0, 0.0, 0.0), extent=2.45, fog=0.006, exposure=1.0):
        return Light(
            self.sun,
            self.power,
            self.ambient,
            self.ground,
            self.horizon,
            fog,
            exposure,
            center,
            extent,
        )


# Colours are scene-referred. Details: cloud cover, offset, air mass.
# Space: stellar visibility, lunar azimuth, lunar altitude, angular radius.
BLUE = Sky(
    (0.37, 0.018, -0.917),
    (2.63, 1.59, 0.91),
    (0.13, 0.27, 0.537),
    (0.067, 0.123, 0.227),
    (0.0006, 0.0021, 0.014),
    (0.037, 0.118, 0.239),
    (0.429, 0.178, 0.109),
    (0.019, 0.044, 0.131),
    (0.323, 3.17, 0.773),
    (1.89, -0.121, 0.273, 0.089),
)
DAWN = Sky(
    (0.232, 0.083, -0.964),
    (4.59, 2.15, 0.796),
    (0.226, 0.386, 0.627),
    (0.188, 0.172, 0.179),
    (0.004, 0.021, 0.057),
    (0.31, 0.428, 0.572),
    (1.867, 0.792, 0.318),
    (0.135, 0.193, 0.317),
    (0.448, 6.86, 0.931),
    (0.49, -0.379, 0.198, 0.051),
)
DAY = Sky(
    (-0.194, 0.298, -0.947),
    (5.63, 4.08, 2.31),
    (0.297, 0.538, 0.76),
    (0.199, 0.268, 0.331),
    (0.008, 0.064, 0.181),
    (0.35, 0.628, 0.734),
    (1.607, 1.31, 0.92),
    (0.18, 0.346, 0.519),
    (0.529, 4.94, 0.82),
    (0.103, 0.35, 0.351, 0.042),
)
ROSE = Sky(
    (0.141, 0.055, -0.984),
    (5.32, 2.077, 0.661),
    (0.262, 0.261, 0.417),
    (0.241, 0.126, 0.116),
    (0.017, 0.008, 0.059),
    (0.327, 0.203, 0.28),
    (2.208, 0.624, 0.149),
    (0.127, 0.088, 0.192),
    (0.466, -1.75, 1.18),
    (0.912, -0.281, 0.236, 0.073),
)
DUSK = Sky(
    (-0.199, 0.014, -0.985),
    (3.172, 1.139, 0.537),
    (0.202, 0.271, 0.438),
    (0.218, 0.125, 0.142),
    (0.004, 0.009, 0.036),
    (0.18, 0.135, 0.216),
    (1.864, 0.592, 0.181),
    (0.067, 0.068, 0.146),
    (0.411, 2.231, 1.137),
    (1.214, 0.181, 0.222, 0.127),
)
POLAR = Sky(
    (-0.324, 0.111, -0.928),
    (1.36, 1.7, 2.57),
    (0.131, 0.246, 0.416),
    (0.083, 0.142, 0.139),
    (0.001, 0.002, 0.017),
    (0.021, 0.106, 0.158),
    (0.177, 0.386, 0.413),
    (0.026, 0.077, 0.118),
    (0.306, -2.215, 0.962),
    (1.82, 0.23, 0.211, 0.067),
)


def turbulence(n=128):
    """Periodic, correlated fields down to the voxel cutoff. Used for volume density."""
    rng = np.random.default_rng(2124)
    f = np.fft.fftfreq(n) * n
    k2 = f[:, None, None] ** 2 + f[None, :, None] ** 2 + f[None, None, : n // 2 + 1] ** 2
    fields = []
    for base, slope in [(4.0, 1.09), (11.0, 1.17), (3.0, 1.51), (22.0, 1.01)]:
        g = rng.standard_normal((n, n, n), dtype="f4")
        spectral = np.fft.rfftn(g)
        spectral *= (base**2 + k2) ** (-slope)
        v = np.fft.irfftn(spectral)
        fields.append(np.uint8(np.clip(127.5 + v * (42.0 / v.std()), 0.0, 255.0)))
    return np.stack(fields, axis=3)


class Worlds:
    def __init__(self, ctx):
        self.gl = ctx
        self.maps = {}
        self.skies = OrderedDict()
        density = turbulence()
        volume = ctx.texture3d(density.shape[:3], 4, density.tobytes())
        volume.build_mipmaps()
        self.maps["billows"] = volume

    def load(self, slot):
        if slot not in self.maps:
            file = ART / (MAPS[slot] + ".webp")
            with Image.open(file) as im:
                tex = self.gl.texture(im.size, len(im.getbands()), im.tobytes())
            tex.repeat_y = False
            tex.repeat_x = slot not in ("bands",)
            tex.build_mipmaps()
            self.maps[slot] = tex
        self.maps[slot].use(SLOTS[slot])

    def prepare(self, stage, scene):
        self.load("billows")
        if scene.sky is not None:
            self.load("stars")
            self.load("moonMap")
            self.dome(stage, scene.sky)
        for slot in scene.maps:
            self.load(slot)

    def dome(self, stage, sky):
        from .renderer import set_values

        if sky not in self.skies:
            width = 7168 if stage.print_size[0] >= 1600 else 4096
            tex = self.gl.texture((width, width // 4), 4, dtype="f2")
            tex.repeat_y = False
            target = self.gl.framebuffer(tex)
            target.use()
            source = stage.screen("atmosphere.frag")
            set_values(
                source.program,
                sun=sky.sun,
                cloudBase=sky.cloud,
                skyTop=sky.zenith,
                skyEdge=sky.horizon,
                solar=sky.light,
                deck=sky.detail,
            )
            source.render(vertices=3)
            target.release()
            tex.build_mipmaps()
            self.skies[sky] = tex
            if len(self.skies) > 3:
                self.skies.popitem(last=False)[1].release()
        self.skies.move_to_end(sky)
        self.skies[sky].use(SLOTS["dome"])
