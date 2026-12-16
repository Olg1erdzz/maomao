"""Render the same Cairo layers used by the desktop window."""
import math
from pathlib import Path
import cairo
from PIL import Image
from artwork import draw, W, H
from maomao import Hands

base = Path(__file__).parent
hands = Hands()
frames = []
for i in range(80):
    t = i / 20
    if i in (7, 14, 19, 24, 31, 36, 42, 46, 48, 53):
        code = {
            7: 38,
            14: 45,
            19: 25,
            24: 31,
            31: 40,
            36: 44,
            42: 39,
            46: 30,
            48: 26,
            53: 45,
        }[i]
        hands.key(code, True, t)
        hands.key(code, False, t)
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 496, 400)
    c = cairo.Context(surface)
    c.scale(0.4, 0.4)
    c.set_source_rgb(0.83, 0.94, 0.66)
    c.paint()
    draw(
        c,
        t,
        hands.sample(t),
        (17 * math.sin(t * math.pi), 6 * math.sin(t * math.pi * 2)),
        happy=60 <= i < 72,
    )
    frames.append(
        Image.frombytes("RGB", (496, 400), bytes(surface.get_data()), "raw", "BGRX")
    )
frames[0].save(
    base / "preview.gif", save_all=True, append_images=frames[1:], duration=50, loop=0
)
surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 496, 400)
c = cairo.Context(surface)
c.scale(0.4, 0.4)
draw(c, 0, Hands().sample(0))
surface.write_to_png(str(base / "maomao.png"))
