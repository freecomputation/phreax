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

A HOLD lists the commands for missing prerequisites. Run only the ones
you need. Only package installation uses sudo. The check itself neither
installs packages nor downloads sources. A fresh host may need

```sh
sudo apt update
sudo apt install qemu-system-x86 qemu-system-gui golang-go curl gpgv trisquel-keyring
```

For the **first guest boot**, QEMU, KVM, a display, gpgv and the Trisquel
keyring are enough with a cached ISO and signature. Add curl to fetch them.
Go and the two sibling repositories are for **building the trial kit**.
You can prepare those while installing Ecne. From inside the Trinity
checkout, clone each missing project only if its destination is absent.

```sh
git clone https://github.com/freecomputation/workstation-installer.git ../workstation-installer
git clone https://github.com/freecomputation/security-guardian.git ../security-guardian
go version
./master-controller check --installer ../workstation-installer
```

The compiler needs to be Go 1.22 or newer. Preserve existing checkouts
and lab disks. If the control exists, skip creation. Use a separate checkout
for a repeat.

## See what is running

During `./boot-lab install --fetch` the large ISO download uses curl's
transfer meter. It shows bytes, rate and an estimated time when the server
reports the size. HASH counts the bytes read to check the download. CACHE
counts the second pass over the stored image. A cached image skips the
download and the first pass. Neither counter proves the signature is valid.
Wait for the signer check and the QEMU window.

To inspect a run already in progress, open another terminal in this checkout.

```sh
./boot-lab status
./boot-lab status --watch
```

The first command takes one sample. The second samples every two seconds.
Ctrl+C in the status terminal stops only the observer. This works with older
downloads in this checkout. TEMP shows the temporary file and CACHE shows
the saved ISO. A file that stops growing for 15 seconds can be waiting on
the network or left over from an interruption. Check the original terminal
before taking action. Disk activity alone cannot confirm a guest boot.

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
system-coordinator status
dpkg --audit
```

Power off. Run each of these separately on the host and power off between
runs. The second check boots the preserved control with a temporary overlay.

| Host command | Required observation |
| --- | --- |
| `./boot-lab resume` | The converted guest boots through GRUB without the kit. Sign into MATE. Run `workstation-installer verify` and `system-coordinator status`. Open MATE Terminal and system-console. Confirm there is no desktop-hub window. Check the kernel, panel, themes, original wallpaper and test files. |
| `./boot-lab restore` | The original Ecne installation boots, the workstation package is absent, and the original appearance and test file checksums match. |

Record the three source revisions, kit digests, last verified stage and
first failure. Keep each observation pending until directly witnessed.
If interrupted, preserve the lab for investigation. Never repurpose
a modified trial disk as the control.

The [QEMU boot options](https://www.qemu.org/docs/master/system/invocation.html)
allow a single installation boot from CD followed by normal disk boot.
A partition table and signature are only preliminary checks. The guest
window is where the actual GRUB and MATE checks happen.
