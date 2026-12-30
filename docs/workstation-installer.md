# workstation-installer · Trinity GNU/Linux in place

[workstation-installer](https://github.com/freecomputation/workstation-installer) is the Go installer
for a Trinity workstation trial on an existing Trisquel 12 Ecne amd64 MATE
desktop. The first trial runs inside a **disposable, offline QEMU or KVM guest**.
It uses a local, unsigned package. Recovery requires a complete guest snapshot.

## Build and check

Choose a new directory. Compare the source revision with the
[tested trial checkpoint](https://github.com/freecomputation/workstation-installer/commit/30677a99273620a26582f4c310ea8091230c2a4913f7918d4250c65a29b789f5)
and review the current main. The older checkpoint used different command
names. Build all components from the revisions in the current catalog.

```sh
git clone https://github.com/freecomputation/workstation-installer.git
cd workstation-installer
git rev-parse HEAD
```

Use an ordinary GNU/Linux account with Go 1.22 or later, Make, coreutils,
dpkg and util-linux. The Go build and tests work offline.

```sh
GOMAXPROCS=1 make check build
./workstation-installer plan
```

The plan is read-only. For a technical walkthrough with no host checks,
run `./workstation-installer preview --details`. The six stages use plain
text. Live checks report results as they finish. A failed operation stops
the sequence. The terminal retains consent, authentication and package
output in order.

## Read the plan

A HOLD blocks the trial and makes the plan return 1. WARN requests attention,
including missing evidence. NOTE gives context. A passing plan does not
qualify hardware for deployment. The checks cover Ecne and amd64, live boot
indicators, desktop dependencies, the package database, space, memory,
power, thermal readings and access to KVM. They exclude peripheral batteries.
Without external power, a detected battery at or below 20% or with an
unreadable charge blocks the trial. workstation-installer also stops at a reported thermal
limit or below 128 MiB of available RAM.
Each of `/usr`, `/var` and `/tmp` needs 128 MiB
and at least 128 free file entries where reported.

Visible LUKS layers under root and home provide partial evidence. Swap, boot
files, backup protection and recovery keys require separate checks. workstation-installer
does not format or encrypt volumes, upload a report or require AI credentials.

## Convert a disposable guest

Follow the [acceptance and recovery checks](https://github.com/freecomputation/workstation-installer/blob/main/TRIAL.md).
Use synthetic files and an ordinary desktop administrator. Check that
Bash, Python 3, python3-gi, gir1.2-gtk-3.0 and gir1.2-vte-2.91 are installed. Disconnect the
guest network and exclude host drives, shared folders and credentials. Test
restoration from the powered-off snapshot before proceeding. A VM marker
alone cannot establish that a machine is safe to discard.

Provide the [pinned security-guardian 0.5.0 bundle](security-guardian.md) separately. workstation-installer uses
the installed reference first. In a guest with no installation it can
use `/opt/trial/security-guardian` on root-owned, read-only executable media. Keep
enrollment records and credentials off that media.

1. In the **guest's MATE Terminal**, run `/opt/trial/workstation-installer init` from the
   prepared kit or `./workstation-installer init --trial` for a development build.
   Expect **Make sure you have backed up your files** before consent. Review
   the plan and proposed changes. Press Enter at confirmation to cancel.
   The guest's sudo program handles any password prompt.
2. Watch the six stages of inspection, security-guardian checks, package preparation,
   installation, desktop activation and verification. workstation-installer compares
   security-guardian's report with the live kernel settings before package work.
   It preserves the vendor identity link, installs `trinity-workstation`
   and activates the GTK, icon and window themes for the current account.
   It compares the existing wallpaper settings and verifies package files,
   ownership and desktop state before reporting success.
3. Verify the current session immediately. Open **workstation-installer** or
   run `workstation-installer verify` inside MATE. Repeat verification with the original
   reviewed executable. A matching rerun should make no changes.
4. For recovery, power off and restore the whole snapshot, including the
   user's home. Removing the package alone can leave a diversion, the saved
   link and desktop settings. Stop on unexpected package or file changes.

The trial retains the Trisquel ID for compatibility, sets `VARIANT_ID=trinity`
and uses a Trinity display name. Trisquel continues to supply the kernel,
applications and package sources. Full system updates, developer tool
installation, Guix, system-kernel and hardware deployment are separate work. This is
an unsigned development trial with no claim of FSF endorsement.

## Compare the desktop

Use the [Neofetch profile](../tools/x200-neofetch.conf) in the same MATE
account before conversion and after signing in again. Review the config
first because Neofetch runs it as shell code. From the Trinity checkout
with the Trisquel build of Neofetch available, run

```sh
sh tools/x200-fetch.sh
```

The helper uses the checked Neofetch 7.1.0-4trisquel1 script in the
private lab when available. Elsewhere it uses the installed package.
It never installs packages or starts workstation-installer.

Compare the OS name and three theme settings. Expect the kernel and desktop
to stay the same on the control system. The profile omits the default
user and host title and limits the theme names it prints. A terminal
prompt or title bar can still identify a user. Review any capture privately
before sharing it. Use both workstation-installer verifiers and the preservation checks
to confirm the result.

The [Go viewer source](../tools/try-trinity/main.go) archives the earlier
offline desktop test with security-guardian. It references the private pilot9 guest
and its matching disc. The checkout contains no guest disks or credentials.
Run its two offline tests with
`go test tools/try-trinity/main.go tools/try-trinity/main_test.go`.

## Physical X200

The [hardware draft](https://github.com/freecomputation/workstation-installer/blob/main/X200.md)
targets the laptop's installed Ecne MATE session. Run
`./workstation-installer plan --x200 --plain` as the desktop user. This is also
the default plan on the reference X200. The plan checks the installed
security-guardian reference, runtime settings, release and recovery evidence.
Stop at any HOLD. The guest trial cannot authorize a physical installation.

`GOMAXPROCS=1 make candidate` builds an unsigned candidate for review.
The maintainer must independently authenticate the release and signing
key. The owner must test an offline backup, rescue boot, console and restore
on a separate target using the [recovery guide](https://github.com/freecomputation/workstation-installer/blob/main/RECOVERY.md).
The local approval records that drill for the exact release. workstation-installer
cannot perform or independently verify the drill.

## Source recovery

Retrieve the Trinity draft separately with
`git clone https://github.com/freecomputation/trinity.git trinity-source`.
Compare both revisions with the [coordination record](https://github.com/freecomputation/trinity/issues/1).
Use `make package stage` in a clean Trinity checkout. Keep machine-specific
state, keys and backups out of Git. Source recovery cannot recover personal
files, an encrypted volume, a lost passphrase or a bootloader. Before any
future hardware deployment, test an independent offline backup, a working
local console and bootable rescue media.
