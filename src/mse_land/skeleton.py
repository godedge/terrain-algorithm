"""Seeded procedural construction of a simple hierarchical ridge network.

This is a geometric generator, not a tectonic simulation. It creates one or
more gently perturbed trunk ridges and attaches shorter side ridges to them.
All coordinates are in grid-index units.
"""
from __future__ import annotations

from dataclasses import dataclass
import math

import numpy as np

from .terrain import Ridge


@dataclass(frozen=True)
class RidgeNetworkConfig:
    width: int = 256
    height: int = 256
    seed: int = 7
    trunk_count: int = 1
    branches_per_trunk: int = 4
    trunk_crest: float = 80.0
    branch_crest_ratio: float = 0.62
    ridge_width: float = 9.0
    branch_length_ratio: float = 0.28
    sinuosity: float = 0.08

    def __post_init__(self) -> None:
        if self.width < 8 or self.height < 8:
            raise ValueError("network dimensions must both be >= 8")
        if self.trunk_count < 1 or self.branches_per_trunk < 0:
            raise ValueError("trunk_count must be positive and branch count non-negative")
        if self.trunk_crest < 0 or self.ridge_width <= 0:
            raise ValueError("crest must be non-negative and ridge_width positive")
        if not 0.0 <= self.branch_crest_ratio <= 1.0:
            raise ValueError("branch_crest_ratio must be in [0, 1]")
        if not 0.05 <= self.branch_length_ratio <= 0.6:
            raise ValueError("branch_length_ratio must be in [0.05, 0.6]")
        if not 0.0 <= self.sinuosity <= 0.25:
            raise ValueError("sinuosity must be in [0, 0.25]")


def _clip_point(point: tuple[float, float], width: int, height: int) -> tuple[float, float]:
    return (
        float(np.clip(point[0], 0.0, width - 1.0)),
        float(np.clip(point[1], 0.0, height - 1.0)),
    )


def _sample_polyline(points: tuple[tuple[float, float], ...], t: float) -> tuple[float, float]:
    scaled = float(np.clip(t, 0.0, 1.0)) * (len(points) - 1)
    index = min(int(scaled), len(points) - 2)
    local = scaled - index
    a, b = points[index], points[index + 1]
    return (a[0] + (b[0] - a[0]) * local, a[1] + (b[1] - a[1]) * local)


def generate_ridge_network(config: RidgeNetworkConfig) -> tuple[Ridge, ...]:
    """Create deterministic trunk-and-branch ridge polylines.

    Trunks are broad, gently perturbed chords through the map. Branches attach
    to sampled trunk positions and extend toward alternating sides. This gives
    the heightfield generator a non-empty structural skeleton without asking
    the user to hand-author every polyline.
    """
    rng = np.random.default_rng(config.seed)
    width, height = config.width, config.height
    result: list[Ridge] = []
    base_length = 0.72 * min(width, height)

    for trunk_index in range(config.trunk_count):
        angle = (trunk_index / config.trunk_count) * math.pi + rng.uniform(-0.18, 0.18)
        direction = np.array([math.cos(angle), math.sin(angle)], dtype=np.float64)
        normal = np.array([-direction[1], direction[0]], dtype=np.float64)
        center = np.array(
            [width * rng.uniform(0.38, 0.62), height * rng.uniform(0.38, 0.62)],
            dtype=np.float64,
        )
        length = base_length * rng.uniform(0.82, 1.12)
        controls: list[tuple[float, float]] = []
        for i, t in enumerate(np.linspace(-0.5, 0.5, 7)):
            lateral = rng.normal(0.0, config.sinuosity * min(width, height))
            point = center + direction * (t * length) + normal * lateral
            controls.append(_clip_point((float(point[0]), float(point[1])), width, height))
        trunk_points = tuple(controls)
        trunk = Ridge(
            points=trunk_points,
            crest=config.trunk_crest,
            width=config.ridge_width,
        )
        result.append(trunk)

        for branch_index in range(config.branches_per_trunk):
            # Keep attachments away from the trunk endpoints.
            t = float(rng.uniform(0.16, 0.84))
            anchor = np.array(_sample_polyline(trunk_points, t), dtype=np.float64)
            side = -1.0 if branch_index % 2 == 0 else 1.0
            bend = rng.uniform(-0.35, 0.35)
            branch_angle = math.atan2(normal[1] * side, normal[0] * side) + bend
            branch_direction = np.array(
                [math.cos(branch_angle), math.sin(branch_angle)], dtype=np.float64
            )
            branch_length = min(width, height) * config.branch_length_ratio * rng.uniform(0.7, 1.25)
            branch_points: list[tuple[float, float]] = [_clip_point((float(anchor[0]), float(anchor[1])), width, height)]
            for fraction in (0.35, 0.7, 1.0):
                curvature = normal * (side * config.sinuosity * min(width, height) * fraction * 0.35)
                point = anchor + branch_direction * (branch_length * fraction) + curvature
                branch_points.append(_clip_point((float(point[0]), float(point[1])), width, height))
            # A clipped branch can collapse at the boundary; discard degenerate geometry.
            if any(
                math.dist(branch_points[i], branch_points[i + 1]) > 1e-6
                for i in range(len(branch_points) - 1)
            ):
                result.append(
                    Ridge(
                        points=tuple(branch_points),
                        crest=config.trunk_crest * config.branch_crest_ratio,
                        width=config.ridge_width * rng.uniform(0.72, 0.95),
                    )
                )

    return tuple(result)
