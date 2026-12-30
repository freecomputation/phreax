# guest-launcher · one host, independent workers

system-kernel is the intended host. Its Linux memory manager, scheduler and KVM
subsystem control execution. A regular user's local guest-launcher process asks
QEMU to launch workers. KVM is preferred when accessible. Software emulation
is the slower fallback. No nested virtualization is required. The first two
worker types also run under the supported Trisquel host for control tests.

| Worker | Payload | Assigned RAM |
| --- | --- | ---: |
| linux | Supported Trisquel Linux-libre and BusyBox | 256 MiB |
| hurd | GNU Mach, Hurd servers, Bash and GNU Coreutils | 768 MiB |
| system-kernel | A separately built system-kernel candidate with a fresh initramfs | 384 MiB |

A worker is a narrow computing environment. The host has the full desktop and
GNU development tools. There is no general guest shell or network protocol.
Each instance owns a separate virtual CPU and private memory. The Linux
workers have no disks. Hurd uses a read-only boot disc and a temporary disk
overlay. Its minimal runtime has no APT sources, user services or persistent
writable store. Stop and rotation discard transient state.

## Use

On an image with the worker payloads, run `./guest-launcher status` and
`./guest-launcher demo` as a regular user. For interactive work run `./guest-launcher console`.

```text
start linux-worker linux
start hurd-worker hurd
compare linux-worker hurd-worker Test both implementations
relay linux-worker hurd-worker Thy word is a lamp unto my feet
relay hurd-worker linux-worker Verify the return path
copy linux-worker spare-worker
list
rotate spare-worker hurd
run spare-worker words Measure this sentence
stop spare-worker
quit
```

`copy` boots the same type from immutable inputs. It never clones memory,
keys, identity or running state. `rotate` checks the replacement's identity
and computes a known answer before switching the name. Already admitted
requests drain on the old worker. New requests go to the replacement.
If the new worker cannot boot, the original stays selected. A timeout or
invalid reply shuts down the affected worker. Rotate or stop it explicitly.
The desktop kernel does not change.

Jobs accept 1 through 96 bytes. The console uses UTF-8. Uppercase conversion
uses the ASCII alphabet and word counting uses ASCII whitespace. `compare`
runs the same SHA-256 operation on two workers and checks the result locally.
`relay` asks the first worker to uppercase input, verifies it, then sends
those bytes to the second worker for a digest and checks that reply too.
The small jobs exercise interoperability. They do not imply a speedup.
Never give this preview secrets or a general application workload.

Admission reserves at least 768 MiB or one fifth of physical RAM for the
desktop, whichever is larger, and budgets 128 MiB per worker for overhead.
The check includes both workers during rotation. Each console has its own
budget and checks current available memory. This is an estimate, not a
system-wide guarantee. The machine can still experience memory pressure.

## Trust and limits

Only fixed commands cross local serial pipes. The guest parser never runs
supplied code. Boot logs, input, output and deadlines are bounded. The
launcher requests the QEMU sandbox and gives guests no host directory,
network adapter, monitor socket or physical device. Linux and Hurd run
different code but share the host, hardware and operator. Agreement cannot
attest to a compromised host. KVM, QEMU, each guest kernel and its parsers
remain in the attack surface.

The installed manifest checks for changed bytes in a root-owned store. It
cannot authenticate a replacement manifest from a hostile administrator.
Keep source review, distribution signature checks and installation trust
separate. There is no downloaded live patch or remote execution service.
