# When to pause and switch models

This is the Trinity maintainer's workflow for conserving usage while checking difficult changes. These are project recommendations. The CLI does not enforce this document. A model switch does not grant additional privileges.

## Decide before starting, before changing scope and after failures

Use the first matching case. Prefer one well-scoped question over passing the entire project to a more expensive model.

1. **Operator action required.** Stop before live installation, privileged host changes, partitioning, boot selection, firmware work, changing trusted baselines, signing or release. Identify the exact operation, target, risk and rollback. Obtain explicit authority for that operation if it has not already been given. Missing credentials, permissions, network, space, tests, machine access or verified source are prerequisites. Name the missing prerequisite and stop only that dependency. A different model cannot supply it. Never ask for a private key or password in chat.
2. **GPT-6.3 Astra** (`gpt-6.3-astra`). Go directly here for decisions that establish or weaken trust boundaries, memory safety, access control, kernel internals, concurrency, boot integrity, key handling, update trust, installer storage semantics or release security. Pause *before* implementing a new security policy or accepting a risky exception. Also request Astra when Sol has reproduced a deep design failure and cannot explain or bound it after one focused investigation. Ask for a specific design or review, threat assumptions, required tests and rollback. Do not spend time cycling through Sol first for these decisions.
3. **GPT-6.2 Sol** (`gpt-6.2-sol`). Request this for ambiguous cross-component behavior, unresolved dependency or packaging conflicts, complex build logic, nontrivial installer wiring or persistent failures whose solution is unclear. For routine work, reproduce the failure and try at most two distinct evidence-based fixes for the same cause. If neither resolves it, or the next move is guesswork, stop and ask Sol. Never retry identical commands without new evidence. An obvious missing tool is an environment problem.
4. **GPT-6.1 Terra** (`gpt-6.1-terra`). Continue independently on bounded changes with clear requirements, established designs and observable tests. Examples include documentation, deterministic manifests, ordinary packaging, fixtures, building an unchanged kernel, measuring resource use and running reviewed tests in disposable guests. Preserve the current work. Do not ask for a model switch simply because a job is long.

Use default effort initially. Ask for High, if offered, when sustained reasoning is warranted. Avoid parallel model calls, long repeated transcripts, continuous monitoring and unattended retries. Do not invent quota figures. The operator can check remaining limits with `/status`. If the operator states a budget or a limit is shown, preserve a handoff before starting work that cannot fit.

## What stopping means

Pause the affected work immediately. Do not continue writing the risky change, promote a draft, merge, deploy, relax policy or modify tests to hide a failure. Preserve unrelated edits and stop at a recoverable point. If safe, run a minimal reproducer and capture the relevant diff summary. Never discard work to make a clean handoff.

**Tell the operator in the active Codex terminal immediately.** End the turn after the checkpoint and notice. A GitHub comment alone does not notify the operator in this session. Do not switch models, launch a second paid agent or buy credits automatically. If the model cannot be selected, leave the task paused and offer an independent low-risk task.

Use this exact structure, completing every field. Name just one model. For a non-model blocker use OPERATOR ACTION REQUIRED and replace the model line with the missing prerequisite.

```text
PHREAX PAUSED — <milestone and task>
Switch to <model name> (<model ID>) using /model. Suggested effort <level>.
Reason: <decision or failed check, risk, and why this model>
Checkpoint: <branch, base SHA, changed paths, uncommitted work>
Evidence: <smallest reproduction, expected and actual results, attempts>
Unchanged: <host, protected state and other untouched boundaries>
Next prompt: <self-contained question and first verification command>
Return to Terra when: <testable conditions>
```

If interrupted or switching sessions, keep a local checkpoint in ignored `private/` when writable. Share only a sanitized summary through the existing coordination workflow if authorized. Never upload logs, private identifiers, credentials, raw machine inventories or conversation history. Do not commit incomplete work merely to change models.

## Higher-model instructions

The operator selects the requested model with `/model`, confirms with `/status` and submits the next prompt. With a new session, open the same checkout and read the checkpoint and actual diff first. Do not assume a model switch transferred state. Check the assignment against current instructions.

Resolve the named decision only. Reproduce when safe, identify the cause, bound the change and add or identify regression tests. A proposed design must define what must remain true and how to revert. If evidence is unavailable, say what is missing. Do not bounce between models or approve your own unverified security assumptions. If independent review is required, keep the PR pending for another reviewer.

When the decision is resolved, say **RETURN TO TERRA**, summarize the accepted design or tested fix, list outstanding checks and give the next command. The operator switches back using `/model`. Resume ordinary implementation only within that scope.

## Examples

- **P1 staging.** Terra implements the specified regular-file allowlist and tests ordinary paths. A reproducible difference in manifests across packaging tools goes to Sol. A proposal to allow archive symlinks or extract as root pauses for Astra review. Preserve existing rejection behavior.
- **P2 security-guardian.** A missing checkout calls for a fixture or verified source. Conflicting bundle bytes across tools warrant Sol diagnosis. Changing the trusted digest or enrollment trust model requires security review and maintainer acceptance.
- **Kernel.** Terra can compare two configuration files. Sol can diagnose unexpected module package contents. Astra must evaluate changing memory management, driver isolation or hardening choices. A real reboot remains an operator decision. See [kernel development](kernel.md).

Model availability varies by account and CLI version. Consult [Codex models](https://developers.openai.com/codex/models/) and [usage](https://developers.openai.com/codex/pricing/). No model is a runtime dependency of Trinity.
