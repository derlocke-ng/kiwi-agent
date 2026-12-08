"""What Kiwi Agent knows without GTK: the machine agent's status file, an enrolment code, the
machine agent's commands as root. The command and the window both use it.

The machine agent on this desktop (put there by the network at enrolment; kiwi-server's
clientagent.py) writes /run/kiwi-client/status every minute, readable by everyone and without a
secret in it: one fact a line, "key value".
"""

import base64
import os
import re
import ssl
import subprocess
import tempfile
import time
import urllib.error
import urllib.request

STATUS = os.environ.get("KIWI_CLIENT_STATUS", "/run/kiwi-client/status")
AGENT = "/usr/local/sbin/kiwi-client-agent"
JOIN = re.compile(
    r"echo\s+([A-Za-z0-9+/=]+)\s*\|\s*base64 -d.*?(https://[^\s);\"']+/api/client/join/[A-Za-z0-9_-]{16,64})"
)


def read_status(path=STATUS):
    """The machine agent's last word: {} when there is none (not enrolled) or nothing yet."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError:
        return {}
    out = {"vpn": []}
    for line in text.splitlines():
        key, _sp, value = line.partition(" ")
        value = value.strip()
        if key == "vpn":
            link, _sp, addr = value.partition(" ")
            out["vpn"].append({"link": link, "address": addr})
        elif key in ("asked", "ok", "uptime", "crypt", "clevis") and value.isdigit():
            out[key] = int(value)
        elif key:
            out[key] = value
    return out


def ago(seconds):
    """'just now', '5 minutes ago', '2 hours ago', '3 days ago'."""
    seconds = max(0, int(seconds))
    if seconds < 90:
        return "just now"
    for size, word in ((86400, "day"), (3600, "hour"), (60, "minute")):
        if seconds >= size:
            n = seconds // size
            return f"{n} {word}{'' if n == 1 else 's'} ago"
    return "just now"


def reported(st, now=None):
    """(level, words) of the last report, in the control page's state words: reporting (ok),
    away (warn: old or refused), not enrolled (bad: the network never took one)."""
    now = now if now is not None else time.time()
    if not st:
        return "bad", "not enrolled (no machine agent on this desktop)"
    answer = st.get("answer", "")
    if answer == "200" and now - st.get("asked", 0) < 300:
        return "ok", "reporting (last report {})".format(ago(now - st.get("ok", now)))
    if st.get("ok"):
        why = answer.split(" ", 1)[1] if " " in answer else answer
        return "warn", "away (last report {}; now: {})".format(
            ago(now - st["ok"]), why or "no answer"
        )
    return "bad", "not enrolled (no report yet: %s)" % (answer or "no answer")


def disk(st):
    """(level, words) of the disk: encrypted, bound to the network's Tang servers (NBDE) or waits
    to be bound."""
    if not st.get("crypt"):
        return "warn", "not encrypted"
    if st.get("unlock") == "bound":
        return "ok", "encrypted, NBDE: bound to the network's Tang servers"
    if st.get("unlock") == "waits":
        return "warn", "encrypted, LUKS password only: not bound to the network's Tang servers yet"
    return "ok", "encrypted, LUKS password only"


def updates(st):
    u = st.get("updates", "")
    if u == "staged":
        return "one staged, applied at the next reboot"
    if u in ("", "none-staged", "0"):
        return "none waiting" if u else "not known"
    return f"{u} waiting"


LINK = re.compile(
    r"^\s*(https://[^\s/#]+(?::\d+)?)/api/client/join/([A-Za-z0-9_-]{16,64})#ca=([0-9a-f]{64})\s*$"
)


def parse_link(text):
    """(the control page, the join address, the CA's SHA-256) from the short link the control page
    shows; None when it is not one."""
    m = LINK.match(text or "")
    return (m.group(1), f"{m.group(1)}/api/client/join/{m.group(2)}", m.group(3)) if m else None


def fetch_ca(page, sha, opener=None):
    """The network's CA from its control page, as base64, once its SHA-256 is the one the link
    names: before that nothing from there is trusted (the page's own certificate is not checked
    yet, the sum is what counts)."""
    import hashlib

    unchecked = ssl.create_default_context()
    unchecked.check_hostname = False
    unchecked.verify_mode = ssl.CERT_NONE
    with (opener or urllib.request.urlopen)(
        page + "/api/client/ca", timeout=30, context=unchecked
    ) as r:
        ca = r.read(65536)
    if hashlib.sha256(ca).hexdigest() != sha:
        raise ValueError("the control page's CA is not the one the link names: not enrolled")
    return base64.b64encode(ca).decode()


# the join code the control page shows (kiwi-server 2.336): the page's name, a slash, and twenty-five
# characters in five groups. The code proves the page: its answer carries the network's CA and a sum
# of it made with the code, which only the page and the holder of the code can make.
CODE_LETTERS = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
CODE = re.compile(
    r"^\s*(?:https://)?([A-Za-z0-9.-]+(?::\d+)?)\s*[/\s]\s*([0-9A-Za-z][0-9A-Za-z\s-]{23,40})\s*$"
)


def plain_code(text):
    """A join code as it is compared (25 characters), however it was typed: lower case, spaces,
    dashes, O for 0, I or L for 1. None for anything that is not one."""
    t = re.sub(r"[\s-]", "", str(text or "")).upper()
    t = t.replace("O", "0").replace("I", "1").replace("L", "1")
    return t if len(t) == 25 and all(c in CODE_LETTERS for c in t) else None


def parse_code(text):
    """(the control page, the code) from a join code as the control page shows it
    (control.papaya.home/XXXXX-XXXXX-XXXXX-XXXXX-XXXXX); None when it is not one."""
    m = CODE.match(text or "")
    code = plain_code(m.group(2)) if m else None
    return (f"https://{m.group(1).lower()}", code) if code else None


def fetch_code_ca(page, code, opener=None):
    """The network's CA from its control page, as base64, once the page has proved it with the join
    code: the sum it sends is the CA's HMAC with the code as key. Before that nothing from there is
    trusted, and the page is asked with a sum of the code, never the code."""
    import hashlib
    import hmac
    import json

    unchecked = ssl.create_default_context()
    unchecked.check_hostname = False
    unchecked.verify_mode = ssl.CERT_NONE
    ident = hashlib.sha256(b"kiwi-join-id\n" + code.encode()).hexdigest()[:32]
    try:
        with (opener or urllib.request.urlopen)(
            f"{page}/api/client/code/{ident}", timeout=30, context=unchecked
        ) as r:
            got = json.loads(r.read(131072))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            raise ValueError(
                "the control page does not know this code: it is used up, too old, or mistyped"
            ) from exc
        raise
    ca = str(got.get("ca") or "").encode()
    want = hmac.new(code.encode(), b"kiwi-join-ca\n" + ca, hashlib.sha256).hexdigest()
    if not ca or not hmac.compare_digest(want, str(got.get("mac") or "")):
        raise ValueError("the control page could not prove itself with this code: not enrolled")
    return base64.b64encode(ca).decode()


def is_join(text) -> bool:
    """Is this something a computer joins with: a join code, the link, or the command?"""
    return bool(parse_code(text) or parse_link(text) or parse_join(text))


def join_target(text, opener=None):
    """(the network's CA as base64, the join address) from the join code, the link or the command."""
    got = parse_join(text)
    if got:
        return got
    link = parse_link(text)
    if link:
        page, url, sha = link
        return fetch_ca(page, sha, opener), url
    code = parse_code(text)
    if not code:
        return None
    page, key = code
    return fetch_code_ca(page, key, opener), f"{page}/api/client/join/{key}"


def parse_join(command):
    """(the network's CA as base64, the join address) from the command the control page shows; None
    when it is not one."""
    m = JOIN.search(command or "")
    return (m.group(1), m.group(2)) if m else None


def fetch_join(ca_b64, url, opener=None):
    """The agent's installer, checked against the network's CA the command carries. Its key is in it:
    it is kept in memory and goes to root's shell on stdin."""
    ca = base64.b64decode(ca_b64).decode()
    if "BEGIN CERTIFICATE" not in ca:
        raise ValueError("the command carries no certificate")
    folder = os.environ.get("XDG_RUNTIME_DIR") or tempfile.gettempdir()
    fd, path = tempfile.mkstemp(prefix="kiwi-ca-", suffix=".pem", dir=folder)
    try:
        with os.fdopen(fd, "w") as f:
            f.write(ca)
        context = ssl.create_default_context(cafile=path)  # this network's CA, and only it
        with (opener or urllib.request.urlopen)(url, timeout=30, context=context) as r:
            return r.read()
    finally:
        os.remove(path)


def as_root(argv, data=None, runner=subprocess.run):
    """A command as root through polkit (pkexec asks for the password in its own window). (exit, words)."""
    r = runner(["pkexec"] + list(argv), input=data, capture_output=True)
    said = (r.stderr or r.stdout or b"").decode(errors="replace").strip().splitlines()
    return r.returncode, (said[-1] if said else "")


def vpn_connections(runner=subprocess.run):
    """{the kiwi connections NetworkManager has: up?}."""
    try:
        r = runner(
            ["nmcli", "-t", "-f", "NAME,DEVICE", "connection", "show"],
            capture_output=True,
            text=True,
        )
    except OSError:
        return {}
    out = {}
    for line in (r.stdout or "").splitlines():
        name, _sep, device = line.partition(":")
        if name.startswith("kiwi-"):
            out[name] = bool(device)
    return out


ADMIN_GROUPS = ("wheel", "sudo", "admin")


def is_admin(groups=None):
    """Is the person running the app one of the computer's admins (wheel, sudo, admin)? Only they
    are offered what changes the computer; polkit asks them for their password anyway."""
    import grp

    if groups is None:
        names = set()
        for gid in os.getgroups():
            try:
                names.add(grp.getgrgid(gid).gr_name)
            except KeyError:
                continue
        groups = names
    return bool(set(groups) & set(ADMIN_GROUPS)) or os.geteuid() == 0
