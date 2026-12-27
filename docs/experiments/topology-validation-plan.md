# Topology Validation Plan

- **Status:** Experimental plan; proposed for review
- **Related decision:** ADR-0002 (dual-layer terrain state and topology lifecycle)
- **Related PR:** #8
- **Date:** 2026-12-27

> **Scope gate:** This document defines experiments for evaluating ADR-0002. Approval of this plan does not close Phase 0, approve Phase 1, authorize implementation of the proposed topology architecture, or authorize merging PR #8. Experiments may produce evidence and prototypes only within their individually approved scope.

> **Required revision addendum:** Read [topology-validation-revision-addendum.md](topology-validation-revision-addendum.md) together with this plan. The addendum supersedes this document wherever it adds stricter execution requirements or conflicts with the original illustrative configuration template. The machine-readable configuration schema is [topology-experiment.schema.json](schemas/topology-experiment.schema.json). The original template is not executable by itself.

## 1. Purpose and decision questions

This plan turns ADR-0002's measurement contract into falsifiable experiments. It does not select a final topology representation or silently promote an experimental method to the project baseline.

The first round compares three representation families:

1. **Contour tree / merge tree family:** candidate for scalar-field critical-point hierarchy, persistence, and merge/split structure.
2. **Morse-Smale / Forman family:** candidate for critical points and ascending/descending manifold structure, subject to a feasibility gate.
3. **Lightweight critical-point + watershed family:** explicit critical-point detection and watershed labels, with geometry derived from field-layer routing and segmentation.

These are candidates, not an assumed ranking. A contour/merge tree does not by itself provide all ridge/channel geometry; a lightweight watershed representation may not preserve all Morse-Smale relations; a Forman route may add substantial discretization and flat-region complexity. The experiment must measure the trade-offs rather than assume equivalence.

### 1.1 Required distinctions

Every report must distinguish:

- **Internal consistency:** whether an output satisfies the invariants of the selected implementation.
- **External correctness:** whether the output agrees with independent analytic or explicitly enumerated reference truth.
- **Numerical stability:** whether small controlled perturbations cause bounded, interpretable changes.
- **Operational cost:** extraction, simplification, validation, memory, and scaling.
- **Physical evolution:** changes in the authoritative field, which must not be conflated with changes in the interpretation algorithm.

A snapshot that is internally consistent but fails external correctness is not VALID.

## 2. Pre-registered review and acceptance checklist

A plan or experiment is not review-ready unless it answers all applicable questions below before the run:

1. What exact hypothesis is being tested, and what observation would falsify it?
2. What is the ground-truth source: analytic continuous field, exact sampled-grid construction, manually enumerated fixture, or an explicitly qualified reference implementation?
3. How are continuous truth and discrete sampled-grid truth distinguished?
4. If no trustworthy ground truth exists, is the result explicitly exploratory rather than a correctness pass?
5. Which field, grid, connectivity, boundary, flat-cell, tie-breaking, and filtration conventions are fixed?
6. What are the units, scale definitions, initial values, calibration status, and sensitivity ranges of every threshold?
7. Which criteria are hard invariants, which are soft warnings, and what are their acceptance budgets?
8. What is the region definition for localized extraction failures, and how is sensitivity to that definition tested?
9. Which snapshot-quality, freshness, and regional-reliability states apply independently?
10. How are fixed-support and tracked-support scheduling observables compared during feature motion, reassignment, merge, and split?
11. What does each scheduling guarantee cover, and what does it explicitly not guarantee?
12. What is the fallback if a candidate fails, and what evidence is required before a retry?
13. What is the declared target grid size and hardware/software environment for cost evaluation?
14. What result would cause an ADR revision, a new ADR, or abandonment of a candidate?
15. Does the report explicitly state that experiment approval is not Phase 0 closure or Phase 1 authorization?

Uncalibrated parameters must be recorded as **uncalibrated**. A run using them may be an exploratory or conditional result; it cannot be reported as an unconditional pass. Do not invent universal numerical thresholds merely to fill a template.

## 3. Ground-truth protocol and correctness gates

### 3.1 Reference hierarchy

Use the strongest available reference for each claim, and label it:

- **G1 — Analytic continuous truth:** a field with known critical structure and, where tractable, known separatrices or watershed boundaries.
- **G2 — Exact discrete truth:** a small grid and combinatorial structure enumerated by hand or by a separately verified exhaustive procedure. This is the strongest reference for testing a specific discrete convention.
- **G3 — Controlled construction truth:** a synthetic field assembled from known components, with the expected discrete result declared before running the candidate.
- **G4 — Reference implementation:** a separately implemented method. This is comparative evidence, not ground truth unless independently validated against G1/G2.
- **G5 — Naturalistic or unlabelled terrain:** useful for plausibility and performance, but not a correctness pass without independent labels.

Never use the candidate algorithm to generate its own labels and then claim agreement with those labels as external correctness.

### 3.2 Continuous truth versus sampled-grid truth

For each analytic field, retain both:
- the continuous analytic reference; and
- the sampled grid plus its declared discrete interpretation.

Report errors against both where meaningful. A candidate must not be penalized for unavoidable sampling error as if it were an implementation bug, nor may sampling ambiguity be used to excuse a disagreement with an exactly specified discrete fixture.

For fixtures with ties, plateaus, or non-isolated critical sets, declare the expected equivalence class before the run. Do not demand a unique answer where the mathematical or discrete convention does not define one.

### 3.3 Minimum fixture family

Start with small hand-checkable fixtures (4x4 and 8x8 where possible), then analytic fields at multiple resolutions:

- a single isolated peak and pit;
- a saddle field such as z(x,y) = x^2 - y^2, including its expected critical point and reference separatrix under the chosen convention;
- multiple peaks with a known merge hierarchy;
- nested basins and competing saddles;
- asymmetric ridges and divides;
- flat plateaus connected to sloping regions;
- boundary-touching features and no-outlet regions;
- controlled noise and near-degenerate critical structures;
- known merge, split, re-pairing, and moving-feature sequences.

The saddle fixture must compare more than critical-point detection. It must evaluate the location and geometry of the separatrix / watershed boundary against the declared reference.

### 3.4 External correctness metrics

Report applicable metrics independently of internal invariants:

- critical-point precision, recall, type confusion, and location error in grid units;
- critical-point pairing precision/recall and pairing identity errors;
- watershed label agreement and Adjusted Rand Index (ARI), with label permutation handled correctly;
- watershed boundary symmetric-difference area and Hausdorff distance in grid units;
- ridge/channel geometry distance against a declared reference where such truth exists;
- unassigned-cell fraction, and the exact spatial distribution of disagreements;
- false-positive and false-negative structural events on labelled sequences.

For an unambiguous, exactly representable discrete fixture, the expected discrete result must match exactly. For analytic continuous fixtures, report discretization error separately and compare convergence across resolutions.

A candidate cannot be marked VALID solely because its own critical-point predicate, partition rules, or discrete-flow invariants pass.

## 4. Scheduling experiments

Compare at least three policies:

- **B0 — Baseline:** fixed N_topo evolution steps.
- **T1 — Rate heuristic:** ADR-0002's tau_i estimate from the field-derived observable and historical slope window.
- **E1 — Epsilon accumulation trigger:** a stability-bound candidate based on the sup-norm difference from the last analyzed field.

### 4.1 Epsilon trigger: scope and conditions

For a fixed domain, grid, scalar-field convention, and compatible persistence construction, the persistence-diagram stability result gives:

d_B(D(z_last), D(z_current)) <= ||z_current - z_last||_infinity = epsilon.

If a feature's persistence is greater than 2 epsilon, its diagram point cannot be matched to the diagonal under this bound. Thus epsilon reaching p*/2 is a conservative trigger for re-analysis when p* is the configured significance threshold.

Operational candidate:

- store z_last for the last full topology analysis;
- each evolution step compute epsilon = max_cell |z_current - z_last|;
- request a full analysis when epsilon >= p*/2 for the relevant scalar field and filtration convention;
- after analysis, reset the reference field and record the diagram/configuration version.

This is a bound on persistence-diagram movement and diagonal matching, not a guarantee that critical-point positions, watershed labels, ridge/channel geometry, feature identities, or intermediate events are unchanged. It does not replace spatial monitoring or event validation.

Preconditions to verify:
- same grid/domain and compatible scalar-field units;
- same filtration and persistence definition;
- no unrecorded remapping, resampling, or change of boundary convention;
- the significance threshold p* is defined in the same units as persistence;
- the implementation's diagram distance and norm use compatible conventions.

If any precondition fails, the trigger is unavailable and must be reported as such, not silently applied.

### 4.2 Rate heuristic stress test

For T1, compare linear and accelerating observables, including s(t)=s0-a t^beta for beta in {1,2,3,4}. Include cases where the observable approaches a declared event condition, cases where it does not, and cases with non-monotonic behavior.

The test must distinguish:
- forecast error in estimated time-to-event;
- missed or late topology analyses;
- analysis count / computational cost;
- false early triggers.

The historical median slope is not a future rate upper bound. No calibrated eta may be claimed to generalize beyond the tested acceleration family and parameter range.

Also test computational-bound conflicts. If the requested interval from a safety rule is below the configured lower computational bound, record that the safety inequality was not satisfied, the effective interval selected, and the resulting guarantee as unavailable. Do not imply both constraints were met.

### 4.3 Fixed versus tracked support

Compare at least two semantics:

- **Fixed spatial support:** observable is sampled over a region anchored to world/grid coordinates.
- **Tracked support:** observable follows a candidate feature using an explicitly named association/tracking rule.

Test feature translation, deformation, near-collision, merge, split, disappearance, and ambiguous identity. Record when the observable becomes undefined, decouples from the feature, jumps to another feature, or has its history reset.

Tracked support must not use an AMBIGUOUS or otherwise unconfirmed identity as authoritative evidence. If the tracker cannot establish a unique association, mark the scheduling signal unavailable and fall back to the declared baseline / non-feature-specific trigger.

Compare signal continuity, event lead time, false trigger rate, missed event rate, and computation count. A fixed support is not assumed inferior; a tracked support is not assumed correct.

## 5. Snapshot state model: orthogonal dimensions

Do not encode quality, freshness, and regional reliability as one mutually exclusive enum. Represent them as independent fields:

- **Quality:** VALID or UNCERTAIN.
- **Freshness:** CURRENT or STALE, relative to an exact field version/hash and extractor configuration.
- **Regional reliability:** a collection of region-scoped results, each RELIABLE or EXTRACTION_UNRELIABLE, with region identifier, method, and diagnostics.

A snapshot may therefore be globally quality-VALID and CURRENT while one region is EXTRACTION_UNRELIABLE. Consumers must query all relevant dimensions.

### 5.1 Permitted use by dimension

- Only quality-VALID, freshness-CURRENT evidence from a reliable region may publish or confirm authoritative structural claims for that region.
- UNCERTAIN evidence is diagnostic only.
- STALE evidence cannot be published as current topology or confirm/reject an event, but may be retained as historical evidence and used as a non-authoritative spatial observation template.
- A stale template may support cheap field-side monitoring only if its provenance, age, transform, and region are explicit. It cannot independently establish current feature identity or trigger a topology rewrite.
- EXTRACTION_UNRELIABLE excludes the affected region from structural confirmation. It must not be interpreted as evidence of a physical transition.
- Unaffected regions remain eligible if their own quality/freshness/reliability requirements pass.

Test a field that advances every evolution step. Verify that freshness invalidation prevents stale publication while old templates can still support bounded field-side observation. Verify that template age and spatial drift eventually disable or refresh the template under a declared policy.

## 6. Regional failure and partition-bias experiments

A region is an experimental unit, not an intrinsic truth. Compare at least:

1. fixed-size overlapping windows in grid coordinates;
2. watershed-aligned regions where a valid watershed reference exists;
3. failure-density clustering as a diagnostic alternative, with clustering parameters recorded.

Do not let a candidate define its own failure regions and then use those same regions as the sole evidence that its failures are acceptably localized.

Inject identical localized and spatially distributed failures, then vary window origin/size, watershed segmentation, and clustering parameters. Report:
- region membership changes;
- failure rate per region and globally;
- area excluded from confirmation;
- cases where a region boundary splits or merges a failure cluster;
- sensitivity of EXTRACTION_UNRELIABLE decisions to the partition scheme.

The primary report must always include grid-level failure masks and global failure counts, independent of region aggregation. If the unreliable-region conclusion changes materially with reasonable partition changes, mark the result partition-sensitive / UNCERTAIN rather than selecting the most favorable partition.

## 7. Identity and event tests

Use pre-labelled synthetic sequences for unchanged features, movement, merge, split, re-pairing, equal-score ambiguity, and spatially close competing features. Document how labels were produced: analytic construction, manual enumeration, or a separately validated reference. A candidate extractor must not supply its own ground truth.

Report matching precision/recall, false-match rate, ambiguity rate, and event attribution precision/recall. Define whether assignment is global or per-feature, how one-to-many conflicts are resolved, and how local ambiguity affects a merge/split event.

Test intermediate events that occur between two analyzed snapshots (for example birth-death-birth and successive capture events). Compare endpoint-only net-change attribution with high-frequency reference snapshots. A final-state difference cannot be assumed to identify every event that occurred in between.

Keep significance persistence p_i distinct from any event-significance threshold unless the experiment explicitly defines and validates their relationship. If thresholds adapt over time, report threshold drift and test whether it creates artificial births/deaths.

## 8. Discrete topology feasibility experiments

### 8.1 Candidate comparison

Compare:
- contour tree / merge tree for scalar-field hierarchy and persistence;
- lightweight critical-point plus watershed representation;
- Morse-Smale / Forman route for richer manifold structure.

State explicitly which outputs each method does and does not provide. Do not treat tree hierarchy, watershed partition, and geometric 1-manifolds as interchangeable.

### 8.2 Forman feasibility spike: minimum completion gate

The spike is complete only when it provides all of the following, or records a specific blocker and a NO-GO / DEFER conclusion:

1. a declared cell complex (cubical or triangulated), including vertex/edge/face incidence and boundary conventions;
2. an explicit mapping/extension from vertex scalar samples to the values or ordering used on higher-dimensional cells, with proof or tests for the required discrete Morse conditions;
3. a deterministic flat/plateau and equal-height treatment, tested on hand-constructed plateaus without silently perturbing the field;
4. a generated discrete gradient field on at least one 4x4 and one 8x8 hand-checkable fixture;
5. checks for valid pairing, acyclicity, and critical-cell classification under the selected formulation;
6. a clear YES / NO / DEFER conclusion on whether persistence pairing is computable and maintainable for the project use case;
7. runtime and memory observations, with limitations stated.

A demo gradient field alone is not a pass. If simulation-of-simplicity or perturbation is used, quantify introduced critical cells and sensitivity to perturbation order. If a watershed-derived construction is used, document its assumptions and whether it preserves the intended field semantics.

### 8.3 Flow compatibility

If the field layer uses MFD/D-infinity routing and a structural candidate uses a Forman/steepest discrete gradient, do not assume their paths or manifolds are equivalent. Either:
- validate each structural claim against the matching method-specific reference; or
- explicitly define and test a cross-method correspondence.

Compare MFD accumulation / watershed outputs with candidate discrete-gradient structures on flat, shallow-slope, and anisotropic fixtures. Report disagreement; do not turn disagreement into a generic support failure without diagnosing the semantic mismatch.

## 9. Performance and scaling

Declare the project's target grid sizes before the benchmark. Minimum comparison set: 256x256, 512x512, and 1024x1024; include 2048x2048 when memory permits. Record CPU, RAM, operating system, Python/runtime versions, dependencies, seed, and input fixture.

Measure separately:
- field-side monitoring;
- topology extraction;
- persistence simplification;
- identity matching;
- consistency validation;
- external correctness comparison.

For each stage report wall time, peak memory, and repeated-run distribution. Fit or report empirical scaling trends across sizes; do not infer target-resolution behavior from 256x256 alone.

Where possible, precompute field-layer routing / watershed arrays and use indexed or constant-time sample lookups for geometry support checks. Still measure the full end-to-end cost and include preprocessing. An optimization is not accepted if it changes semantics without a separate correctness comparison.

Project-specific budgets must be declared before a candidate can pass the cost gate. Until then, report measurements as unqualified, not as a pass.

## 10. Experiment configuration template

The following is a schema sketch, not a set of approved default values. Every run must copy it into a versioned experiment config and fill all required fields. Values marked null must be explicitly supplied or the corresponding test remains exploratory.

```yaml
experiment:
  id: REQUIRED
  hypothesis: REQUIRED
  status: exploratory  # exploratory | calibrated | confirmatory
  code_revision: REQUIRED
  field_fixture: REQUIRED
  ground_truth:
    class: G1  # G1 | G2 | G3 | G4 | G5
    provenance: REQUIRED
    independent_of_candidate: true
    continuous_and_discrete_truth_separated: true

grid:
  width: REQUIRED
  height: REQUIRED
  spacing_x: REQUIRED
  spacing_y: REQUIRED
  boundary_policy: REQUIRED
  connectivity: REQUIRED
  flat_and_tie_policy: REQUIRED

representation:
  candidates: [contour_merge_tree, lightweight_watershed, forman_morse_smale]
  selected_candidate: REQUIRED
  filtration: REQUIRED
  scalar_extension_to_cells: REQUIRED

validation:
  internal_invariants:
    hard_rules: REQUIRED
    soft_metrics: REQUIRED
  external_truth:
    critical_point_metrics: REQUIRED
    pairing_metrics: REQUIRED
    watershed_ari: REQUIRED
    boundary_distance: REQUIRED
    geometry_metrics: REQUIRED
  thresholds:
    value: REQUIRED
    units: REQUIRED
    scale_definition: REQUIRED
    calibration_status: uncalibrated
    provenance: REQUIRED
  regions:
    partition_method: REQUIRED
    parameters: REQUIRED
    sensitivity_sweep: REQUIRED

scheduling:
  policy: REQUIRED  # baseline | rate_heuristic | epsilon_trigger | hybrid
  persistence_threshold: REQUIRED
  epsilon_trigger:
    enabled: false
    norm: infinity
    field_and_filtration_compatibility_checked: false
  rate_heuristic:
    observable: REQUIRED
    support_semantics: REQUIRED  # fixed | tracked
    tracking_rule: REQUIRED
    history_window_steps: REQUIRED
    eta: REQUIRED
  computational_bounds:
    min_interval_steps: REQUIRED
    max_interval_steps: REQUIRED
    bound_conflict_policy: REQUIRED

state_model:
  quality_policy: REQUIRED
  freshness_reference: field_version_and_hash
  stale_template:
    observation_only: true
    max_age_steps: REQUIRED
    drift_limit: REQUIRED
  regional_reliability:
    partition_method: REQUIRED
    failure_budget: REQUIRED

performance:
  hardware: REQUIRED
  software_versions: REQUIRED
  target_grid_sizes: [256, 512, 1024]
  include_2048_if_memory_permits: true
  runtime_budget: REQUIRED
  memory_budget: REQUIRED

decision:
  gates: REQUIRED
  result: REQUIRED  # pass | conditional | fail | inconclusive
  limitations: REQUIRED
  follow_up_or_adr_action: REQUIRED
```

No placeholder is an implicit default. If a required value is missing, the affected gate is not evaluated.

## 11. Failure, retry, and architecture feedback

Every experiment must end with one of four outcomes:

- **PASS:** all pre-registered hard and quantitative gates pass within the tested domain.
- **CONDITIONAL:** no hard failure, but one or more thresholds are uncalibrated or soft budgets are not yet justified.
- **FAIL:** a pre-registered hard gate fails or the candidate contradicts its declared reference.
- **INCONCLUSIVE:** the fixture, ground truth, or measurement method cannot distinguish the competing explanations.

A retry is permitted only when the report names a concrete cause, a changed hypothesis or method, and a new pre-registered test. Repeating the same run without a methodological change does not erase a failure.

Architecture feedback rules:

1. A localized implementation defect may be fixed in the candidate branch and rerun against the same frozen fixtures.
2. A failed method-specific candidate may be deferred while another already-declared candidate is tested; the negative result remains in the report.
3. If evidence changes a core decision in ADR-0002, revise ADR-0002 before implementation proceeds.
4. If the evidence motivates a materially different architecture or replacement decision, create a new ADR (for example ADR-0003) that supersedes or amends ADR-0002 and links the negative results.
5. No experiment result silently changes an ADR, closes Phase 0, or authorizes Phase 1.

## 12. Review outputs and exit criteria

The first review of this plan must check:
- correctness and applicability of the persistence stability argument and its preconditions;
- completeness and independence of the ground-truth protocol;
- separation of internal consistency from external correctness;
- orthogonality of quality, freshness, and regional reliability;
- support semantics and ambiguous-tracking behavior;
- partition-bias controls;
- Forman spike gates and flow compatibility;
- target-grid scaling and cost reporting;
- failure/retry/ADR feedback rules;
- explicit scope boundaries.

The plan may be accepted as an experimental protocol only when each item is answered or explicitly marked deferred with a reason and owner. Acceptance of this plan authorizes only the experiments listed here, not implementation of a selected production topology method.

**Phase boundary:** Phase 0's six outstanding review comments remain independent. This plan does not resolve them. Phase 0 remains open, and Phase 1 is not approved.
