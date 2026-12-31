<div align="center">

<img src="desktop/seal.svg" width="108" height="108" alt="Trinity seal">

# Trinity

**A local system backend for Trisquel GNU/Linux**

[Run the backend](#run-the-backend) · [Simulation](#try-a-simulation) · [Architecture](docs/architecture.md) · [Desktop recovery](docs/desktop.md) · [Security](SECURITY.md)

</div>

Trisquel provides the MATE desktop, panel, applications and terminal.
Trinity runs underneath it. A single coordinator observes the machine,
explains when optional work should wait and maintains a small local history.
An operator can rehearse changes and failures with the system console.

**0.1 developer preview.** Trisquel 12 Ecne on a ThinkPad X200 is the
first target. Other distributions are a future goal. The normal backend
does not change the host identity, desktop, bootloader, kernel, package
sources or security policy. No signed public release is available.

## Run the backend

From this checkout as an ordinary user, use Python 3 to read the current
conditions. No graphical session or workstation conversion is required.

```sh
./system-coordinator status
```

Run `./system-coordinator watch` for a foreground monitor. Stop with
Ctrl+C. The quiet `session` command supports a session manager and can
repair its own journal once. Only one process can record changes for the
account. A missing security observation stays unknown and can hold work.

To build a standalone archive for local testing, run

```sh
make backend
tar -tzf build/trinity-backend.tar.gz
```

The archive contains the coordinator, console, their Python modules and
license. It installs nothing and includes no desktop or autostart files.
See [backend operation](docs/architecture.md#run-without-the-desktop)
for the extracted commands and current platform dependencies.

## Try a simulation

From a Trinity checkout, run the following as an ordinary user with Python 3.

```sh
./system-console
```

Step one instruction with Left or Right. Use `b` and `B` to jump between
blocks. Press `x` to disconnect a wire and `3` to compare the outcomes.
Press `r` to restore the original conditions. The [console guide](docs/system-console.md)
covers breakpoints, inspection and recovery.

For a reproducible test without a graphical session, run

```sh
./system-console simulate kernel-trial --wire security-guardian --at 22
./system-console simulate fallback
make simulate
./system-console fault-test all
```

These are modeled operations. The first command shows a hold when security
evidence goes missing. The second shows a failed kernel trial returning to
the working system. Neither command touches the boot configuration.

## Restore an earlier desktop trial

The Trisquel desktop stays in place. The recovery command is available
in the source checkout. It is separate from the backend archive.

To undo an earlier desktop trial, save your work in the wallpaper shells
and type `exit` in each. From a regular MATE Terminal in this checkout, run

```sh
./desktop-hub --restore
```

The [desktop guide](docs/desktop.md) explains how saved preferences and
older Trinity theme overrides are handled.

## One system, six projects

| Project | Responsibility |
| --- | --- |
| **trinity** | Assemble the backend and test its behavior against the host. |
| [system-kernel](https://github.com/freecomputation/system-kernel) | Study the GNU Linux-libre control and qualify future changes against the Trisquel recovery kernel. |
| [system-coordinator](https://github.com/freecomputation/system-coordinator) | Decide when optional work can run, explain holds and recover a damaged private journal once. |
| [security-guardian](https://github.com/freecomputation/security-guardian) | Monitor protection and own the machine’s security references. |
| [workstation-installer](https://github.com/freecomputation/workstation-installer) | Keep the older in-place conversion experiment isolated in disposable guests. |
| [desktop-terminal](https://github.com/freecomputation/desktop-terminal) | Independent terminal wallpaper experiment, excluded from Trinity. |

GNU Linux-libre keeps its upstream version. The first deliberate source or
effective configuration change becomes **system-kernel v0.1**. The Trisquel
kernel remains the working default and recovery reference.

Routine coordination runs in the user session. The current repair mechanism
is limited to its own observation history. Desktop repairs, kernel trials
and group updates can be rehearsed. The [master-controller](master-controller)
checks the assembly and models staged updates offline. Continuous operation
is a design goal. A full kernel replacement still requires a controlled boot.

## Workstation preview

The earlier conversion lab changes the guest's system identity. Its
[GRUB to MATE test](docs/boot-lab.md) is separate from ordinary backend use.

> **Make sure you have backed up your files**

Run `./trinityctl preview --plain` for a quick technical overview from this
checkout. For the full package details, in the **workstation-installer**
checkout run

```sh
make build
./workstation-installer preview --details
```

Preview prints the stages without starting a conversion. The separate
`plan` command reads live conditions. Only a prepared, disposable guest
kit uses `/opt/trial/workstation-installer init`. Read the [trial guide](docs/workstation-installer.md)
and [X200 requirements](docs/workstation-installer.md#physical-x200) first.

## Development guide

| Goal | Read |
| --- | --- |
| Continue from the latest assignment | [Current handoff](HANDOFF.md) |
| Start a local or remote Codex session | [Agent instructions](AGENTS.md) and [GitHub workflow](docs/coordination.md) |
| Know when Terra should pause for Sol, Astra or the operator | [Model escalation and handoff](docs/escalation.md) |
| Develop the GNU Linux-libre kernel | [Control build, patches, tests and rollback](docs/kernel.md) |
| Follow or resume long build jobs | [Local terminal commands](docs/forge.md) |
| Review the engineering plan | [Engineering milestones and acceptance tests](docs/plan.md) |
| Troubleshoot after login (optional) | [workstation-installer comparison and security-guardian service checks](docs/x200.md#first-login-after-a-workstation-trial) |
| Validate on a laptop | [X200 field guide](docs/x200.md) |
| Launch isolated workers | [guest-launcher](docs/guest-launcher.md) and [build inputs](docs/inputs.md) |
| Integrate the defense coordinator | [security-guardian contract](docs/security-guardian.md) |
| Report results | [Coordination issue tracker](https://github.com/freecomputation/trinity/issues/1) and [report template](docs/report.md) |
| Handle sensitive findings | [Security and recovery](SECURITY.md) |

The shared repository is [freecomputation/trinity](https://github.com/freecomputation/trinity). Start from a clean branch and preserve existing development work. Never post private system logs.

## Build the diagnostic profile

Use an ordinary account with Python 3.8+, make, apt and dpkg-deb. No downloads or package installation are needed for the build.

```sh
make package
dpkg-deb --contents build/*.deb
./trinityctl browser
./trinityctl check
```

Run `make stage` to build and inspect the package payload under
`build/stage/root/`. The adjacent `manifest.json` lists the three files with
their modes, sizes and SHA-256 hashes. An identical repeat succeeds without
replacing the tree. See the [staging guide](docs/staging.md) for conflicts and
recovery.

The development package stages seven global APT authentication and freshness settings, the diagnostic tool and the license. The tests extract a package under a temporary directory, query the actual APT parser with isolated settings, test later overrides and compare two builds byte for byte on the same toolchain. The build has no installation step. Keep this unsigned preview for staging. A full build needs a maintainer contact, signed release process and clean guest tests.

## Interpret results

- CHECK needs review. UNKNOWN means the value was unset or could not be confirmed. Both produce exit code 1. An APT default can be safe even if the key is unset. Global values cannot establish source-specific options or package provenance. Repositories that lack valid signatures or fresh metadata may require maintenance.
- For Abrowser, compare the visible PID and parent fields with about:processes. The tool reads the running executable link, AppArmor label and status fields without recording URLs or command lines. A named unconfined profile may permit user namespaces for the browser sandbox. Seccomp 2 indicates filter mode. Confirm the effective content process sandbox level in about:support. Other executable paths, updated binaries marked deleted and inaccessible processes are outside this sample.
- The [security-guardian contract](docs/security-guardian.md) identifies the exact source, size and SHA-256 of the expected bundle. A newer build needs independent review. Active units alone cannot establish firewall health or a completed timer run.
- The two X200 CPU checks quote kernel status. Software hardening cannot guarantee full hardware mitigation.

This repository contains source for the development preview. No system image, credential, AI runtime, personal laptop backup or security-guardian baseline is part of it. The build tool writes only under build/ and temporary test directories. The source is supplied under GNU AGPL v3, see LICENSE.

## Trinity projects

**trinity** · [workstation-installer](https://github.com/freecomputation/workstation-installer) · [desktop-terminal](https://github.com/freecomputation/desktop-terminal) · [system-kernel](https://github.com/freecomputation/system-kernel) · [system-coordinator](https://github.com/freecomputation/system-coordinator) · [security-guardian](https://github.com/freecomputation/security-guardian)
