# MSE-Land prototype 1: explicit ridge heightfield

## Scope

This branch contains the first executable algorithm slice: a deterministic
heightfield formed from an explicit network of ridge polylines. It does not
implement hydrology, erosion, sediment transport, valley carving, or
multi-resolution feedback.

## Method

For each grid cell p and each ridge polyline r, compute the minimum Euclidean
distance d(p,r) to its line segments. The ridge contribution is

    H_r(p) = C_r exp(-0.5 (d(p,r) / w_r)^2)

where C_r is crest relief and w_r is the Gaussian width. The resulting field is

    H(p) = max(H_base, H_base + max_r H_r(p)) + B(p)

where B is an optional smooth background component. The maximum operator is
used instead of summation so intersecting ridges do not create arbitrarily
large peaks. Optional seeded roughness is disabled by default.

## Coordinate and unit convention

The current prototype uses grid-index coordinates and arbitrary consistent
height units. It is not yet georeferenced. A future physical configuration
must introduce cell spacing in metres and convert all geometric distances
accordingly.

## Known limitations

- A polyline is an input constraint; this version does not discover a natural
  ridge graph or guarantee realistic branching topology.
- Gaussian cross-sections produce rounded ridges, not sharp crests or cliffs.
- There is no valley network or drainage enforcement yet.
- The optional background relief is analytic, not a geological process.
- Complexity is O(N_cells * N_ridge_segments); spatial acceleration is deferred
  until profiling demonstrates a need.

## Local verification

From the repository root:

    python -m pip install -e ".[dev]"
    python -m pytest -q

The code has been authored in this branch but has not been executed in the
authoring environment. The local agent should run the commands above and
report the actual output before this prototype is considered verified.
