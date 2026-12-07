# kiwi-agent

Kiwi Agent is a small app for a person's computer in a
[Kiwi network](https://github.com/derlocke-ng/kiwi-server): a desktop, a laptop, a
system on a portable disk. It shows what the network's agent on the computer says,
and lets the computer's admins join the network, bind the disk to the network's
rings, update and leave.

The agent itself comes from the network: kiwi-server puts it on the computer when
the computer joins. The agent works without this app.

- Status: first version, **0.1.0**, not tried on a joined computer yet
- Runs on: Linux with Python 3.11, GTK 4 and libadwaita 1.5 (Fedora Silverblue,
  Bluefin, Fedora, Debian 13); joining needs kiwi-server 2.330.0 or later on the
  control node, *Bind* and its rebinds 2.331.0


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

prints what the agent last said. A computer that is not in a network yet joins with
the join code your network's control page shows for it (its page there, *Join code*):
type it into *Join a Network…*, or

```bash
kiwi-agent join control.papaya.home/7K2QX-M0PD9-RTA4H-PCW3N-B5E8G
```

## Documentation

| Page | What it covers |
|---|---|
| [Using Kiwi Agent](docs/usage.md) | what the window shows, who may do what, the commands |
| [Development](docs/development.md) | tests, CI, the kit, releasing |

Release notes: [CHANGELOG.md](CHANGELOG.md).

## License

GPL-3.0-or-later — see [LICENSE](LICENSE).
