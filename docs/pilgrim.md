# Pilgrim · Trinity GNU/Linux in place

[Pilgrim](https://github.com/freecomputation/pilgrim/pull/1) is the Go installer
for a Trinity workstation trial on an existing Trisquel 12 Ecne amd64 MATE
desktop. The first trial runs inside a **disposable, offline QEMU or KVM guest**.
It uses a local, unsigned package. Recovery requires a complete guest snapshot.

## Build and rehearse

Choose a new directory. Compare the source revision with the
[tested trial checkpoint](https://github.com/freecomputation/pilgrim/commit/9b844dca9ee991476c042355ee9693b1c108a7d11b59540c47f71b6cf02c335e)
and any later changes in the draft before running the code.

```sh
git clone --branch x200/pilgrim-go https://github.com/freecomputation/pilgrim.git pilgrim-source
cd pilgrim-source
git rev-parse HEAD
```

Use an ordinary GNU/Linux account with Go 1.22 or later, Make, coreutils,
dpkg and util-linux. The Go build and tests work offline.

```sh
GOMAXPROCS=1 make check build
./build/pilgrim plan
./build/pilgrim preview
```

Both commands after the build are read-only. The full-screen rehearsal follows
Psalm 119:105 (KJV) from sunrise to the drawing of the Trinity seal. Maximize
a UTF-8 terminal. Press Enter to skip, add `--still` for a static panel, or
use `--plain` for ASCII. Set `TRINITY_REDUCE_MOTION=1` to disable animation.
The portable renderer uses terminal cells. A direct Kitty session can use
pixel graphics. The older Python commands in the Trinity tree remain as a
backup and do not run the Go installer.

## Read the plan

A HOLD blocks the trial and makes the plan return 1. WARN requests attention,
including missing evidence. NOTE gives context. A passing plan does not
qualify hardware for deployment. The checks cover Ecne and amd64, live boot
indicators, desktop dependencies, the package database, space, memory,
power, thermal readings and access to KVM. They exclude peripheral batteries.
Without external power, a detected battery at or below 20% or with an
unreadable charge blocks the trial. Pilgrim also stops at a reported thermal
limit or below 128 MiB of available RAM.
Each of `/usr`, `/var` and `/tmp` needs 128 MiB
and at least 128 free file entries where reported.

Visible LUKS layers under root and home provide partial evidence. Swap, boot
files, backup protection and recovery keys require separate checks. Pilgrim
does not format or encrypt volumes, upload a report or require AI credentials.

## Convert a disposable guest

Follow the [acceptance and recovery checks](https://github.com/freecomputation/pilgrim/blob/9b844dca9ee991476c042355ee9693b1c108a7d11b59540c47f71b6cf02c335e/TRIAL.md).
Use synthetic files and an ordinary desktop administrator. Disconnect the
guest network and exclude host drives, shared folders and credentials. Test
restoration from the powered-off snapshot before proceeding. A VM marker
alone cannot establish that a machine is safe to discard.

Provide the [pinned Noqed 0.5.0 bundle](noqed.md) separately. Pilgrim uses
the installed reference first. In a guest with no installation it can
use `/opt/trial/noqed` on root-owned, read-only executable media. Keep
enrollment records and credentials off that media.

1. Run `./build/pilgrim init --trial` in the **guest's MATE Terminal**. Review
   the plan and proposed changes. Press Enter at confirmation to cancel.
   The guest's sudo program handles any password prompt.
2. Watch the six stages of inspection, Noqed checks, package preparation,
   installation, desktop activation and verification. Pilgrim compares
   Noqed's report with the live kernel settings before package work.
   It preserves the vendor identity link, installs `trinity-workstation`
   and activates the GTK, icon and window themes for the current account.
   It compares the existing wallpaper settings and verifies package files,
   ownership and desktop state before the film and completion message.
3. Save any guest work and restart when ready. Open **Trinity Workbench** or
   run `pilgrim verify` inside MATE. Repeat verification with the original
   reviewed executable. A matching rerun should make no changes.
4. For recovery, power off and restore the whole snapshot, including the
   user's home. Removing the package alone can leave a diversion, the saved
   link and desktop settings. Stop on unexpected package or file changes.

The trial retains the Trisquel ID for compatibility, sets `VARIANT_ID=trinity`
and uses a Trinity display name. Trisquel continues to supply the kernel,
applications and package sources. Full system updates, developer tool
installation, Guix, King and hardware deployment are separate work. This is
an unsigned development trial with no claim of FSF endorsement.

## Physical X200

The [hardware draft](https://github.com/freecomputation/pilgrim/blob/9b844dca9ee991476c042355ee9693b1c108a7d11b59540c47f71b6cf02c335e/X200.md)
targets the laptop's installed Ecne MATE session. Run
`./build/pilgrim plan --x200 --plain` as the desktop user. This is also
the default plan on the reference X200. The plan checks the installed
Noqed reference, runtime settings, release and recovery evidence.
Stop at any HOLD. The guest trial cannot authorize a physical installation.

`GOMAXPROCS=1 make candidate` builds an unsigned candidate for review.
The maintainer must independently authenticate the release and signing
key. The owner must test an offline backup, rescue boot, console and restore
on a separate target using the [recovery guide](https://github.com/freecomputation/pilgrim/blob/9b844dca9ee991476c042355ee9693b1c108a7d11b59540c47f71b6cf02c335e/RECOVERY.md).
The local approval records that drill for the exact release. Pilgrim
cannot perform or independently verify the drill.

## Source recovery

Retrieve the Trinity draft separately with
`git clone --branch x200/p3-ecne https://github.com/freecomputation/trinity.git trinity-source`.
Compare both revisions with the [coordination record](https://github.com/freecomputation/trinity/issues/1).
Use `make package stage` in a clean Trinity checkout. Keep machine-specific
state, keys and backups out of Git. Source recovery cannot recover personal
files, an encrypted volume, a lost passphrase or a bootloader. Before any
future hardware deployment, test an independent offline backup, a working
local console and bootable rescue media.
