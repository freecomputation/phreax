# Working between the X200 and remote sessions

[The repository](https://github.com/freecomputation/trinity) is the shared project record. Git carries committed files. The [coordination issue](https://github.com/freecomputation/trinity/issues/1) tracks claims, questions and test results. Neither session runs in the background just because an issue changes. Ask the next session to sync and continue. Never upload chat exports or personal support screenshots.

## Bootstrap on the laptop

Use a fresh directory alongside any older copy. If the destination exists, inspect it and reuse it only after verifying its origin.

```sh
mkdir -p ~/Projects
cd ~/Projects
git clone https://github.com/freecomputation/trinity.git trinity-git
cd trinity-git
git status --short --branch
cat AGENTS.md HANDOFF.md
codex -m gpt-6.1-terra --sandbox workspace-write --ask-for-approval on-request
```

The ordinary build needs no Codex installation. Run `make package` directly if working manually. When using a local agent, enter the following task after reviewing the checkout.

> Read AGENTS.md, docs/escalation.md and HANDOFF.md. Observe the model pause rules and notify me directly when a switch is required. Act as the X200 session. Check the coordination issue and open PRs if accessible. Start the next unclaimed assignment now. Implement it, test it and update the handoff. Keep the installed system unchanged. Prepare a reviewed branch and report the actual test results and publication status.

For remote work use the same text with “remote session” as the role. Keep credentials in the local credential manager. A public clone can work even when pushing or viewing issues from the terminal is unavailable.

## Synchronize without losing work

1. Run `git status --short --branch`. Inspect changes. Do not reset, overwrite or clean existing work. With a clean working tree run the commands below. If a fast-forward fails, inspect divergence and keep both histories.
2. Use a new branch per task and role. Substitute the actual role and milestone for the example. Claim it in the coordination issue with the exact base SHA. If the other session is active, avoid the same files.
3. Keep unredacted reports in ignored local storage, outside any tree used as a build input. Record only aggregate results in GitHub.

```sh
git fetch origin
git switch main
git merge --ff-only origin/main
git rev-parse HEAD
git switch -c x200/p1-stage
```

## Send work back

Review untracked files too. Stage intended paths by name. The example assumes P1 adds a module called stage.py. Adapt it to the actual change.

```sh
git status --short
git diff
make package
git add -- stage.py tests.py Makefile HANDOFF.md
git diff --cached --check
git diff --cached
git commit -m "Stage Trinity profile and test deterministic manifests"
git rev-parse HEAD
```

When authorized to publish the reviewed changes, use `git push -u origin HEAD` from the feature branch. Open a PR into main, identify the tested commit and link it in the coordination issue. Confirm the branch on GitHub. Without push access keep the branch local and report the commit ID. Never embed access tokens in a URL or paste secrets into a session.

The receiving session fetches the branch, compares its diff against main, reruns the acceptance checks and reports discrepancies on the PR. Review any edit to agent instructions, source pins, workflows or signing settings before relying on it. Merge only with maintainer authority. Update the coordination thread with the merged revision and next available work. If a PR has merged but HANDOFF.md is stale, verify the files on main and fix the record.
