"""Render a sample lap with the desktop renderer."""
from pathlib import Path
import random
import cairo
from PIL import Image
from flight import Flight, desk, lift_arms, W, DURATION
from artwork import draw


def render():
    random.seed(6)
    flight = Flight(2 * W, 0, 1.3 * W, 0)
    hits = [(0, (1, 4)), (0, (1, 8))]
    for i in range(-10, 124):
        t = i / 20
        surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 720, 520)
        c = cairo.Context(surface)
        grad = cairo.LinearGradient(0, 0, 0, 520)
        grad.add_color_stop_rgb(0, 0.65, 0.84, 0.98)
        grad.add_color_stop_rgb(1, 0.91, 0.98, 0.89)
        c.set_source(grad)
        c.paint()
        c.translate(483, 318)
        c.scale(0.17, 0.17)
        if 0 <= t < DURATION:
            desk(c, hits)
            flight.draw(c, t)
            lift_arms(c, hits, t)
        else:
            draw(c, t, hits)
        yield Image.frombytes(
            "RGB", (720, 520), bytes(surface.get_data()), "raw", "BGRX"
        ).quantize(colors=256)


if __name__ == "__main__":
    frames = render()
    next(frames).save(
        Path(__file__).with_name("flight.gif"),
        save_all=True,
        append_images=frames,
        duration=50,
        loop=0,
    )
