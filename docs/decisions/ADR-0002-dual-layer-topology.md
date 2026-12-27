# ADR-0002: Dual-layer terrain state and topology lifecycle

- **Status:** Proposed; requires technical review and experiments
- **Date:** 2026-12-27
- **Supersedes:** None
- **Related:** ADR-0001, Phase 0 architecture review, PR #4–#7

## Context

MSE-Land must represent both (1) continuous physical fields on a regular grid and
(2) geomorphic structure such as peaks, saddles, ridges, channels, and drainage
basins. These representations serve different purposes and must not be forced
into one data structure.

The current ridge-polyline graph prototype (PR #7) infers endpoint-to-interior
attachments from geometric proximity. It is useful as an experiment and
diagnostic, but geometric contact is not sufficient evidence of a
geomorphologically meaningful connection. It is not the target topology model.

A second risk is topology flicker: small numerical changes or extraction noise
may create, remove, or re-pair critical structures even when no meaningful
geomorphic event has occurred.

## Decision

Adopt a **dual-layer architecture** as the working design:

1. **Field layer (physical authority during evolution):** regular-grid fields
   for elevation, bedrock, sediment thickness, water/discharge, and sediment
   flux. SPACE, MFD/D-infinity routing, hillslope diffusion, and mass accounting
   operate on these fields.
2. **Structure layer (derived interpretation during evolution):** graph and
   complex representations of critical points, ridge/divide structures,
   channels, and watershed relationships. It is derived from the field layer
   and may carry confidence, persistence, provenance, and temporal identity.
3. **Initialization exception:** a programmatically specified structural
   hypothesis may guide initial geometric reconstruction. The resulting field
   must then be independently analyzed and checked. The initialized structure
   is not automatically authoritative if the reconstructed field contradicts it.
4. **Evolution rule:** structure must never rigidly constrain physical field
   updates merely to preserve an existing topology. Physical processes update
   the field; structural analysis detects and interprets the resulting changes.
5. **Topology candidate:** evaluate a Morse-Smale complex with persistence
   simplification as a leading candidate, not a preselected final dependency.
   Compare it with simpler critical-point / watershed representations before
   committing to implementation.

## Operational lifecycle

- **Periodic analysis:** extract a structural snapshot from the current field.
- **Field-side change signals:** monitor measurable changes in tracked
  candidate regions (for example, saddle-region elevation, local relief, or
  drainage connectivity indicators). These signals may request an early
  structural analysis; they do not independently authorize a topology rewrite.
- **Persistence filtering:** suppress structures below the selected
  significance criterion.
- **Identity association:** match structures across snapshots and record
  births, deaths, merges, splits, and pairing/reassignment changes.
- **Consistency validation:** compare structural claims against the current
  field. Failed checks mark the structure as stale or uncertain; they do not
  modify the physical field.
- **Topology update:** publish a new structural version only after the
  acceptance rules pass. Preserve the previous version and an explicit change
  record for reproducibility.

## Four implementation criteria and provisional answers

### 1. Topology analysis interval

Do not hard-code a universal ratio between dt_topo and dt_evo. The physical
time represented by one numerical step depends on grid scale, process
parameters, drainage area, slope, and local state; SPACE parameters such as
K, m, and n alone do not determine a safe topology interval.

Use the following provisional policy:

- Run a full structural analysis at a configurable baseline interval of
  N_topo evolution steps.
- Permit field-side change signals to request an earlier analysis.
- Estimate a local structural-change timescale for tracked feature i as
  tau_i = s_i / max(|ds_i/dt|, epsilon), where s_i is its current
  significance measure and ds_i/dt is its estimated rate of change.
- Choose the next analysis interval so that
  dt_topo <= eta * min_i(tau_i) over tracked features, subject to configured
  lower and upper computational bounds. eta is a dimensionless safety factor
  calibrated by experiments, not a universal constant.
- If no reliable rate estimate exists, fall back to the baseline interval and
  record that the interval was not adaptively justified.

This is a scheduling heuristic, not a proof that no event can be missed.
Validation must include synthetic fast-event cases and timestep refinement.

### 2. Structural consistency criteria

Every published structural snapshot must carry the field version/hash and
extraction configuration used to create it. At minimum, validate:

- **Critical-point support:** each reported peak, pit, or saddle maps to a
  valid grid neighborhood and satisfies the selected discrete critical-point
  criterion.
- **Elevation agreement:** the stored critical-point elevation agrees with
  the sampled field value within a scale-aware tolerance.
- **Manifold / edge support:** each ridge or channel segment is supported by
  the corresponding ascending/descending flow or watershed relation under the
  selected discrete formulation; a polyline proximity test alone is not enough.
- **Ordering constraints:** where required by the chosen complex, endpoint and
  paired-critical-point relationships satisfy the algorithm's ordering and
  incidence rules.
- **Watershed consistency:** basin labels form a valid partition under the
  selected routing / segmentation convention; boundary and flat-cell policies
  are explicit.
- **Numerical robustness:** report residuals and counts of unresolved,
  degenerate, or ambiguous cells rather than silently forcing a classification.

Tolerance values must be scale-aware (grid spacing, elevation scale, and
floating-point precision) and documented per test. The exact discrete
definitions depend on the topology method selected in criterion 4.

### 3. Structural identity matching

Do not identify structures using array index or nearest position alone.
Use a provisional multi-attribute association score combining:

- spatial displacement normalized by grid spacing;
- critical-point type compatibility;
- persistence / significance similarity;
- local neighborhood or basin-overlap similarity;
- adjacency and critical-point pairing compatibility.

Perform one-to-one matching for unchanged features first, then represent
unmatched and many-to-many relationships explicitly as births, deaths, merges,
splits, or **re-pairing / reassignment**. A feature may retain spatial identity
while its persistence pairing changes; that must be a distinct event.

The exact score, weights, and assignment algorithm remain experimental. Tests
must include crowded features, equal-score ties, one-to-many and many-to-one
changes, and pairing changes without spatial relocation. Matching must be
deterministic for a fixed input and configuration.

### 4. Discrete topology and persistence method

Do not select steepest-descent or Forman discrete gradients by intuition alone.
Evaluate at least:

- a grid-neighborhood steepest / steepest-descent formulation with explicit
  tie-breaking;
- a Forman-style discrete gradient formulation, if a correct and maintainable
  implementation is feasible.

For each candidate, specify connectivity (e.g. 4- or 8-neighborhood), boundary
handling, equal-height / flat-region treatment, degenerate critical-point
handling, and deterministic tie-breaking. These choices are part of the
algorithm, not implementation details.

Evaluate persistence simplification separately from raw extraction. Record
which critical-point pairs are cancelled, the persistence measure used, and
the effect of threshold changes on feature count, spatial displacement,
watershed stability, and event detection. Use synthetic fields with known
critical points and controlled noise, then compare against hand-constructed
reference cases.

Morse-Smale complex plus persistence simplification remains a candidate until
these tests establish acceptable correctness, stability, and computational
cost. No threshold value is standardized by this ADR.

## Pending-event state machine

Field-side signals and periodic structural analysis are independent evidence
streams. A signal may create a pending event, but the structural layer is only
updated after confirmation.

Provisional states:

- DETECTED: a field-side signal requests review.
- PENDING: awaiting an independent structural snapshot.
- CONFIRMED: the snapshot supports a significant structural change; publish
  the new topology version.
- REJECTED: the snapshot does not support the signal or the change is below
  significance.
- EXPIRED: confirmation did not arrive within the configured number of
  evolution steps; retain the event in the log but do not change topology.

A confirmed event records both evidence sources, the field versions, the
significance values, and the matching result. Expiration is not proof that no
physical change occurred; it means the event was not confirmed under the
configured observation policy.

## Validation plan

Before this architecture is treated as approved:

1. Build synthetic scalar fields with analytically or manually known peaks,
   saddles, pits, ridges, and watershed partitions.
2. Add controlled amplitude noise and compare raw versus simplified topology.
3. Repeat with grid refinement and small perturbations to test stability.
4. Construct synthetic merge, split, and re-pairing sequences to test identity
   tracking and event states.
5. Test fast events at different dt_topo intervals and compare against a
   high-frequency reference extraction.
6. Measure runtime and memory on representative grids, including the target
   256x256 prototype and larger planned grids.
7. Keep field-layer numerical tests separate from topology extraction tests;
   topology failure must not silently alter or invalidate the physical field.

## Consequences

### Positive

- Physical evolution remains grounded in conservative field calculations.
- Topological interpretation can change without forcing artificial changes to
  the field.
- Structural uncertainty, persistence, and temporal identity become explicit.
- Alternative topology algorithms can be compared behind a stable interface.

### Costs and risks

- Two representations require versioning, validation, and synchronization.
- Persistence simplification and identity matching introduce parameters and
  computational cost.
- Event detection cannot guarantee zero missed events; observation intervals
  and significance thresholds must be calibrated.
- A topology snapshot may temporarily be stale or uncertain relative to the
  latest field version.

## Scope boundaries

This ADR does not implement a Morse-Smale complex, persistence algorithm,
event detector, identity matcher, watershed solver, or geomorphic process.
It does not close the outstanding Phase-0 review comments and does not approve
Phase 1. PR #7 remains a limited geometric graph experiment unless separately
revised. All numerical choices marked provisional require experiments and
technical review before implementation is treated as the project baseline.
