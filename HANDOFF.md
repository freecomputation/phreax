# Current handoff · Trinity 0.1

**Phase** • Source preview. No release ISO, installed distribution, update server or signing infrastructure exists here yet.

**Next work** • Independent P1 and P2 review, followed by the Ecne amd64 build. Coordinate in [GitHub Issues](https://github.com/freecomputation/trinity/issues/1) before editing overlapping files.

## Operating mode

Start with GPT-6.1 Terra on the bounded P1 assignment. Follow [the pause rules](docs/escalation.md) before advancing to work with a different risk level. If resuming after a pause, read the last checkpoint and confirm the requested model before proceeding.

**Parallel work available** • GNU Linux-libre customization starts with [K0](docs/kernel.md). A separate session can claim the baseline recipe and measurement template without touching P1. No kernel patch, installation or reboot has been approved by this handoff.

## P2 offline integration

Run `make package`, then `./trinityctl verify-noqed /path/to/build/noqed` on the
[reviewed bundle](docs/noqed.md). The X200 run passed 23 tests and the bundle
from a clean copy of the pinned revision matched. Noqed execution and upstream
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
- The independently maintained Noqed 0.5.0 reference is recorded in [the integration contract](docs/noqed.md). The reference covers source identity and a deterministic bundle. It does not prove any machine is trustworthy.
- The previous development archive is a starting point. This repository supersedes its instructions. No evidence yet establishes a bootable Trinity image, a fresh installation on the X200 or a successful rollback.

## Open decisions

Confirm the target Trisquel release and architecture before choosing the installer branch. Decide the package maintainer contact, release signing process and update support capacity before public binary distribution. Choose a tested per-application profile before enabling stricter browser rules. Leave the working profile intact meanwhile.

## Next handoff format

Use the [report template](docs/report.md). Replace the current assignment with verified progress and the next owner. Retain past reports in commit history and link the relevant PR. Record the commit tested in the PR or issue after committing. Do not attempt to embed a commit's own hash inside that commit.
