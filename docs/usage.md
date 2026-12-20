# Using Kiwi Agent

The window has four parts. It reads them from `/run/kiwi-client/status`, which the
machine agent (the background service the network puts on the desktop) writes every
minute. Without that file the desktop is not enrolled yet.

| Part | What it shows |
|---|---|
| The network | the desktop's name in the network, its control node, and its state with its last report: *reporting* (green: the network took a report within the last minutes), *away* or *not enrolled*, the same words as on the control page |
| VPN | its VPN connection from the network's profile, with a switch to bring it up or down |
| Disk | whether the disk is encrypted, and whether it is bound to the network's Tang servers (NBDE) beside its LUKS password |
| Operating System | its OS and kernel, and whether OS updates wait |

## Who may do what

Everyone sees the same. The buttons that change the desktop are only there for its
admins (members of `wheel`, `sudo` or `admin`); polkit asks them for their password.
A person without those rights is told that the network's admin decides.

| Button | What happens, as root |
|---|---|
| *Enrol…* | the enrolment code from the control page (this desktop's page there, *Enrolment code*; it looks like `control.papaya.home/7K2QX-M0PD9-RTA4H-PCW3N-B5E8G`): the control page proves itself with the code and sends the network's CA, then the app fetches the machine agent with it and installs it. Typed in any case, with or without the dashes. The link and the command of an older control page work too |
| *Bind…* | the LUKS password, once: Clevis goes on the system, and a Clevis binding to the network's Tang servers is added beside the password. On Bluefin and Silverblue Clevis counts from the next reboot; bind once more then |
| *Update OS* | the OS update: rpm-ostree or apt |
| *Unenrol…* | the machine agent takes away what it put on the desktop: its VPN connection, the network's CA, the Clevis binding, and itself |

## Commands

```bash
kiwi-agent
```

prints what the machine agent last said; it ends with 0 while the desktop is reporting.

```bash
kiwi-agent join
```

enrols the desktop with the enrolment code from the control page, which looks like
`control.papaya.home/7K2QX-M0PD9-RTA4H-PCW3N-B5E8G`. It asks for the code and does not show
it; a script gives it on standard input. As an argument (`kiwi-agent join CODE`) it works too,
but every user of this computer can read it there while the command runs.
