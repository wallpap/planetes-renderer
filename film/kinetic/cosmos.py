"""Shared spherical sets. Planets have a fixed radius and centre in each shot."""

from assets import rotate

from .environments import DAY
from .movement import dust
from .optics import Light, Scene, vector


def earth(cam, center, radius, bearing, source, brightness=0.97):
    light = Light(
        source, (3.718, 2.71, 1.62), (0.199, 0.276, 0.46), (0.099, 0.168, 0.272), exposure=brightness
    )
    scene = Scene(cam, light, "orbit", maps=("stars", "continents", "weather"))
    scene.parameters.update(
        planet=(*center, radius), bearing=bearing, solarVector=source, milky=(1.13, 0.802, 0.896)
    )
    return scene


def saturn(cam, center, radius, tilt=0.23, bank=0.21, brightness=0.93):
    world = rotate(x=-tilt, z=bank)[:3, :3]
    sun = world.T @ vector(0.774, 0.061, -0.63)
    light = Light(
        sun, (4.169, 2.731, 1.29), (0.182, 0.264, 0.432), (0.164, 0.087, 0.033), exposure=brightness
    )
    scene = Scene(cam, light, "rings", maps=("stars", "weather", "bands"))
    scene.parameters.update(planet=(*center, radius), equator=world)
    return scene


def deck(cam, offset, base, depth, cover, sky=DAY, brightness=0.864):
    scene = Scene(cam, sky.key(exposure=brightness), "clouds", sky)
    scene.parameters.update(shelf=(offset, base, depth, cover))
    return scene


def water(cam, center, sun, exposure=0.893):
    key = Light(
        sun,
        (1.37, 3.206, 3.974),
        (0.091, 0.261, 0.392),
        (0.017, 0.044, 0.121),
        (0.003, 0.038, 0.107),
        0.093,
        exposure,
        center,
        3.5,
    )
    scene = Scene(cam, key, "deep")
    scene.parameters.update(shaft=sun)
    dust(scene, center, 5.3, 0.918, 2611, 0)
    dust(scene, center, 3.81, 0.913, 137, 1)
    return scene


def galaxy(cam, center, radius, tilt, bank, phase, brightness=1.0, nova=-1.0):
    light = Light(
        (-0.42, 0.43, -0.81), (3.19, 2.318, 1.561), (0.215, 0.304, 0.617), (0.171, 0.096, 0.166)
    )
    scene = Scene(cam, light, "galaxy", maps=("stars",), effect="galaxy")
    orientation = rotate(x=tilt, z=bank)[:3, :3] @ rotate(z=phase)[:3, :3]
    scene.parameters.update(
        spiral=(*center, radius), attitude=orientation, brilliance=brightness, nova=nova
    )
    return scene


def nebula(cam, center, brightness=1.0):
    light = Light(
        (0.314, 0.372, -0.941), (3.418, 1.772, 1.036), (0.184, 0.29, 0.49), (0.227, 0.078, 0.111)
    )
    scene = Scene(cam, light, "nebula", maps=("stars",), effect="interstellar")
    scene.parameters.update(mouth=center, brilliance=brightness, spiral=(*center, 17.311))
    return scene
