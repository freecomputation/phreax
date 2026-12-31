# Engineering plan · Trinity

Build a local backend that keeps Trisquel's desktop intact on modest
hardware. First test the [standalone runtime](architecture.md#run-without-the-desktop)
with and without a desktop session. Verify the same decisions from the same
input, one writer per user, a bounded history and no changes to the host
identity, appearance, boot path or package sources. Additional distributions
require their own observer and update tests. The kernel, diagnostic profile,
image and conversion milestones below are independent research tracks.

Design for a hostile network, untrusted documents, compromised applications, removable media, package tampering, loss of a laptop and persistence across boots. Assume the operator already has legitimate local access. Document residual risks. Milestone numbers define acceptance criteria, not completion dates.

## Live system conversion

The [37 research objectives](../research/README.md#research-objectives) and
[Ship of Theseus protocol](../research/manuscript.md#the-ship-of-theseus-experiment)
define the long-term research program. Evaluate the original computation's
lineage, behavior, state and progress separately. Treat old guest results
as evidence only for the workloads and layers observed.

The first bounded step is a handoff between two disposable decision workers.
Run `make research`, `make book` and then `make handoff` under an ordinary
Linux account. Recover both model records from the book and compare them.
Collect the timing evidence and negative controls before a service experiment.
The planned King supervisor is an open research objective. The GNU Linux-libre
control remains a separate study.

## Kernel development

The [GNU Linux-libre plan](kernel.md) runs alongside these milestones. K0 establishes the control, K1 covers configuration and packaging, K2 governs source changes and K3 qualifies deployment. An experimental kernel must pass K3 before promotion. Keep the supported distribution kernel as a fallback. Apply [model escalation rules](escalation.md) at each decision.

## P0 · Source preview

Run `make package` and inspect the package with `dpkg-deb --contents build/*.deb`. Expect the diagnostic executable, APT configuration fragment and license. The builder also creates Debian control and conffiles metadata. No maintainer script should run during installation. Keep apt-config tests isolated from host configuration. The initial builder uses fixed timestamps. Compare bytes on identical toolchains before claiming repeatability.

## P1 · Inspectable staging

Add `make stage` after the package checks. Produce `build/stage/root/` and `build/stage/manifest.json` from the local build. Reject missing inputs and unexpected package names. Never process untrusted packages with root privileges.

- Validate archive entries before writing. Only admit expected directories and regular files. Reject absolute paths, parent traversal, duplicate entries, symlinks, hardlinks, devices, sockets, FIFOs, set-ID and unexpected write permissions. Limit total bytes and file count. Include tests that leave an outside sentinel unchanged.
- Only allow the three P0 payload paths. Require mode 0755 for the executable and 0644 for configuration and license. Verify intended package ownership using archive metadata. Staging remains owned by the developer.
- Use a fresh private temporary directory under a validated output parent. Never follow a pre-existing symlink or delete an arbitrary output tree. Preserve the last good result on failure. Define safe repeat behavior.
- Serialize a versioned manifest sorted by normalized relative path. Include SHA-256, size and octal mode for each file. Exclude host paths, account names and clock time. Place it outside the staged root. Write tests for tampering, unexpected personal files and two independent builds.

Done when the negative fixtures pass, a repeated build is identical on the same toolchain and a fresh clone can reproduce the instructions.

## P2 · security-guardian integration

Follow [the integration contract](security-guardian.md). Test missing, matching and mismatched bundles offline. Stage enrollment instructions in a separate reviewed change. Extend the payload allowlist deliberately if adding files. Require zero pre-enrolled identities and no use of a logged-in builder as the target user.

## P3 · Clean Trisquel build

1. Confirm upstream release support and amd64 compatibility. Review [Trisquel makeiso](https://gitlab.trisquel.org/trisquel/makeiso) and [package helpers](https://gitlab.trisquel.org/trisquel/package-helpers). Pin a reviewed commit and record the exact dependencies, archive signing fingerprints, dates and package versions. Verify signatures against independently trusted keys. Do not mix Ubuntu repositories into a live Trisquel installation.
2. Use a disposable build VM with enough disk and RAM. Build and boot an unchanged upstream control first. Record resource usage. A larger build host is acceptable. The X200 remains the compatibility target.
3. Apply the tested package and branding through an explicit build step in the target root. Retain source, licensing, package provenance and update compatibility. Avoid overwriting upstream-owned files silently. Never copy the daily laptop filesystem.
4. Audit both the live medium and installed filesystem for credentials, host-specific data, copied random seeds, package sources and release markers. Exclude AI clients and machine-specific state. Compare against the control build.
5. Boot the ISO under legacy BIOS in a disposable guest without shared disks. Verify the installer, login, updates and recovery. Test two independent installations for unique identities. A boot menu alone is insufficient evidence.

## P4 · Defense and usability

- Offer fresh disk encryption at install and review swap, resume and lost-device recovery. Never clone an encrypted container across machines.
- Exercise security-guardian and distribution kernel settings together. Test restart and recovery after a conflicting policy. Never silence a warning simply to reduce its count.
- Preserve browser sandboxing. Prototype AppArmor policy in a guest, test normal workflows, assess denials and document rollback before enforcement. Never force all profiles into enforce mode.
- Keep networking usable. Test the optional inbound filter, name resolution, service discovery, VPN and file sharing. Document the effect of the chosen profile on each. Keep USB enrollment per machine and preserve keyboard recovery.
- Run [the X200 matrix](x200.md) after guest tests. Record cold boot, suspend, idle memory, CPU, disk activity, battery and responsiveness against a comparable upstream installation. Do not claim performance gains without measurements.

## P5 · Release and maintenance

Retain Trisquel security updates and keep any independent package set narrow. Define owners and response capacity before shipping a separate archive. For each advisory track upstream fix, affected Trinity versions, rebuild, regression results and publication time. Test signed updates, expiry, interrupted transactions, rollback and recovery media.

Publish build inputs, corresponding sources, manifests, checksums, detached signatures, public key verification instructions, release notes and known limitations. Keep private signing material outside development sessions. Review [GNU distribution guidelines](https://www.gnu.org/distros/free-system-distribution-guidelines.html). Never imply endorsement or declare an experimental build suitable for high-risk use. No release until a fresh install and a recovery drill succeed.
