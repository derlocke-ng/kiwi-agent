"""kiwi-agent — this desktop in its Kiwi network.

A small app beside the machine agent on a desktop, a person's PC or laptop (kiwi-server puts the
machine agent there at enrolment; docs/README.md): whether the desktop is reporting, its VPN
connection, its disk, its OS updates, and Enrol, Bind, Update OS and Unenrol for its admins.
"""

from pathlib import Path

from .kit import AppInfo

__version__ = "0.4.0"
APP = "kiwi-agent"
# The GTK application's id. The desktop entry and the icon are named after it,
# which is how GNOME on Wayland connects the window to its entry.
APP_ID = "eu.kiwinetwork.KiwiAgent"
NAME = "Kiwi Agent"
HOMEPAGE = "https://github.com/derlocke-ng/kiwi-agent"

# install.sh puts data/ next to the package; in a checkout it is two levels up.
_HERE = Path(__file__).resolve().parent
_DATA = next(
    (d for d in (_HERE.parent / "data", _HERE.parent.parent / "data") if d.is_dir()), _HERE
)

INFO = AppInfo(
    app=APP,
    app_id=APP_ID,
    name=NAME,
    version=__version__,
    description="This desktop in its Kiwi network: its VPN, its disk, its OS updates",
    homepage=HOMEPAGE,
    docs=f"{HOMEPAGE}/blob/main/docs/README.md",
    glyph="network",
    stock_colorway="kiwi",
    stock_icon=_DATA / f"{APP_ID}.svg",
)
