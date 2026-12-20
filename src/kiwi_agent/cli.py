"""The command: what the window shows, and enrolment, for a terminal."""

from __future__ import annotations

import argparse
import getpass
import sys
import time

from . import APP, __version__
from .core import status


def join_text(given: str | None) -> str:
    """The enrolment code: asked for at a terminal (not shown), else read from standard input. One
    given as an argument still counts, and it is said that others on this computer could read it."""
    if given:
        print(
            f"{APP}: other users of this computer can read what a command is given. Next time: "
            f"{APP} join, and the code when it asks",
            file=sys.stderr,
        )
        return given
    if sys.stdin.isatty():
        return getpass.getpass("Enrolment code (not shown): ")
    return sys.stdin.read()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog=APP, description="This desktop in its Kiwi network")
    parser.add_argument("--version", action="version", version=f"{APP} {__version__}")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("status", help="what the machine agent last said (the default)")
    p_join = sub.add_parser(
        "join", help="enrol this desktop with the enrolment code from the control page"
    )
    p_join.add_argument(
        "command_text",
        nargs="?",
        help="the enrolment code; better left out: it is asked for then, or read from stdin",
    )
    args = parser.parse_args(argv)

    if args.command == "join":
        text = join_text(args.command_text)
        if not status.is_join(text):
            print(f"{APP}: that is not an enrolment code from the control page", file=sys.stderr)
            return 2
        try:
            script = status.fetch_join(*status.join_target(text))
        except Exception as exc:  # noqa: BLE001 - said to the person
            print(f"{APP}: the machine agent could not be fetched: {exc}", file=sys.stderr)
            return 1
        rc, said = status.as_root(["sh"], script)
        print(
            "enrolled: its first report comes within a minute"
            if rc == 0
            else f"not enrolled: {said}"
        )
        return rc

    st = status.read_status()
    if not st:
        print("not enrolled: no machine agent on this desktop (kiwi-agent join)")
        return 1
    level, words = status.reported(st, time.time())
    print(f"{st.get('name', '?')} in {st.get('control', '?')}")
    if st.get("kind") == "managed":
        print("  managed desktop: you log in with your network account")
    print(f"  state        {words}")
    vpns = ", ".join(f"{v['link']} {v['address']}" for v in st.get("vpn", [])) or "none up"
    print(f"  VPN          {vpns}")
    print(f"  disk         {status.disk(st)[1]}")
    print(f"  OS           {st.get('os', '?')}")
    print(f"  OS updates   {status.updates(st)}")
    return 0 if level == "ok" else 1
