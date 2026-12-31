# Current handoff · Trinity 0.1

**Phase** • Backend on Trisquel. No signed release.

Trisquel supplies the visible MATE desktop. Trinity provides the backend.
The [assembly](docs/integration.md) pins system-coordinator, security-guardian
and the independent kernel study. The standalone runtime contains no
desktop components. Keep the historical conversion kit in disposable
guests. It changes guest identity and is unnecessary for using Trinity.

## Active research / The retiring service

Study 02 ran seven fresh OpenRISC Linux guest boots under Jor1k in V8.
All 42 trials passed. A single guest client completed 1,001 requests while
1,000 workers were replaced in order. Separate trials exercised 26
injected failures before or after append. The observer saw gaps up to
561 ms in the streak. The guest kernel remained in place.

Run `make retirement` with Node.js 20 or later, then follow the
[replication procedure](research/retirement/README.md) in isolation.
All seven traces and sixteen negative controls were checked in V8.
The native command sandbox still prevented the Node CLI and `make package`.
A new physical run and independent replication remain outstanding.
For source rollback use a separate checkout at
`604be0cc0c7ef735ca67c625adc8d30f10b2f46f2a6e8a2d908f4014af5e82d6`.
No package, service or desktop setting was installed.

## Study 01 / The Handoff

[Free Computation's working dissertation](research/README.md) defines the
Ship of Theseus experiment and all 37 objectives. Study 01 uses disposable
decision workers. No host service, desktop, kernel or guest image is changed.
The reported guest milestones remain scoped to their original evidence below.

Begin at the source root under an ordinary account.

```sh
make research book
node research/audit.js
make handoff
make package
```

For a machine-readable Linux report, run
`python3 -I -B research/reproduce.py --native --json`.
Keep the raw results apart from the fixed model data. Repeat across complete
runs and report all failures, timings and missing observations. The separate
read-only stream is `./trinityctl convert observe`. No deployment is required.

In-memory Python ran eight model tests and reproduced all 17,401 evidence
bytes. All 120 cut and intervention conditions produced the expected output
routes at 3,840 positions. A separate restart counterexample matched all
twelve planned outcomes. A direct JavaScript enumerator checked 1,572,864
pairs at widths 19 and 20. At 19 it found four differences, at 20 none.
A PDF readback recovered 20 files and rebuilt both editions byte for byte.
The recovered model and identity tests reproduced both evidence records.
Source and fixture checks covered 26 runtime inputs and ten bad manifest cases.

The native command sandbox failed before startup. No CPython build, actual
socket trial, physical timing, service retirement or host transition is
claimed. Recheck those on Linux. The preceding backend source is
`a67fdaacbea3457f1c94488d56807557ba3048b762617f9a592132baff0b18c1`.
For a source rollback, use a separate checkout at that revision. There is
no installed state from this study to reverse.

## Backend qualification

Qualify [Trinity Core](docs/core.md) in an ordinary Trisquel 12 account.
The checkout and portable archive share the local management commands.
The existing Trisquel desktop, kernel, security policy and package manager
remain in place. Source publication does not deploy anything.

```sh
make qualify
./trinityctl status
./trinityctl inspect
./trinityctl simulate suspend
```

In a stable test directory, run `./trinityctl init`. Check the service after
closing the terminal and logging in again. Check wake recovery, the private
journal and power changes using [the X200 procedure](docs/x200.md).
Use `./trinityctl measure --seconds 600` while awake. Removal uses
`./trinityctl remove` from the same location and retains the history.
For earlier desktop trials use [the separate desktop guide](docs/desktop.md).

## Prior backend verification

In-memory fixtures exercised the service lifecycle, per-account history,
single recovery, CPU and RSS arithmetic, package review and both runtime
layouts. The simulated coordinator passed 8,640 decision combinations and
all 256 eight-sample memory sequences. The 20 scenarios passed 4,416
disconnected or expired wire injections. The preceding revision checked 24 backend
inputs, all 20 shared installer inputs and five kernel control files.
The independent kernel project can audit 193 K0 inputs and compare source
and configuration pairs. It still needs verified upstream source and real
build evidence.

The local command sandbox failed during startup, before CPython, systemd,
Go, package building or hardware tests could run. The fixtures used an
in-memory Python interpreter with simulated OS interfaces. No native build,
running service, X200 result, real recovery or release approval is claimed.
Use the pre-Core Trinity revision `87530290ba580e57d89cd678569ac853d22c8f51edf1ff7c2b318681b2914fba`
for a source comparison or a separate rollback checkout.

## Additional validation

```sh
./master-controller check --installer ../workstation-installer --kernel ../system-kernel
make package stage
```

Run `make check` in each independent coordinator and kernel checkout.
In the matching installer run `GOMAXPROCS=1 make check build`. Keep the
earlier workstation conversion and GRUB tests isolated in disposable guests.
Preserve the original security-guardian installation, private references,
boot settings and all previous build checkpoints.

## Earlier checkpoints

The notes below use current project names for clarity. Their observations
belong to the linked historical revisions, including the binaries and
reference hashes used at that time. Use the matching checkout for recovery.

## Prior first-login checkpoint

**Earlier verification task** • In a clean checkout of `remote/x200-first-login` run
`python3 -B test_first_login.py -v`, then `make package stage` as an
ordinary user. Follow the [first-login guide](docs/x200.md#first-login-after-a-workstation-trial)
in a converted Ecne MATE guest with the original reviewed executable.
Check the workstation-installer launcher, both copies of workstation-installer and the retained
desktop settings. Keep hardware observations separate and private.

## Read-only first-login report

The branch starts at [the P3 checkpoint](https://github.com/freecomputation/trinity/commit/1bc53d56aaa81bec1260df332c3e01c1712899570234b3b6110b9139f2c6bcbc).
`trinityctl first-login` compares the two workstation-installer files and invokes only
the installed verifier after a match. It reads the existing security-guardian pin
and separates active timers from recorded job results. No conversion,
release approval, reference changes or automatic repairs are involved.

All 13 new test methods passed in Skulpt with in-memory substitutes for
file, process, argument parsing and test framework interfaces. This was
an isolated logic check. Native CPython, the package and staging suites,
real systemd, MATE and hardware checks remain open for this revision.
The local shell failed during sandbox startup before any test command ran.
For rollback use the previous checkout. No host rollback is needed.

## Continuing P3 work

Independently review the [X200 draft](docs/workstation-installer.md#physical-x200)
and repeat the [guest trial](docs/workstation-installer.md#convert-a-disposable-guest)
including interruptions. Hardware release qualification still requires
independent key verification and tested laptop recovery. Leave the daily
workstation unchanged. K0 and desktop image jobs remain paused with
local checkpoints. See [local jobs](docs/forge.md) and coordinate in
[issue 1](https://github.com/freecomputation/trinity/issues/1).

## Operating mode

Follow [the pause rules](docs/escalation.md) and the operator's current
instructions. On resuming, read the latest checkpoint first.

**Source integration** • [P1](https://github.com/freecomputation/trinity/pull/2),
[P2](https://github.com/freecomputation/trinity/pull/3) and
[P3](https://github.com/freecomputation/trinity/pull/4) have merged into
`main`. The historical boot image is preserved. Previous trial reports
below describe the revisions tested at the time.
The current system name is Trinity GNU/Linux. The earlier command is now
`trinityctl`. Do not install development packages on the daily host.

## Live workstation-installer and desktop comparison

The [earlier Go draft](https://github.com/freecomputation/workstation-installer/commit/30677a99273620a26582f4c310ea8091230c2a4913f7918d4250c65a29b789f5)
is `0.1~trial2+x200.2`. All 54 tests, the race detector, vet and nine
terminal checks passed. A clean rebuild from the fetched Git tree reproduced
the executable, package, recovery guide and manifest byte for byte.
The package lists fourteen files. Its control archive has no maintainer
scripts. The manifest is unsigned. No hardware installation was attempted.

Two offline guest processes terminated with status 143 during the live
trials. The cause remains unknown. Both disk images passed a read-only
image check. Cold starts on separate copies of both disks passed the
original and installed verifiers, all five security-guardian readings and the full
preservation comparison below. A matching repeat on the first copy made
no changes. On the second, Neofetch reported the new OS and three themes
with unchanged kernel and MATE versions. Both recovered guests powered
down cleanly. Each used a directly loaded control kernel. A continuous
run from consent through completion remains unverified on this revision.

The earlier Go viewer is archived under `tools/try-trinity`. Two offline
tests and vet passed and the rebuilt viewer matched the tested executable.
The [comparison helper](docs/workstation-installer.md#compare-the-desktop) reproduced
the six-field Neofetch baseline and stopped on a changed local copy or
missing profile. Keep machine reports private.

The earlier combined checkout’s read-only X200 plan returned 1. The installed security-guardian pin and
all five settings passed. A signed, independently authenticated X200 kit
and tested offline recovery remain outstanding. No rollback is needed
on the laptop. Use the original powered-off snapshot for guest rollback.

## Earlier workstation-installer with automatic security-guardian checks

The [standalone Go draft](https://github.com/freecomputation/workstation-installer/pull/1)
was tested before the current integration. See the current trial guide for commands.
The [tested source](https://github.com/freecomputation/workstation-installer/commit/9b844dca9ee991476c042355ee9693b1c108a7d11b59540c47f71b6cf02c335e)
passed 44 Go tests with no skips, `go vet` and nine terminal checks.
Rebuilding from the fetched draft reproduced the executable, workstation
package, recovery guide and checksum file byte for byte. The Python preview
in Trinity remains a backup.

The offline Ecne MATE guest preserved the original state on cancellation.
On confirmation, workstation-installer verified the separate security-guardian 0.5.0 bundle and
all five runtime settings before installing the workstation package.
No settings needed repair. The original and installed workstation-installer verified
the result before and after a cold start. The matching repeat made no
changes. workstation-installer launched from its desktop entry. The wallpaper,
synthetic development file, other packages, vendor identity, fstab and
readable boot, APT and AppArmor files matched their original checks.
The guest used a directly loaded control kernel. Bootloader behavior and
a real development account remain untested.

Restoring the original powered-off snapshot to a fresh guest brought
back Trisquel with its original identity and themes and a clean package
audit. With security-guardian absent from both the guest and the test disc, workstation-installer
stopped before confirmation or authentication. The before and after
checks matched. Use the entire snapshot for guest recovery.

The earlier physical X200 plan confirmed
the installed security-guardian reference and five settings. It returned 1 with holds
for release approval, signature and recovery. Package lock visibility
was limited and swap protection unconfirmed. The plan made no changes.
Use the [recovery guide](https://github.com/freecomputation/workstation-installer/blob/9b844dca9ee991476c042355ee9693b1c108a7d11b59540c47f71b6cf02c335e/RECOVERY.md)
before any physical trial. Git recovers the project source only.

## Earlier guest trial and boot history

The operator recorded a successful QEMU desktop boot on 30 December 2026
UTC, before the integrated security-guardian trial. The [earlier build](https://github.com/freecomputation/workstation-installer/commit/9307716e25d35cfbabe5b9779ac017791bc4d2dc16bc500e65eec763c3ef9e74)
passed 27 Go tests with no skips and `go vet`.

The networkless KVM trial exercised cancellation, conversion, verification
from MATE, a repeat with no changes and the installer menu entry after a restart. The
checks compared the wallpaper settings, a synthetic Codex file, other package
states, the vendor identity, fstab and readable boot, APT and AppArmor files.
The disposable account held no real Codex credentials. The guest used a
directly loaded control kernel. Codex authentication, bootloader behavior
and hardware deployment remain untested.

An initial guest exposed an Essential package warning during diversion. The
current path registers the diversion without renaming the original link.
A simulated interruption after registration resumed successfully. Verification
rejected an altered asset mode. Restoring one theme setting required no
reinstall or sudo. Package removal left a diversion and appearance settings.
Recovery used a fresh copy of the powered-off snapshot and passed the
original identity, theme, diversion and package checks. Restore the whole
guest for rollback. Do not install the trial on hardware.

In a clean Trinity export `make package stage` passed 57 tests. Repeating
`python3 -B stage.py` reproduced the manifest. The earlier milestones below
record their original evidence. Their job counts and to-do lists are historical.

## image-builder and artwork checkpoint

Run `./image-builder status`. The two existing isolated guests were still
running at this checkpoint. The standalone runner recognized both active
disks. The control signature and 1,085 pinned package inputs verified offline.
All 48 package tests passed, including eight checks of job control, guest
commands and self-contained SVGs. The new runner still needs a complete
fresh build and interruption drill. Its source reflects the local prototype
with explicit disk and package validation. The original seal and landscape
background rendered locally. They are not yet integrated into a desktop.
Recovery uses the saved workspaces or a fresh checkout. No daily host
deployment or rollback has taken place.

## P3 worker checkpoint

Run `make package`, then `make stage` from a clean copy. All 40 tests passed
under `make package`. The verified, unchanged Ecne amd64 control reached MATE
and reported 6.8.0-107-generic in a networkless BIOS guest. The K0 builder
recovered an interrupted tool installation and restarted packaging. Compilation
of the unchanged 6.8.0-155.155trisquel39 kernel and the separate 959-package
desktop update are still underway. See [build inputs](docs/inputs.md).

[guest-launcher](docs/guest-launcher.md) ran two-way computation, independent digest
verification and a Linux replacement under the existing X200 host. The older
Hurd bootstrap needed its local socket server before shell command substitution.
Word counts now consistently treat non-whitespace bytes as word content.
The rerun passed with real KVM guests. Hurd's priority and fallback console
warnings need review. system-kernel-host operation, replacing the host kernel and
hardware installation are outside that evidence. Quit the console to discard
worker state. Revert the source preview with a fresh copy of the previous
revision. No daily host rollback is needed.

## P2 offline integration

See the [current bundle contract](docs/security-guardian.md) for the renamed build. The earlier X200 run passed 23 tests and the bundle
from a clean copy of the pinned revision matched. security-guardian execution and upstream
tests belong in a disposable guest. Local enrollment stays a separate decision.
The P1 stage in an older checkout may differ. Use a fresh checkout to test this
revision or return to the previous one, preserving earlier outputs.

## P1 staging implementation

The [P1 claim](https://github.com/freecomputation/trinity/issues/1#issuecomment-8203946960)
covers branch `x200/p1-stage`. Run `make package` and `make stage` as a
regular user. Review `build/stage/manifest.json` and the three files under
`build/stage/root/`. Run `make stage` again to check that identical output is
accepted in place. Compare the manifest with one from a clean checkout at
the same revision.

On the development host, all 21 tests passed. The profile checksum matched
the P0 package. The suite covered malformed archive inputs, existing paths,
interruption, competing publishers and failure recovery. No tests were skipped.
Actual X200 behavior, package installation and power loss durability remain
outside that evidence.

For X200 diagnostics, open Abrowser and run `./trinityctl browser` and
`./trinityctl check`. An exit of 1 calls for evidence review. Keep raw output
local. Retain any work in the earlier extracted preview and compare it
manually before bringing changes into this checkout.

The next reviewer should start with `git status --short --branch`, then run
`make stage` in a clean checkout of the P1 revision. On the X200, follow the
[field guide](docs/x200.md) and record sanitized results separately. Follow
[the staging recovery instructions](docs/staging.md#interruption-and-recovery)
if the stage conflicts with an existing tree. To roll back, use a fresh
checkout at the prior revision. No host recovery action is required.

## Evidence already available

- The starter build ran eight Python tests in a Linux development environment. Two package builds on the same toolchain matched. The tests exercised the real APT parser with isolated configuration, later overrides, package contents, executable permissions and synthetic Abrowser process data.
- The independently maintained security-guardian 0.5.0 reference is recorded in [the integration contract](docs/security-guardian.md). The reference covers source identity and a deterministic bundle. It does not prove any machine is trustworthy.
- The previous development archive is a starting point. This repository supersedes its instructions. The disposable workstation trial does not establish a bootable Trinity installer image, hardware installation or hardware recovery.

## Open decisions

The first supported base under test is Trisquel 12 Ecne amd64. Decide the package maintainer contact, release signing process and update support capacity before public binary distribution. Choose a tested per-application profile before enabling stricter browser rules. Leave the working profile intact meanwhile.

## Next handoff format

Use the [report template](docs/report.md). Replace the current assignment with verified progress and the next owner. Retain past reports in commit history and link the relevant PR. Record the commit tested in the PR or issue after committing. Do not attempt to embed a commit's own hash inside that commit.
