# Changelog

The app's version and the kit's version (`KIT_VERSION`) are released together under
one tag.

## 0.3.0 — join by a short link

- *Join a Network…* and `kiwi-agent join` take the short link the control page shows
  (kiwi-server 2.332.0): the app fetches the network's CA, checks it against the SHA-256 in
  the link, and only then fetches the agent with it. The long command still works.

## 0.2.0 — a managed computer says so

- A computer the network manages (kiwi-server 2.332.0: its people log in with the network's
  accounts, its software and settings come from the network) says so in the window and in
  `kiwi-agent`.

## 0.1.0 — first version

- The window: the network, VPN (with a switch), disk, system, from the agent's
  `/run/kiwi-client/status`. *Join a Network…*, *Bind…*, *Update Now* and *Leave…*
  for the computer's admins, as root through polkit; others are told who decides.
- `kiwi-agent` prints the status; `kiwi-agent join` joins from a terminal.
- Started from kiwi-template 0.1.4 (its kit unchanged).
