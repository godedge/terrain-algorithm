"""Explicit graph representation inferred from ridge polylines.

This module records endpoint-to-ridge attachments as graph junctions. It is a
geometric topology layer, not a geomorphic validity or drainage solver.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Sequence

from .terrain import Ridge, _require_finite


@dataclass(frozen=True)
class RidgeNode:
    """A graph node located at a ridge endpoint or branch junction."""

    id: str
    x: float
    y: float
    kind: str

    def __post_init__(self) -> None:
        if not self.id:
            raise ValueError("node id must not be empty")
        _require_finite("node x", self.x)
        _require_finite("node y", self.y)
        if self.kind not in {"endpoint", "junction"}:
            raise ValueError("node kind must be 'endpoint' or 'junction'")


@dataclass(frozen=True)
class RidgeEdge:
    """A ridge polyline with ordered graph nodes along its geometry."""

    id: str
    start_node: str
    end_node: str
    points: tuple[tuple[float, float], ...]
    junction_nodes: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.id or not self.start_node or not self.end_node:
            raise ValueError("edge and endpoint ids must not be empty")
        if len(self.points) < 2:
            raise ValueError("an edge needs at least two points")
        if len(set(self.junction_nodes)) != len(self.junction_nodes):
            raise ValueError("junction node ids on an edge must be unique")
        if self.start_node in self.junction_nodes or self.end_node in self.junction_nodes:
            raise ValueError("edge endpoint ids cannot also be interior junctions")
        for point in self.points:
            if len(point) != 2:
                raise ValueError("each edge point must contain exactly two coordinates")
            _require_finite("edge coordinate", point[0])
            _require_finite("edge coordinate", point[1])


@dataclass(frozen=True)
class RidgeGraph:
    """A collection of ridge edges and their shared endpoint/junction nodes."""

    nodes: tuple[RidgeNode, ...]
    edges: tuple[RidgeEdge, ...]

    def __post_init__(self) -> None:
        node_ids = [node.id for node in self.nodes]
        edge_ids = [edge.id for edge in self.edges]
        if len(node_ids) != len(set(node_ids)):
            raise ValueError("node ids must be unique")
        if len(edge_ids) != len(set(edge_ids)):
            raise ValueError("edge ids must be unique")
        known = set(node_ids)
        for edge in self.edges:
            referenced = (edge.start_node, *edge.junction_nodes, edge.end_node)
            if any(node_id not in known for node_id in referenced):
                raise ValueError(f"edge {edge.id} references an unknown node")
        degree = {node_id: 0 for node_id in known}
        for edge in self.edges:
            for node_id in (edge.start_node, *edge.junction_nodes, edge.end_node):
                degree[node_id] += 1
        for node in self.nodes:
            expected = "junction" if degree[node.id] > 1 else "endpoint"
            if node.kind != expected:
                raise ValueError(f"node {node.id} kind must be {expected}")


def _project_point(
    point: tuple[float, float],
    points: tuple[tuple[float, float], ...],
) -> tuple[float, float, float, int, float, float]:
    """Return distance, projected coordinate, segment index, t, and arc key."""
    px, py = point
    best = (math.inf, 0.0, 0.0, 0, 0.0, math.inf)
    travelled = 0.0
    for index, (a, b) in enumerate(zip(points[:-1], points[1:])):
        dx, dy = b[0] - a[0], b[1] - a[1]
        length2 = dx * dx + dy * dy
        length = math.sqrt(length2)
        t = 0.0 if length2 == 0.0 else max(0.0, min(1.0, ((px-a[0])*dx + (py-a[1])*dy) / length2))
        qx, qy = a[0] + t * dx, a[1] + t * dy
        distance = math.hypot(px-qx, py-qy)
        candidate = (distance, qx, qy, index, t, travelled + t * length)
        if candidate[0] < best[0]:
            best = candidate
        travelled += length
    return best[0], best[1], best[2], best[3], best[4], best[5]


def build_ridge_graph(
    ridges: Sequence[Ridge],
    tolerance: float = 1e-5,
) -> RidgeGraph:
    """Infer graph junctions where a ridge endpoint touches another ridge.

    Only endpoint-to-interior attachments are inferred. Crossings between two
    ridge interiors are deliberately not treated as junctions in this slice.
    """
    _require_finite("tolerance", tolerance)
    if tolerance <= 0.0:
        raise ValueError("tolerance must be positive")
    if not ridges:
        raise ValueError("at least one ridge is required")

    # Endpoint records are keyed by (ridge index, endpoint side).
    endpoint_positions: dict[tuple[int, str], tuple[float, float]] = {}
    attachments: list[tuple[int, float, tuple[float, float], tuple[int, str]]] = []
    for ridge_index, ridge in enumerate(ridges):
        for side, point in (("start", ridge.points[0]), ("end", ridge.points[-1])):
            endpoint_positions[(ridge_index, side)] = point
            best = None
            for parent_index, parent in enumerate(ridges):
                if parent_index == ridge_index:
                    continue
                projected = _project_point(point, parent.points)
                distance, qx, qy, segment_index, segment_t, arc = projected
                # Exclude projections at the parent's own endpoints: those are
                # endpoint-to-endpoint coincidences, not interior attachments.
                if distance <= tolerance and tolerance < segment_t < 1.0 - tolerance:
                    candidate = (distance, parent_index, segment_index, segment_t, arc, (qx, qy))
                    if best is None or candidate[0] < best[0]:
                        best = candidate
            if best is not None:
                _, parent_index, _, _, arc, coordinate = best
                attachments.append((parent_index, arc, coordinate, (ridge_index, side)))

    # Quantized coordinate keys make multiple branches at one anchor share a node.
    def key_for(point: tuple[float, float]) -> tuple[int, int]:
        return (round(point[0] / tolerance), round(point[1] / tolerance))

    endpoint_keys: dict[tuple[int, str], tuple[int, int]] = {}
    parent_junctions: dict[int, list[tuple[float, tuple[int, int]]]] = {}
    attached_endpoints = {child_endpoint for _, _, _, child_endpoint in attachments}
    node_coordinates: dict[tuple[int, int], tuple[float, float]] = {}
    for endpoint, point in endpoint_positions.items():
        if endpoint not in attached_endpoints:
            node_key = key_for(point)
            endpoint_keys[endpoint] = node_key
            node_coordinates.setdefault(node_key, point)

    for parent_index, arc, coordinate, child_endpoint in attachments:
        node_key = key_for(coordinate)
        endpoint_keys[child_endpoint] = node_key
        node_coordinates[node_key] = coordinate
        parent_junctions.setdefault(parent_index, []).append((arc, node_key))

    # Assign stable ids by sorted coordinate keys.
    sorted_keys = sorted(node_coordinates)
    node_id_by_key = {key: f"n{index}" for index, key in enumerate(sorted_keys)}
    edge_data: list[tuple[str, str, str, tuple[tuple[float, float], ...], tuple[str, ...]]] = []
    incidence = {node_id: 0 for node_id in node_id_by_key.values()}
    for ridge_index, ridge in enumerate(ridges):
        start_key = endpoint_keys[(ridge_index, "start")]
        end_key = endpoint_keys[(ridge_index, "end")]
        ordered_junctions: list[str] = []
        seen: set[tuple[int, int]] = set()
        for _, node_key in sorted(parent_junctions.get(ridge_index, []), key=lambda item: item[0]):
            if node_key not in seen and node_key not in {start_key, end_key}:
                ordered_junctions.append(node_id_by_key[node_key])
                seen.add(node_key)
        start_id, end_id = node_id_by_key[start_key], node_id_by_key[end_key]
        edge_id = f"e{ridge_index}"
        edge_data.append((edge_id, start_id, end_id, ridge.points, tuple(ordered_junctions)))
        for node_id in (start_id, *ordered_junctions, end_id):
            incidence[node_id] += 1

    nodes = tuple(
        RidgeNode(
            id=node_id_by_key[key],
            x=node_coordinates[key][0],
            y=node_coordinates[key][1],
            kind="junction" if incidence[node_id_by_key[key]] > 1 else "endpoint",
        )
        for key in sorted_keys
    )
    edges = tuple(RidgeEdge(*data) for data in edge_data)
    return RidgeGraph(nodes=nodes, edges=edges)
