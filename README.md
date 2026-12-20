# kiwi-agent

Kiwi Agent is a small app for a desktop in a
[Kiwi network](https://github.com/derlocke-ng/kiwi-server): a person's PC or laptop,
or a system on a portable disk, that the network looks after. It shows what the
machine agent on the desktop reports, and lets the desktop's admins enrol it, bind
its disk to the network's Tang servers (NBDE), update its OS and unenrol it.

The machine agent is the background service that reports to the network and runs its
jobs. It comes from the network: kiwi-server puts it on the desktop at enrolment. It
works without this app.

- Status: first version, **0.1.0**, not tried on an enrolled desktop yet
- Runs on: Linux with Python 3.11, GTK 4 and libadwaita 1.5 (Fedora Silverblue,
  Bluefin, Fedora, Debian 13); enrolment needs kiwi-server 2.330.0 or later on the
  control node, *Bind* and its rebinds 2.331.0


> [!NOTE]
> Made with the help of AI (Anthropic's Claude, GitHub Copilot).
> Mistakes can still happen: please [tell us](https://github.com/derlocke-ng/kiwi-agent/issues).

## Install

With [kiwi-updater](https://github.com/derlocke-ng/kiwi-updater):

```bash
kiwi add https://github.com/derlocke-ng/kiwi-agent.git
```

```bash
kiwi install kiwi-agent
```

From a checkout, into `~/.local`, without root:

```bash
./install.sh install
```

## Start

Open **Kiwi Agent**, or in a terminal:

```bash
kiwi-agent
```

prints what the machine agent last said. A desktop that is not enrolled yet is enrolled
with the enrolment code your network's control page shows for it (its page there,
*Enrolment code*): type it into *Enrol…*, or run

```bash
kiwi-agent join
```

and type it when it asks. The code looks like `control.papaya.home/7K2QX-M0PD9-RTA4H-PCW3N-B5E8G`.

## Documentation

| Page | What it covers |
|---|---|
| [Using Kiwi Agent](docs/usage.md) | what the window shows, who may do what, the commands |
| [Development](docs/development.md) | tests, CI, the kit, releasing |

Release notes: [CHANGELOG.md](CHANGELOG.md).

## License

GPL-3.0-or-later — see [LICENSE](LICENSE).
