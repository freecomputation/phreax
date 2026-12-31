# system-console · Trinity system console

Trisquel supplies the desktop. Trinity's coordinator can run quietly without
a graphical session. The [standalone backend](architecture.md#run-without-the-desktop)
includes system-console as an optional tool for diagnosis and rehearsal.

In a source checkout, run `./system-console`. In a packaged workstation,
choose **system-console** in the system menu or run `system-console`. The console
fits an 80 by 24 terminal. The first view rehearses a running Trisquel session.
[trinityctl](core.md) exposes the same simulations without curses.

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

Choose **Future system-kernel v0.1 trial**. Set a breakpoint at the recovery check
before the one-time trial. Return to the beginning and continue. Disconnect
the security wire and open Changes. Observe the new hold, then reset to the
original. Only one edit is active at a time. The comparison uses the same
instruction number in both traces.

Plain output and JSON work without curses or a graphical session.

```sh
make simulate
./trinityctl simulate suspend --wire power --at 5 --value stale
./trinityctl simulate history-repair
./trinityctl simulate history-hold
./system-console simulate kernel-trial --wire security-guardian --at 22
./system-console simulate conversion --wire power --at 2 --value battery --duration 2 --json
./system-console simulate persistent
./system-console simulate patch-failed
```

The default `backend` case stays on Trisquel. The `suspend` case models a
wake and new confirmations. The two history cases cover a successful
restore and a hold when there is already a damaged generation. Use
`simulate conversion` explicitly for the older guest sequence.

The rehearsal uses the pinned coordinator's actual observation and decision
logic. Inputs are synthetic. A modeled checkpoint restore is a test of the
return path in this model. Real filesystem changes, security judgments,
package transactions, driver behavior and GRUB boots need independent
guest and hardware checks. The comparison is an operation-level debugger.
It does not emulate CPU instructions, execute arbitrary commands or predict
all possible system behavior.

## Explain a hold

Run `./system-console explain` for one read-only sample. It shows the
observations holding optional work and the reasons that would remain if
each returned to normal. It uses the same decision rules as the coordinator.
A single sample cannot determine whether conditions have stayed healthy
long enough for work to resume. Use `--json` for a structured report.

## Test every wire

```sh
./system-console fault-test conversion
./system-console fault-test all --json
```

Each run disconnects one wire or lets its value expire, beginning at each
instruction in turn. It checks that the earlier trace stayed intact, that
dependent changes stopped, that repairs remained bounded and that user
files, the boot default and the fallback were preserved. A failed check
returns a nonzero status. This exhaustive pass covers only the two faults
and the modeled instructions. It runs on request and uses no live input.

## Security updates

`system-console security-patcher` reads local package information on Ecne. It compares
installed versions with `ecne-security` main using [APT's own origin and
version data](https://apt-team.pages.debian.net/python-apt/library/apt.package.html).
It distinguishes held packages, another preferred candidate and unconfirmed
origins. Missing metadata and no reported candidates are different results.
Cached data may be stale. APT's trust flag reflects its local configuration.

The separate interactive command `system-console security-patcher --open` opens
[the distribution updater](https://manpages.ubuntu.com/manpages/noble/man8/update-manager.8.html)
as the ordinary desktop user. Review the complete transaction there. It can
include non-security updates. The updater owns refresh, authentication,
installation and any administrator prompt. system-console rereads the package state
after the updater returns. Confirm unresolved findings with security-guardian. A missing
restart marker cannot prove that every running process uses the new files.
The Trinity release channel is separate from Trisquel updates.

## Continuous operation

The coordinator runs on fresh observations. During quiet periods it polls
less often. Its private decision history is limited to 32 records. A first
repair can restore an invalid coordinator history from the previous copy
and retain the damaged bytes. Repeated damage stops the repair. The
menu entry and package repair cases are simulation exercises only.

Routine work should preserve the session. A kernel replacement still needs
a controlled transition, and an essential security update can require a
restart. Never conceal that requirement. The separate workstation trial starts the
coordinator with a MATE autostart entry. A user can disable it in MATE Startup
Applications or override the same filename in their autostart directory.

## Cost

The operator interface blocks on keyboard input while idle. Rehearsals stay
in memory. Stepping reads an existing trace. A new edit computes a new
trace. APT inspection runs in a separate process so the package index can
be released afterward. Run `make benchmark` on the intended machine for
median and 95th percentile batch times plus peak resident memory. Repeat it
at least three times in equivalent conditions. Record terminal input latency
and desktop responsiveness separately.
