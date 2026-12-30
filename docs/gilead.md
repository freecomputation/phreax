# Gilead · Trinity system console

For ordinary use, sign in and use the desktop. The system coordinator runs
quietly as your MATE user when the new workstation payload is installed.
Gilead is the optional terminal for diagnosis and rehearsal.

In a source checkout, run `./system-console`. In a packaged workstation,
choose **Gilead** in the system menu or run `system-console`. The console
fits an 80 by 24 terminal. The first view is always a simulation.

## Debug a proposed change

A **block** owns a task. A **wire** carries a defined observation between
blocks. An instruction is one modeled operation, such as checking a package
manifest. Each step records the block, the incoming observations, the
decision and the resulting changes. Moving backward reads earlier records
without undoing anything on the computer.

| Key | Effect |
| --- | --- |
| Up / Down | Choose a rehearsal. In the wires view, select a wire. |
| Left / Right | Step backward or forward by one instruction. |
| `b` / `B` | Next or previous block boundary. |
| Home / End | First or last instruction. |
| `p` / `c` | Toggle a breakpoint or continue to the next breakpoint. |
| `1` to `4` | Steps, wires, original versus rehearsal, return path. |
| `[` / `]` | Select a wire without changing views. |
| `x` / `e` | Disconnect the selected wire or let its observation expire here. |
| `r` | Discard the edit and return to the original trace. |
| `i` / `u` | Separately inspect the real system or its cached security update candidates. |
| `q` | Close the current inspection or exit. |

Choose **Future King v0.1 trial**. Set a breakpoint at the recovery check
before the one-time trial. Return to the beginning and continue. Disconnect
the security wire and open Changes. Observe the new hold, then reset to the
original. Only one edit is active at a time. The comparison uses the same
instruction number in both traces.

Plain output and JSON work without curses or a graphical session.

```sh
make simulate
./system-console simulate king --wire noqed --at 22
./system-console simulate conversion --wire power --at 2 --value battery --duration 2 --json
./system-console simulate persistent
./system-console simulate patch-failed
```

The rehearsal uses the pinned coordinator's actual observation and decision
logic. Inputs are synthetic. A modeled checkpoint restore is a test of the
return path in this model. Real filesystem changes, security judgments,
package transactions, driver behavior and GRUB boots need independent
guest and hardware checks. The comparison is an operation-level debugger.
It does not emulate CPU instructions, execute arbitrary commands or predict
all possible system behavior.

## Security updates

`system-console patches` reads local package information on Ecne. It compares
installed versions with `ecne-security` main using [APT's own origin and
version data](https://apt-team.pages.debian.net/python-apt/library/apt.package.html).
It distinguishes held packages, another preferred candidate and unconfirmed
origins. Missing metadata and no reported candidates are different results.
Cached data may be stale. APT's trust flag reflects its local configuration.

The separate interactive command `system-console patches --open` opens
[the distribution updater](https://manpages.ubuntu.com/manpages/noble/man8/update-manager.8.html)
as the ordinary desktop user. Review the complete transaction there. It can
include non-security updates. The updater owns refresh, authentication,
installation and any administrator prompt. Gilead rereads the package state
after the updater returns. Confirm unresolved findings with Noqed. A missing
restart marker cannot prove that every running process uses the new files.
The Trinity release channel is separate from Trisquel updates.

## Continuous operation

The coordinator runs on fresh observations. During quiet periods it polls
less often. Its private decision history is limited to 32 records. A first
repair can restore an invalid coordinator history from the previous copy
and retain the damaged bytes. Repeated damage stops the repair. The
desktop setting and package repair cases are simulation exercises only.

Routine work should preserve the session. A kernel replacement still needs
a controlled transition, and an essential security update can require a
restart. Never conceal that requirement. The graphical coordinator is a
regular XDG autostart entry. A user can disable it in MATE Startup
Applications or override the same filename in their autostart directory.

## Cost

The operator interface blocks on keyboard input while idle. Rehearsals stay
in memory. Stepping reads an existing trace. A new edit computes a new
trace. APT inspection runs in a separate process so the package index can
be released afterward. Run `make benchmark` on the intended machine for
median and 95th percentile batch times plus peak resident memory. Repeat it
at least three times in equivalent conditions. Record terminal input latency
and desktop responsiveness separately.
