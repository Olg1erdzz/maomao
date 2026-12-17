"""Render dinner with the same vector animation as the desktop pet."""
from pathlib import Path
import cairo
from PIL import Image
from meal import Meal


def render():
    meal = Meal(1440, 0, 330, 0)
    for i in range(-6, 171):
        t = min(meal.duration, max(i / 20, 0))
        surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 720, 400)
        c = cairo.Context(surface)
        gradient = cairo.LinearGradient(0, 0, 0, 400)
        gradient.add_color_stop_rgb(0, 0.98, 0.83, 0.72)
        gradient.add_color_stop_rgb(1, 0.99, 0.95, 0.81)
        c.set_source(gradient)
        c.paint()
        c.translate(350, 114)
        c.scale(0.275, 0.275)
        meal.draw(c, t)
        yield Image.frombytes(
            "RGB", (720, 400), bytes(surface.get_data()), "raw", "BGRX"
        ).quantize(colors=256)


if __name__ == "__main__":
    frames = render()
    next(frames).save(
        Path(__file__).with_name("meal.gif"),
        save_all=True,
        append_images=frames,
        duration=50,
        loop=0,
    )
