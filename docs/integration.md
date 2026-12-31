# Trinity backend and workstation lab

Trinity runs underneath the host desktop. The [backend archive](architecture.md#run-without-the-desktop)
contains [trinityctl](core.md), the coordinator and operator console. Keep each
upstream project's `main` current and use short branches for individual
experiments. Trinity takes explicit revisions. Moving another repository's
branch does not change a running Trinity machine.

| Block | Location | Job |
| --- | --- | --- |
| `system-kernel` | [source](https://github.com/freecomputation/system-kernel) | Study the Linux-libre source control and compare against the Ecne recovery build. |
| `workstation-installer` | [source](https://github.com/freecomputation/workstation-installer) | Test the separate guest conversion and check preservation of MATE. |
| `security-guardian` | [source](https://github.com/freecomputation/security-guardian) | Own security findings and independent protection. |
| `system-coordinator` | [source](https://github.com/freecomputation/system-coordinator) | Coordinate optional work and record changes. |
| `event-matrix` | [observations](../console_core/event_matrix.py) | Track observations, boot boundaries and expiry. |
| `decision-engine` | [rules](../console_core/decision_engine.py) | Explain decisions and wait for stable evidence. |
| `self-repair` | [recovery logic](../console_core/self_repair.py) | Repair an eligible private observation history once, without a user prompt. |
| `system-console` | [operator guide](system-console.md) | Inspect the workstation and compare simulated changes. |
| `security-patcher` | [Ecne package inspection](../console_core/security_patcher.py) | Find security updates and hand off to the existing distribution updater. |
| `release-monitor` | [Release metadata](../console_core/release_monitor.py) | Observe the official release channel. |
| `grub-boot` | [simulation](../console_core/rehearsal.py) | Model the boot menu and known default. |
| `kernel-trial` | [study](kernel.md) | Rehearse a single candidate boot. |
| `desktop-session` | [MATE](desktop.md) | Run the desktop and optional user tools. |
| `desktop-hub` | [workspace planner](../desktop/workspace_planner.py) | Checkout-only launcher and desktop recovery tool. |
| `fault-tester` | [offline tests](../console_core/fault_tester.py) | Check each loss of evidence and explain current holds. |
| `workstation-preview` | [technical preview](../workstation-preview) | Show the steps from a source checkout. |
| `recovery-manager` | [simulation](../console_core/rehearsal.py) | Model recovery from a guest checkpoint. |
| `image-builder` | [build guide](forge.md) | Prepare isolated control jobs with [image-builder](../image-builder). |
| `guest-launcher` | [guest workers](guest-launcher.md) | Supervise isolated workers. |
| `evidence-verifier` | [assembly code](../master-controller) | Compare the source and package records. |
| `master-controller` | [Runtime](../backend/master_controller.py) and [maintainer command](../master-controller) | Manage this account, check assembly inputs and rehearse a staged rollout. |

The names in the console describe responsibilities. Several blocks share
one small Python process. Wires carry typed evidence within that process.
No separate background service per block is needed. The development kit uses matching
commands, service names and file locations. Rebuild the kit as a unit.
Previous deployments retain their own binaries and state. Never rename
active services, copy enrollment records or replace keys to force a match.

## Reproduce the inputs

The [catalog](../console_core/catalog.json) lists the independent source
revisions and the exact security-guardian bundle. The installed program and service use the
same name. An earlier installation needs a separate migration review. The [workstation manifest](../workstation.lock)
contains explicit source paths, installation locations, modes and SHA-256
values. The coordinator inputs are copied unchanged from their recorded
commit under the same project license. Keep the upstream code, tests
and license together when refreshing it. The desktop-terminal experiment and
desktop-hub recovery tool are outside both payloads. The [portable
manifest](../backend.lock) pins the management files separately. The
guest kit has its own startup method. It omits the user service.

```sh
./master-controller check
./master-controller check --installer ../workstation-installer --kernel ../system-kernel
make qualify
```

The second command checks the installer's manifest, console, coordinator
and two MATE entries, then compares all five kernel control inputs.
The two optional paths refer to matching sibling checkouts. A byte mismatch stops the check. Use the matching installer
to assemble the workstation. `make package` in Trinity still builds the
independent diagnostic profile. Neither build installs anything.

The [kernel lock](../kernel/system-kernel.lock) carries the Ecne recipe and input
hashes from the independent kernel study. The two scripts under kernel/
are compatibility copies for existing isolated K0 jobs. A change to their
contents requires matching evidence from the kernel project. Preserve
existing job images and recovery entries. Trinity ships no system-kernel v0.1 binary.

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
