#!/bin/bash
# Pictures of Kiwi Agent's window in made-up states and of its dialogs, drawn by GTK itself (Broadway,
# no screen), in a private session and without any network (tools/private-session.sh says why):
#
#   tools/shots.sh OUT [SOURCE] [TAG]
#
# OUT: where NN-TAG-*.png go. SOURCE: the checkout whose src/ is drawn (this one by default), for
# example a worktree of an older version for before/after pictures. TAG goes into the names
# (default: shot). Nothing real is read or changed: the status, the VPN connections and the admin
# check are made up, nothing runs as root, and no button that does something is pressed. SOURCE's code
# runs for that, in a closed box (below).
set -eu
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/.." && pwd)
[ "${KIWI_PRIVATE_SESSION:-}" = 1 ] || exec "$here/private-session.sh" "$0" "$@"
[ $# -ge 1 ] || { echo "usage: tools/shots.sh OUT [SOURCE] [TAG]" >&2; exit 2; }
out=$(mkdir -p "$1" && cd "$1" && pwd)
src=$(cd "${2:-$root}" && pwd)
tag=${3:-shot}
# Drawing a checkout runs its code. So it gets no network, no process of this computer, an empty home, an empty
# /run/user (the desktop's bus would start anything for it) and everything else read-only; it writes to OUT.
if [ "${KIWI_BOXED:-}" != 1 ]; then
    box=(bwrap --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --tmpfs "$HOME" --tmpfs "/run/user/$(id -u)"
         --ro-bind "$root" "$root" --ro-bind "$src" "$src" --bind "$out" "$out" --bind "$XDG_RUNTIME_DIR" "$XDG_RUNTIME_DIR"
         --unshare-net --unshare-pid --unshare-ipc --die-with-parent --new-session --)
    "${box[@]}" true 2>/dev/null || { echo "shots: bwrap (bubblewrap) cannot make a closed box here, and without one no picture is drawn" >&2; exit 77; }
    exec "${box[@]}" env KIWI_BOXED=1 "$0" "$out" "$src" "$tag"
fi
[ -d "$src/src/kiwi_agent" ] || { echo "shots: no src/kiwi_agent in $src" >&2; exit 2; }
r=$(mktemp -d "$XDG_RUNTIME_DIR/kiwi-agent-shots.XXXXXX")
mkdir -p "$r/home/.config/gtk-4.0"
# no animations: under Broadway a cross-fade can stop half-way and stay so
printf '[Settings]\ngtk-enable-animations=false\n' > "$r/home/.config/gtk-4.0/settings.ini"
# its icon, where an installed app has it (install.sh)
mkdir -p "$r/home/.local/share/icons/hicolor/scalable/apps"
cp "$src/data/eu.kiwinetwork.KiwiAgent.svg" "$r/home/.local/share/icons/hicolor/scalable/apps/"
d=${KIWI_BROADWAY:-9}
gtk4-broadwayd ":$d" >/dev/null 2>&1 &
bw=$!
trap 'kill $bw 2>/dev/null; rm -rf "$r"' EXIT
sleep 1
unset WAYLAND_DISPLAY DISPLAY
env HOME="$r/home" XDG_CONFIG_HOME="$r/home/.config" XDG_DATA_HOME="$r/home/.local/share" \
    GDK_BACKEND=broadway BROADWAY_DISPLAY=":$d" PYTHONDONTWRITEBYTECODE=1 \
    python3 "$here/shots.py" "$src" "$out" "$tag"
