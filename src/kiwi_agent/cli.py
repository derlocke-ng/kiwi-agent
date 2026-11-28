"""The command: what the window shows, and joining, for a terminal."""

from __future__ import annotations

import argparse
import sys
import time

from . import APP, __version__
from .core import status


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog=APP, description="This computer in its Kiwi network")
    parser.add_argument("--version", action="version", version=f"{APP} {__version__}")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("status", help="what the agent last said (the default)")
    p_join = sub.add_parser(
        "join", help="join with the link (or the command) from the control page"
    )
    p_join.add_argument("command_text", nargs="?", help="the link; without it, read from stdin")
    args = parser.parse_args(argv)

    if args.command == "join":
        text = args.command_text or sys.stdin.read()
        if not status.parse_join(text) and not status.parse_link(text):
            print(
                f"{APP}: that is not the link or the command from the control page", file=sys.stderr
            )
            return 2
        try:
            script = status.fetch_join(*status.join_target(text))
        except Exception as exc:  # noqa: BLE001 - said to the person
            print(f"{APP}: the agent could not be fetched: {exc}", file=sys.stderr)
            return 1
        rc, said = status.as_root(["sh"], script)
        print(
            "joined: the network hears from it within a minute"
            if rc == 0
            else f"not joined: {said}"
        )
        return rc

    st = status.read_status()
    if not st:
        print("not in a network: no agent on this computer (kiwi-agent join)")
        return 1
    level, words = status.reported(st, time.time())
    print(f"{st.get('name', '?')} in {st.get('control', '?')}")
    if st.get("kind") == "managed":
        print("  managed by your network: you log in with your account of the network")
    print(f"  last report  {words}")
    vpns = ", ".join(f"{v['link']} {v['address']}" for v in st.get("vpn", [])) or "none up"
    print(f"  VPN          {vpns}")
    print(f"  disk         {status.disk(st)[1]}")
    print(f"  system       {st.get('os', '?')}; updates: {status.updates(st)}")
    return 0 if level == "ok" else 1
