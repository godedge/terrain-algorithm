# Prototype 2: automatic trunk-and-branch ridge skeleton

## Purpose

This slice removes the need to manually draw every ridge polyline. A seeded
procedural generator creates one or more gently perturbed trunk ridges, then
attaches shorter side ridges at sampled points along each trunk. The resulting
`Ridge` objects can be passed directly to `generate_heightfield`.

## Parameters

- `trunk_count`: number of main ridge lines.
- `branches_per_trunk`: requested side branches per trunk.
- `trunk_crest` and `branch_crest_ratio`: relative structural relief.
- `ridge_width`: Gaussian cross-section width used by the heightfield stage.
- `branch_length_ratio`: branch length relative to the smaller map dimension.
- `sinuosity`: bounded lateral perturbation.
- `seed`: deterministic random seed.

## Deliberate limitations

This is a geometric skeleton generator, not a tectonic or geomorphological
simulation. It does not yet solve ridge collisions, drainage divides, valley
networks, peak/saddle hierarchy, uplift fields, or mass conservation. Multiple
trunks are independently placed and may overlap. Clipping keeps coordinates
inside the raster but can shorten branches near map edges.

The output should be treated as a controllable starting structure for visual
experiments, not as physically validated terrain.

## Local verification

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```
