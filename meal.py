"""Dinner animation in the same coordinate system as the typing pose."""
import math
import cairo
from artwork import INK, SKIN, W, color, oval, path, paint, head, arm, keyboard
from flight import smooth

GREEN = "66c957"
RESTING = [(0, (1, 4)), (0, (1, 8))]


def ramp(t, a, b):
    return smooth((t - a) / (b - a))


def pulse(t, a, b, c, d):
    return ramp(t, a, b) * (1 - ramp(t, c, d))


def stroke(c, width, start, *parts, line=INK):
    path(c, start, *parts)
    paint(c, None, width, line)


def eyes(c, closed, look):
    for side in (-1, 1):
        c.save()
        c.scale(side, 1)
        shape = [
            (47, -77),
            (424, -153),
            (504, 36, 394, 181, 223, 161),
            (64, 144, 28, 29, 47, -77),
        ]
        path(c, *shape)
        c.close_path()
        c.save()
        c.clip()
        color(c, "e1deed" if closed else "fffdfd")
        c.paint()
        if closed:
            stroke(c, 13, (111, 22), (161, -82, 311, -102, 377, 8))
        else:
            x = 233 + side * look
            y = -51 + abs(look) * 1.5
            oval(c, x, y, 197, 193, GREEN)
            oval(c, x, y - 19, 142, 151, INK)
            oval(
                c,
                x + side * (49 if look else -32),
                y + (19 if look else -49),
                46,
                50,
                "ffffff",
            )
        c.restore()
        path(c, *shape)
        c.close_path()
        paint(c, None, 10)
        stroke(c, 10, (47, -124), (44, -73), (397, -147))
        c.restore()


def face(c, closed, look, smile, gulp, cheeks, lick):
    # The jaw expands sideways while she chews.
    # Continue the temple curve inward until the first mouthful.
    upper = 389 + cheeks * 86
    lower = 351 + cheeks * 132
    outline = [
        (-488, -104),
        (-443, -96),
        (-308, -442, 305, -442, 443, -96),
        (488, -104),
        (485, 4, 455, 79, 420, 125),
        (upper, 168, lower, 255 + 18 * cheeks, 300, 283 + cheeks * 16),
        (100, 392, -100, 392, -300, 283 + cheeks * 16),
        (-lower, 255 + 18 * cheeks, -upper, 168, -420, 125),
        (-455, 79, -485, 4, -488, -104),
    ]
    path(c, *outline)
    paint(c, INK, 18)
    path(
        c,
        (-420, -150),
        (-64, -213),
        (0, -320),
        (68, -213),
        (420, -150),
        (476, -36, 430, 100, 402, 125),
        (upper - 16, 168, lower - 15, 247 + 15 * cheeks, 293, 273 + cheeks * 14),
        (117, 380, -117, 380, -293, 273 + cheeks * 14),
        (15 - lower, 247 + 15 * cheeks, 16 - upper, 168, -402, 125),
        (-435, 70, -456, -70, -420, -150),
    )
    paint(c, SKIN)
    eyes(c, closed, look)
    if cheeks > 0.15:
        for s in (-1, 1):
            stroke(c, 7, (s * 135, 174), (s * 104, 205, s * 121, 226, s * 128, 242))
            oval(c, s * 275, 208, 54, 19, "ffb7b5")
        stroke(c, 10, (-53, 181), (-15, 159, 18, 159, 47, 165))
        stroke(c, 7, (-52, 302), (-23, 322, 22, 307, 38, 278))
    elif gulp > 0.03:
        oval(c, 0, 194, 80 * gulp, 109 * gulp, INK)
        oval(c, -14 * gulp, 248, 43 * gulp, 28 * gulp, "fc8093")
    elif smile:
        path(c, (-58, 175), (-15, 194, 32, 178, 57, 142), (62, 273, -35, 292, -58, 175))
        paint(c, INK, 9)
        oval(c, 0, 229, 26, 12, "ff8797")
    else:
        stroke(c, 11, (-51, 218), (-20, 170, 19, 169, 55, 218))
        if lick > 0.1:
            path(c, (-39, 199), (-55, 200 - 90 * lick, 24, 191 - 102 * lick, 18, 189))
            paint(c, "ff8697", 8)


def bowl(c, food):
    oval(c, 0, 1, 204, 57, INK)
    oval(c, 0, -1, 180, 39, "564856")
    if food > 0.01:
        c.save()
        c.scale(1, food)
        oval(c, 0, -19, 184, 147, "eeebe0")
        for i in range(15):
            angle = i * math.pi / 14
            oval(
                c, 156 * math.cos(angle), -19 - 125 * math.sin(angle), 28, 32, "eeebe0"
            )
        for x, y in [
            (-108, -69),
            (-69, -125),
            (-30, -82),
            (48, -134),
            (88, -75),
            (126, -48),
            (-4, -29),
        ]:
            oval(c, x, y, 9, 14, "fffffc")
        c.restore()
    path(c, (-202, 0), (-153, 61, 153, 61, 202, 0), (183, 222, -175, 222, -202, 0))
    paint(c, "26202a", 13)
    stroke(c, 17, (-74, 162), (74, 162))
    stroke(c, 10, (-149, 63), (-137, 89, -119, 102, -95, 112), line="595060")


def limb(c, x, y, cx, cy, ex, ey, width=105):
    for w, col in [(width + 27, INK), (width, SKIN)]:
        stroke(c, w, (x, y), (cx, cy, cx, cy, ex, ey), line=col)


def dinner(c, t):
    lift = pulse(t, 3.12, 3.81, 4.88, 5.43)
    chew = pulse(t, 4.96, 5.35, 6.66, 6.98)
    bite = math.cos((t - 5.35) * math.tau / 0.72)
    reach = pulse(t, 1.89, 2.4, 2.68, 3.08)
    happy = 1.12 < t < 1.98 or 2.9 < t < 3.44 or t > 6.78
    closed = t < 0.86 or lift > 0.32 or 2.95 < t < 3.32 or t > 6.83
    enter = ramp(t, 0.72, 1.18)
    lower = ramp(t, 5.22, 5.83)
    # One deliberate tilt toward the bowl, then settle into the front pose.
    settle = ramp(t, 4.88, 5.55)
    x = 562 + 34 * settle - 35 * lift
    y = 397 + 18 * lift
    tilt = -0.16 * (1 - settle) - 0.32 * lift
    # Dress and belt.
    path(c, (442, 618), (671, 615), (744, 988), (408, 988))
    c.close_path()
    paint(c, GREEN, 21)
    path(c, (437, 824), (699, 824), (718, 918), (425, 918))
    paint(c, INK)
    bx = 1000 - 241 * lift
    by = 773 - 200 * lift + 428 * (lower + 1 - enter)
    limb(
        c,
        652,
        708,
        751 + 32 * lower,
        885 - 108 * lower,
        bx - 68 - 148 * lower,
        by + 97 - 376 * (lower + 1 - enter),
    )
    c.save()
    c.translate(x, y)
    c.rotate(tilt)
    face(
        c,
        closed,
        58 * (1 - chew),
        happy,
        pulse(t, 3.34, 3.64, 4.96, 5.22),
        chew * (0.91 + 0.09 * bite),
        reach,
    )
    c.restore()
    if t < 5.84:
        c.save()
        c.translate(bx, by)
        c.rotate(-lift * 1.36)
        bowl(c, 1 - ramp(t, 3.95, 5.02))
        c.restore()
    if lift > 0.3:
        for i in range(8):
            u = (t - 3.68 - i * 0.128) / 0.31
            if 0 < u < 1:
                oval(
                    c,
                    679 - 88 * u,
                    538 + 65 * u + 12 * math.sin(i * 7),
                    12,
                    17,
                    "fffdf3",
                )
    # The left hand points the chopsticks at the rice, then drops out of the way.
    hx = 390 + 178 * reach - 177 * lift - 29 * chew
    hy = 847 - 151 * reach + 64 * lift
    limb(c, 413, 726, 292 + 45 * reach, 816, hx, hy, 120)
    sticks = pulse(t, 0.87, 1.2, 3.06, 3.48)
    if sticks > 0:
        c.save()
        c.translate(hx, hy)
        c.rotate(-1.1 + 0.97 * reach)
        c.scale(sticks, sticks)
        for s in (-1, 1):
            path(
                c,
                (-91, s * 37 - 13),
                (351, s * 7 - 5),
                (351, s * 7 + 5),
                (-91, s * 37 + 13),
            )
            paint(c, INK)
        c.restore()


class Meal:
    duration = 8.15

    def __init__(self, left, right, above, below):
        self.dx = -min(left, 1.16 * W) if left >= right else min(right, 1.16 * W)
        self.dy = -min(above, 330)

    def draw(self, c, t):
        c.save()
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        # Change expressions at the blink, with a small dip to absorb the pose change.
        dip = pulse(t, 0.50, 0.72, 0.72, 0.92) + pulse(t, 7.09, 7.32, 7.32, 7.55)
        c.save()
        c.translate(0, 62 * dip)
        c.scale(1, 1 - 0.075 * dip)
        if 0.72 <= t < 7.32:
            dinner(c, t)
        else:
            c.translate(-143, -384 + 24 * pulse(t, 0, 0.14, 0.17, 0.33))
            head(c, 0, 0, float(0.56 < t < 0.9 or 7.15 < t < 7.56), False, rim=1 - dip)
        c.restore()
        if t < 1.05 or t > 7.35:
            self.toss(c, t)
        c.restore()

    def toss(self, c, t):
        out = t < 1.05
        u = max(0, (t - 0.2) / 0.85) if out else 1 - ramp(t, 7.35, 7.99)
        side = 1 if self.dx > 0 else -1
        lift = math.sin(math.pi * u)
        arc = (484 - self.dy) * 4 * u * (1 - u) if out else 70 * lift
        c.save()
        c.translate(694 + self.dx * (1 - (1 - u) ** 2 if out else u), 824 - arc)
        c.rotate(side * (u * 5.1 if out else -0.17 * lift))
        scale = 1 - u * 0.72 if out else 1 - 0.35 * u
        c.scale(scale, scale)
        c.translate(-837, -1208)
        c.push_group()
        keyboard(c, RESTING)
        c.pop_group_to_source()
        c.paint_with_alpha(1 - ramp(u, 0.69, 1))
        c.restore()
        c.save()
        swing = pulse(t, 0.14, 0.4, 0.49, 0.78)
        c.translate(-143 + side * 60 * swing, -384 - 54 * swing)
        c.push_group()
        for i, hit in enumerate(RESTING):
            c.save()
            ax, ay = (1290, 1105) if i else (392, 1121)
            c.translate(ax, ay)
            c.rotate((1 if i else -1) * 0.73 * swing)
            c.translate(-ax, -ay)
            arm(c, i, *hit)
            c.restore()
        c.pop_group_to_source()
        c.paint_with_alpha(1 - ramp(t, 0.51, 0.76) if out else ramp(t, 7.46, 7.8))
        c.restore()
