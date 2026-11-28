# Using Kiwi Agent

The window has four parts. It reads them from `/run/kiwi-client/status`, which the
network's agent writes every minute. Without that file the computer is not in a
network yet.

| Part | What it shows |
|---|---|
| The network | the computer's name in the network, its control node, and when the network last took its report (green: within the last minutes) |
| VPN | its VPN connection from the network's profile, with a switch to bring it up or down |
| Disk | whether the disk is encrypted, and whether it opens by the network's rings beside its passphrase |
| System | its system and kernel, and whether updates wait |

## Who may do what

Everyone sees the same. The buttons that change the computer are only there for its
admins (members of `wheel`, `sudo` or `admin`); polkit asks them for their password.
A person without those rights is told that the network's admin decides.

| Button | What happens, as root |
|---|---|
| *Join a Network…* | the command from the control page: the agent is fetched, checked against the network's CA the command carries, and installed |
| *Bind…* | the disk's passphrase, once: clevis goes on the system, and the network's rings are added beside the passphrase. On Bluefin and Silverblue clevis counts from the next start; bind once more then |
| *Update Now* | the system's update: rpm-ostree or apt |
| *Leave…* | the agent takes away what it put on the computer: its VPN connection, the network's CA, the disk's binding, and itself |

## Commands

```bash
kiwi-agent
```

prints what the agent last said; it ends with 0 when the network took the last report.

```bash
kiwi-agent join 'THE COMMAND'
```

joins with the command from the control page (or reads it from standard input).
