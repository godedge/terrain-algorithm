# Prototype 3: explicit ridge graph topology

## Purpose

This experiment adds a graph view over existing ridge polylines. It identifies
ridge endpoints that touch the interior of another ridge and represents that
location as a shared junction node. Each ridge remains a geometric edge with
its original polyline; junction IDs are recorded in order along the edge.

## Data model

- `RidgeNode`: stable ID, 2D position, and kind (`endpoint` or `junction`).
- `RidgeEdge`: stable ID, start/end node IDs, source polyline, and ordered
  interior junction node IDs.
- `RidgeGraph`: validates unique IDs, references, and node degree/kind
  consistency.
- `build_ridge_graph`: converts a sequence of `Ridge` objects into this
  representation using a configurable geometric tolerance.

The existing `generate_ridge_network` and `generate_heightfield` APIs remain
unchanged. Call `build_ridge_graph(generate_ridge_network(config))` to inspect
the inferred graph.

## Scope and limitations

This is an explicit connectivity representation, not a claim that the
generated network is geomorphologically realistic. The current inference only
detects an endpoint lying on the interior of another ridge. It does not detect
interior-to-interior crossings, resolve overlapping or nearly parallel ridges,
infer peaks/saddles, construct valleys or watersheds, or simulate uplift and
erosion. The tolerance is expressed in the same planimetric units as ridge
coordinates.

A future topology stage should replace geometric inference with construction
that emits graph nodes and edges directly, avoiding ambiguity when ridge
segments cross or overlap. No hydrology, sediment transport, mass conservation,
or Phase-0 review item is addressed here.

## Local verification

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
```
