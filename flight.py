"""Flight choreography and drawing. Distances are in artwork units."""
import math
import cairo
import random
from artwork import INK, SKIN, W, head, keyboard, arm, path, paint, color, oval

DURATION = 5.6
PREPARATION = 0.26
REST = 60


class Idle:
    def __init__(self, now):
        self.enabled = True
        self.reset(now)

    def reset(self, now):
        self.last = now
        self.next = now + random.uniform(90, 150)

    def due(self, now, held):
        if self.enabled and not held and now >= self.next:
            return random.choice(("flight", "meal"))
        return None


def smooth(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)


class Flight:
    duration = DURATION

    def __init__(self, left, right, above, below):
        # Choose a direction with enough room for a lap.
        self.dx = random.choice(
            [d for d in (-left, right) if abs(d) >= min(W, max(left, right))]
        )
        self.dx = math.copysign(
            min(abs(self.dx), W * random.uniform(1.65, 2.65)), self.dx
        )
        self.dy = -min(above, random.uniform(1.1, 1.6) * W)
        if above < W * 0.45 and below > above:
            self.dy = min(below, 1.15 * W)
        self.wave = random.uniform(0.7, 1)

    def position(self, t):
        u = smooth((t - PREPARATION) / (DURATION - 2 * PREPARATION))
        a = math.pi * u
        x = self.dx * math.sin(a) ** 2
        y = self.dy * math.sin(a) * (0.66 + 0.56 * self.wave * math.cos(a))
        return (x + 612, y + 444 + 42 * math.sin(2 * math.pi * t) * math.sin(a))

    def draw(self, c, t):
        c.save()
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        x, y = self.position(t)
        dx, dy = self.position(t + 0.04)
        edge_time = min(t, DURATION - t)
        deploy = smooth(edge_time / 0.64)
        speed = min(1, math.hypot(dx - x, dy - y) / 57)
        direction = 1 if dx >= x else -1
        # A tapered wake follows the actual path, including the turn.
        for width, tint, alpha in [
            (212, "83fc55", 0.24),
            (118, "b9ff6a", 0.46),
            (33, "f5ffd5", 0.86),
        ]:
            for i in range(16, 0, -1):
                a, b = self.position(t - i * 0.046)
                c.move_to(a, b)
                c.line_to(*self.position(t - (i - 1) * 0.046))
                c.set_line_width(width * (1 - i / 18))
                color(c, tint, alpha * speed * (1 - i / 17))
                c.stroke()
        c.translate(x, y + 35 * math.sin(math.pi * min(1, edge_time / 0.38)))
        k = 1 - 0.41 * deploy
        c.scale(k, k)
        angle = math.atan2(dy - y, abs(dx - x) + 0.001)
        # Let the body swing around the head during changes of direction.
        lean = math.atan2(dx - x, max(12, y - dy + 10))
        c.save()
        c.rotate(lean * deploy)
        c.scale(deploy or 0.001, deploy or 0.001)
        body(c, t)
        c.restore()
        c.rotate(direction * angle * 0.22 * speed)
        if direction < 0 and deploy > 0.55:
            c.scale(-1, 1)
        c.translate(-755, -828)
        turn = min(
            abs(t - DURATION / 2 + 0.02),
            abs(t - 0.34) if self.dx < 0 else abs(DURATION - t - 0.34),
        )
        head(
            c,
            12 * deploy,
            (-32 + 20 * math.sin(angle)) * deploy,
            1 if turn < 0.06 else 0,
            False,
            rim=1 - smooth(edge_time / PREPARATION),
        )
        c.restore()


def body(c, t):
    # Far arm, then the bent shoe and the straight leg.
    for side in (-1, 1):
        c.save()
        c.scale(side, 1)
        c.translate(245, 204)
        c.rotate(0.11 * math.sin(t * 6 + side))
        path(c, (0, 0), (154, -63, 315, 36, 290, 113), (256, 188, 151, 105, 0, 109))
        paint(c, SKIN, 26)
        c.restore()
    c.save()
    c.translate(0, 497)
    c.rotate(0.11 * math.sin(t * 5))
    path(c, (-75, 0), (-73, 231), (-65, 339, 65, 339, 73, 231), (77, 0))
    paint(c, INK, 24)
    path(c, (-61, 0), (-59, 191), (58, 191), (62, 0))
    paint(c, "ffffff", 10)
    oval(c, 0, 236, 36, 23, "ffffff")
    c.restore()
    path(c, (-89, 260), (-104, 549), (100, 549), (85, 260))
    c.close_path()
    paint(c, "55bc39", 26)
    path(c, (-94, 398), (93, 398), (97, 469), (-96, 469))
    paint(c, INK)
    c.save()
    c.translate(-106, 489)
    c.rotate(0.33 + 0.13 * math.sin(t * 5))
    oval(c, 0, 0, 70, 102, INK)
    oval(c, 0, -10, 50, 74, "ffffff")
    path(c, (-55, 1), (-30, 19, 20, 24, 56, 11))
    paint(c, None, 16)
    c.restore()


def desk(c, hits):

    c.save()
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.translate(-143, -384)
    keyboard(c, hits)
    c.restore()


def lift_arms(c, hits, elapsed):
    c.save()
    c.translate(-143, -384)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    lift = smooth(min(elapsed, DURATION - elapsed) / 0.34)
    if lift < 1:
        c.push_group()
        c.translate(0, -78 * lift)
        for i, hit in enumerate(hits):
            arm(c, i, *hit)
        c.pop_group_to_source()
        c.paint_with_alpha(1 - lift)
    c.restore()
