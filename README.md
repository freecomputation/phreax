<div align="center">

<img src="desktop/seal.svg" width="108" height="108" alt="Trinity seal">

# Trinity GNU/Linux

**An operating system built to keep working through change**

[Try a simulation](#try-a-simulation) · [Components](docs/integration.md) · [Desktop](docs/desktop.md) · [Kernel](docs/kernel.md) · [Recovery](SECURITY.md)

</div>

Trinity is an independent GNU/Linux distribution in development. Its goal
is a computer that can explain its own condition, rehearse a change, apply
it when the evidence supports it and recover when something fails. It is
designed to run locally on modest hardware, starting with a Libreboot
ThinkPad X200.

The parts fit together as **blocks** with defined jobs. **Wires** carry
observations between them. If a wire goes quiet, the system must recognize
the missing evidence before it lets a dependent operation proceed.

**0.1 developer preview.** The current starting point is an installed
Trisquel 12 Ecne amd64 MATE system. The workstation trial preserves the
distribution’s package sources and working boot path. Keep conversion
tests inside a disposable offline guest. There is no signed public release,
production update channel or replacement host kernel.

For the [GRUB to MATE guest test](docs/boot-lab.md), start with `./boot-lab check`.
It reports missing prerequisites before building the trial kit.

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

## Work on the desktop

Try a live foreground Bash workspace as your usual user in MATE on X11.
A shell opens beside the [ridge observatory](https://github.com/freecomputation/desktop-terminal/blob/78da99235b77d679636803fa7332cad7e4a1e84c837cf776bf9340ea3eb204af/docs/observatory.svg).
The preview leaves panel and login settings alone. Shell commands are real.

```sh
./desktop-terminal --preview blue
```

Use **Ctrl+Shift+P** to search apps and actions inside the workspace.
**Ctrl+Shift+Enter** branches in the current directory. **Ctrl+Shift+G**
shows live instruments. **Ctrl+Shift+I** toggles a plain terminal and
**Ctrl+Shift+T** cycles the palettes. Type
`exit` in each shell to leave the preview.

For the bottom MATE panel too, use `./desktop-hub --preview blue`.
It temporarily applies the desktop palette and panel settings for 30 seconds.
The [desktop guide](docs/desktop.md) covers task switching, rollback and login setup.

## One system, six projects

| Project | Responsibility |
| --- | --- |
| **trinity** | Select exact revisions, integrate the workstation and test the full sequence. |
| [system-kernel](https://github.com/freecomputation/system-kernel) | Study the GNU Linux-libre control and qualify future changes against the Trisquel recovery kernel. |
| [system-coordinator](https://github.com/freecomputation/system-coordinator) | Decide when optional work can run, explain holds and recover a damaged private journal once. |
| [security-guardian](https://github.com/freecomputation/security-guardian) | Monitor protection and own the machine’s security references. |
| [workstation-installer](https://github.com/freecomputation/workstation-installer) | Check the target, prepare the package and verify an in-place conversion. |
| [desktop-terminal](https://github.com/freecomputation/desktop-terminal) | Run split Bash sessions and display local readings on the MATE wallpaper. |

GNU Linux-libre keeps its upstream version. The first deliberate source or
effective configuration change becomes **system-kernel v0.1**. The Trisquel
kernel remains the working default and recovery reference.

Routine coordination runs in the user session. The current repair mechanism
is limited to its own observation history. Desktop repairs, kernel trials
and group updates can be rehearsed. The [master-controller](master-controller)
checks the assembly and models staged updates offline. Continuous operation
is a design goal. A full kernel replacement still requires a controlled boot.

## Workstation preview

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
| Build the distribution | [Engineering milestones and acceptance tests](docs/plan.md) |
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
