# system-kernel · GNU Linux-libre study and recovery

[The independent kernel project](https://github.com/freecomputation/system-kernel)
owns source research and experiments. GNU Linux-libre is the source control.
The first deliberate source or effective configuration divergence starts
**system-kernel v0.1**. Record the exact parent release and digest independently of
the system-kernel version. A rebuild timestamp or repository name does not establish
a divergence.

Trisquel's packaged Linux-libre is the Ecne compatibility and recovery
reference. Its [pinned inputs](../kernel/system-kernel.lock) are checked with
`./master-controller check`. The existing K0 job and its historical file
names remain compatible. Never replace a running job's inputs.

Run `./trinityctl kernel --json` for the pinned study state. Compare a
sibling checkout with `./master-controller check --kernel ../system-kernel`.
In the independent project, `./system-kernel audit DEPOT --json` checks
two source inputs and 191 package files. The [study guide](https://github.com/freecomputation/system-kernel/blob/main/docs/study.md)
covers the offline source and configuration comparison. A matching
release string cannot verify a running binary. The upstream archive
still needs independent verification.

Substantial kernel customization is a project goal. This is an engineering plan. No custom kernel is shipped in this revision. Start alongside P1 with isolated measurement work. Keep a supported Trisquel kernel available for comparison and recovery.

## K0 · Establish the control build — Terra

- Record the supported Trisquel release, target architecture and exact kernel package version. Resolve the matching verified source, distribution patches, GNU Linux-libre cleaning process, configuration, compiler, packaging tools and build dependencies. Distinguish a distro build from upstream GNU Linux-libre. Record source origin, authenticated metadata and digests. Missing provenance blocks the build.
- Maintain a versioned recipe and sanitized metadata in the kernel project. Keep large source trees, object files, signing keys and host inventories outside Git. Pin dependencies. Review downloaded build scripts before executing them. Use an unprivileged isolated builder with separate source and output directories. Avoid exhausting the X200's memory, disk or battery.
- Rebuild the unchanged baseline first. Use the target release's packaging process. Produce installable packages for a disposable guest, matching modules and headers, an exact config and a build manifest. Record repeatability and investigate differences. Do not run host install targets or write to /boot, /lib/modules or firmware.
- Establish a baseline using the same workload and environment for each comparison. Record cold boot time to login, idle resident memory, CPU load, application start time, suspend/resume results and power use where measurable. Repeat trials at least three times. Report median and range with hardware, power state and tool versions. Keep guest and real-machine numbers separate.

## K1 · Configuration and packaging — Terra and Sol

Start with the supported distribution configuration. Keep a minimal reviewed configuration delta per feature. Run olddefconfig in an isolated output tree and inspect the resulting diff, including dependencies and newly introduced symbols. Do not trim a general-purpose kernel solely from currently loaded drivers. Retain a generic recovery option and avoid CPU instructions unsupported by the X200.

Preserve early boot storage, encrypted root and resume paths, loopback and live media support, graphics, Wi-Fi, Ethernet, USB input and storage, audio, thermal management, power states and accessibility. Validate AppArmor, seccomp, namespaces, nftables, audit and security-guardian dependencies. Do not treat a configuration symbol as proof of runtime enforcement.

Sol handles distribution packaging, ABI or dependency conflicts and nontrivial build failures. Use distinct package names and version identifiers so candidate modules never replace the fallback. Verify package transactions, initramfs contents, module loading and removal in a disposable guest. Follow the escalation guide for decisions affecting security or boot design.

## K2 · Source changes and security review — Astra

Before modifying kernel internals, provide one hypothesis per patch series. State the problem, intended improvement, affected subsystems, trust assumptions, maintenance cost, expected metrics, regression tests and revert path. Ask Astra for a bounded design review before implementation and independent review before integration. Terra may prepare reproductions, fixtures and measurement scripts while awaiting a separate assignment.

Prioritize measurable improvements to desktop latency, memory pressure, suspend reliability, power management and defensive isolation. Prefer maintained upstream fixes where applicable. Keep source changes separate from configuration and packaging changes. Record upstream origin, rationale and removal conditions for every local patch. Reject performance gains obtained by silently disabling security checks, processor mitigations or free-software requirements.

## K3 · Qualification and maintenance

1. Build the control and candidate on comparable toolchains. Inspect warnings, package differences, firmware dependencies, configuration and patch provenance. Run suitable kernel selftests and subsystem tests in isolated guests. Report pass, fail, skip and missing coverage separately.
2. Boot a disposable BIOS guest with both control and candidate installed. Test module compatibility, encrypted test volumes, ordinary workloads and [the X200 matrix](x200.md). Exercise rollback to the control kernel and removal of the candidate in the guest.
3. Obtain maintainer authorization for a named hardware trial. Verify offline backups, rescue media and the working fallback. Keep the candidate non-default for the first boot. Verify the fallback can boot before considering promotion. No firmware change is part of this work.
4. Compare repeated measurements and remaining security findings. Document any hardware limitation, including unavailable CPU mitigations. Block promotion on data loss, failed rollback, broken essential hardware, lost protections or unexplained regressions.
5. Track upstream security fixes against each supported branch. Rebase and retest the patch series, publish corresponding source and build instructions, and retire patches superseded upstream. If maintenance falls behind, prefer the supported distribution kernel pending review.

References include [Trisquel build process](https://trisquel.info/en/wiki/how-trisquel-made), [GNU Linux-libre](https://www.fsfla.org/ikiwiki/selibre/linux-libre/), [kernel build notes](https://docs.kernel.org/admin-guide/quickly-build-trimmed-linux.html) and [kernel selftests](https://docs.kernel.org/dev-tools/kselftest.html).
