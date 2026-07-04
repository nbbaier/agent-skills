# Spec Template (Tier 1)

The spec captures **decisions**, from the user's perspective and the architecture's — not implementation detail. It is deliberately **path-free**: no file paths, no code snippets. Those belong in the leaf plans (Tier 2), where they are anchored to a commit and drift-checked. In the spec they only rot.

Write it by **synthesizing** what the session and the pointed-at context already contain. Do not interview the user to fill it. Use the project's domain vocabulary (from `CONTEXT.md`) throughout, and respect ADRs in the area you're touching.

One exception to the no-code rule: if a prototype or the session produced a snippet that encodes a decision more precisely than prose can — a state machine, a reducer shape, a schema, a type — inline just the decision-rich part and note it came from a prototype. Not a working demo; the load-bearing bit.

---

## Template

```markdown
# Spec: <feature name>

## Problem Statement

The problem the user is facing, from the user's perspective. What hurts today.

## Solution

The solution to that problem, from the user's perspective. What will be true
when this ships.

## User Stories

A long, numbered list. Each in the form:

1. As a <actor>, I want <capability>, so that <benefit>.

Cover every aspect of the feature — happy paths, edge actors, admin/ops views,
error and empty states. This list is the backbone the decomposition slices
against, so err toward exhaustive.

## Implementation Decisions

The architectural decisions that were made (not file-level detail):

- Which modules/subsystems will be built or modified, described by role.
- The interfaces/contracts that change — shapes and responsibilities, not paths.
- Schema and data-model changes.
- API contracts.
- Technical clarifications the user gave during the session.
- Any decision inherited from an ADR that constrains this work.

Do NOT include specific file paths or code snippets (they go stale). Exception:
the prototype-snippet carve-out noted above.

## Seams & Testing Decisions

- **The seam(s)** at which this feature will be tested — confirmed with the user
  in Phase 2. Prefer existing seams; use the highest seam possible; fewer new
  seams is better (ideal: one). Name each seam and why it was chosen.
- What makes a good test here: assert external behavior at the seam, not
  implementation details.
- Which subsystems will be tested, and the prior-art tests in the repo that new
  tests should be modeled after (by description — the leaf plan will cite the path).

## Out of Scope

What this spec explicitly does not cover, so the decomposition doesn't sprawl
and reviewers know the boundary.

## Open Questions

Anything genuinely undecided. Do NOT fabricate a decision to look complete — an
honest open question is worth more than an invented answer that the executor
will build on. Resolve these with the user (one at a time, each with a
recommended answer) before or during decomposition where they block a slice.

## Further Notes

Anything else worth carrying forward: constraints, non-obvious context from the
ingested material, links to the source docs/issues this spec synthesized.
```

---

## Quality bar — check before finishing the spec

- Is every claim here a _decision_ or _requirement_, not an implementation detail that belongs in a plan?
- Are there any file paths or code snippets that shouldn't be here? (Remove them unless they're the prototype-snippet exception.)
- Do the user stories cover the feature exhaustively enough to decompose against?
- Are the seams named and **confirmed with the user**?
- Is every open question honestly flagged rather than papered over with an invented answer?
- Does the language match the repo's domain vocabulary and stay consistent with relevant ADRs?
