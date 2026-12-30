# GRUB to MATE conversion test

The test runs in a disposable amd64 QEMU guest. The host never runs the
installer. Boot the original Ecne installation through its own GRUB, convert
a private copy, boot it again without the kit and check the recovery copy.

**Current evidence** • The launch arguments and synthetic boot sectors
have fixture coverage. A real boot, conversion and recovery are pending.
A passing simulation or a closed QEMU window cannot certify those steps.

## Start with the host

Use sibling checkouts named `trinity`, `workstation-installer` and
`security-guardian`. Use an ordinary desktop user on an Ecne amd64 build
machine with KVM, QEMU with GTK, Python 3, Go 1.22 or newer, Make, coreutils,
dpkg, util-linux and xorriso. Allow 2 GiB of guest memory and room for the
3.65 GB ISO, two 24 GiB sparse images and temporary writes. Never commit the
private lab, credentials, user files or enrollment records.

```sh
cd trinity
./boot-lab check
```

A HOLD lists missing prerequisites before compilation. A new checkout
needs a control disk. If it exists, skip creation. Use a separate checkout
for a repeat. Nothing here selects a host drive, edits GRUB or installs
packages on the host.

## Create the control once

```sh
./boot-lab install --fetch
```

This optional download uses curl and the pinned ISO and signature only.
Omit `--fetch` if both are in `build/depot/`. Existing input hashes and
the Trisquel signing key are checked before a new image can be created.
Use a trusted host keyring and gpgv. No download occurs from the guest.

In the guest window install Ecne onto its one empty **virtual** disk.
Use only synthetic files and a separate test account. Use the standard
MATE desktop with the dependencies in the [trial guide](workstation-installer.md).
Power off after installation. The private `build/boot-lab/control.img`
will never be reused as a writable target by this tool.

```sh
./boot-lab baseline
```

This boots the control with temporary changes. Hold Shift during BIOS
startup if GRUB is hidden. Check the installed entry, Linux-libre, greeter,
MATE sign-in, wallpaper and test files. Record the kernel release and test
file checksums privately. Then power off. Stop if any check fails.

## Run the test

```sh
./boot-lab test
```

This command verifies the matching installer, runs native tests, builds
the installer and the independent security bundle, checks its exact pin,
makes a read-only kit and boots a fresh copy of the powered-off control.
QEMU has no network card, shared filesystem or direct kernel argument.
Boot through GRUB and sign in. In the **guest's MATE Terminal only**, mount
the test disc and start the trial.

```sh
sudo mkdir -p /opt/trial
sudo mount -t iso9660 -o ro,nosuid,nodev,exec /dev/sr0 /opt/trial
/opt/trial/workstation-installer init
```

Expect **Make sure you have backed up your files**. First cancel by
pressing Enter. Check the original identity and absence of the workstation
package. Repeat the last command and confirm only inside this disposable
guest. Stop on a HOLD. Review the six stage results and use both verifiers.

```sh
/opt/trial/workstation-installer verify
workstation-installer verify
system-console simulate all
desktop-terminal --check
dpkg --audit
```

Power off. Run each of these separately on the host and power off between
runs. The second check boots the preserved control with a temporary overlay.

| Host command | Required observation |
| --- | --- |
| `./boot-lab resume` | The converted guest boots through GRUB without the kit. Sign into MATE. Run `workstation-installer verify` and `system-coordinator status`. Open desktop-hub, desktop-terminal and system-console. Check the kernel, original wallpaper and test files. |
| `./boot-lab restore` | The original Ecne installation boots, the workstation package is absent, and the original appearance and test file checksums match. |

Record the three source revisions, kit digests, last verified stage and
first failure. Keep each observation pending until directly witnessed.
If interrupted, preserve the lab for investigation. Never repurpose
a modified trial disk as the control.

The [QEMU boot options](https://www.qemu.org/docs/master/system/invocation.html)
allow a single installation boot from CD followed by normal disk boot.
A partition table and signature are only preliminary checks. The guest
window is where the actual GRUB and MATE checks happen.
