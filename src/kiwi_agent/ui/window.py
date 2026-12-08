"""The main window: this desktop in its Kiwi network.

What is the kit's and what is the app's:
  kit   header bar, menu, About, Preferences (Appearance, Window), window size,
        settings file
  app   the four groups (the network, VPN, disk, operating system), Unenrol, the dialogs

It shows the same to everyone. What changes the desktop goes to the machine agent as root
through polkit (core/status.py, as_root), and is offered to the desktop's admins only:
a person without sudo is told who decides.
"""

from __future__ import annotations

from gi.repository import Adw, Gio, GLib, Gtk

from .. import INFO
from ..core import status as core
from ..kit import geometry, header, worker
from ..kit.prefs import Preferences
from ..kit.settings import Store

DEFAULTS: dict = {}
CSS = b"""
.ka-dot { min-width: 10px; min-height: 10px; border-radius: 999px; }
.ka-dot.ok { background: @success_bg_color; }
.ka-dot.warn { background: @warning_bg_color; }
.ka-dot.bad { background: @error_bg_color; }
"""


def dot(level: str) -> Gtk.Widget:
    d = Gtk.Box(valign=Gtk.Align.CENTER)
    d.add_css_class("ka-dot")
    d.add_css_class(level)
    return d


class Window(Adw.ApplicationWindow):
    def __init__(self, **kwargs) -> None:
        super().__init__(title=INFO.name, **kwargs)
        self.store = Store(INFO, DEFAULTS)
        self.admin = core.is_admin()
        geometry.restore(self, INFO)
        self.connect("close-request", self.on_close)
        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_display(
            self.get_display(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )
        self.header = header.build(
            self, INFO, on_refresh=self.refresh, on_preferences=self.open_preferences
        )
        self.toasts = Adw.ToastOverlay()
        view = Adw.ToolbarView()
        view.add_top_bar(self.header)
        view.set_content(self.toasts)
        self.set_content(view)
        self.refresh()
        GLib.timeout_add_seconds(30, self._tick)

    def on_close(self, *_a) -> bool:
        geometry.remember(self, INFO)
        return False

    def open_preferences(self) -> None:
        Preferences(INFO, self.store, self).present(self)

    def _tick(self) -> bool:
        self.refresh()
        return GLib.SOURCE_CONTINUE

    # ---- what the machine agent says ------------------------------------------------
    def refresh(self) -> None:
        worker.run(lambda: (core.read_status(), core.vpn_connections()), self.show)

    def toast(self, words: str) -> None:
        self.toasts.add_toast(Adw.Toast(title=GLib.markup_escape_text(words), timeout=6))

    def show(self, got) -> None:
        st, conns = got
        self.header.kit_title.set_subtitle(st.get("name", "") if st else "")
        self.toasts.set_child(self.joined(st, conns) if st else self.not_joined())

    def not_joined(self) -> Gtk.Widget:
        page = Adw.StatusPage(
            icon_name=INFO.app_id,
            title="Not Enrolled",
            description="Your network's control page shows an enrolment code for this desktop "
            "(Add smartphone or PC, Desktop). Type it here."
            if self.admin
            else "Your network's admin enrols this desktop.",
        )
        if self.admin:
            b = Gtk.Button(label="Enrol…", halign=Gtk.Align.CENTER)
            b.add_css_class("pill")
            b.add_css_class("suggested-action")
            b.connect("clicked", lambda *_a: self.join_dialog())
            page.set_child(b)
        return page

    def row(self, group, title, subtitle, level=None, suffix=None) -> Adw.ActionRow:
        r = Adw.ActionRow(title=GLib.markup_escape_text(title or ""))
        r.set_subtitle(GLib.markup_escape_text(subtitle or ""))
        if level:
            r.add_prefix(dot(level))
        if suffix:
            r.add_suffix(suffix)
        group.add(r)
        return r

    def button(self, label, callback, css=None) -> Gtk.Button | None:
        """A button for an admin of this desktop; nothing for anyone else."""
        if not self.admin:
            return None
        b = Gtk.Button(label=label, valign=Gtk.Align.CENTER)
        if css:
            b.add_css_class(css)
        b.connect("clicked", lambda *_a: callback())
        return b

    def joined(self, st: dict, conns: dict) -> Gtk.Widget:
        page = Adw.PreferencesPage()
        net = Adw.PreferencesGroup(title="The Network")
        level, words = core.reported(st)
        self.row(net, st.get("name", "?"), st.get("control", ""))
        self.row(net, "State", words, level)
        page.add(net)

        vpn = Adw.PreferencesGroup(
            title="VPN", description="Its VPN connection comes from the network's profile"
        )
        if conns:
            for name, up in sorted(conns.items()):
                switch = Gtk.Switch(active=up, valign=Gtk.Align.CENTER)
                switch.connect("notify::active", lambda s, _p, n=name: self.vpn(n, s.get_active()))
                links = ", ".join(v["address"] for v in st.get("vpn", []) if v["link"] == name)
                said = ("up: " + links) if up and links else ("up" if up else "down")
                self.row(vpn, name, said, "ok" if up else "warn", switch)
        else:
            self.row(
                vpn,
                "No VPN Connection",
                "this desktop is not on the VPN, or its profile has not come yet",
            )
        page.add(vpn)

        disk = Adw.PreferencesGroup(title="Disk")
        level, words = core.disk(st)
        bind = self.button("Bind…", self.bind_dialog) if st.get("unlock") == "waits" else None
        self.row(disk, "Encryption", words, level, bind)
        page.add(disk)

        managed = st.get("kind") == "managed"
        system = Adw.PreferencesGroup(
            title="Operating System",
            description="Managed desktop: your network's admins decide about its software and "
            "settings; you log in with your network account."
            if managed
            else ""
            if self.admin
            else "Your network's admin decides about OS updates and software on this desktop.",
        )
        self.row(system, st.get("os", "?"), "kernel {}".format(st.get("kernel", "?")))
        self.row(
            system, "OS Updates", core.updates(st), None, self.button("Update OS", self.update)
        )
        page.add(system)

        if self.admin:
            leave = Adw.PreferencesGroup()
            self.row(
                leave,
                "Unenrol",
                "takes away its VPN connection, the network's CA, its Clevis binding and the "
                "machine agent",
                None,
                self.button("Unenrol…", self.leave_dialog, "destructive-action"),
            )
            page.add(leave)
        return page

    # ---- what it does -------------------------------------------------------------------
    def root(self, argv, data=None, done="") -> None:
        def finish(got) -> None:
            rc, said = got
            self.toast(done if rc == 0 else ("not done: " + (said or f"exit {rc}")))
            self.refresh()

        worker.run(lambda: core.as_root(argv, data), finish)

    def vpn(self, name: str, up: bool) -> None:
        def turn() -> None:
            Gio.Subprocess.new(
                ["nmcli", "connection", "up" if up else "down", name],
                Gio.SubprocessFlags.STDERR_SILENCE,
            ).wait(None)

        worker.run(turn, lambda _r: self.refresh())

    def update(self) -> None:
        self.toast("the OS update runs; it may take a while")
        self.root(
            [core.AGENT, "update"], done="updated: a new OS image counts from the next reboot"
        )

    def dialog(self, title, body, action, callback, destructive=False) -> Adw.AlertDialog:
        d = Adw.AlertDialog(heading=title, body=body)
        d.add_response("cancel", "Cancel")
        d.add_response("go", action)
        look = (
            Adw.ResponseAppearance.DESTRUCTIVE if destructive else Adw.ResponseAppearance.SUGGESTED
        )
        d.set_response_appearance("go", look)
        d.connect("response", lambda _d, r: callback() if r == "go" else None)
        return d

    def leave_dialog(self) -> None:
        self.dialog(
            "Unenrol This Desktop?",
            "Its VPN connection, the network's CA, the machine agent and its Clevis binding to the "
            "network's Tang servers go; the disk is unlocked by its LUKS password, as before. The "
            "control page lists it until it is removed there.",
            "Unenrol",
            lambda: self.root(
                [core.AGENT, "leave"], done="unenrolled: this desktop left the network"
            ),
            destructive=True,
        ).present(self)

    def bind_dialog(self) -> None:
        entry = Adw.PasswordEntryRow(title="LUKS Password")
        box = Gtk.ListBox(css_classes=["boxed-list"])
        box.append(entry)
        d = self.dialog(
            "Bind the Disk to the Network's Tang Servers?",
            "Its LUKS password is asked once, to add the Clevis binding beside it; the password "
            "keeps working. Clevis is installed first; on Bluefin or Silverblue that counts from "
            "the next reboot, then bind once more.",
            "Bind",
            lambda: self.root(
                [core.AGENT, "bind", "--stdin"],
                entry.get_text().encode(),
                done="bound: from the next boot the network's Tang servers unlock the disk",
            ),
        )
        d.set_extra_child(box)
        d.present(self)

    def join_dialog(self) -> None:
        # one line: the enrolment code as the control page shows it (the link and the command of
        # older control pages are taken too)
        entry = Gtk.Entry(
            placeholder_text="control.papaya.home/XXXXX-XXXXX-XXXXX-XXXXX-XXXXX",
            activates_default=True,
            width_chars=44,
        )
        entry.add_css_class("monospace")

        def go() -> None:
            text = entry.get_text()
            if not core.is_join(text):
                self.toast("that is not an enrolment code from the control page")
                return
            self.toast("fetching the machine agent from the network")

            def fetch() -> bytes:
                ca_b64, url = core.join_target(text)
                return core.fetch_join(ca_b64, url)

            worker.run(
                fetch,
                lambda script: self.root(
                    ["sh"], script, done="enrolled: its first report comes within a minute"
                ),
                lambda e: self.toast(f"not enrolled: {e}"),
            )

        d = self.dialog(
            "Enrol This Desktop",
            "The enrolment code from your network's control page (this desktop's page there, "
            "Enrolment code). It works once.",
            "Enrol",
            go,
        )
        d.set_extra_child(entry)
        d.present(self)
