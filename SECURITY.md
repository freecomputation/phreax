# Security and recovery

Trinity 0.1 is an experimental source preview. Test builds as an ordinary user. For installer and enforcement experiments use a disposable VM with no host disks, credential forwarding or personal folders attached. Take a known-good guest snapshot and exercise restoration before policy changes.

## Sensitive information

This repository and its issues are public. Share only reviewed source, synthetic fixtures and sanitized results. Exclude chat transcripts, terminal photos, tokens, SSH material, signing secrets, shell history, browser data, usernames, serial numbers, machine IDs, network identifiers, attached-device inventories, host baselines and unfiltered journals. Ignore rules are a convenience. Check the entire staged diff. Avoid uploading private files even to a draft PR.

If sensitive material is exposed, stop sharing it, revoke affected credentials using a trusted environment and notify the maintainer privately. Removing a file in a later commit cannot retract public copies. Use GitHub private reporting if available for a security-sensitive defect. Otherwise establish a private channel with the maintainer before sharing details. Use the public tracker for sanitized coordination only.

## Changes and recovery

The P0 build creates a local development package and runs isolated tests. To abandon it, retain any needed source changes and discard the generated package. No host policy rollback is required for building. Do not install unsigned previews on a daily system. Use a clean guest to test package installation, removal, residual configuration and the effect on updates. A guest snapshot is the recovery point if package removal fails. Never erase unrelated APT settings.

Before any future hardware deployment, establish a tested offline backup, rescue medium, working local console and recovery instructions for the exact release. Keep a trusted copy of the previous release and all machine-specific records private. Require an explicit target and confirmation before disk replacement. Never make a distributed image from an encrypted personal installation.

The target includes hostile networks and untrusted workloads. The project cannot guarantee prevention against compromised firmware, unavailable microcode, physical access, stolen secrets or an adversary already controlling the kernel. Report these limits honestly.
