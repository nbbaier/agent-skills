# Decomposition (Tier 1 → Tier 2)

Break the spec into work items that can be picked up independently and built in order. The unit is the **tracer bullet**: a thin **vertical slice** that cuts through every integration layer end-to-end.

## Vertical slices, not horizontal layers

- Each slice delivers a narrow but **complete** path through every layer it touches (schema → API → UI → tests), not a horizontal slab of one layer ("all the endpoints," "the whole schema").
- A completed slice is **demoable or verifiable on its own**. If it isn't, it's too horizontal — reshape it.
- **Prefactoring goes first.** "Make the change easy, then make the easy change." If the codebase needs a seam moved or a type widened before the feature is easy to add, that prefactor is its own slice #1, blocking the rest.
- Prefer the fewest slices that still keep each one independently shippable. A slice that can only be verified once three others land is a dependency-ordering smell — look for a thinner cut.

## Classify each slice: greenfield vs. existing

Carry the Phase-1 classification down to each slice, because it changes what the leaf plan looks like:

- **Touches existing code** → the plan will inline current-state excerpts and stamp a drift SHA.
- **Greenfield** → the plan will describe target interfaces/seams/types; no excerpts, no drift check.

A single feature routinely mixes both (e.g. prefactor an existing module, then add new modules against it). Note it per slice.

## Dependency ordering

Order slices so the codebase is never left broken between them where possible, and so blockers land before the work that needs them. Record blockers explicitly per slice. Prefactor slices and any "verification baseline" slice (when the repo has no working test/build) come first.

## Quiz the user before writing plans

Present the breakdown as a numbered list. Per slice, show:

- **Title** — short, descriptive.
- **Delivers** — the end-to-end behavior this slice makes real (one line).
- **Greenfield / existing** — which, so the user sees where drift-anchoring will and won't apply.
- **Blocked by** — which slices must land first (or "none").
- **User stories covered** — which spec stories this addresses.

Then ask:

- Does the granularity feel right — too coarse, too fine?
- Are the dependency relationships correct?
- Should any slices merge or split?

Iterate until the user approves. Only then write the leaf plans (Phase 4). Publish slices in dependency order so real identifiers exist to fill each slice's "blocked by" before its dependents are written.
