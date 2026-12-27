import numpy as np

from mse_land import RidgeNetworkConfig, generate_ridge_network


def test_network_is_deterministic_for_a_seed():
    config = RidgeNetworkConfig(width=160, height=180, seed=42)
    a = generate_ridge_network(config)
    b = generate_ridge_network(config)
    assert a == b


def test_network_contains_trunks_and_requested_branches():
    config = RidgeNetworkConfig(trunk_count=2, branches_per_trunk=3, seed=9)
    network = generate_ridge_network(config)
    assert len(network) == 8


def test_all_points_are_inside_the_heightfield():
    config = RidgeNetworkConfig(width=96, height=80, seed=17, trunk_count=3)
    network = generate_ridge_network(config)
    for ridge in network:
        for x, y in ridge.points:
            assert 0.0 <= x <= config.width - 1
            assert 0.0 <= y <= config.height - 1


def test_generated_network_can_drive_heightfield():
    from mse_land import TerrainConfig, generate_heightfield

    network_config = RidgeNetworkConfig(width=96, height=80, seed=3)
    terrain_config = TerrainConfig(width=96, height=80)
    field = generate_heightfield(terrain_config, generate_ridge_network(network_config))
    assert field.shape == (80, 96)
    assert field.dtype == np.float64
    assert np.isfinite(field).all()


def test_invalid_branch_parameters_are_rejected():
    import pytest

    with pytest.raises(ValueError):
        RidgeNetworkConfig(branch_crest_ratio=1.5)
