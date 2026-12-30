<div align="center">

<img src="desktop/seal.svg" width="108" height="108" alt="Trinity seal">

# Trinity GNU/Linux

**A Trisquel desktop with a built-in system console**

[Workstation](docs/pilgrim.md) · [Gilead](docs/gilead.md) · [Components](docs/integration.md) · [Kernel](docs/kernel.md) · [Recovery](SECURITY.md)

</div>

Trinity brings an installed Trisquel 12 Ecne amd64 MATE desktop forward
in place. It is designed for a Libreboot ThinkPad X200. The aim is a quiet
desktop that handles routine work automatically and lets you rehearse a
change before it reaches the machine.

**0.1 developer preview.** The current conversion trial is for a disposable
guest. There is no signed public release, King replacement kernel or live
fleet rollout. The proposed 1.0 release is “2600”.

## Try the system console

```sh
./system-console
```

Gilead starts in rehearsal. Step one operation with Left and Right or jump
between blocks with `b` and `B`. Disconnect a wire with `x`, then press
`3` to compare the original and altered outcomes. Reset with `r`.
The [console guide](docs/gilead.md) covers breakpoints, recovery, local
inspection and security updates. For a plain offline check, run
`make simulate`.

## Workstation

> **Make sure you have backed up your files**

[Pilgrim](https://github.com/freecomputation/workstation-installer) checks the
machine and the independent [Noqed](https://github.com/freecomputation/security-guardian)
reference, applies the workstation package and verifies the result.
The prepared guest kit starts with `/opt/trial/pilgrim init`. The existing
`pilgrim preview` is read-only. Use `--still` for static color or `--plain`
for ASCII. Read the [guest and recovery guide](docs/pilgrim.md) before a
trial and the [X200 requirements](docs/pilgrim.md#physical-x200) before
considering hardware. The older Python preview remains available separately.

[King](https://github.com/freecomputation/system-kernel) keeps GNU Linux-libre
as the source control. The first deliberate divergence becomes **King v0.1**.
The supported Trisquel kernel remains the reference for boot and recovery.
[Queen](https://github.com/freecomputation/system-coordinator) coordinates
optional work using current observations and preserves a small private
history. See [how the blocks and wires fit together](docs/integration.md).

## Development guide

| Goal | Read |
| --- | --- |
| Continue from the latest assignment | [Current handoff](HANDOFF.md) |
| Start a local or remote Codex session | [Agent instructions](AGENTS.md) and [GitHub workflow](docs/coordination.md) |
| Know when Terra should pause for Sol, Astra or the operator | [Model escalation and handoff](docs/escalation.md) |
| Develop the GNU Linux-libre kernel | [Control build, patches, tests and rollback](docs/kernel.md) |
| Follow or resume long build jobs | [Local terminal commands](docs/forge.md) |
| Build the distribution | [Engineering milestones and acceptance tests](docs/plan.md) |
| Troubleshoot after login (optional) | [Pilgrim comparison and Noqed service checks](docs/x200.md#first-login-after-a-workstation-trial) |
| Validate on a laptop | [X200 field guide](docs/x200.md) |
| Launch isolated workers | [Castling](docs/castling.md) and [build inputs](docs/inputs.md) |
| Integrate the defense coordinator | [Noqed contract](docs/noqed.md) |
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
- The Noqed hash pins one reviewed build from https://github.com/freecomputation/security-guardian at 7b7f5dde3c927615da89e7c332482abfe50fac18112c17916127be006ed8979e. A newer build needs independent review. Active units alone cannot establish firewall health or a completed timer run.
- The two X200 CPU checks quote kernel status. Software hardening cannot guarantee full hardware mitigation.

This is a source project, not a bootable ISO. No system image, credential, AI runtime, personal laptop backup or Noqed baseline is part of it. The build tool writes only under build/ and temporary test directories. The source is supplied under GNU AGPL v3, see LICENSE.
