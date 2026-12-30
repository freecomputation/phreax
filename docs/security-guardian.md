# security-guardian integration contract

[security-guardian](https://github.com/freecomputation/security-guardian) is an independent upstream project. Trinity checks a reference bundle and observes unit state. security-guardian manages its own installed files, monitoring policy and trusted references. The P0 package does not enroll an account or install services.

| Reference | Value |
| --- | --- |
| Upstream version | 0.5.0 |
| GitHub revision | [1d89f43e64b914f1805a9613a5c23706151638ac02d12b185d1bc5ee3eade6c3](https://github.com/freecomputation/security-guardian/commit/1d89f43e64b914f1805a9613a5c23706151638ac02d12b185d1bc5ee3eade6c3) |
| Expected bundle SHA-256 | `99cf3827da424e333154429d428c395e5dc62f7cd36f82975fe9536b6848da81` |
| Bundle size | 322629 bytes |
| Installed path | `/usr/local/lib/security-guardian/security-guardian` |
| Coordinator and desktop monitor | `security-guardian.service` and `security-guardian-home.service` |
| Maintenance timers | `security-guardian-privilege.timer` and `security-guardian-packages.timer` |

## Automatic checks in workstation-installer

The [Go installer](workstation-installer.md) checks the same bundle before conversion.
It compares security-guardian's read-only `harden --json` report with five kernel
settings covering address randomization, hard links, symlinks, regular
files and FIFOs. Missing or inconsistent evidence stops package work.
After activation, `workstation-installer verify` reads the live settings again.

On the X200 only the installed reference is eligible. Its coordinator
retains control of repairs. The read-only plan checks the bundle and
kernel values without running security-guardian. In an isolated guest with no installed
copy, workstation-installer can use a separate verified bundle on read-only media.
A partial installation blocks that fallback. Only the guest trial can
apply explicitly approved increases for this boot when the coordinator
is inactive. workstation-installer does not enroll users or change trusted references,
services, firewall rules or startup policy.

## Offline test procedure

Use a disposable copy of trusted sources at the reviewed revision. Confirm provenance and inspect changes before running a build. Preserve all existing work there. In the disposable copy run these commands as a regular user.

```sh
python3 -I contrib/bundle.py
sha256sum build/security-guardian
```

From the Trinity checkout, run `./trinityctl verify-security-guardian /path/to/build/security-guardian`.
The development pin is a reproducibility check. It does not authorize deployment.
This offline check reads a single regular file. OK requires the pinned size and
digest. CHECK means a difference or unsupported file type. UNKNOWN means
the file is missing or inaccessible. The command returns zero only on OK.
The installed check uses the same comparison at the installed path.

Compare with the pinned digest before executing the bundle. On a mismatch stop the integration step. Confirm the source revision, packaging method and toolchain. Never promote the observed hash automatically. Keep a test fixture for an absent binary and a different digest so tests work without downloads.

After a match, run `build/security-guardian --version` and `make check` in isolation. Review changes to upstream code, tests, service templates, dependencies and permissions before advancing the pin. Update the diagnostic constant, reference table and fixtures together.

## Fresh-machine enrollment design

1. Start with a verified installation, a local desktop account and a tested recovery path. Complete distribution updates before creating references. Never factory-copy /var/lib/security-guardian or user state.
2. From the local console review [upstream setup](https://github.com/freecomputation/security-guardian/blob/main/docs/service.md) and [firewall behavior](https://github.com/freecomputation/security-guardian/blob/main/docs/firewall.md). Use the matching reviewed source version. Preview setup before applying it. Let the owner choose between the workstation filter and an existing firewall. Warn about incoming SSH, sharing and discovery.
3. Enroll only after the target user exists. Never assume UID 1000. Do not store passwords, run from the live installer session, accept prompts automatically or enroll as the image builder. Do not repeat setup on an already enrolled machine.
4. Verify the unit sources, active states and actual firewall. Reboot and check again. Test application and network usability. Review any drift against expected package changes before approving individual reference updates.
5. For recovery, use the matching version's documented rollback in a disposable guest first. Keep previous references separately. Disabling the coordinator affects protection and requires an explicit recovery decision.

A matching bundle is one integrity signal. Active timers alone cannot show that scheduled tasks succeeded. A host with root compromise cannot attest to its own state.
