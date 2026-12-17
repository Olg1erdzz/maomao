"""Vector layers in the coordinate system of the supplied reference."""
import math
import cairo

W, H = 1240, 1000
INK, SKIN, GREEN = "0b0911", "ffe3e1", "92d116"


def color(c, hex_value, alpha=1):
    c.set_source_rgba(*(n / 255 for n in bytes.fromhex(hex_value)), alpha)


def paint(c, fill, width=0, line=INK):
    if fill:
        color(c, fill)
        c.fill_preserve()
    if width:
        color(c, line)
        c.set_line_width(width)
        c.stroke()
    c.new_path()


def path(c, start, *segments):
    c.new_path()
    c.move_to(*start)
    for s in segments:
        (c.line_to if len(s) == 2 else c.curve_to)(*s)


def oval(c, x, y, w, h, fill):
    c.save()
    c.translate(x, y)
    c.scale(w, h)
    c.arc(0, 0, 1, 0, math.tau)
    c.restore()
    paint(c, fill)


def box(c, x, y, w, h, r, fill, stroke=0, line=INK):
    for i, (a, b) in enumerate(
        ((x + w - r, y + r), (x + w - r, y + h - r), (x + r, y + h - r), (x + r, y + r))
    ):
        c.arc(a, b, r, (i - 1) * math.pi / 2, i * math.pi / 2)
    c.close_path()
    paint(c, fill, stroke, line)


def eye(c, right, dx, dy, blink):
    c.save()
    if right:
        shape = [
            (919, 836),
            (1082, 706),
            (1194, 783),
            (1207, 953, 1152, 1052, 1060, 1043),
            (966, 1035, 913, 935, 919, 836),
        ]
        x, y, rx, ry = 1135, 853, 181, 175
    else:
        shape = [
            (351, 776),
            (659, 725),
            (834, 826),
            (825, 1031, 636, 1176, 464, 1080),
            (355, 1022, 319, 877, 351, 776),
        ]
        x, y, rx, ry = 686, 872, 265, 221
    if blink > 0.92:
        if right:
            path(c, (942, 894), (1023, 944, 1114, 919, 1165, 870))
        else:
            path(c, (406, 898), (490, 957, 698, 985, 802, 899))
        paint(c, None, 25)
    else:
        c.translate(0, 900)
        c.scale(1, 1 - blink)
        c.translate(0, -900)
        path(c, *shape)
        c.close_path()
        c.save()
        c.clip()
        c.set_source_rgb(1, 1, 1)
        c.paint()
        x += dx
        y += dy
        oval(c, x, y, rx, ry, GREEN)
        oval(c, x + 18, y - 7, rx * 0.77, ry * 0.81, INK)
        oval(c, x + (23 if right else 92), y - 4, 46, 58, "ffffff")
        c.restore()
        path(c, *shape)
        c.close_path()
        paint(c, None, 24)
    c.restore()


def head(c, dx, dy, blink, happy, *, rim=1.0):
    outline = [
        (270, 721),
        (287, 737, 317, 751, 342, 756),
        (433, 407, 1013, 362, 1194, 726),
        (1216, 711, 1244, 677, 1254, 657),
        (1277, 953, 1110, 1179, 791, 1190),
        (409, 1193, 222, 941, 270, 721),
    ]
    path(c, *outline)
    paint(c, INK, 32 * rim, "fffaf2")
    path(
        c,
        (350, 797),
        (348, 664, 592, 567, 801, 569),
        (1054, 559, 1194, 721, 1195, 856),
        (1194, 1040, 1026, 1169, 766, 1173),
        (491, 1184, 328, 1010, 350, 797),
    )
    paint(c, SKIN)
    for side in (False, True):
        eye(c, side, dx, dy, blink)
    path(
        c,
        *outline[:3],
        (1194, 726),
        (1199, 801),
        (1066, 717),
        (912, 717),
        (859, 645, 836, 619, 813, 597),
        (786, 713),
        (351, 781),
        (332, 863),
        (270, 721)
    )
    paint(c, INK, 6)
    path(c, (647, 717), (864, 842), (866, 798))
    paint(c, None, 23)
    path(c, (901, 799), (907, 841), (1080, 712))
    paint(c, None, 23)
    if happy:
        path(c, (812, 1036), (839, 1086, 894, 1086, 927, 1027))
    else:
        path(c, (791, 1055), (841, 1003, 885, 1000, 916, 1043))
    paint(c, None, 17)


def keyboard(c, hits):
    c.save()
    c.translate(343, 1126)
    c.transform(cairo.Matrix(1, -0.054, 0.39, 1, 0, 0))
    box(c, 0, 0, 879, 226, 32, "927b97", 26, "fffaf2")
    box(c, 0, 0, 879, 226, 32, "927b97", 16)
    box(c, 0, 0, 879, 194, 32, "d2c0d8", 14)
    box(c, 24, 16, 831, 161, 18, "6a586f")
    for row, lengths in enumerate(
        (
            [1] * 12 + [2],
            [1.5] + [1] * 11 + [1.5],
            [2] + [1] * 10 + [2],
            [1.5, 1.5, 1, 6, 1, 1.5, 1.5],
        )
    ):
        x = 34
        for i, units in enumerate(lengths):
            w = 58 * units - 6
            y = 22 + row * 38
            active = any(power > 0.35 and (row, i) == target for power, target in hits)
            fill = "b0f541" if active else ("a3e2ef" if units > 1 else "fff6fa")
            box(c, x, y + 7, w, 28, 8, "978ba9")
            box(c, x, y + 6 * active, w, 26, 7, fill)
            x += 58 * units
    for i in range(3):
        oval(c, 76 + 26 * i, 210, 7, 6, ("adf155", "a7eaff", "ffb9d6")[i])
    c.restore()


def arm(c, right, power, target):
    c.save()
    if right:
        c.translate(1290, 1105)
        c.scale(-1, 1)
    else:
        c.translate(392, 1121)
    row, idx = target
    c.rotate(-0.13 + power * (0.29 + 0.068 * row))
    c.scale(1 + power * (0.04 + 0.025 * (idx % 4)), 1)
    shape = [
        (0, 0),
        (81, -96, 211, -126, 295, -78),
        (381, -30, 341, 87, 254, 85),
        (174, 87, 118, -13, 0, 0),
    ]
    path(c, *shape)
    c.save()
    c.clip()
    color(c, SKIN)
    c.paint()
    path(
        c,
        (99, -124),
        (48, -70, 48, -6, 60, 40),
        (187, 85),
        (164, -22, 233, -77, 289, -90),
        (248, -136),
    )
    paint(c, "507fa2", 12, "3b526c")
    for x in (89, 158):
        path(c, (x + 78, -110), (x + 21, -90, x - 9, -8, x, 63))
        paint(c, None, 15, "76b4d4")
    c.restore()
    path(c, *shape)
    paint(c, None, 20)
    c.restore()
    if power > 0.64:
        x, y = (876, 1130) if right else (778, 1160)
        c.save()
        c.translate(x, y - 30 * (1 - power))
        c.scale(power, power)
        path(
            c,
            (0, -43),
            (10, -11),
            (32, 0),
            (10, 9),
            (0, 41),
            (-10, 9),
            (-32, 0),
            (-10, -11),
            (0, -43),
        )
        paint(c, "e3ff62", 7)
        c.restore()


def draw(c, t, hits, gaze=(0, 0), blink=0, happy=False, sleeping=False):
    c.save()
    c.translate(-143, -384)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    left, right = hits[0][0], hits[1][0]
    c.save()
    c.translate(
        755 + gaze[0] * 0.27,
        938 + 6 * math.sin(t * 2) + 13 * max(left, right) + 26 * sleeping,
    )
    c.rotate(0.019 * (left - right))
    c.translate(-755, -938)
    head(c, *gaze, 1 if sleeping or happy else blink, happy)
    c.restore()
    keyboard(c, hits)
    for i, hit in enumerate(hits):
        arm(c, i, *hit)
    if sleeping:
        for i in range(3):
            c.save()
            c.translate(1100 + i * 77, 613 - 62 * i + 9 * math.sin(t * 3 + i))
            c.scale(1 + i * 0.28, 1 + i * 0.28)
            path(c, (0, 0), (36, 0), (0, 39), (36, 39))
            shape = c.copy_path()
            paint(c, None, 24, "ffffff")
            c.append_path(shape)
            paint(c, None, 12)
            c.restore()
    c.restore()
