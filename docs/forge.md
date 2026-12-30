# Local preparation jobs

The primary development path is now an in-place transition from an installed
Trisquel system. These independent, optional image-builder jobs prepare a comparison
desktop and the unchanged K0 kernel. Neither job installs anything on your
computer or converts it to Trinity. You can close chat and use an ordinary
terminal. No model, API key, service or scheduler is involved.

From this checkout on the build laptop, run

```sh
./image-builder status
./image-builder run
```

Use `run live` for the Ecne desktop alone or `run kernel` for K0 alone.
The K0 job uses `build/lab/vm/kernel.img`. Keep any older private images
and job records intact. Resume them only with their matching source revision.
A fresh build starts from the unchanged control. A running job is followed. A completed
job is skipped. New jobs run one at a time. Keep the terminal open while
building. You can check status separately. Progress marks count log lines
or package events, so they do not predict time remaining.

## On another machine

Use a trusted amd64 Trisquel 12 Ecne checkout with regular-user KVM access,
the Trisquel archive keyring, Python 3, GNU Make, dpkg, APT, curl, GnuPG
verification tools, cpio, e2fsprogs and xorriso. Use an installed
`qemu-system-x86_64` or the pinned Ecne fallback with compatible host
libraries. Use a private checkout on a single local filesystem with hard
links. Keep AC power, cooling and storage available throughout the build.
The working files are sparse. The maximum workspace sizes are 48 GiB for
the desktop and 128 GiB for K0, plus temporary inputs and scratch space.
Allow for growth and other workloads. VM allocations are 1536 and 1792 MiB.

```sh
make package
./image-builder fetch
./image-builder verify
./image-builder run
```

Only `fetch` needs the network. See [the input record](inputs.md) before
downloading. If an archive has retired a pinned file, stop for review.
A restricted `fetch kernel` needs a system QEMU installation. The full
download includes all the packages for the fallback. The run verifies
the inputs again and creates disposable, networkless guests. Never execute
the guest scripts on the host. No host directories or physical disks are
passed through. A completed desktop is an updated root in a VM, not an ISO.
A completed K0 job still needs package review and guest boot tests.

## Recovery

Keep the checkout and all of `build/lab/vm` together. Serial logs, disks and
job records are private. The workspace file, inode, input set, size and
owner must match. A job record prevents accidental mix-ups, not tampering by
someone with your account. Keep other writers out of the checkout. The
runner checks the Linux file locks held by QEMU and serial completion markers.
Never substitute an image, create your own job marker or attach a running
disk elsewhere. Never delete a checkpoint to retry.

On unexpected interruption, check the private log and use the same run
command to resume the saved disk. The guest retains its extracted root,
completed tool installation and build checkpoints. A kernel object that was
in flight may need rebuilding. A guest-reported failure or a changed disk
stops the run. Diagnose the issue in isolation. For a new attempt use a
separate checkout and keep the old workspace. There is no host rollback
step. A prepared filesystem is development material and may contain temporary
guest identities. Never distribute these disks.
