import pytest

from mse_land import Ridge
from mse_land.topology import RidgeGraph, build_ridge_graph


def test_branch_endpoint_becomes_shared_junction():
    ridges = (
        Ridge(points=((0.0, 0.0), (10.0, 0.0)), crest=80.0, width=2.0),
        Ridge(points=((5.0, 0.0), (5.0, 4.0)), crest=50.0, width=1.5),
    )
    graph = build_ridge_graph(ridges)

    junctions = [node for node in graph.nodes if node.kind == "junction"]
    assert len(junctions) == 1
    junction = junctions[0]
    assert junction.x == pytest.approx(5.0)
    assert junction.y == pytest.approx(0.0)
    assert graph.edges[0].junction_nodes == (junction.id,)
    assert graph.edges[1].start_node == junction.id


def test_disconnected_ridges_remain_separate_components():
    ridges = (
        Ridge(points=((0.0, 0.0), (4.0, 0.0)), crest=10.0, width=1.0),
        Ridge(points=((8.0, 0.0), (8.0, 4.0)), crest=8.0, width=1.0),
    )
    graph = build_ridge_graph(ridges)
    assert len(graph.nodes) == 4
    assert all(node.kind == "endpoint" for node in graph.nodes)


def test_multiple_branches_can_share_one_junction():
    trunk = Ridge(points=((0.0, 0.0), (10.0, 0.0)), crest=80.0, width=2.0)
    branch_a = Ridge(points=((5.0, 0.0), (5.0, 3.0)), crest=40.0, width=1.0)
    branch_b = Ridge(points=((5.0, 0.0), (5.0, -3.0)), crest=40.0, width=1.0)
    graph = build_ridge_graph((trunk, branch_a, branch_b))
    junctions = [node for node in graph.nodes if node.kind == "junction"]
    assert len(junctions) == 1
    assert len(graph.edges[0].junction_nodes) == 1
    assert graph.edges[1].start_node == graph.edges[2].start_node == junctions[0].id


def test_graph_rejects_unknown_node_references():
    from mse_land.topology import RidgeEdge

    edge = RidgeEdge("e0", "missing-a", "missing-b", ((0.0, 0.0), (1.0, 1.0)))
    with pytest.raises(ValueError, match="unknown node"):
        RidgeGraph(nodes=(), edges=(edge,))


def test_graph_builder_rejects_invalid_tolerance():
    ridge = Ridge(points=((0.0, 0.0), (1.0, 0.0)), crest=10.0, width=1.0)
    with pytest.raises(ValueError):
        build_ridge_graph((ridge,), tolerance=0.0)
