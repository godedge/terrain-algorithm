# Input validation hardening (Phase-1c experiment)

## Scope

This slice hardens the public configuration and ridge data objects used by the
first two geometry prototypes. It does not add terrain processes or change the
heightfield/ridge-generation algorithms.

## Changes

- Reject NaN and positive/negative infinity in elevations, widths, ratios,
  roughness, sinuosity, and ridge coordinates.
- Require dimensions, seeds, trunk counts, and branch counts to be integer
  values; booleans are rejected even though Python treats them as integers.
- Keep existing valid defaults and parameter ranges unchanged.
- Add focused regression tests for non-finite values and malformed integer
  configuration.

## Why this matters

Invalid floating-point inputs can bypass ordinary range comparisons (notably
NaN), then propagate into generated geometry or numerical arrays. Non-integer
dimensions can fail later inside NumPy with less useful errors. Rejecting these
values at the configuration boundary makes failures deterministic and local.

## Validation request

Run the complete test suite on the target environment and report the exact
Python/NumPy versions, test summary, and working-tree status. Also run the
existing 256x256 seeded ridge-network-to-heightfield smoke test.

## Limitations

This is input validation only. It does not establish geomorphic plausibility,
ridge topology, watershed structure, hydrology, erosion, sediment transport,
or mass conservation. It does not resolve the open Phase-0 review.
