# P1 staging publication and recovery

This design covers publication of the [three P1 payload files](plan.md#p1--inspectable-staging)
and their manifest. The unit of publication is the whole `build/stage/` directory.

| Destination at publication | Result |
| --- | --- |
| Absent | Publish the complete candidate in one operation. |
| Exactly matches the validated candidate | Succeed without writing to the existing tree. |
| Anything else, including an empty directory or unreadable entry | Fail and preserve it. Use a fresh checkout for changed inputs. |

## Scope and assumptions

Run unprivileged in a trusted checkout on a local Linux filesystem. The source,
checkout ancestors and output parent must stay under the developer's control.
Use a private checkout if others can write through group permissions or ACLs.
Concurrent P1 runs may create their own candidates and race to publish. Exclude
other edits, mount changes, cleanup and hostile writers with the developer's
access during a run. No assumption of safety follows from a directory name,
a matching manifest alone or the presence of an old temporary directory.

## Implementation contract

1. Reject root before processing packages. Run the package checks first.
   Validate `build/` **before any builder writes there**. The current
   `build.py` accepts an existing symlink to a directory via `mkdir(exist_ok=True)`.
   Guard that entry point too if it runs as a prerequisite. Create a missing
   parent privately, open it relative to the trusted checkout with
   `O_DIRECTORY | O_NOFOLLOW`, and require developer ownership and no world
   write permission. Fail on errors without changing existing permissions.
2. Give each run its own mode 0700 temporary workspace under that parent.
   For example, `stage: check` can call `build.build()` in the workspace
   and consume that exact package without racing on the shared package name.
   Apply all P1 package and archive checks before writing payloads. Build a
   separate mode 0700 `candidate/` inside the workspace containing only
   `root/` and `manifest.json`. Set explicit modes (0755 for payload
   directories, 0644 for the manifest and P1 modes for files). Close all
   writes successfully and verify the result before publication.
3. Use Linux [renameat2 with RENAME_NOREPLACE](https://man7.org/linux/man-pages/man2/rename.2.html)
   from the workspace directory descriptor and literal `candidate` to the
   build descriptor and literal `stage`. This is the only operation that
   can create the public name. For Python 3.8, a small libc binding via
   `ctypes.CDLL(None, use_errno=True)` can declare the arguments as
   `int, char *, int, char *, unsigned int`, result `int`, flag 1.
   Capture errno immediately on failure. Only EEXIST permits comparison.
   Fail closed if unavailable or unsupported. An existence check followed
   by ordinary rename can overwrite an empty directory created in between.
4. On EEXIST, compare against the expected tree derived from validated
   input. Traverse only fixed names, one component at a time relative to
   open directory descriptors. Reject missing and extra entries, wrong
   types, owner or modes, and multiply linked files. Check metadata without
   following links before opening. Use `O_NOFOLLOW` at every component,
   `O_DIRECTORY` for directories and nonblocking reads for regular files.
   Recheck opened descriptors. Bound enumeration by the expected counts
   and reads by the expected sizes. Compare every file's bytes including
   the canonical manifest. Never take paths from the existing manifest.
   Report a bounded error without printing unexpected names or contents.

## Interruption and recovery

The first successful rename wins. A competing writer can only compare or
fail. A process exit before the rename can leave private scratch space.
After the rename the complete tree remains visible, even if the caller
never saw a success message. Rerun with the same inputs to verify. This
covers process interruption, with no power-loss durability guarantee.

Clean up only the private workspace created by this invocation. Never
scan for or delete older workspaces. Report cleanup failures separately
and leave published output alone. For rollback stop staging, retain the
old checkout and use a fresh clone at the prior revision. Inspect any
leftovers manually. No host recovery action is needed.

## Regression tests for implementation

- Exercise the real make target with a symlinked build parent and an
  outside sentinel. Verify no package, temporary file or stage escaped.
- Test empty, unrelated, inaccessible, symlinked (including dangling),
  hardlinked and special entries at the destination or below it. Include
  a FIFO with a timeout, wrong modes, extra personal files, changed payload
  with an unchanged manifest and a matching forgery of both. Preserve the
  previous tree and outside sentinel in every rejection.
- Compare independent builds and verify an identical repeat preserves
  inodes and modification times. Race two publishers with equal and
  different candidates. Expect one complete tree, success for identical
  inputs and a conflict for the differing loser.
- Inject write, close, validation and rename failures, including missing
  no-replace support. Interrupt just before and after publication. Verify
  visibility, recovery on repeat and preservation of unrelated scratch
  directories. Check the full archive fixture matrix in P1 separately.
