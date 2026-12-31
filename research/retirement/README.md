# The retiring service

*The Living System* / Study 02 · Free Computation

A Linux client kept a single input descriptor open after unlinking its
file. It obtained 1,001 successive replies from 1,001 distinct service
processes. Each old service exited and the client waited for it before the
next service started. The replacement inherited no input descriptor.
Only the client kept that file open throughout the trial.

The guest runs OpenRISC Linux 5.8.0+ under Jor1k. Its file server uses
memory, and the controller supplies no host disk or network forwarding.
A small init fixture mounts guest proc and tmpfs before switching to
UID 1000. The controller accepts a clean exit only with zero Ethernet
frames. Every identifier in the transcripts belongs to this synthetic
guest fixture. No workstation identifiers or real application data enter
the logs.

## Check without booting a guest

Use Node.js 20 or later from the repository root. No packages are needed.

```sh
node research/retirement/lab.js check
node research/retirement/test.js
```

The first command reconstructs every expected reply and digest from
the trial definitions and the recorded process lifetimes. The second
also rejects sixteen deliberate changes, including a replaced client,
a rewind, a missing reap, a repeated effect and a fabricated digest.
The evidence includes the observer's raw serial events for all seven
boots, the original schedule and the derived [statistics](results.json).
The checks establish internal consistency. A new run is needed to test
the execution independently.

## Reproduce with an emulator

Use a disposable, unprivileged, offline environment for execution.
Review the pinned third-party code and guest binaries first. A JavaScript
context is no substitute for process isolation. The archived kernels and
tools serve only as laboratory fixtures. The distribution, kernel study
and Trinity backend do not depend on them.

Prepare local source trees using the two upstream revisions in
[assets.json](assets.json). These commands fetch files into a new
temporary directory. For an already populated directory, set `assets`
to its path and omit this step.

```sh
assets=$(mktemp -d)
git clone --filter=blob:none --no-checkout https://github.com/s-macke/jor1k "$assets/jor1k"
git -C "$assets/jor1k" checkout --detach 3c7103badda04aa899df779a258b7f2c22f04b95
git clone --filter=blob:none --no-checkout https://github.com/s-macke/jor1k-sysroot "$assets/jor1k-sysroot"
git -C "$assets/jor1k-sysroot" checkout --detach 4c4219592a7ea3c9c8510ec00801c24c01f25cc0
```

The launcher reads only the three named inputs and checks their lengths
and SHA-256 digests. The following commands can run disconnected.
Send fresh output to a separate directory. A long trial can take minutes.

```sh
out=$(mktemp -d)
for plan in cycle-1 cycle-2 cycle-3 cycle-4 cycle-5 recovery streak
do
    node research/retirement/lab.js run "$plan" "$assets" > "$out/$plan.json" || break
done
```

Each invocation checks its own recording before writing it. Progress
and the summary go to standard error. Compare logical outcomes. Guest
PIDs, time, CPU accounting and the PID-bearing log digests can vary.
The archived runs used a V8 harness driving [machine.js](machine.js)
with an in-memory file reader and a millisecond wall clock.
[lab.js](lab.js) provides a Node adapter with a monotonic clock.
The original environment could exercise the guest and checker directly
but could not launch a native Node CLI or the host packaging suite.

## Results

Seven boots yielded 42 trials, 2,313 checked replies, 1,104 reaped
services and 26 deliberately failed workers. All final effect digests
matched. The five short cycles rotated condition order. The table reports
the complete set of observer gaps between replies 24 and 25, in ms.
The injected exits in these cycles happen **at request 26**.

| Condition | Cycle 1 | Cycle 2 | Cycle 3 | Cycle 4 | Cycle 5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Same process | 47 | 51 | 52 | 61 | 41 |
| New process, A to A | 142 | 205 | 152 | 187 | 151 |
| New process, A to B | 150 | 156 | 156 | 173 | 141 |
| A to B, later exit before append | 153 | 158 | 165 | 208 | 151 |
| A to B, later exit after append | 160 | 159 | 148 | 196 | 150 |

The recovery sweep also placed each exit on both sides of each append
from 25 through 32. Both injected exits used status 73. The client
reissued the same request. The surviving tmpfs log distinguished a
missing append from a lost acknowledgement. Its digest includes the
original writer, which catches an erroneous second write by the successor.

The 1,000-replacement streak took 158,147 ms from first to last reply.
The median gap was 140 ms, the 99th percentile 375 ms and the maximum
561 ms. The client kept nine observed descriptors and sampled resident
memory ranged from 70 to 72 guest pages. The unlinked input offset
finished at 3,898 bytes. Sparse samples cannot rule out leaks.
Timings include emulation and observer scheduling.

## What survived

The continuing shell client, open input, boot and tmpfs survived.
A and B implement different arithmetic recurrences in one script.
Their process identities changed. Only one request was outstanding.
The fault model includes a completed append or no append and excludes
torn writes, power loss, arbitrary I/O, competing writers, lost tmpfs,
kernel replacement and malicious inputs. No host service was installed
or restarted. End the emulator to discard all guest state.
