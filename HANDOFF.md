# Current handoff · PHREAX 0.1

**Phase** • Source preview. No release ISO, installed distribution, update server or signing infrastructure exists here yet.

**Next work** • X200 workspace validation and milestone P1. Remote session can independently validate P0 and prepare P2 fixtures. Coordinate in [GitHub Issues](https://github.com/freecomputation/phreax/issues/1) before editing overlapping files.

## Operating mode

Start with GPT-6.1 Terra on the bounded P1 assignment. Follow [the pause rules](docs/escalation.md) before advancing to work with a different risk level. If resuming after a pause, read the last checkpoint and confirm the requested model before proceeding.

**Parallel work available** • GNU Linux-libre customization starts with [K0](docs/kernel.md). A separate session can claim the baseline recipe and measurement template without touching P1. No kernel patch, installation or reboot has been approved by this handoff.

## P1 publication decision · design only

The [P1 claim](https://github.com/freecomputation/phreax/issues/1#issuecomment-8203946960)
remains on `x200/p1-stage`. Resume there with `git status --short --branch`.
Terra can implement [publish once and compare on repeat](docs/staging.md),
the P1 archive checks and the regression tests together. Preserve existing
destinations on conflict. Use a fresh checkout to roll back or change inputs.

On a Linux development filesystem, `make package` passed eight tests.
Disposable probes confirmed ordinary rename replaced an empty directory,
no-replace publication preserved all four existing destination fixtures,
and abrupt process exit around rename left the expected visibility.
No staging implementation, hardware validation or deployment was tested.
Run `make stage` twice and compare a fresh clone after implementation.

## First X200 assignment

Run from a fresh clone, with Abrowser open for the process check.

```sh
git status --short --branch
git log -1 --oneline
make package
dpkg-deb --contents build/phreax-profile_0.1~dev1_all.deb
./phreax browser
./phreax check
```

A diagnostic exit of 1 means review the evidence. Keep output local. Record only test counts, relevant component versions, categorical results and build hash. See [X200 checks](docs/x200.md).

1. Work on a separate branch. Implement `make stage` and its negative tests per [P1](docs/plan.md#p1--inspectable-staging). Do not install the development package.
2. Repeat the build in a fresh directory and compare the manifests. Record the tool versions for discrepancies. Do not remove a user's existing build directory to do this.
3. Prepare the P1 pull request and handoff. If P2 is free, proceed with the offline Noqed integration test. If it is claimed, work on the independent X200 test matrix.
4. Retain any work in the earlier extracted preview. Compare changes manually. Never copy it over this checkout wholesale.

## Evidence already available

- The starter build ran eight Python tests in a Linux development environment. Two package builds on the same toolchain matched. The tests exercised the real APT parser with isolated configuration, later overrides, package contents, executable permissions and synthetic Abrowser process data.
- The independently maintained Noqed 0.5.0 reference is recorded in [the integration contract](docs/noqed.md). The reference covers source identity and a deterministic bundle. It does not prove any machine is trustworthy.
- The previous development archive is a starting point. This repository supersedes its instructions. No evidence yet establishes a bootable PHREAX image, a fresh installation on the X200 or a successful rollback.

## Open decisions

Confirm the target Trisquel release and architecture before choosing the installer branch. Decide the package maintainer contact, release signing process and update support capacity before public binary distribution. Choose a tested per-application profile before enabling stricter browser rules. Leave the working profile intact meanwhile.

## Next handoff format

Use the [report template](docs/report.md). Replace the current assignment with verified progress and the next owner. Retain past reports in commit history and link the relevant PR. Record the commit tested in the PR or issue after committing. Do not attempt to embed a commit's own hash inside that commit.
