# Trinity GNU/Linux · 0.1 developer preview

Trinity is being built to convert an existing Trisquel 12 Ecne amd64 installation in place. The current trial runs in a disposable guest. Recovery uses a whole-guest snapshot. The target is a Libreboot ThinkPad X200, Linux-libre and a usable desktop. The proposed 1.0 release is “2600”. Noqed is an independent defense coordinator.

The project command is `trinityctl`. This keeps it distinct from the existing, unrelated `trinity` package. King is the planned Linux-libre host. The other two roles belong to separate GNU/Linux and GNU/Hurd guests. See [the architecture](docs/architecture.md).

## Pilgrim

[Pilgrim](https://github.com/freecomputation/pilgrim/pull/1) converts a running
Ecne MATE desktop in place. It checks five live protections with Noqed
before installing Trinity Workbench, desktop themes and system identification.
The unsigned trial is for disposable offline guests only.
In the standalone Go checkout, run `GOMAXPROCS=1 make check build`, then
`./build/pilgrim plan` as your desktop user. The plan is read-only.
The live presentation follows the actual checks. Use `--still` for a
static display or `--plain` for ASCII output. On the reference laptop,
`./build/pilgrim plan --x200 --plain` also checks for a signed release
and local recovery approval. See the [X200 prerequisites](docs/pilgrim.md#physical-x200).
The older Python preview in this repository remains a backup. Follow the
[trial and recovery guide](docs/pilgrim.md) before testing in a VM. Keep
daily systems unchanged.

## Start here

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

## Build locally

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
- The Noqed hash pins one reviewed build from https://github.com/freecomputation/noqed at 7b7f5dde3c927615da89e7c332482abfe50fac18112c17916127be006ed8979e. A newer build needs independent review. Active units alone cannot establish firewall health or a completed timer run.
- The two X200 CPU checks quote kernel status. Software hardening cannot guarantee full hardware mitigation.

This is a source project, not a bootable ISO. No system image, credential, AI runtime, personal laptop backup or Noqed baseline is part of it. The build tool writes only under build/ and temporary test directories. The source is supplied under GNU AGPL v3, see LICENSE.
