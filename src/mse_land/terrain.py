"""Deterministic heightfield generation from an explicit ridge network.

This is a deliberately small Phase-1 experiment, not an erosion or hydrology
solver. Coordinates are expressed in grid-index units (x, y); elevations and
ridge widths use the same arbitrary vertical/planimetric unit.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Sequence

import numpy as np
from numpy.typing import NDArray


def _require_integer(name: str, value: int, minimum: int) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, np.integer)) or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")


def _require_finite(name: str, value: float) -> None:
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite")


@dataclass(frozen=True)
class Ridge:
    """A ridge polyline with a crest elevation and Gaussian half-width."""

    points: tuple[tuple[float, float], ...]
    crest: float
    width: float

    def __post_init__(self) -> None:
        if len(self.points) < 2:
            raise ValueError("a ridge needs at least two points")
        _require_finite("ridge crest", self.crest)
        _require_finite("ridge width", self.width)
        if self.width <= 0:
            raise ValueError("ridge width must be positive")
        if self.crest < 0:
            raise ValueError("ridge crest must be non-negative")
        if any(len(point) != 2 for point in self.points):
            raise ValueError("each ridge point must contain exactly two coordinates")
        if any(not math.isfinite(float(v)) for point in self.points for v in point):
            raise ValueError("ridge coordinates must be finite")


@dataclass(frozen=True)
class TerrainConfig:
    width: int = 256
    height: int = 256
    base_elevation: float = 0.0
    background_relief: float = 0.0
    seed: int = 7
    roughness: float = 0.0

    def __post_init__(self) -> None:
        _require_integer("width", self.width, 2)
        _require_integer("height", self.height, 2)
        _require_integer("seed", self.seed, 0)
        for name, value in (
            ("base_elevation", self.base_elevation),
            ("background_relief", self.background_relief),
            ("roughness", self.roughness),
        ):
            _require_finite(name, value)
        if self.base_elevation < 0 or self.background_relief < 0:
            raise ValueError("elevations must be non-negative")
        if not 0.0 <= self.roughness <= 1.0:
            raise ValueError("roughness must be in [0, 1]")


def _distance_to_polyline(
    xx: NDArray[np.float64],
    yy: NDArray[np.float64],
    points: Sequence[tuple[float, float]],
) -> NDArray[np.float64]:
    """Return minimum Euclidean distance from each grid point to segments."""
    best = np.full(xx.shape, np.inf, dtype=np.float64)
    for (x0, y0), (x1, y1) in zip(points[:-1], points[1:]):
        dx, dy = x1 - x0, y1 - y0
        denom = dx * dx + dy * dy
        if denom == 0:
            t = np.zeros_like(xx)
        else:
            t = np.clip(((xx - x0) * dx + (yy - y0) * dy) / denom, 0.0, 1.0)
        px, py = x0 + t * dx, y0 + t * dy
        d2 = (xx - px) ** 2 + (yy - py) ** 2
        best = np.minimum(best, d2)
    return np.sqrt(best)


def generate_heightfield(
    config: TerrainConfig,
    ridges: Sequence[Ridge],
) -> NDArray[np.float64]:
    """Generate a heightfield by taking the maximum influence of ridge forms.

    Each ridge contributes crest * exp(-0.5 * (distance / width)^2).
    Taking the maximum (rather than summing) prevents intersections from
    creating unbounded artificial peaks. Optional seeded roughness is a
    small multiplicative perturbation and defaults to disabled.
    """
    if not ridges:
        raise ValueError("at least one ridge is required")

    y, x = np.mgrid[0 : config.height, 0 : config.width]
    xx = x.astype(np.float64)
    yy = y.astype(np.float64)
    field = np.full((config.height, config.width), config.base_elevation, dtype=np.float64)

    for ridge in ridges:
        distance = _distance_to_polyline(xx, yy, ridge.points)
        influence = ridge.crest * np.exp(-0.5 * (distance / ridge.width) ** 2)
        field = np.maximum(field, config.base_elevation + influence)

    if config.background_relief:
        nx = xx / max(config.width - 1, 1)
        ny = yy / max(config.height - 1, 1)
        broad = np.sin(np.pi * nx) ** 2 * np.sin(np.pi * ny) ** 2
        field += config.background_relief * broad

    if config.roughness:
        rng = np.random.default_rng(config.seed)
        noise = rng.standard_normal(field.shape)
        amplitude = config.roughness * max(float(np.ptp(field)), 1.0) * 0.02
        field += amplitude * noise

    if not np.isfinite(field).all():
        raise FloatingPointError("generated terrain contains NaN or infinity")
    return field
