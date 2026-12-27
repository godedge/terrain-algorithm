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
- Keep persistence p_i (the extractor's birth-death value used for filtering)
  separate from the scheduling signal s_i(t). Pairing changes and persistence
  threshold crossings can be discontinuous, so persistence itself is not
  treated as a differentiable scheduling signal. Define s_i(t) as a continuous
  field-derived observable on a fixed support for the feature class (for example,
  local-relief or saddle-to-neighbouring-divide elevation contrast).
- Estimate ds_i/dt by a finite-difference slope over a configurable window of
  at least three field observations. The initial candidate is the median of
  pairwise slopes. Record the observations, window, and estimate. Do not
  differentiate across identity reassignment; reset the history or mark the
  estimate unavailable.
- Estimate tau_i = max(|s_i|, s_floor) /
  max(|ds_i/dt|, rate_floor), where s_floor and rate_floor are explicit,
  scale-aware configuration values. Features below a configured minimum
  support/significance are excluded from adaptive scheduling and use the
  baseline interval.
- Choose the next analysis interval so that
  dt_topo <= eta * min_i(tau_i) over tracked features, subject to configured
  lower and upper computational bounds. eta is a dimensionless safety factor
  calibrated by experiments, not a universal constant.
- If no reliable rate estimate exists, fall back to the baseline interval and
  record that the interval was not adaptively justified.

This is a scheduling heuristic, not a proof that no event can be missed.
Validation must compare predicted intervals with high-frequency reference
snapshots, include fast-event cases, and repeat under timestep refinement.
The scheduling observable, finite-difference window, floors, and eta must be
reported in every experiment; they are calibration parameters, not universal
constants.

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

Make each check measurable and include its result in the snapshot report:

- Critical-point support rate = supported reported points / all reported
  points. Re-evaluate the named discrete critical-point predicate on each
  stored support neighborhood; any unsupported point cannot be published as
  confirmed.
- Elevation agreement: report maximum and RMS absolute residual. Use
  tol_z = max(k_fp * eps * Z_scale, alpha_z * Z_scale), with nonzero documented
  Z_scale, machine epsilon eps, and explicit k_fp and alpha_z configuration
  parameters.
- Manifold / edge support: sample each segment at spacing no larger than one
  grid cell; test each sample against the method's discrete flow, watershed
  boundary, or channel relation. Report supported-sample fraction, maximum
  grid-distance, and unsupported segment length. Configure acceptance fraction
  and distance tolerance; endpoint-only checks are insufficient.
- Ordering constraints: enumerate method-specific incidence, pairing, and
  ordering invariants and report violation count. Any hard-invariant violation
  blocks VALID status.
- Watershed consistency: define labels for flats, boundaries, and no-outlet
  cells. Verify each in-domain cell has exactly one valid basin label or an
  explicitly declared unassigned category. Report unassigned fraction and
  duplicate/conflicting assignments; undeclared unassigned cells or duplicates
  fail the partition check.
- Numerical robustness: report residual distributions, unresolved/degenerate/
  ambiguous fractions, and their spatial clustering. Compare them with
  configured per-test budgets. A region exceeding its configured failure-rate
  budget is extraction-unreliable, not evidence of physical transition.

Classify snapshots explicitly:
- VALID: all hard invariants pass and all configured quantitative budgets are
  met; eligible for topology publication and downstream structural signals.
- UNCERTAIN: no hard invariant fails, but a soft metric exceeds its warning
  budget or local ambiguity remains; diagnostics/visualisation only, not event
  confirmation or authoritative structural signals.
- STALE: source field version/hash is not current, or extractor configuration
  is obsolete; excluded from current calculations and field-side triggering,
  retained only as historical evidence.
- EXTRACTION_UNRELIABLE(region): spatially clustered/repeated failures exceed
  the regional budget; affected region excluded from event confirmation and
  accompanied by diagnostics.

All numeric budgets, sampling rules, and scale definitions must be explicit
in experiment configuration before a run. The ADR does not claim universal
thresholds; calibration must publish chosen values and sensitivity results.
The discrete predicates depend on the method selected in criterion 4.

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

Normalize the association score to [0, 1] with documented component
normalization and weights. A pair is eligible for unchanged-feature matching
only if its score is at least configured T_match and type/incidence constraints
are compatible. Calibrate T_match on labelled synthetic sequences and report
precision, recall, and false-match rate.

If the best and second-best eligible scores differ by less than configured
ambiguity margin delta_amb, emit AMBIGUOUS rather than forcing a winner. Exact
ties are ambiguous unless independent constraints resolve them. Ambiguous
identities remain diagnostic only and cannot support event attribution.
Deterministic tie handling is required, but determinism does not override
ambiguity. T_match, delta_amb, weights, and assignment algorithm remain
experimental. Test crowded features, near-equal and equal-score ties,
merge/split, and re-pairing without spatial relocation.

### 4. Discrete topology and persistence method

Do not select steepest-descent or Forman discrete gradients by intuition alone.
Evaluate at least:

- a grid-neighborhood steepest / steepest-descent formulation with explicit
  tie-breaking;
- a Forman-style discrete gradient formulation, if a correct and maintainable
  implementation is feasible.

Before implementing Forman, perform a feasibility spike documenting the cell
complex and data association. A regular quadrilateral grid is naturally a
cubical complex; compare a cubical-complex discrete Morse route with a
triangulated route, including diagonal policy and connectivity consequences.
If neither route preserves intended grid semantics maintainably, keep Forman
as a conceptual comparator in the first experiment round rather than silently
substituting another complex.

For each implemented candidate, specify connectivity (e.g. 4- or
8-neighborhood), boundary handling, equal-height / flat-region treatment,
degenerate critical-point handling, and deterministic tie-breaking. These
choices are part of the algorithm, not implementation details.

Evaluate persistence simplification separately from raw extraction. Record
which critical-point pairs are cancelled, the persistence measure used, and
the effect of threshold changes on feature count, spatial displacement,
watershed stability, and event detection. Use synthetic fields with known
critical points and controlled noise, then compare against hand-constructed
reference cases.

Each candidate's experiment report must include measurable gates:

- Correctness: precision/recall against analytic or explicitly enumerated
  critical points, location error in grid units, and partition/invariant
  violations. Unambiguous representable noiseless fixtures must match their
  declared expected result exactly. If discretization prevents exact matching,
  declare the expected equivalence class before the run.
- Stability: feature match rate under controlled perturbations, feature-count
  variation, critical-point displacement in grid units, and (when diagrams
  exist) bottleneck-distance change normalized by perturbation amplitude.
  Report distributions over repeated perturbations and continuous analytic
  reference fields sampled at multiple resolutions where possible.
- Cost: wall-clock runtime and peak memory for extraction, simplification,
  and validation separately, at 256x256 and larger target grids. Record
  hardware, software versions, and inputs. A candidate cannot pass the cost
  gate until project-specific runtime and memory budgets are declared before
  comparison; without budgets, measurements are reported but remain unqualified.

Morse-Smale complex plus persistence simplification remains a candidate until
these tests establish the project-approved correctness, stability, and cost
budgets. Thresholds and budgets are versioned experiment configuration, not
hidden constants. No universal threshold is standardized by this ADR.

## Pending-event state machine

Field-side signals and periodic structural analysis are independent evidence
streams. A signal may create a pending event, but the structural layer is only
updated after confirmation by a VALID snapshot and an unambiguous association.

Provisional states:

- DETECTED: a field-side signal requests review.
- PENDING: awaiting an independent structural snapshot.
- CONFIRMED: a VALID snapshot supports a significant structural change and
  identity/event association is unambiguous; publish the new topology version.
- REJECTED: a VALID snapshot does not support the signal or the change is below
  the configured significance criterion.
- EXPIRED: confirmation did not arrive within the configured number of
  evolution steps; retain the event in the log but do not change topology.

The significance threshold and expiration interval are explicit, jointly
calibrated configuration parameters. Until calibrated, events may be logged
as experimental observations but cannot update authoritative topology. Stale,
uncertain, or extraction-unreliable snapshots cannot confirm or reject events.

If a field-side signal persists after expiry, a new detection must reference
the prior expired event through a lineage identifier and classify it as a
continuation, recurrence, or newly separated signal. The temporal/spatial
association policy is configurable and must be tested to avoid duplicate
expiry records or permanently suppressed signals.

A confirmed event records both evidence sources, field versions, significance
values, validation status, matching result, and lineage. Expiration is not
proof that no physical change occurred; it means the event was not confirmed
under the configured observation policy.

## Validation plan

Before this architecture is treated as approved:

1. Build synthetic scalar fields with analytically or manually known peaks,
   saddles, pits, ridges, and watershed partitions, including continuous
   analytic fields sampled at multiple resolutions.
2. Add controlled amplitude noise and compare raw versus simplified topology.
3. Repeat with grid refinement and small perturbations to test stability.
4. Construct synthetic merge, split, re-pairing, ambiguous-match, and
   persistent-signal-after-expiry sequences to test identity tracking/events.
5. Test fast events at different dt_topo intervals and compare against a
   high-frequency reference extraction.
6. Measure runtime and peak memory for extraction, simplification, and
   validation separately on 256x256 and larger grids; declare project budgets
   before calling a candidate acceptable.
7. Inject localized extraction failures and verify regional unreliability is
   reported without being interpreted as a field event.
7. Keep field-layer numerical tests separate from topology extraction tests;
   topology failure must not silently alter or invalidate the physical field.

## Consequences

### Positive

- Physical evolution remains grounded in conservative field calculations.
- Topological interpretation can change without forcing artificial changes to
  the field.
- Structural uncertainty, persistence, provenance, and temporal identity
  become explicit.
- Extraction instability can be distinguished from physical transition signals.
- Alternative topology algorithms can be compared behind a stable interface.

### Costs and risks

- Two representations require versioning, validation, and synchronization.
- Persistence simplification and identity matching introduce parameters and
  computational cost.
- Event detection cannot guarantee zero missed events; observation intervals
  and significance thresholds must be calibrated.
- A topology snapshot may temporarily be stale, uncertain, or locally
  extraction-unreliable relative to the latest field version.
- Quantitative acceptance budgets require labelled fixtures and project-level
  performance targets; this ADR defines the measurement contract, not final
  universal numeric values.

## Scope boundaries

This ADR does not implement a Morse-Smale complex, persistence algorithm,
event detector, identity matcher, watershed solver, or geomorphic process.
It does not close the outstanding Phase-0 review comments and does not approve
Phase 1. PR #7 remains a limited geometric graph experiment unless separately
revised. All numerical choices marked provisional require experiments and
technical review before implementation is treated as the project baseline.
