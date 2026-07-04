# Leaf Plan Template (Tier 2)

Every plan is written for an executor that has **zero context**: it has not seen this session, the spec, or the other plans, and may be a smaller/cheaper model. Assume it follows explicit instructions well and fills gaps, recovers from ambiguity, and knows when to stop badly.

Three properties make a plan executable by a weaker model:

1. **Self-contained context** — everything needed is in the file: the relevant decisions (restated, not "see the spec"), target shapes or current-state excerpts, conventions, commands.
2. **Verification gates** — every step ends with a command and its expected result. The executor never has to *judge* whether it succeeded.
3. **Hard boundaries and escape hatches** — explicit out-of-scope list, and "STOP and report" conditions instead of improvising when reality doesn't match.

## The greenfield / existing switch

One structural fork, decided per slice in recon:

- **Existing code** — the slice modifies code that's there. Include **Current state** excerpts (from your own reads, `file:line`) and stamp **Planned at** with `git rev-parse --short HEAD`; the **Drift check** applies.
- **Greenfield** — the slice creates new code. There is nothing to excerpt and no SHA to drift against, so **omit Current state, Planned at, and Drift check.** Replace them with a **Target shape** section: the interfaces, seams, type shapes, and file layout to create. Everything else (commands, scope, steps, test plan, done criteria, STOP conditions) stays.

Sections below are marked `[existing]`, `[greenfield]`, or unmarked (always).

File naming: `NNN-short-slug.md`, numbered in execution order (or the tracker's issue conventions — see destinations.md).

---

## Template

```markdown
# Plan NNN: <Imperative title — what will be true after this plan>

> **Executor instructions**: Follow this plan step by step. Run every
> verification command and confirm the expected result before moving to the
> next step. If anything in the "STOP conditions" section occurs, stop and
> report — do not improvise. Work test-first at the seam named below.
> When done, update the status row for this plan in the index — unless a
> reviewer dispatched you and told you they maintain it.
>
> **Drift check (run first)** [existing only]:
> `git diff --stat <planned-at SHA>..HEAD -- <in-scope paths>`
> If any in-scope file changed since this plan was written, compare the
> "Current state" excerpts against the live code before proceeding; on a
> mismatch, treat it as a STOP condition.

## Status

- **Priority**: P1 | P2 | P3
- **Effort**: S | M | L
- **Risk**: LOW | MED | HIGH
- **Kind**: greenfield | existing
- **Depends on**: NNN-*.md / #issue (or "none")
- **Delivers**: the end-to-end slice this completes, one line
- **Planned at** [existing only]: commit `<short SHA>`, <YYYY-MM-DD>
- **Spec / parent**: <PRD path or parent issue ref>

## Why this matters

2–5 sentences: the decision this implements (restated from the spec — the
executor never reads the spec), and what's true when it lands. Intent is what
lets the executor make a correct judgment call when a detail is slightly off.

## Current state  [existing]

The facts the executor needs, inlined — never "as in the spec":

- The relevant files, each with one line on its role:
  - `src/orders/api.ts` — order-list endpoint; slice extends it (lines 130–160)
- Short excerpts of the code as it exists today, with `file:line` markers, enough
  that the executor can confirm it's looking at the right thing.
- The repo conventions that apply, with a pointer to one exemplar file:
  "Errors follow the Result pattern — see `src/lib/result.ts`, used in
  `src/users/api.ts:40-60`. Match it."
- Any domain vocabulary or ADR constraint this must honor, quoted from the docs
  (the executor has not read them).

## Target shape  [greenfield]

What to create, described precisely enough to build against:

- The interfaces / function signatures / type shapes to introduce.
- The seam this slices through, and where new modules sit relative to existing ones.
- File layout to create (new paths are fine here — they don't exist yet to drift).
- Conventions and domain vocabulary to follow, with an exemplar file to mirror
  in style even though this code is new: "structure the module like
  `src/users/service.ts`."

## Commands you will need

| Purpose   | Command                  | Expected on success |
|-----------|--------------------------|---------------------|
| Install   | `pnpm install`           | exit 0              |
| Typecheck | `pnpm typecheck`         | exit 0, no errors   |
| Tests     | `pnpm test -- <filter>`  | all pass            |
| Lint      | `pnpm lint`              | exit 0              |

(Exact commands from this repo — verified during recon, not guessed.)

## Scope

**In scope** (the only files you should modify or create):
- `src/orders/api.ts`
- `src/orders/api.test.ts` (create)

**Out of scope** (do NOT touch, even though they look related):
- `src/orders/legacy-api.ts` — deprecated; v1 clients still pinned to it.
- The public response shape — clients depend on it.

## Git workflow

(Filled from recon — match the repo's observed conventions.)

- Branch: `blueprint/NNN-<slug>` (or the repo's convention if one is evident)
- Commit per step or logical unit; message style: <match repo — include an
  example from `git log`>
- Do NOT push or open a PR unless the operator instructed it.

## Steps

Work **test-first at the seam** (see Test plan). A typical rhythm per behavior:
write the failing test → make it pass → refactor → verify.

### Step 1: <imperative title>

What to do, precisely. Reference exact files/symbols (or target shapes for
greenfield). Include the code shape when it's load-bearing.

**Verify**: `<command>` → <expected output>

### Step 2: ...

(Each step small enough to verify independently. Order so the codebase is never
broken between steps where possible — add new path, switch callers, remove old.)

## Test plan

The seam and its discipline come from the spec's Testing Decisions:

- **Seam**: <the seam this slice is tested at>. Assert **external behavior** at
  this seam — not implementation details.
- New tests to write, in which file, covering which cases (happy path, the
  specific behavior this slice adds, named edge cases from the user stories).
- **Prior-art test to model after**: `src/users/api.test.ts` — mirror its
  structure and style.
- Verification: `<test command>` → all pass, including the N new tests.

## Done criteria

Machine-checkable. ALL must hold:

- [ ] `pnpm typecheck` exits 0
- [ ] `pnpm test` exits 0; the new tests for <X> exist and pass
- [ ] <slice-specific check, e.g. `grep -rn "<old pattern>" src/` returns nothing>
- [ ] No files outside the in-scope list are modified (`git status`)
- [ ] Index / parent status updated

## STOP conditions

Stop and report (do not improvise) if:

- [existing] The code at the "Current state" locations doesn't match the excerpts
  (the codebase drifted since this plan was written).
- A step's verification fails twice after a reasonable fix attempt.
- The work appears to require touching an out-of-scope file.
- You discover the assumption "<key assumption>" is false.

## Maintenance notes

For whoever owns this code after the change lands:

- What future changes will interact with this.
- What a reviewer should scrutinize in the diff.
- Any follow-up explicitly deferred out of this slice (and why).
```

---

## Quality bar — check before finishing each plan

- Could a model that has never seen this repo or the spec execute this with only the plan file and the repo? If any step needs session/spec knowledge, inline it.
- Is every verification a command with an expected result, not a judgment ("make sure it works")?
- Does every step name exact files/symbols (existing) or exact target shapes (greenfield), not "the relevant module"?
- Is the seam named, and does the test plan assert behavior at it rather than internals?
- Are the STOP conditions specific to this slice's real risks, not boilerplate?
- For an existing-code plan: is "Planned at" filled and do the drift-check paths match the Scope section? For a greenfield plan: are Current state / Planned at / Drift check correctly **absent**?
- No secret values anywhere — locations and credential types only.
