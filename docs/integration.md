# One Trinity workstation

Trinity integrates small components as one workstation payload. Keep each
upstream project's `main` current and use short branches for individual
experiments. Trinity takes explicit revisions. Moving another repository's
branch does not change a running Trinity machine.

| Block | Location | Job |
| --- | --- | --- |
| `system-kernel` | [King](https://github.com/freecomputation/system-kernel) | Study the Linux-libre source control and compare against the Ecne recovery build. |
| `workstation-installer` | [Pilgrim](https://github.com/freecomputation/workstation-installer) | Prepare and verify the desktop in place. |
| `security-guardian` | [Noqed](https://github.com/freecomputation/security-guardian) | Own security findings and independent protection. |
| `system-coordinator` | [Queen](https://github.com/freecomputation/system-coordinator) | Coordinate optional work and record changes. |
| `event-matrix` | [Matrix](../gilead_core/trinity_matrix.py) | Track observations, boot boundaries and expiry. |
| `decision-engine` | [Mind](../gilead_core/mind.py) | Explain decisions and wait for stable evidence. |
| `self-repair` | [Raphael](../gilead_core/self_repair.py) | Repair an eligible private observation history once, without a user prompt. |
| `system-console` | [Gilead](gilead.md) | Inspect the workstation and compare simulated changes. |
| `security-patcher` | [Ecne package inspection](../gilead_core/patches.py) | Find security updates and hand off to the existing distribution updater. |
| `release-monitor` | [Release metadata](../gilead_core/release_monitor.py) | Observe the official release channel. |
| `master-controller` | [Maintainer command](../master-controller) | Check assembly inputs and rehearse a staged rollout. |

The names in the console describe responsibilities. Several blocks share
one small Python process. Wires carry typed evidence within that process.
No separate background service per block is needed. Existing deployment
paths, package names, kit verification and service units retain compatibility.

## Reproduce the inputs

The [catalog](../gilead_core/catalog.json) lists the independent source
revisions and the exact Noqed bundle. The guardian's newer checkout name
does not change its pinned 0.5.0 bundle. The [workstation manifest](../workstation.lock)
contains explicit source paths, installation locations, modes and SHA-256
values. The coordinator sources are copied without modifications at the
recorded commit under the same project license. Keep the upstream code,
tests and license together when refreshing it.

```sh
./master-controller check
./master-controller check --installer ../workstation-installer
make check
```

The second command also compares the installer's copy of every console
and coordinator input. It expects a sibling checkout of the matching
installer. A byte mismatch stops the check. Use the matching installer
to assemble the workstation. `make package` in Trinity still builds the
independent diagnostic profile. Neither build installs anything.

The [kernel lock](../kernel/king.lock) carries the Ecne recipe and input
hashes from the independent kernel study. The two scripts under kernel/
are compatibility copies for existing isolated K0 jobs. A change to their
contents requires matching evidence from the kernel project. Preserve
existing job images and recovery entries. Trinity ships no King v0.1 binary.

## Supervised updates, in rehearsal

The intended single public channel is
[freecomputation/trinity releases](https://github.com/freecomputation/trinity/releases).
A user who enables a future managed channel should not need to update
individual components or respond to routine prompts. Administrators can
pause the next group and keep unaffected machines on their existing package.
The preview has no fleet credentials, remote command channel or automatic
network check.

```sh
./master-controller rehearse --eligible 100 --group 5
./master-controller rehearse --eligible 99 --group 5 --pilot verified
./master-controller rehearse --pilot failed
./master-controller rehearse --pilot verified --pause
./master-controller rehearse --missing-evidence
```

Each invocation is independent. Counts are hypothetical, with no list of
devices. The release monitor can explicitly check the public
[latest release endpoint](https://docs.github.com/en/rest/releases/releases#get-the-latest-release)
with `./system-console release-monitor`. This sends an anonymous HTTPS
request to GitHub, which can observe normal connection metadata. It
recognizes a complete stable release listing and a single named amd64
workstation asset. It downloads no package and grants no installation
authority. It never follows a moving branch as an update source.

A real rollout still needs reviewed distribution trust, independent
release authentication, recovery and interruption drills, verified
eligibility and staged guest testing. Keep live updates disabled until
that work is approved. No public release is produced by these tools.
