"""Optically spaced Mincho, brush accents and the two handwritten calls."""
import json
import math
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .handwriting import signature

FONTS = Path(__file__).resolve().parents[1] / 'fonts'


@dataclass(frozen=True)
class Mark:
    x: float
    y: float
    size: int
    accent: str = ''
    upright: bool = False
    angle: float = 0.
    dark_until: float = 0.


# Split a line only where the voice takes a breath. Both pieces refer to the
# original lyric so a change of shot cannot duplicate or drop a syllable.
subtitle_file = FONTS.parent / 'subtitles.json'
SUBTITLES = json.loads(subtitle_file.read_text('utf8')) if subtitle_file.exists() else {}
BREATHS = {float(key): value for key, value in SUBTITLES.get('breaks', {}).items()}
ACCENTS = SUBTITLES.get('accents', {})


PLACEMENT = {
    9.70: Mark(.50, .448, 142),
    23.42: Mark(.838, .351, 58, ACCENTS.get('23.42', ''), True),
    30.02: Mark(.748, .802, 55, ACCENTS.get('30.02', ''), angle=-2.2),
    33.02: Mark(.247, .156, 57, ACCENTS.get('33.02', ''), angle=-1.1),
    36.88: Mark(.163, .413, 56, ACCENTS.get('36.88', ''), True),
    41.69: Mark(.172, .196, 80, ACCENTS.get('41.69', ''), angle=-3.7),
    43.77: Mark(.22, .724, 55, ACCENTS.get('43.77', ''), angle=-1.3),
    47.27: Mark(.228, .163, 55, ACCENTS.get('47.27', ''), angle=-1.3),
    50.39: Mark(.199, .755, 54, ACCENTS.get('50.39', ''), angle=-1.8),
    54.32: Mark(.206, .814, 63, ACCENTS.get('54.32', ''), angle=-1.8),
    57.53: Mark(.808, .195, 53, ACCENTS.get('57.53', ''), angle=-4.5),
    62.19: Mark(.709, .829, 56, ACCENTS.get('62.19', ''), angle=-3.7),
    78.21: Mark(.5, .807, 110, angle=-3.9),
    81.45: Mark(.128, .401, 59, ACCENTS.get('81.45', ''), True),
    84.70: Mark(.241, .837, 55, ACCENTS.get('84.7', ''), angle=-2.),
    87.97: Mark(.562, .846, 56, ACCENTS.get('87.97', ''), angle=-2.),
    91.75: Mark(.484, .189, 57, ACCENTS.get('91.75', ''), angle=-2.5),
    98.31: Mark(.303, .834, 56, ACCENTS.get('98.31', ''), angle=-1.2),
    101.74: Mark(.272, .772, 55, ACCENTS.get('101.74', ''), angle=-.5),
    119.41: Mark(.806, .467, 60, ACCENTS.get('119.41', ''), True),
    126.23: Mark(.864, .476, 54, ACCENTS.get('126.23', ''), True),
    133.04: Mark(.107, .459, 54, ACCENTS.get('133.04', ''), True),
    136.29: Mark(.501, .681, 55, ACCENTS.get('136.29', '')),
    139.97: Mark(.5, .829, 53, ACCENTS.get('139.97', '')),
    143.31: Mark(.492, .832, 57, ACCENTS.get('143.31', ''), angle=-3.4),
    146.62: Mark(.242, .793, 56, ACCENTS.get('146.62', ''), angle=-2.8, dark_until=151.09),
    151.09: Mark(.129, .506, 60, ACCENTS.get('151.09', ''),True),
    158.26: Mark(.854, .394, 58, ACCENTS.get('158.26', ''), True),
    174.23: Mark(.731, .215, 101, angle=-5.4),
    177.41: Mark(.145, .429, 59, ACCENTS.get('177.41', ''), True),
    180.47: Mark(.238, .721, 57, ACCENTS.get('180.47', ''), angle=-3.4),
    183.59: Mark(.335, .839, 56, ACCENTS.get('183.59', ''), angle=-3.4),
    187.71: Mark(.871, .495, 52, ACCENTS.get('187.71', ''), True),
    194.14: Mark(.639, .836, 54, ACCENTS.get('194.14', ''), angle=1.3),
    197.54: Mark(.754, .882, 54, ACCENTS.get('197.54', ''), angle=1.3),
    228.89: Mark(.50, .831, 60, ACCENTS.get('228.89', '')),
    235.81: Mark(.274, .861, 61, ACCENTS.get('235.81', '')),
    238.97: Mark(.726, .861, 61, ACCENTS.get('238.97', '')),
    241.84: Mark(.5, .814, 58, ACCENTS.get('241.84', '')),
    246.08: Mark(.5, .167, 55, ACCENTS.get('246.08', '')),
    255.41: Mark(.536, .781, 125, angle=-4.2),
    259.78: Mark(.125, .408, 60, ACCENTS.get('259.78', ''), True),
    262.84: Mark(.278, .787, 56, ACCENTS.get('262.84', ''), angle=-5.7),
    266.14: Mark(.559, .847, 56, ACCENTS.get('266.14', ''), angle=-2.9),
    270.08: Mark(.521, .863, 55, ACCENTS.get('270.08', ''), angle=-1.3),
    276.42: Mark(.481, .834, 56, ACCENTS.get('276.42', ''), angle=-1.7),
    279.85: Mark(.741, .817, 55, ACCENTS.get('279.85', ''), angle=-1.7),
    284.01: Mark(.162, .441, 56, ACCENTS.get('284.01', ''), True),
    290.30: Mark(.718, .154, 56, ACCENTS.get('290.3', ''), angle=-2.),
    293.54: Mark(.289, .843, 55, ACCENTS.get('293.54', ''), angle=-3., dark_until=297.54),
    297.54: Mark(.44, .848, 57, ACCENTS.get('297.54', ''), dark_until=301.16),
    304.36: Mark(.525, .846, 57, ACCENTS.get('304.36', ''), angle=-1.7),
    308.02: Mark(.623, .871, 57, ACCENTS.get('308.02', ''), angle=-.3),
}


@dataclass(frozen=True)
class Phrase:
    start: float
    end: float
    text: str
    answer: float = 0.
    byline: str = ''


def phrasing(cues):
    for cue in cues:
        if cue.start in BREATHS:
            first, split = BREATHS[cue.start]
            if not cue.japanese.startswith(first):
                raise ValueError(f'Check lyric break at {cue.start}')
            yield Phrase(cue.start, split, first)
            yield Phrase(split, cue.end, cue.japanese[len(first):].strip())
        else:
            name = cue.chinese if cue.start == 9.70 else ''
            yield Phrase(cue.start, cue.end, cue.japanese, cue.answer, name)


@lru_cache
def face(family, size):
    files = {'text': 'shipporimincho/ShipporiMincho-Medium.ttf',
             'brush': 'yujisyuku/YujiSyuku-Regular.ttf',
             'display': 'cormorantgaramond/CormorantGaramond[wght].ttf'}
    result = ImageFont.truetype(str(FONTS / files[family]), 2*size)
    if family == 'display':
        result.set_variation_by_axes([430 if size > 80 else 545])
    return result


def display_line(text, size, tracking):
    font = face('display', size)
    canvas = Image.new('L', (3400, 462))
    draw = ImageDraw.Draw(canvas)
    x = 120
    for char in text:
        draw.text((x, 231), char, fill=255, font=font, anchor='lm')
        x += font.getlength(char) + 2*tracking
    return canvas.crop(canvas.getbbox())


def main_title(phrase, mark):
    name = display_line(phrase.text, mark.size, 37)
    artist = display_line(phrase.byline, 36, 16)
    mask = Image.new('L', (name.width+240, name.height+artist.height+348))
    mask.paste(name, (120, 120))
    origin = ((mask.width-artist.width)//2, name.height+228)
    mask.paste(artist, origin)
    gold = Image.new('L', mask.size)
    gold.paste(255, (0, name.height+180, mask.width, mask.height))
    return mask, gold


def japanese(phrase, mark):
    upright = mark.upright
    canvas = Image.new('L', (544, 2480) if upright else (3616, 544))
    highlight = Image.new('L', canvas.size)
    draw = ImageDraw.Draw(canvas)
    pen = 160
    whisper = phrase.text == mark.accent
    for char in phrase.text:
        hot = char in mark.accent
        scale = 1. if whisper else 1.29 if hot else 1. if ord(char) >= 0x4e00 else .92
        em = round(mark.size*scale)
        font = face('brush' if hot else 'text', em)
        advance = 2*em + round(.28*mark.size)
        center = pen+advance//2
        xy = (272, center) if upright else (center, 272)
        draw.text(xy, char, 255, font, anchor='mm')
        if hot:
            box = (0, pen, 544, pen+advance) if upright else (pen, 0, pen+advance, 544)
            highlight.paste(255, box)
        pen += advance
    l, t, r, b = canvas.getbbox()
    if min(l, t, canvas.width-r, canvas.height-b) < 80:
        raise ValueError(f'Overset type for {phrase.text}')
    crop = (l-108, t-108, r+108, b+108)
    return canvas.crop(crop), highlight.crop(crop)

def script_paths(phrase, mark):
    # The last stroke of the first word becomes the thread between the calls.
    # With each refrain the distance between hands shrinks.
    gap, step = {78.21: (168., 42.), 174.23: (107., 19.), 255.41: (44., 5.)}[phrase.start]
    delay = phrase.answer-phrase.start
    points = []
    draw = min(1.09, delay*.684)
    scale = mark.size/170.
    distance = 552.*scale + gap
    cx, cy = distance + 552.*scale + 156., mark.size + step + 144.
    width, height = 2*round(cx), 2*round(cy)
    for i, side in enumerate((-1, 1)):
        origin = np.array([cx+side*distance, cy+side*step])
        speed = draw if i == 0 else .798
        for path, times in signature():
            ink = 2.*scale*(path-(384., 121.))
            # Set the two hands apart by their slant and baseline, not a font change.
            ink[:, 0] += .069*side*ink[:, 1]
            ink[:, 1] += side*4.*np.sin(.012*ink[:, 0])
            points.append((ink+origin, times*speed+i*delay, False))
        if i == 0:
            end = points[-1][0][-1]
        else:
            start = points[-3][0][0]
    u = np.linspace(0, 1, 260)
    tie = end + u[:, None]*(start-end)
    tie[:, 1] += (46.*np.sin(2.*np.pi*u)-28.*np.sin(np.pi*u))*min(1., gap/160.)
    times = (delay-.39) + u*.572
    points.insert(5, (tie, times, True))
    return (width, height), points


def handwriting(phrase, mark):
    size, strokes = script_paths(phrase, mark)
    field = np.zeros(size[::-1], 'f4')
    when = np.ones_like(field)
    for points, times, thread in strokes:
        dx, dy = np.gradient(points, axis=0).T
        slope = (dy-.38*dx)/np.maximum(.001, np.hypot(dx, dy))
        radius = (2.51+4.81*np.maximum(0., slope)+.68*np.sin(29.*times))*mark.size/110.
        if thread:
            radius = 1.65+.534*np.sin(19.*times)
        else:
            radius *= .69+.31*np.sin(np.linspace(0, np.pi, len(times)))**.39
        for (x, y), r, at in zip(points, radius, times):
            iy, ix = round(y), round(x)
            area = np.s_[iy-13:iy+14, ix-13:ix+14]
            yy, xx = np.ogrid[iy-13:iy+14, ix-13:ix+14]
            a = np.clip(r+.5-np.hypot(xx-x, yy-y), 0., 1.)
            when[area] = np.where(a > 0., np.minimum(when[area], at/(phrase.end-phrase.start)), when[area])
            field[area] = np.maximum(field[area], a)
    mask = Image.fromarray(np.uint8(field*255+.5))
    # Carry the time of the nearest wet stroke into its penumbra, so the
    # shadow never gives away the second word before the singer answers.
    clock = when*field
    density = field.copy()
    for radius in (4., 14.):
        convolution = ImageFilter.GaussianBlur(radius)
        blurred = np.asarray(mask.filter(convolution), dtype='f4')/255.
        time = Image.fromarray(np.uint8(255*field*when+.5)).filter(convolution)
        clock += np.asarray(time, dtype='f4')/255.
        density += blurred
    arrival = np.where(field > .01, when, clock/np.maximum(density, .0001))
    return mask, Image.fromarray(np.uint8(np.clip(arrival*255.+.5, 0, 255)))


def typeset(phrase):
    mark = PLACEMENT[phrase.start]
    if phrase.byline:
        mask, attr = main_title(phrase, mark)
        style = 2
    elif phrase.answer:
        mask, attr = handwriting(phrase, mark)
        style = 3
    else:
        mask, attr = japanese(phrase, mark)
        style = int(mark.upright)
    soft = mask.filter(ImageFilter.GaussianBlur(3.35))
    shade = mask.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(15))
    return Image.merge('RGBA', (mask, soft, shade, attr)), style


def layout(phrase, seconds, size):
    mark = PLACEMENT[phrase.start]
    span = phrase.end-phrase.start
    f = (seconds-phrase.start)/span
    age = f-.5
    x, y = mark.x*1920., mark.y*1080.
    underwater = 119.41 <= phrase.start < 133.04
    if mark.upright:
        y += (35. if underwater else -12.)*age
    elif phrase.byline:
        y -= 13.*age
    elif not phrase.answer:
        x += (14. if x < 960. else -14.)*age
        y -= 9.*age
    radians = math.radians(mark.angle)
    frame = (x, y, .5*size[0], .5*size[1])
    pace = min(.586, .055*len(phrase.text), span*.194)
    motion = (math.cos(radians), math.sin(radians), pace, float(underwater))
    return frame, motion


class Titles:
    def __init__(self, context, cues, pollen):
        self.gl = context
        self.phrases = tuple(phrasing(cues))
        self.pollen = pollen
        self.current = None
        self.texture = None
        self.style = 0

    def change(self, phrase):
        canvas, self.style = typeset(phrase)
        if self.texture is not None:
            self.texture.release()
        self.texture = self.gl.texture(canvas.size, 4, canvas.tobytes())
        self.texture.repeat_x = self.texture.repeat_y = False
        self.texture.build_mipmaps(max_level=4)
        if phrase.answer:
            self.strokes = script_paths(phrase, PLACEMENT[phrase.start])[1]
        self.current = phrase

    def nib(self, age):
        if self.current.answer:
            for path, times, thread in reversed(self.strokes):
                if times[0] <= age <= times[-1]:
                    x = np.interp(age, times, path[:, 0])
                    y = np.interp(age, times, path[:, 1])
                    taper = min(1., (age-times[0])*63., (times[-1]-age)*59.)
                    return (.5*x, .5*y, taper*(.59 if thread else 1.))
        return (0., 0., 0.)

    def place(self, seconds, program):
        phrase = next((p for p in self.phrases if p.start <= seconds < p.end), None)
        if phrase is None:
            program['textStyle'].value = -1
            return
        if phrase != self.current:
            self.change(phrase)
        self.texture.use(11)
        age = seconds-phrase.start
        text_box, motion = layout(phrase, seconds, self.texture.size)
        for shader in (program, self.pollen.program):
            shader['textStyle'].value = self.style
            shader['textBox'].value = text_box
            shader['textMotion'].value = motion
            shader['textTime'].value = (age, phrase.end-seconds, phrase.answer-phrase.start)
        program['penHead'].value = self.nib(age)
        program['darkBrush'].value = int(seconds < PLACEMENT[phrase.start].dark_until)
        # Scatter light from actual ink locations on the HDR negative.
        # Let the same halation filter catch the lettering and the scenery.
        self.gl.enable(gl.BLEND)
        self.pollen.render(mode=gl.POINTS, vertices=self.texture.width*self.texture.height//84)
        self.gl.disable(gl.BLEND)
