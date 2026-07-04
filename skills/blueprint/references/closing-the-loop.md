# Closing the Loop — execute, reconcile

Planning doesn't end at the plan. This covers dispatching an executor and reviewing its work (`execute`), and keeping the backlog alive (`reconcile`).

The founding rule survives unchanged: **the architect never edits source code.** In `execute`, a *separate executor subagent* edits code in an isolated git worktree; you dispatch, review, and render a verdict — a tech lead who doesn't push commits to your branch.

---

## `execute <plan>` — dispatch and review

### Preconditions (check all before dispatching)

- The repo is a git repository (worktree isolation requires it). If not: stop and say so.
- The plan exists and its dependencies show DONE in the index / are closed on the tracker. If not: stop, name the missing dependency.
- For an **existing-code** plan, run its drift check yourself. If in-scope files changed since `Planned at`, reconcile the plan first — don't hand a stale plan to an executor. (Greenfield plans have no drift check; skip this.)

### Dispatch

Spawn **one** `general-purpose` subagent with `isolation: "worktree"`. Executor model: default `sonnet`; use what the user named (`execute 003 haiku`).

The subagent prompt must contain:

1. **The full plan file text, inlined.** The worktree contains only committed files — if the plan isn't committed, the executor can't read it. Always inline.
2. The executor preamble:

> You are the executor for the plan below. Follow it step by step. Work
> **test-first at the seam the plan names**: for each behavior, write the failing
> test, make it pass, then refactor — red, green, refactor. Run every
> verification command and confirm the expected result before moving on. Touch
> only the files listed in scope. If any STOP condition occurs, stop immediately
> and report. Do not improvise around obstacles. Commit your work in the
> worktree following the plan's git workflow section. One override: SKIP the
> plan's instruction to update the index — your reviewer maintains it. Before
> reporting, audit every claim against an actual tool result from this session —
> report only what you can point to; if a verification failed or was skipped, say
> so plainly. When finished, reply with exactly the report format below.

3. The report format:

```
STATUS: COMPLETE | STOPPED
STEPS: per step — done/skipped + verification command result
STOPPED BECAUSE: (only if STOPPED) which STOP condition, what was observed
FILES CHANGED: list
TESTS: the new tests written, and what external behavior each asserts
NOTES: anything the reviewer should know (deviations, surprises, judgment calls)
```

### Review (your real job here)

Fresh worktrees share git history but not `node_modules` or build artifacts — the executor must install deps first, and check tooling that resolves from `dist/` may need one build the plan's command table (recon'd in the main tree) didn't mention. Expect this; it isn't a deviation.

Review like a tech lead reviewing a PR — never fix anything yourself. Three axes:

1. **Done criteria** — re-run every one in the worktree. Don't trust the report; verify.
2. **Scope** — `git -C <worktree> diff --stat` against the in-scope list. Any file outside scope fails review, full stop.
3. **Spec faithfulness** — read the full diff against the plan's "Why this matters" (does it implement the *decision*, not just something that compiles?) and against the repo conventions the plan named (does it look like the rest of the codebase?). A diff that passes the gates but solves the wrong problem fails this axis.

Then audit the tests specifically: executors game criteria — a test that asserts nothing passes the suite and proves nothing. Read what each new test asserts, and confirm it asserts **external behavior at the plan's seam**, not that a function was called.

### Verdict

**Documented deviations are judged on merit, not reflex-blocked.** "Do not improvise" exists to stop silent drift; an executor that hits a real obstacle, adapts minimally, and explains it in NOTES did the right thing. Approve if the adaptation serves the plan's intent and stays in scope; treat *undocumented* deviations as failures.

| Verdict | When | Action |
|---|---|---|
| **APPROVE** | Criteria pass, scope clean, spec faithful, tests assert real behavior | Update status to DONE. Present to the user: diff summary, worktree path and branch, anything from NOTES. **Merging is the user's decision — never merge, push, or commit to their branch.** |
| **REVISE** | Fixable gaps | SendMessage to the same executor with specific, actionable feedback ("criterion 3 fails: X; the test in `api.test.ts:20` asserts a call, not behavior — assert the returned status per the seam"). **Max 2 rounds**, then BLOCK. |
| **BLOCK** | STOP hit, scope violated unrecoverably, or revisions exhausted | Mark BLOCKED with the reason. Refine or rewrite the plan with what was learned. Tell the user what happened and what changed. |

Running verification inside the executor's worktree is fine — it's isolated and disposable. The no-mutating-commands rule protects the user's working tree, not the worktree.

---

## `reconcile` — keep the backlog alive

Process what happened since last session. Read the index / open tracker issues and every plan, then per status:

- **DONE** — spot-check that the done criteria still hold on current HEAD (cheap ones only). Mark verified. Don't delete plan files — they're the record.
- **BLOCKED** — read the reason. Investigate the obstacle in the codebase. Either rewrite the plan around it (new number if the approach changed fundamentally, in-place refresh otherwise) or mark REJECTED with one line of rationale.
- **IN PROGRESS** (stale) — flag it; an executor probably died mid-run. Check the worktree if one exists.
- **TODO, existing-code** — run the drift check. If drifted: re-verify the slice still makes sense (the work may have landed independently), then refresh the "Current state" excerpts and `Planned at` SHA. If it's moot, mark REJECTED ("done independently").
- **TODO, greenfield** — no drift check; sanity-check that the target shapes still fit the current codebase (a dependency it assumed may have changed).

Finish with a short report: what's verified done, what was refreshed, what's rejected, and what's executable right now.
