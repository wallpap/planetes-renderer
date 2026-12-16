"""Linear-light render of the automata, the sea and the orbital sequences."""

from functools import lru_cache
from pathlib import Path

import moderngl as gl
import numpy as np

from assets import unit
from ocean import tidal_memory

from ..ice import belt
from ..lettering import Titles
from .aviary import JOINTS, build_swallow
from .environments import SLOTS, Worlds
from .instruments import (
    build_astrolabe,
    build_cylinder,
    build_dial,
    build_mooring,
    build_shell,
)
from .mesh import Material
from .optics import smooth

ROOT = Path(__file__).resolve().parent
OPTICS = ROOT / "gl"
TYPE = ROOT.parent / "shaders"
MODELS = {
    "swallow": build_swallow,
    "shell": build_shell,
    "cylinder": build_cylinder,
    "dial": build_dial,
    "astrolabe": build_astrolabe,
    "mooring": build_mooring,
}
TEXTURES = {
    **SLOTS,
    "randomMap": 0,
    "shadows": 1,
    "waves": 2,
    "writing": 3,
    "transmission": 4,
    "negative": 9,
    "halation": 10,
    "captions": 11,
    "composite": 12,
    "reflection": 17,
    "tidal": 18,
}


@lru_cache(None)
def shader(name):
    src = OPTICS / name
    if not src.exists():
        src = TYPE / name
    lines = []
    for line in src.read_text(encoding="utf-8").splitlines():
        if line.startswith("#include"):
            lines.append(shader(line.split('"')[1]))
        elif line == "#materials":
            lines.extend(f"#define M_{m.name} {m.value}" for m in Material)
        elif line == "#joint_count":
            lines.append(f"#define JOINT_COUNT {JOINTS}")
        else:
            lines.append(line)
    return "\n".join(lines) + "\n"


def set_values(program, **fields):
    for key, value in fields.items():
        if key not in program:
            continue
        if isinstance(value, np.ndarray) and value.ndim > 1:
            program[key].write(np.ascontiguousarray(value.swapaxes(-1, -2), "f4"))
        else:
            program[key].value = value


class Shape:
    def __init__(self, ctx, mesh, main, shadow):
        vbo = ctx.buffer(np.concatenate(mesh.patches))
        ibo = ctx.buffer(np.concatenate(mesh.indices))
        layout = (vbo, "3f 3f 2f 2f", "vertex", "normal", "texcoord", "part")
        self.visible = ctx.vertex_array(main, [layout], ibo)
        self.shadow = ctx.vertex_array(shadow, [(vbo, "3f 20x 2f", "vertex", "part")], ibo)


class Stage:
    def __init__(self, context, size, radio, ink, waves, cues, supersample=False):
        self.gl = context
        self.print_size = size
        self.supersample = supersample
        self.size = tuple(2 * x for x in size) if supersample else size
        self.shaders = {}
        self.models = {}
        self.ice = None
        self.textures = []
        self.pins = np.tile(np.eye(4, dtype="f4"), (JOINTS, 1, 1))
        self.radio = radio
        self.worlds = Worlds(context)
        self.titles = Titles(context, cues, self.screen("pollen.frag", "pollen.vert"))
        self.opaque = self.program("object.frag", "object.vert")
        self.shadow = self.program("shadow.frag", "shadow.vert")
        self.sources = context.buffer(reserve=8192, dynamic=True)
        self.flashes = context.vertex_array(
            self.program("glint.frag", "glint.vert"), [(self.sources, "4f 2f/i", "source", "level")]
        )
        self.dust = self.screen("dust.frag", "dust.vert")
        self.cluster = self.screen("cluster.frag", "cluster.vert")
        self.focus = self.screen("resolve.frag")
        self.halation = self.screen("bloom.frag")
        self.finish = self.screen("print.frag")
        set_values(self.finish.program, resolution=self.print_size)
        rng = np.random.default_rng(1293)
        random = rng.integers(0, 256, (512, 512, 4), dtype="u1")
        self.texture(random).use(0)
        shadow_width = 4096 if supersample else 2048
        self.depth = context.depth_texture((shadow_width, shadow_width))
        self.depth.repeat_x = self.depth.repeat_y = False
        self.depth.compare_func = "<="
        self.cast = context.framebuffer(depth_attachment=self.depth)
        self.depth.use(1)
        sea = context.texture3d(waves.shape[2::-1], 4, waves.tobytes(), dtype="f2")
        sea.build_mipmaps(max_level=5)
        sea.use(2)
        self.waves = sea
        self.texture(ink, "f2", False).use(3)
        self.texture(radio[None], "f4", False).use(4)
        self.texture(tidal_memory(), "f2", False).use(18)
        self.mirror, self.looking_glass = self.buffer(tuple(x // 2 for x in self.size), True)
        self.negative, self.resolved = self.buffer(self.size)
        if self.supersample:
            self.scene = context.simple_framebuffer(self.size, components=4, dtype="f2", samples=4)
        else:
            self.scene = context.framebuffer(
                self.negative, depth_attachment=context.depth_renderbuffer(self.size)
            )
        self.composite, self.accum = self.buffer(self.size)
        self.glow, self.bloom = self.buffer(tuple(x // 2 for x in size))
        self.output = context.simple_framebuffer(size, components=4)
        self.gl.enable(gl.PROGRAM_POINT_SIZE)
        self.gl.blend_func = gl.ONE, gl.ONE
        self.gl.depth_func = "<="

    def texture(self, data, dtype="f1", repeat=True):
        tex = self.gl.texture(data.shape[1::-1], data.shape[-1], data.tobytes(), dtype=dtype)
        tex.repeat_x = tex.repeat_y = repeat
        if min(data.shape[:2]) >= 16:
            tex.build_mipmaps()
        self.textures.append(tex)
        return tex

    def buffer(self, size, depth=False):
        texture = self.gl.texture(size, 4, dtype="f2")
        texture.repeat_x = texture.repeat_y = False
        z = self.gl.depth_renderbuffer(size) if depth else None
        return texture, self.gl.framebuffer(texture, depth_attachment=z)

    def program(self, frag, vert):
        program = self.gl.program(vertex_shader=shader(vert), fragment_shader=shader(frag))
        set_values(program, resolution=self.size, **TEXTURES)
        return program

    def screen(self, frag, vert="full.vert"):
        if frag not in self.shaders:
            program = self.program(frag, vert)
            self.shaders[frag] = self.gl.vertex_array(program, [])
        return self.shaders[frag]

    def models_pass(self, scene, shadow):
        program = self.shadow if shadow else self.opaque
        for item in scene.objects:
            if item.mesh not in self.models:
                builder = MODELS[item.mesh]
                self.models[item.mesh] = Shape(self.gl, builder(), self.opaque, self.shadow)
            shape = self.models[item.mesh]
            self.pins[: len(item.joints)] = item.joints
            set_values(
                program, bones=self.pins, model=item.model, palette=item.palette, energy=item.energy
            )
            geometry = shape.shadow if shadow else shape.visible
            geometry.render()

    def photograph(self, scene, seconds, sound, elapsed, progress, weight=1.0, additive=False):
        cam, key = scene.camera, scene.light
        radio = self.radio[max(0, min(len(self.radio) - 1, round(seconds * 240)))]
        marks = {
            "t": seconds,
            "elapsed": elapsed,
            "progress": progress,
            "sound": sound,
            "radio": radio,
            "submerged": int(scene.world == "deep"),
            "eye": cam.eye,
            "focal": cam.focal,
            "camera": cam.axes.T,
            "projection": cam.clip(),
            "sun": unit(np.asarray(key.direction)),
            "direct": key.power,
            "skylight": key.ambient,
            "fill": key.bounce,
            "haze": key.fog,
            "mist": key.density,
            "shadowSize": key.extent,
            "lightProjection": key.shadow_view(),
            "lampCount": len(scene.lamps),
            **scene.parameters,
        }
        if scene.lamps:
            lights = np.zeros((2, 2, 4), "f4")
            lights[: len(scene.lamps)] = scene.lamps
            marks["lamps"] = lights.reshape(4, 4).T
        self.worlds.prepare(self, scene)
        if scene.sky is not None:
            marks.update(space=scene.sky.space, solar=scene.sky.light)
        self.cast.use()
        self.cast.clear(depth=1.0)
        if scene.objects:
            set_values(self.shadow, **marks)
            self.gl.enable(gl.DEPTH_TEST)
            self.models_pass(scene, True)
            self.gl.disable(gl.DEPTH_TEST)

        if scene.world in ("coast", "polar"):
            written = min(1.0, max(0.0, (seconds - 57.42) / 4.21))
            marks.update(strokeTime=written, backwards=0)
            self.looking_glass.use()
            self.looking_glass.clear()
            if scene.objects:
                flip = np.diag([1.0, -1.0, 1.0, 1.0])
                mirror = {
                    **marks,
                    "eye": cam.eye * (1.0, -1.0, 1.0),
                    "projection": cam.clip() @ flip,
                    "backwards": 1,
                }
                self.gl.enable(gl.DEPTH_TEST)
                set_values(self.opaque, **mirror)
                self.models_pass(scene, False)
                self.gl.disable(gl.DEPTH_TEST)
            self.mirror.build_mipmaps(max_level=5)
            self.mirror.use(17)
        marks["backwards"] = 0
        self.scene.use()
        self.scene.clear()
        backdrop = self.screen(scene.world + ".frag")
        set_values(backdrop.program, **marks)
        if scene.world in ("coast", "binary", "rings", "polar", "orbit"):
            self.gl.enable(gl.DEPTH_TEST)
        backdrop.render(vertices=3)
        self.gl.disable(gl.DEPTH_TEST)
        if scene.effect in ("galaxy", "interstellar"):
            set_values(self.cluster.program, **marks)
            self.gl.enable(gl.BLEND)
            if scene.effect == "galaxy":
                set_values(self.cluster.program, kind=0)
                self.cluster.render(mode=gl.POINTS, vertices=321651)
            set_values(self.cluster.program, kind=1)
            self.cluster.render(mode=gl.POINTS, vertices=32823)
            self.gl.disable(gl.BLEND)
        if scene.objects:
            set_values(self.opaque, **marks)
            self.gl.enable(gl.DEPTH_TEST)
            self.models_pass(scene, False)
            self.gl.disable(gl.DEPTH_TEST)
        if scene.effect == "ice":
            if self.ice is None:
                self.ice, self.fragments = belt(self.gl, self.program("ice.frag", "ice.vert"))
            set_values(self.ice.program, **marks)
            self.gl.enable(gl.DEPTH_TEST)
            self.ice.render(instances=self.fragments)
            self.gl.disable(gl.DEPTH_TEST)
        if self.supersample:
            self.gl.copy_framebuffer(self.resolved, self.scene)
        self.negative.build_mipmaps(max_level=5)
        self.negative.use(9)
        self.accum.use()
        if additive:
            self.gl.enable(gl.BLEND)
        set_values(
            self.focus.program,
            iris=cam.aperture,
            focus=cam.focus,
            focal=cam.focal,
            weight=weight,
            exposure=key.exposure,
            hasSurfaces=int(bool(scene.objects) or scene.effect == "ice"),
        )
        self.focus.render(vertices=3)
        self.gl.enable(gl.BLEND)
        marks.update(focus=cam.focus, iris=cam.aperture, weight=weight * key.exposure)
        if scene.clouds:
            set_values(self.dust.program, **marks)
            for kind, count, region, velocity in scene.clouds:
                set_values(self.dust.program, kind=kind, region=region, velocity=velocity)
                self.dust.render(mode=gl.POINTS, vertices=count)
        if scene.glints:
            self.sources.write(np.asarray(scene.glints, "f4"))
            set_values(self.flashes.program, **marks)
            self.flashes.render(vertices=3, instances=len(scene.glints))
        self.gl.disable(gl.BLEND)

    def print_frame(self, seconds, fade=1.0):
        self.titles.place(seconds, self.finish.program)
        self.composite.use(12)
        self.bloom.use()
        self.halation.render(vertices=3)
        self.glow.build_mipmaps(max_level=6)
        self.glow.use(10)
        self.output.use()
        set_values(self.finish.program, t=seconds, fade=fade)
        self.finish.render(vertices=3)

    def draw(self, seconds, sound):
        from .score import exposures

        frames = exposures(seconds, sound, self.radio, self.supersample)
        for index, (scene, elapsed, progress, weight) in enumerate(frames):
            self.photograph(scene, scene.time, sound, elapsed, progress, weight, index > 0)
        self.print_frame(seconds, smooth(0.0, 0.422, seconds) * smooth(364.25, 354.1, seconds))
