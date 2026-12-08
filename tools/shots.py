#!/usr/bin/env python3
"""Kiwi Agent's window in made-up states, and its dialogs, each drawn into a PNG: to show a change of
what a person sees before it is merged.

    tools/shots.sh OUT [SOURCE] [TAG]

Runs only through tools/shots.sh (a private session, Broadway, no network). Nothing real is read or
changed: the status, the VPN connections and the admin check are made up here, a root command would
stop the run, and the dialogs are drawn and closed without a button pressed.
"""

import os
import sys
import time

if os.environ.get("KIWI_PRIVATE_SESSION") != "1" or os.environ.get("GDK_BACKEND") != "broadway":
    sys.exit("shots: only through tools/shots.sh (a private session, drawn by Broadway)")
SRC, OUT, TAG = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, os.path.join(SRC, "src"))
sys.dont_write_bytecode = True

import gi  # noqa: E402

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
gi.require_version("Gsk", "4.0")
from gi.repository import Adw, Gdk, Gio, GLib, Graphene, Gsk, Gtk  # noqa: E402

from kiwi_agent.core import status as core  # noqa: E402
from kiwi_agent.ui import window as W  # noqa: E402

NOW = int(time.time())
REPORTING = {
    "name": "desk",
    "control": "https://control.example",
    "asked": NOW,
    "answer": "200",
    "ok": NOW - 30,
    "os": "Fedora Silverblue 43",
    "kernel": "6.18.4",
    "vpn": [{"link": "kiwi-example", "address": "10.9.0.40/32"}],
    "crypt": 1,
    "unlock": "waits",
    "updates": "staged",
    "kind": "managed",
}
AWAY = dict(
    REPORTING,
    ok=NOW - 7200,
    answer="403 its clock is 9 minutes off",
    kind="",
    unlock="bound",
    updates="2",
)
NEVER = dict(REPORTING, ok=0, answer="000 no answer", crypt=0, unlock="", kind="")
BG = Gdk.RGBA()
BG.parse("#fafafb")


def refuse(*_a, **_k):
    raise SystemExit("shots: a command as root was asked for; nothing may run")


core.as_root = refuse


def render(widget):
    """The widget as it is drawn now, as PNG bytes; None while it has no size yet."""
    w, h = widget.get_width(), widget.get_height()
    if not w or not h:
        return None
    snap = Gtk.Snapshot.new()
    snap.append_color(BG, Graphene.Rect().init(0, 0, w, h))
    Gtk.WidgetPaintable.new(widget).snapshot(snap, w, h)
    renderer = Gsk.CairoRenderer.new()
    renderer.realize_for_display(Gdk.Display.get_default())
    png = renderer.render_texture(
        snap.to_node(), Graphene.Rect().init(0, 0, w, h)
    ).save_to_png_bytes()
    renderer.unrealize()
    return png.get_data()


def shoot(name, png):
    path = os.path.join(OUT, f"{name[:2]}-{TAG}-{name[3:]}.png")
    with open(path, "wb") as f:
        f.write(png)
    print("wrote", os.path.basename(path), flush=True)


def spin(seconds):
    end = time.time() + seconds
    ctx = GLib.MainContext.default()
    while time.time() < end:
        ctx.iteration(False)
        time.sleep(0.01)


def shot(name, widget, unlike=None):
    """shoot() once the picture has something in it (a page is laid out late without a screen) and,
    for a dialog, once it differs from the window without it (`unlike`). Returns what it drew."""
    spin(1.5)
    png = None
    for _again in range(8):
        png = render(widget)
        if png and len(png) > 9000 and png != unlike:
            break
        spin(0.7)
    else:
        print(f"shots: {name} stayed blank or without its dialog", flush=True)
    if png:
        shoot(name, png)
    return png


def state(st, admin, conns):
    core.read_status = lambda path=None: dict(st) if st else {}
    core.vpn_connections = lambda runner=None: dict(conns)
    core.is_admin = lambda groups=None: admin


def window(app):
    win = W.Window(application=app)
    win.present()
    spin(1.5)
    return win


def dialog(win, name, opener):
    plain = render(win)
    opener()
    shot(name, win, plain)
    d = win.get_visible_dialog()
    if d is not None:
        d.force_close()
    spin(0.5)


def run(app):
    state({}, True, {})  # not enrolled, for one of its admins
    win = window(app)
    shot("01-not-enrolled", win)
    dialog(win, "02-enrol-dialog", win.join_dialog)
    win.destroy()
    state({}, False, {})  # not enrolled, for anyone else
    win = window(app)
    shot("03-not-enrolled-not-admin", win)
    win.destroy()
    state(REPORTING, True, {"kiwi-example": True})  # reporting, managed, its disk not bound yet
    win = window(app)
    shot("04-reporting-managed", win)
    dialog(win, "05-bind-dialog", win.bind_dialog)
    dialog(win, "06-unenrol-dialog", win.leave_dialog)
    win.destroy()
    state(AWAY, True, {"kiwi-example": False})  # away, its disk bound
    win = window(app)
    shot("07-away", win)
    win.destroy()
    state(NEVER, False, {})  # no report taken yet, not encrypted, no VPN
    win = window(app)
    shot("08-never-reported-not-admin", win)
    win.destroy()


def main():
    os.makedirs(OUT, exist_ok=True)
    app = Adw.Application(
        application_id="eu.kiwinetwork.KiwiAgentShots", flags=Gio.ApplicationFlags.NON_UNIQUE
    )
    result = []

    def activate(_app):
        Gtk.Settings.get_default().set_property("gtk-enable-animations", False)
        try:
            run(app)
            result.append(0)
        except BaseException:  # noqa: BLE001 - said, then the run ends with 1
            import traceback

            traceback.print_exc()
            result.append(1)
        app.quit()

    app.connect("activate", activate)
    app.hold()
    app.run([sys.argv[0]])
    code = result[0] if result else 2
    print(f"shots: done ({code})", flush=True)
    os._exit(code)


if __name__ == "__main__":
    main()
