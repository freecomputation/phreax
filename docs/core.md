# Trinity Core 0.1 · operator guide

Trisquel runs the desktop. Trinity observes six local signals and records
decisions in the user's account. This is a development preview for GNU/Linux.
It needs Python 3 and Linux procfs. Service management requires a systemd
user manager. The optional package review uses Trisquel 12 and python3-apt.
There is no automatic network request, desktop launcher or privileged helper
in the portable backend.

## Check the build

Run these commands from the Trinity checkout as an ordinary user.

```sh
make qualify
./trinityctl simulate
./trinityctl status
./trinityctl inspect --json
```

The first command tests commands, service fixtures, history, measurements,
package review, release metadata, simulations, assembly and the extracted
archive. It builds `build/trinity-backend.tar.gz`. It never enables a service.
The tests use disposable state. Status and inspection read the live host.

For a portable copy, extract your own build into an empty directory and use
`trinity-backend/bin/trinityctl` there. Keep the complete directory together.
The same commands work in the checkout. The separate development profile
Debian package only carries the earlier diagnostic commands.

## Conversion research

```sh
./trinityctl convert
./trinityctl convert trial
./trinityctl convert trial --cut 24 --fault wrong-delay --json
```

With no action, `convert` prints the finite procedure and exits. The trial runs two temporary child processes with the same policy. It sends synthetic frames over local sockets. Only the parent selects results. The original stays current through observation 32. A mismatch or missing replacement reply sends that observation back to the original. Loss of the original stops the experiment.

The cut is the final original observation before eligibility for transfer. Choose 1 through 30. Synthetic interventions are `none`, `before-cut`, `after-cut` and `wrong-delay`. The last one adds a second to the proposed delay at the second post-cut step. A pass on that trial means the publisher detected the fault and returned to the original. A measured step includes comparison and replay at the cut. It excludes the input probe, inter-sample sleep, parent setup and cleanup. A first reply may still include child startup.

For a separate read-only experiment, `./trinityctl convert observe` reads six local signals 32 times with five seconds between observations. Allow at least 155 seconds. Progress is printed as observations arrive. Add `--json` for a single final report. The procedure leaves the account journal and managed service alone. It does not install, retire or restart any existing component.

The [research kit](../research/README.md) contains the model, Linux tests, evidence and annotated listings. Run those checks from the source checkout. The portable archive carries the conversion command and its two modules.

## Start once for this account

Use a regular, signed-in test account. Choose a stable directory that will
be accessible on subsequent logins. Close any manual `system-coordinator watch`
or `session` first. The older guest kit has its own login entry and already
runs the coordinator. Keep only one startup method.

```sh
./trinityctl init
./trinityctl status
./trinityctl health
```

Initialization asks [systemctl](https://www.freedesktop.org/software/systemd/man/255/systemctl.html)
to enable and start [trinity-coordinator.service](../trinity-coordinator.service)
for this user. The unit locates the coordinator beside its own file using
[the systemd fragment directory](https://www.freedesktop.org/software/systemd/man/255/systemd.unit.html#Specifiers).
The runtime is used in place. A source change will affect a new start.
Use a separate, stable extracted build when testing a development branch.

A second initialization leaves a running service alone. A failed fresh
activation can remove its new links when the manager confirms it is idle.
Check status after a failure. A successful start reports the manager's
state at that moment. Allow time for the first sample and check health
again. Closing a terminal leaves the service running. Its lifetime follows
the user manager. Trinity never enables login lingering.

| Command | Effect |
| --- | --- |
| `./trinityctl stop` | Stop the service now. Keep login startup enabled. |
| `./trinityctl start` | Start an initialized service. |
| `./trinityctl restart` | Reload a changed unit if needed and restart its process. |
| `./trinityctl remove` | Stop this service and unlink its two startup links. Keep the runtime and private journal. |

Remove the service from the same directory **before** moving or deleting it.
The two links live under the account's systemd user configuration, in
`user/` and `user/default.target.wants/`. Other files, units and overrides
are preserved. A different fragment, drop-in, conflicting file or unknown
manager state stops service changes. Review such a conflict locally.

## Read the evidence

- `status` shows the managed service, journal and one new sample. A manual
  foreground monitor or legacy login entry runs outside that service.
- `health` returns 1 if the service is down, login startup is disabled, the
  unit needs reloading, history is missing or live conditions hold optional
  work. A battery hold can be normal. The individual checks explain it.
- `inspect` connects every observed value to its source and consumer.
  The JSON report includes reasons, contributors and recorded boot counts.
- `ready` checks a single sample. `wait --timeout 180` requires stable readings
  and exits on timeout. Neither command starts the optional work.
- `history --limit 10` describes recent decisions. `event-matrix` counts boots
  with low memory, kernel fallback and failure of security-guardian. Only the
  last 32 changes are retained. Counts describe observed boots in that window.
- `kernel` compares the running release name with the Ecne reference and
  displays the upstream study state. Supply both `--expected` and `--fallback`
  for a specific trial. Name matching cannot establish kernel provenance.

Use `--json` for machine-readable reports. Ordinary diagnostic output excludes
process and invocation IDs. History is context only. A green single sample
cannot replace the coordinator's stability check. Unknown signals stay
unknown. In particular, an absent independent security-guardian assessment
can hold work on an otherwise functioning laptop.

## Test changes without making them

```sh
./trinityctl simulate suspend
./trinityctl simulate suspend --wire power --at 5 --value stale
./trinityctl simulate history-repair
./trinityctl simulate history-hold
./trinityctl fault-test all
```

The default rehearsal uses a running Trisquel login. The
[system console](system-console.md) can step through a rehearsal one
operation or block at a time. The older `conversion` case is separate.

The session compares [Linux boot and monotonic clocks](https://docs.python.org/3/library/time.html#time.CLOCK_BOOTTIME).
A shift of at least one second invalidates a sample spanning sleep and
requires fresh, consecutive observations. While waiting, the coordinator
checks the clocks at most five seconds apart without running additional
system probes. It writes decisions on change and keeps no periodic heartbeat.

## Recover a journal

`./trinityctl repair` previews the action without creating files. Automatic
repair is confined to an existing damaged `history.json` under
`$XDG_STATE_HOME/system-coordinator` or `~/.local/state/system-coordinator`.
A valid, private previous generation must exist. The coordinator keeps the
damaged original as `history.damaged.json`, restores and verifies the prior
generation, then refuses a second repair while the quarantine exists.

When the session is stopped, `./trinityctl repair --apply` requests that same
procedure under the normal writer lock. A busy writer, unsafe path or earlier
quarantine blocks a manual restoration. Preserve the files for inspection
if recovery fails. No boot, package, security reference or personal document
is a repair target.

## Review maintenance

```sh
./trinityctl health --security
./trinityctl security-patcher
./trinityctl kernel
```

The optional Ecne scan uses cached package information. Unconfirmed metadata,
audit issues, candidates and a restart marker require review. An empty list
cannot establish that the cache is current. From an interactive desktop
terminal, `./trinityctl security-patcher --open` hands control to Trisquel's
updater. Review the full transaction there. Trinity rescans after it closes.
An explicit `release-monitor` request checks public GitHub metadata online.
No Trinity release is downloaded or installed.

## Measure the coordinator

With the managed service running and the laptop awake, allow it to settle.
Measure a quiet ten-minute interval on external power and repeat on battery.

```sh
./trinityctl measure --seconds 600
```

The targets are **below 1% of one CPU** and **below 50 MiB peak resident
memory**. Measurement accepts 60 to 3,600 seconds. It uses the process and
waited children’s [CPU ticks](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html)
over elapsed awake time and the coordinator's lifetime
[resident high-water mark](https://man7.org/linux/man-pages/man5/proc_pid_status.5.html).
It reports [write counter differences](https://man7.org/linux/man-pages/man5/proc_pid_io.5.html)
when readable. These counters cover more than the journal. Separate services
and concurrent child memory are outside the resident-memory figure.

Exit 0 means both targets were met for this measurement. Exit 1 means at least
one target was missed. A detected suspend, restart or invalid interval returns
2. Record normal load, power source and the measured numbers separately.
Exercise suspend and resume outside the timing window. Use
[the X200 guide](x200.md) for the hardware checks.
