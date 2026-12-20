# Changelog

The app's version and the kit's version (`KIT_VERSION`) are released together under
one tag.

## 0.4.2 — the enrolment code stays out of sight

- `kiwi-agent join` asks for the enrolment code and does not show it. As an argument the code
  could be read by every user of the computer while the command ran; it still works that way,
  with a word about it.
- For developers: `tools/shots.sh` draws in a closed box (bubblewrap) that can write to the
  pictures' folder only, and a release has to be a commit of `main`, signed by a key `main`
  names.

## 0.4.1 — the network's words

- The words of the Kiwi network's word list (8 December 2026), as the control page and Kiwi
  Server say them: a desktop is *enrolled* (*Enrol…*, *Unenrol…*, enrolment code), its state
  is *reporting*, *away* or *not enrolled*, the background service is the *machine agent*, the
  disk is bound to the network's *Tang servers* (NBDE) beside its *LUKS password*, and
  *Update OS* brings *OS updates*. The desktop entry drops "Network client". Commands, files
  and the status file stay as they are (`kiwi-agent join` too).
- `tools/shots.sh`: pictures of the window in made-up states and of its dialogs, in a private
  session without any network (docs/development.md).

## 0.4.0 — join with a code

- *Join a Network…* and `kiwi-agent join` take the join code the control page shows
  (kiwi-server 2.336.0): the page's name and twenty-five characters in five groups, like
  `control.papaya.home/7K2QX-M0PD9-RTA4H-PCW3N-B5E8G`. One line to type or paste, in any
  case, with or without the dashes. The control page proves itself with the code: it sends the
  network's CA with a sum only the page and the holder of the code can make, and only then the
  app fetches the agent. The link and the command of older control pages still work.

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
