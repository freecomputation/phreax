# Trinity backend

Trinity is a Christian free software project. Its name calls for reverence and
care. Technical roles describe the software, never persons of the Trinity.
Keep prompts, warnings and recovery instructions clear for everyone.

## Trisquel and Trinity

Trisquel owns the visible MATE desktop and supplies the running system.
Trinity coordinates work underneath it. The coordinator runs without GTK,
a window manager or a terminal emulator. The operator console is optional.

| Responsibility | Current implementation |
| --- | --- |
| Desktop and account preferences | Trisquel MATE, Caja, Marco and MATE Terminal |
| Local control and health checks | [trinityctl](core.md) and the master-controller command routes |
| Continuous observation and readiness | One unprivileged `system-coordinator session` process per account |
| Decision history and repair | The last 32 changes in the user's state directory, with one recovery attempt from a valid previous copy |
| Protection evidence | A separately installed security-guardian service reports its own status |
| Package updates | The Ecne check reads distribution metadata. Trisquel performs transactions through its updater. |
| Release tracking | The release monitor inspects metadata on request. It never executes a download. |
| Conversion research | A serial publisher compares two disposable decision workers with an uninterrupted control. See [Study 01](../research/README.md). |
| Diagnostics and simulation | `system-console` on demand, with no automatic changes to the running host |

## Run without the desktop

Run `make backend` from the checkout. Extract your own local build into
an empty working directory and use the three commands under `bin`. The
following example creates a temporary directory for this checkout.

```sh
work=$(mktemp -d) &&
tar -xzf build/trinity-backend.tar.gz -C "$work" &&
"$work/trinity-backend/bin/trinityctl" status &&
"$work/trinity-backend/bin/system-console" simulate all
```

Extracting the archive starts nothing. [Trinity Core](core.md) supports
optional startup through the systemd user manager. Initialize from a stable
directory, outside the temporary extraction above. Run `system-coordinator watch` to record
changes until Ctrl+C, or `system-coordinator session` for quiet operation.
The session command stays in the foreground for its parent to supervise.
Stop it before removing a test copy. Its private history is kept separately
under `$XDG_STATE_HOME/system-coordinator` or `~/.local/state/system-coordinator`.
A status check reads live observations and does not start a background job.

The [build](../build_backend.py) selects two commands and sixteen library
inputs from the [workstation manifest](../workstation.lock). The
[portable manifest](../backend.lock) adds trinityctl, six backend modules
and a user service beside the coordinator. This gives 26 checked runtime
files plus the license. The separate
guest package adds the MATE session and console menu entries. The older
workstation conversion, APT profile, desktop recovery tool, kernel study and
boot lab are all outside the archive.

## Supporting another distribution

Keep the decision engine independent of distribution tools. The Linux
observer currently reads procfs and sysfs and asks systemd about machine and
guardian state. Unavailable evidence remains unknown. The package check
recognizes Trisquel Ecne only. A new host needs tested observation sources
and its own package manager integration. Run the same replay, missing-input
and preservation checks before claiming support. The distribution keeps
control of its own repositories, keys, update UI and desktop choices.

## Blocks and wires

See the [assembly guide](integration.md) for canonical process names and
[system-console](system-console.md) for the step debugger. The workstation can observe
conditions, explain holds and repair its own private history. Simulations
are separate from real execution. A release listing alone grants no control
over a machine.

## Separate kernel and guest experiments

| Role | Kernel and userland | Boundary |
| --- | --- | --- |
| system-kernel | The custom GNU Linux-libre host and Trisquel-derived GNU desktop | Owns the physical devices, memory, scheduling and access to KVM |
| GNU/Linux | A supported unmodified distribution kernel with its own GNU userspace | An isolated QEMU guest for compatibility and fallback testing |
| GNU/Hurd | The Hurd servers on GNU Mach with a matching GNU userspace | A separate experimental QEMU guest |

These are research targets outside the backend runtime. Check the handoff for evidence of each working path.
system-kernel is itself a Linux kernel. Retain the standard Linux syscall ABI, ELF
loader, glibc and GNU build tools. Test an existing binary and a new program
built from source. Hardware, CPU features, libraries, kernel modules and policy
still matter. A Hurd program uses a different ABI. Build for its own target.
Do not substitute a Hurd kernel under a running Linux desktop or add Debian
repositories to the Trisquel root.

The supported Trisquel kernel is the initial hardware default and independent
rescue boot until system-kernel passes [qualification](kernel.md). Guest kernels have
no authority to choose the next host boot or change its update trust. A
regular user's local launcher must verify inputs and confine each guest.
Start offline, without host devices, directories, key forwarding or writable
shared disks. Boot immutable media read-only and keep any writable state
private to one guest. Never combine the kernels' writable root filesystems.

## Continuity

Work on the host can continue while starting, switching focus between and
stopping isolated guests. Treat a guest shutdown like a separate computer
shutdown. Save its work first. A guest transition does not migrate arbitrary
running processes, GPU contexts, keys or filesystems between kernels.

Linux [livepatch](https://docs.kernel.org/livepatch/livepatch.html) targets
individual functions. Deployment needs an exact build match, a trusted module
signature, reviewed consistency and rollback plans, and confirmation that all
tasks completed the transition. Never force a stuck transition. No live patch
service or patch signing authority is included in this preview.

The supported Ecne procedure for replacing the host kernel requires a controlled boot. Even
Linux's newer [Live Update Orchestrator](https://docs.kernel.org/core-api/liveupdate.html)
uses kexec and preserves selected state with cooperating software. The Ecne
6.8 baseline predates that facility. Preserve user data and a known-good
fallback. Never initiate a host reboot or kexec from a diagnostic or builder.

## Build and recovery tools

- `image-builder` prepares the guest inputs from reviewed sources.
- `evidence-verifier` describes the offline assembly checks in `master-controller`.
- `recovery-manager` models the return to a known working checkpoint.
- `guest-launcher` starts and supervises independent workers.

See [Debian GNU/Hurd](https://www.debian.org/ports/hurd/hurd-cd) for
experimental guest support. Inclusion requires separately authenticated,
free inputs and their corresponding sources.
