"""Use XInput2 raw key transitions without translating them to text."""
import ctypes as ct
from ctypes import c_int as Int, c_void_p as Ptr, byref
from gi.repository import GLib


class Mask(ct.Structure):
    _fields_ = [("device", Int), ("length", Int), ("bits", ct.c_char_p)]


class Cookie(ct.Structure):
    _fields_ = [
        ("type", Int),
        ("serial", ct.c_ulong),
        ("sent", Int),
        ("display", Ptr),
        ("extension", Int),
        ("event", Int),
        ("cookie", ct.c_uint),
        ("data", Ptr),
    ]


class RawKey(ct.Structure):
    _fields_ = Cookie._fields_[:6] + [
        ("time", ct.c_ulong),
        ("device", Int),
        ("source", Int),
        ("detail", Int),
    ]


class Keyboard:
    def __init__(self, callback):
        self.callback = callback
        x = self.x = ct.CDLL("libX11.so.6")
        xi = ct.CDLL("libXi.so.6")
        x.XOpenDisplay.restype = Ptr
        self.d = d = Ptr(x.XOpenDisplay(None))
        if not d:
            raise RuntimeError("无法连接 X11")
        x.XDefaultRootWindow.restype = ct.c_ulong
        self.op = Int()
        if not x.XQueryExtension(
            d, b"XInputExtension", byref(self.op), byref(Int()), byref(Int())
        ):
            raise RuntimeError("XInput 不可用")
        if xi.XIQueryVersion(d, byref(Int(2)), byref(Int(0))) != 0:
            raise RuntimeError("需要 XInput 2")
        # XIAllMasterDevices, XI_RawKeyPress (13) and XI_RawKeyRelease (14)
        mask = Mask(1, 2, b"\x00\x60")
        if xi.XISelectEvents(d, ct.c_ulong(x.XDefaultRootWindow(d)), byref(mask), 1):
            raise RuntimeError("无法订阅按键事件")
        x.XFlush(d)
        self.watch = GLib.io_add_watch(x.XConnectionNumber(d), GLib.IO_IN, self.read)

    def read(self, *_):
        x, d = self.x, self.d
        buf = (ct.c_long * 24)()
        while x.XPending(d):
            x.XNextEvent(d, buf)
            ev = Cookie.from_buffer(buf)
            if (
                ev.type == 35
                and ev.extension == self.op.value
                and x.XGetEventData(d, buf)
            ):
                try:
                    if ev.event in (13, 14):
                        self.callback(
                            RawKey.from_address(ev.data).detail, ev.event == 13
                        )
                finally:
                    x.XFreeEventData(d, buf)
        return True

    def reconcile(self, held):
        """Recover missed releases after focus changes or keyboard grabs."""
        state = (ct.c_ubyte * 32)()
        if self.x.XQueryKeymap(self.d, state):
            for code in tuple(held):
                if 0 <= code < 256 and not state[code // 8] & (1 << (code % 8)):
                    self.callback(code, False)
        # The synchronous query can buffer X events before GLib sees them.
        self.read()

    def close(self):
        GLib.source_remove(self.watch)
        self.x.XCloseDisplay(self.d)
