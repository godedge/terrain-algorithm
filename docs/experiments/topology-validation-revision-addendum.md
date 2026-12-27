# Topology Validation Plan — Required Revision Addendum

- **Status:** Required revisions to PR #9; this addendum supersedes conflicting operational details in the original plan.
- **Parent plan:** [topology-validation-plan.md](topology-validation-plan.md)
- **Scope:** Experimental protocol only. This does not close Phase 0, approve Phase 1, select a production topology representation, or authorize merging PR #8 or PR #9.

## 1. Execution boundary: analytic evolution driver first

The repository does not yet contain the production field-layer evolution, erosion/deposition, or MFD/D-infinity routing systems. The first scheduling and event experiments must therefore not depend on an implementation that does not exist.

The first experimental round uses an **analytic_parametric** driver: a declared function z(x,y;t) with explicit parameters and event times that are analytically known or independently enumerated. This is a controlled test driver for scheduling, identity, and event attribution only. It is not a geomorphological process model and cannot validate physical evolution.

Every driver records its type, expression or generator revision, parameter grid, event-time truth, grid and units, seed where relevant, and content hash. Supported driver values are analytic_parametric, field_layer_stub, and real_field_layer. The initial protocol permits analytic_parametric only. A field_layer_stub is exploratory and must not silently stand in for validated erosion or routing. Real field-layer experiments remain deferred until the corresponding project modules exist and pass their own validation.

Any experiment requiring production MFD/D-infinity routing, SPACE-like evolution, or mass-conserving field updates is **NO-GO / DEFER** until those dependencies exist and are independently validated. Do not write a temporary unvalidated MFD implementation and then use it as ground truth or as a method-comparison authority. The original plan's §8.3 MFD/Forman flow-compatibility experiment is deferred until this dependency gate is satisfied.

## 2. Frozen truth-artifact contract

Truth artifacts are immutable inputs. A minimal fixture package contains:

- truth.json: schema version, fixture ID, generator name/revision, provenance, declaration timestamp, grid and topology conventions, and SHA-256 for each payload;
- critical_points.json: stable fixture-local IDs, coordinates/cells, type, and equivalence-class information where uniqueness is not defined;
- pairings.json: paired feature IDs, pairing convention, persistence values, and units;
- basin_labels.npy: integer label array plus an explicit reserved value for unassigned cells;
- boundary_mask.npy and, where applicable, separatrix_mask.npy;
- events.json: ordered events with time, type, participating feature IDs, lineage links, and analytic/manual truth source.

The truth generator must be independent of candidate modules and must not import them. The loader verifies every payload hash before use and opens artifacts read-only. Record both continuous analytic truth and sampled-grid discrete truth where both exist. Event schemas distinguish birth, death, movement, merge, split, capture, and re-pairing; event identity and lineage are frozen before candidate execution.

A boolean such as independent_of_candidate: true is not sufficient evidence of independence. Static import checks are useful guards, but reviewers must also inspect shared conventions and helper logic for correlated errors.

## 3. Candidate-neutral TopologySnapshot contract

Each candidate adapter emits a versioned snapshot with:

- field version/hash, grid/domain, units, boundary/connectivity/flat policies;
- extractor name/version/config hash and snapshot timestamp;
- quality and freshness fields plus region-scoped reliability records;
- critical_points, pairings, basin_labels, segments, and region_masks where the candidate provides them;
- an explicit capability map distinguishing provided, not_provided, and not_applicable.

A missing capability must never be encoded as an empty list: an empty list means the method computed the quantity and found no items. Candidate-specific pairing concepts retain a method/convention label; unlike pairing semantics must not be compared as if interchangeable. Adapters may normalize field names and units but must not invent missing structures.

## 4. Epsilon-trigger theorem contract and blind-spot tests

For a fixed finite cell/simplicial complex K, a fixed filtration construction, and two compatible scalar functions f and g on that same construction, the persistence-diagram stability result gives:

d_B(D(f), D(g)) <= ||f - g||_infinity.

For sampled grids, declare exactly how vertex samples induce filtration values. If values are extended to cells or interpolated over a geometric domain, state that rule and establish that measured epsilon bounds the corresponding function difference. For fixed nonnegative linear interpolation weights summing to one, the maximum vertex-wise difference bounds the interpolated difference; do not add an arbitrary Lipschitz factor unless the chosen extension requires one.

The operational epsilon is max(abs(z_current - z_last)) over declared discrete field samples. It may be used in the stability inequality only when the persistence construction uses a compatible extension for which this discrete maximum is a valid upper bound. Different grids, complexes, filtrations, boundary conventions, or field-to-cell extensions are not covered merely because array shapes match.

The standard bottleneck distance uses the L-infinity point metric. The distance of a persistence point (birth, death) to the diagonal is persistence/2 under this metric. Therefore persistence > 2 epsilon is the correct sufficient condition for that point not to be matched to the diagonal under the stability bound. Do not replace this with a square-root-of-two factor.

Define p* as the pre-registered minimum persistence retained as significant for this experiment. It is not an unspecified minimum over all raw diagram points. Persistence and epsilon must use the same scalar units and scale, normally vertical elevation units for an unnormalized elevation filtration. Any normalization, rank transform, or weighting requires an explicit validated conversion. Record persistence_threshold, event_significance_threshold, persistence_units, filtration, norm, and the relationship between persistence and event thresholds (identical or distinct_with_validation). The program asserts unit/scale compatibility before enabling E1. If an assertion cannot be established, E1 is unavailable.

Run the same labelled event sequences against B0, T1, and E1. Add a **non-monotonic epsilon round-trip** fixture in which an analytic field passes through a transient capture/merge or separatrix event and later returns close to its initial field. Measure maximum epsilon relative to the last full analysis, event recall, missed-event count, and analysis count. The high-frequency reference sequence comes from the analytic event construction, not candidate snapshots. Report E1 round-trip misses separately. The stability theorem is an endpoint diagram bound, not a no-missed-events guarantee.

## 5. Geometry truth and metrics

For geometric references, record geometry_truth_source as G1_ANALYTIC, G2_ENUMERATED, or G4_VALIDATED_WITH_G1_G2. If a metric has no defensible reference at a given resolution, list it in skipped_metrics with a machine-readable reason; omission is not zero error and cannot count as a pass.

At larger resolutions, a declared resolution-convergence study is convergence evidence, not absolute geometric correctness truth. Report boundary symmetric-difference area and both directed boundary distances where applicable. Hausdorff distance must state the grid adjacency/rasterization convention; add a robust percentile distance (at least the 95th percentile) so a single outlier does not dominate the only reported geometric statistic. ARI measures partition agreement, not boundary location. Pairing precision/recall measures identity agreement, not persistence-value accuracy; report persistence-value error separately where reference truth supports it.

## 6. Failure injection and region sensitivity

Every injected failure declares target_layer (critical_point, pairing, basin_label, boundary_mask, manifold_segment, or provenance), a frozen injection mask/artifact, and its SHA-256. "Identical failure" means the same target layer, affected IDs/cells, and corruption operation, not merely the same number of altered values.

The first minimum sensitivity sweep includes at least four window origins, three window sizes, and two declared clustering parameter settings where those methods apply. Report the full sweep rather than only its best outcome. The material-change criterion is pre-registered in the experiment config. If no calibrated numeric criterion exists, any reliability-state flip across reasonable partitions forces partition-sensitive / UNCERTAIN.

## 7. Performance protocol for Windows and feature matching

Separate correctness_grid_sizes from scaling_grid_sizes. Correctness fixtures begin at 4x4 and 8x8, with 32x32 analytic convergence cases where useful. Scaling measurements use 256x256, 512x512, and 1024x1024; 2048x2048 is optional and cost-only, never a correctness gate. Run scaling only for candidates that pass the applicable small-fixture correctness gate. Declare max_experiments_budget and pre-register repetitions to prevent an unbounded Cartesian product.

For each measured stage, use at least five repetitions after a declared warm-up and report median and interquartile range. Report per-stage empirical scaling trends and, where enough sizes exist, log-log slope and fit quality. Measure monitoring, extraction, simplification, identity matching, consistency validation, external correctness, and preprocessing separately.

On Windows, psutil's peak working-set value is a process-lifetime high-water mark; do not present the same cumulative value as an independent peak for each sequential stage. Prefer isolated child processes per measured stage or sample process working-set during that stage. Use tracemalloc only as a supplementary Python-allocation measure, not as the sole NumPy memory measure. Record BLAS thread settings; compare a fixed single-thread run with the configured/default thread mode when evaluating repeatability.

Identity matching reports feature count and association candidate/matrix size. If a dense n-by-n matrix is used, report estimated and observed memory and matching time. Measure feature-count growth with resolution. Evaluate spatial/radius pruning or sparse candidate generation before large-scale runs; do not assume feature count grows with grid cell count.

## 8. Configuration and output evidence

The Draft 2020-12 JSON Schema at
`docs/experiments/schemas/topology-experiment.schema.json` is the single
authoritative configuration contract. The former YAML sketch in the plan is
superseded. The canonical positive and negative fixtures are:

- `docs/experiments/examples/example.config.valid.yaml`
- `docs/experiments/examples/example.config.invalid.yaml`

S0.0 adds the following executable contract artifacts:

- `tools/experiments/validate_topology_config.py`
- `tests/experiments/test_topology_config_schema.py`
- `requirements-experiments.txt`
- `.github/workflows/topology-config-contract.yml`

The validator checks Draft 2020-12 schema validity, parses YAML safely, and
uses a JSON Schema `FormatChecker`. Schema version 1.0 permits only the
`analytic_parametric` driver; conditional driver inputs are non-null and
non-empty. Confirmatory/calibrated configurations require calibrated
thresholds. PASS requires calibrated thresholds, a calibrated or confirmatory
status, all declared gates passing, and no skipped metric that is also listed
as required. G4/G5 cannot produce correctness PASS. Repetition and grid-size
minimums are enforced by the schema.

The date-time format is syntactically checked. The temporal assertion
`declared_at <= run_start` remains a runtime preflight requirement and is not
claimed as implemented by S0.0. Likewise, S0.0 does not yet verify that driver
entrypoints or truth payloads exist, recompute payload hashes, freeze resolved
configuration hashes, or provide an immutable ledger. Those belong to later
S0 steps.

A schema-valid configuration is necessary but not sufficient to execute an
experiment. Before execution, runtime preflight must verify driver availability,
driver output shape/dtype/finiteness, fixture existence, every payload hash,
truth pre-registration time, and code/config revisions. Missing or mismatched
evidence must stop execution; it must never be silently interpreted as zero
error or PASS.

## 9. Experiment matrix and staged execution

S0 is split into independently reviewable deliverables. Completing one step
does not imply that the next step is ready.

- **S0.0 — Configuration contract (implemented on
  `experiments/s0-0-config-contract`; pending local execution and independent
  review):** authoritative schema, positive/negative YAML examples, validator,
  regression tests, and CI. This step validates configuration shape and
  selected cross-field constraints only.
- **S0.1 — Driver and frozen truth artifacts (not yet implemented):** analytic
  driver entrypoint, 4x4 and 8x8 frozen fixtures, manifest and payload-level
  hashes, independent-generator checks, and destructive hash/pre-registration
  tests.
- **S0.2 — Candidate-neutral snapshot contract (not yet implemented):**
  standalone snapshot schema and read-only adapter smoke tests, including
  explicit capability semantics so unsupported output cannot masquerade as an
  empty computed result.
- **S0.3 — Evidence, ledger, and measurement harness (not yet implemented):**
  metrics/timings/environment/artifact schemas, immutable hash-chained JSONL
  ledger, retry linkage, stage-completeness checks, and Windows measurement
  probes.

**S0 exit gate:** all S0.0–S0.3 artifacts must exist; their positive tests and
destructive negative tests must pass on a clean checkout; and the local
execution report must show no formal-repository modifications. Deleting any
required S0 artifact must cause preflight to stop with `S0_INCOMPLETE`.
Until this gate is met, S1/S2/S3 outcomes are restricted to INCONCLUSIVE and
must not be represented as topology correctness or scheduling evidence.

- **S1 — Small-fixture correctness:** one lightweight critical-point +
  watershed candidate, 4x4/8x8 fixtures, external correctness metrics, and
  adversarial self-consistent-but-wrong cases. A small-fixture hard failure
  blocks scaling.
- **S2 — Scheduling:** B0/T1/E1 on identical analytic sequences, with
  non-monotonic round-trip and intermediate events. Compare event recall at
  matched analysis cost and report the recall/cost Pareto frontier; report
  missed events and total cost separately.
- **S3 — Scaling:** only S1-passing candidates, 256/512/1024; 2048 optional
  cost-only.
- **Deferred:** full Forman feasibility spike, production MFD/Forman flow
  compatibility, full partition sensitivity matrix, G5 plausibility, and
  all-candidate full matrix. Each deferred item must state dependency, reason,
  and owner.

The lightweight candidate is the first implementation slice for cost and
execution reasons only. It is not preselected as the final representation. No
candidate receives architecture preference from being tested first.

## 10. Required non-claims

Reports must not claim:
1. epsilon trigger or persistence stability guarantees no missed topology events;
2. G4 reference implementation, candidate-generated high-frequency snapshots, or temporary unvalidated MFD code is independent truth;
3. exploratory or conditional results equal correctness PASS;
4. one grid size proves target-resolution scalability;
5. any candidate has been selected, Forman is feasible, or MFD and Forman flows are equivalent;
6. internal consistency implies external correctness;
7. thresholds are calibrated or universal without calibration evidence;
8. EXTRACTION_UNRELIABLE means a physical transition occurred;
9. performance optimization preserved semantics without an independent equivalence comparison;
10. this plan closes Phase 0, approves Phase 1, or authorizes merging PR #8 or PR #9.

## 11. Scope and ownership

This addendum authorizes no production implementation. The local Agent may execute only explicitly approved S0 checks and report reproducible logs; it must not invent missing drivers, ground truth, or thresholds, write core project algorithms, or modify the formal repository. GPT-6 remains responsible for project code and documentation changes. Yuanbao HY4 independently reviews engineering and experimental validity. DeepSeek is not a required PR-review gate in the current workflow. The user retains final approval.

Phase 0's six outstanding review comments remain independent. Phase 0 remains open, and Phase 1 is not approved.
