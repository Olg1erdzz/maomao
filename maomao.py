#!/usr/bin/python3
import math
import os
import random
import time
import cairo
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GLib
from artwork import W, H, draw
from input_x11 import Keyboard
from flight import Flight, Idle, REST, desk, lift_arms
from meal import Meal


def locate(code):
    # Standard Xorg physical rows. Split at 5/6, T/Y, G/H and B/N.
    for row, (base, end) in enumerate(((10, 22), (24, 35), (38, 48), (52, 61))):
        if base <= code <= end:
            i = code - base
            side = int(i >= 5)
            if row == 3:
                return side, (3, 2 + side * 2)
            return side, (row, min(i + (row != 0), 12 - (row == 2)))
    side = int(code in (36, 62, 105, 108, 134) or code >= 65)
    return side, (3, 3 if code == 65 else 6 * side)


class Hands:
    def __init__(self):
        self.held = {}
        self.start = [-1.0, -1.0]
        self.release = [-1.0, -1.0]
        self.targets = [(1, 4), (1, 8)]

    def key(self, code, pressed, t):
        if pressed:
            side, target = locate(code)
            self.held[code] = side
            self.start[side] = t
            self.targets[side] = target
        else:
            side = self.held.pop(code, None)
            if side is not None and side not in self.held.values():
                self.release[side] = t

    def sample(self, t):
        hits = []
        for i in (0, 1):
            age = t - self.start[i]
            power = max(0, min(1, (0.17 - age) / 0.095))
            if i in self.held.values():
                power = max(0.79, power)
            else:
                power = max(power, 0.79 * max(0, 1 - (t - self.release[i]) / 0.09))
            hits.append((power, self.targets[i]))
        return hits


class Pet(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="毛毛打字桌宠")
        self.set_visual(self.get_screen().get_rgba_visual())
        self.set_app_paintable(True)
        self.set_decorated(False)
        self.set_keep_above(True)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_accept_focus(False)
        self.set_resizable(False)
        self.add_events(Gdk.EventMask.BUTTON_PRESS_MASK | Gdk.EventMask.SCROLL_MASK)
        self.connect("button-press-event", self.press)
        self.connect("scroll-event", self.scroll)
        self.connect("draw", self.render)
        self.connect("size-allocate", self.shape)
        self.pointer = self.get_display().get_default_seat().get_pointer()
        self.hands = Hands()
        self.keyboard = None
        self.idle = Idle(time.monotonic())
        self.next_key_check = 0
        self.layer = None
        self.blink_at = self.idle.last + 4
        self.smile_until = 0
        self.gaze = (0, 0)
        self.follow = True
        self.prev = None
        self.set_size(310)
        self.corner()
        self.set_typing(True)
        self.connect("destroy", self.cleanup)
        self.show_all()
        self.timer = GLib.timeout_add(25, self.tick)

    def cleanup(self, *_):
        GLib.source_remove(self.timer)
        self.set_typing(False)
        if self.layer:
            self.layer.destroy()

    def wake(self):
        self.idle.reset(time.monotonic())
        if self.layer:
            self.layer.destroy()
            self.layer = None
            self.prev = None
            self.shape(self, self.get_allocation())
            self.queue_draw()

    def fly(self):
        self.start_action(Flight)

    def eat(self):
        self.start_action(Meal)

    def start_action(self, action_type):
        # Idle.due guards automatic launches. Manual launches always take priority.
        if self.layer:
            return
        x, y = self.get_position()
        area = (
            self.get_display().get_monitor_at_window(self.get_window()).get_workarea()
        )
        scale = self.width / W
        left = max(0, x - area.x)
        right = max(0, area.x + area.width - x - self.width)
        above = max(0, y - area.y)
        below = max(0, area.y + area.height - y - self.get_allocated_height())
        self.action = action_type(*(a / scale for a in (left, right, above, below)))
        # A separate click-through surface leaves the keyboard draggable.
        overlay = self.layer = Gtk.Window(type=Gtk.WindowType.POPUP)
        overlay.set_visual(self.get_screen().get_rgba_visual())
        overlay.set_app_paintable(True)
        overlay.set_accept_focus(False)
        overlay.set_keep_above(True)
        overlay.set_transient_for(self)
        dx = round(scale * self.action.dx)
        dy = round(scale * self.action.dy)
        self.offset = (-min(dx, 0), -min(dy, 0))
        overlay.move(x - self.offset[0], y - self.offset[1])
        overlay.set_size_request(
            self.width + abs(dx), self.get_allocated_height() + abs(dy)
        )
        overlay.connect("draw", self.render_action)
        self.started = time.monotonic()
        overlay.realize()
        overlay.get_window().input_shape_combine_region(cairo.Region(), 0, 0)
        overlay.show()
        self.shape(self, self.get_allocation())
        self.queue_draw()

    def render_action(self, _, c):
        c.set_operator(cairo.OPERATOR_CLEAR)
        c.paint()
        c.set_operator(cairo.OPERATOR_OVER)
        c.translate(*self.offset)
        c.scale(self.width / W, self.width / W)
        elapsed = min(time.monotonic() - self.started, self.action.duration)
        self.action.draw(c, elapsed)
        if isinstance(self.action, Flight):
            lift_arms(c, self.hands.sample(time.monotonic()), elapsed)
        return True

    def set_typing(self, on):
        if self.keyboard:
            self.keyboard.close()
        self.hands = Hands()
        self.keyboard = Keyboard(self.key) if on else None

    def key(self, code, down):
        if self.layer and not down:
            # Releasing the key used to activate the menu must not cancel the action.
            self.hands.key(code, False, time.monotonic())
            return
        self.wake()
        self.hands.key(code, down, self.idle.last)

    def set_size(self, w):
        self.wake()
        if self.get_window():
            area = (
                self.get_display()
                .get_monitor_at_window(self.get_window())
                .get_workarea()
            )
            x, y = self.get_position()
            w = max(186, min(620, w))
            self.move(
                max(area.x, min(x, area.x + area.width - w - 8)),
                max(area.y, min(y, area.y + area.height - round(w * H / W) - 8)),
            )
        self.width = max(186, min(620, w))
        self.set_size_request(self.width, round(self.width * H / W))
        self.resize(self.width, round(self.width * H / W))

    def corner(self):
        self.wake()
        display = self.get_display()
        area = (display.get_primary_monitor() or display.get_monitor(0)).get_workarea()
        self.move(
            area.x + area.width - self.width - 24,
            area.y + area.height - round(self.width * H / W) - 24,
        )

    def shape(self, _, rect):
        if not self.get_window():
            return
        surface = cairo.ImageSurface(cairo.FORMAT_A8, rect.width, rect.height)
        ctx = cairo.Context(surface)
        ctx.scale(rect.width / W, rect.height / H)
        if self.layer and isinstance(self.action, Flight):
            desk(ctx, Hands().sample(0))
        else:
            draw(ctx, 0, Hands().sample(0))
        self.get_window().input_shape_combine_region(
            Gdk.cairo_region_create_from_surface(surface), 0, 0
        )

    def scroll(self, _, e):
        self.set_size(
            self.width + (31 if e.direction == Gdk.ScrollDirection.UP else -31)
        )
        return True

    def press(self, _, e):
        self.wake()
        if e.button == 1:
            self.smile_until = self.idle.last + 0.85
            self.begin_move_drag(1, int(e.x_root), int(e.y_root), e.time)
        elif e.button == 3:
            menu = self.menu = Gtk.Menu()

            def item(title, fn, checked=None):
                if checked is None:
                    entry = Gtk.MenuItem(label=title)
                    entry.connect("activate", lambda *_: fn())
                else:
                    entry = Gtk.CheckMenuItem(label=title)
                    entry.set_active(checked)
                    entry.connect("toggled", lambda w: fn(w.get_active()))
                menu.append(entry)

            item("飞一圈", self.fly)
            item("吃饭", self.eat)
            item(
                "待机随机动作",
                lambda on: setattr(self.idle, "enabled", on),
                self.idle.enabled,
            )
            menu.append(Gtk.SeparatorMenuItem())
            item("跟随打字", self.set_typing, self.keyboard is not None)
            item("视线跟随", lambda on: setattr(self, "follow", on), self.follow)
            menu.append(Gtk.SeparatorMenuItem())
            for name, size in [("小号", 217), ("标准", 310), ("大号", 434)]:
                item(name, lambda w=size: self.set_size(w))
            item("回到右下角", self.corner)
            menu.append(Gtk.SeparatorMenuItem())
            item("退出毛毛", self.destroy)
            menu.show_all()
            menu.popup_at_pointer(e)
        return True

    def tick(self):
        t = time.monotonic()
        if self.keyboard and self.hands.held and t >= self.next_key_check:
            self.next_key_check = t + 1
            if t - self.idle.last >= 0.5:
                self.keyboard.reconcile(self.hands.held)
        if self.layer:
            if t - self.started < self.action.duration:
                self.layer.queue_draw()
                return True
            self.wake()
        choice = self.idle.due(t, self.hands.held)
        if choice:
            self.start_action({"flight": Flight, "meal": Meal}[choice])
            return True
        x, y = self.get_position()
        _, px, py = self.pointer.get_position()
        if self.follow:
            target = (
                27 * math.tanh((px - x - self.width * 0.5) / 420),
                17 * math.tanh((py - y - self.width * 0.4) / 370),
            )
        else:
            target = (0, 0)
        self.gaze = tuple(a + 0.28 * (b - a) for a, b in zip(self.gaze, target))
        if t > self.blink_at + 0.18:
            self.blink_at = t + random.uniform(3, 7)
        blink = max(0, 1 - abs(t - self.blink_at - 0.09) / 0.09)
        sleep = t - self.idle.last > REST and not self.hands.held
        signature = (
            int(t * 12),
            self.hands.sample(t),
            tuple(round(a) for a in self.gaze),
            blink,
            sleep,
            t < self.smile_until,
        )
        if signature != self.prev:
            self.prev = signature
            self.queue_draw()
        return True

    def render(self, _, c):
        c.set_operator(cairo.OPERATOR_CLEAR)
        c.paint()
        c.set_operator(cairo.OPERATOR_OVER)
        c.scale(self.get_allocated_width() / W, self.get_allocated_height() / H)
        if self.layer:
            if isinstance(self.action, Flight):
                desk(c, self.hands.sample(time.monotonic()))
            return True
        if self.prev is None:
            self.tick()
        _, hits, gaze, blink, sleep, happy = self.prev
        draw(c, time.monotonic(), hits, gaze, blink, happy, sleep)
        return True


def activate(app):
    if app.get_windows():
        app.get_windows()[0].corner()
    else:
        Pet(app)


if __name__ == "__main__":
    if os.environ.get("XDG_SESSION_TYPE") == "wayland":
        raise SystemExit("请使用 Ubuntu on Xorg 会话运行毛毛。")
    app = Gtk.Application(application_id="local.maomao.TypingPet")
    app.connect("activate", activate)
    raise SystemExit(app.run())
