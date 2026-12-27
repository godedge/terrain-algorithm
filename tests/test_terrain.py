import numpy as np
import pytest

from mse_land import Ridge, TerrainConfig, generate_heightfield


def sample_ridges():
    return [
        Ridge(points=((12, 20), (70, 42), (140, 30)), crest=80, width=9),
        Ridge(points=((70, 42), (90, 100), (120, 150)), crest=55, width=7),
    ]


def test_shape_dtype_and_finite_values():
    result = generate_heightfield(TerrainConfig(160, 180), sample_ridges())
    assert result.shape == (180, 160)
    assert result.dtype == np.float64
    assert np.isfinite(result).all()


def test_ridge_crests_are_higher_than_distant_background():
    result = generate_heightfield(TerrainConfig(160, 180), sample_ridges())
    assert result[42, 70] > result[170, 150]


def test_seeded_roughness_is_reproducible():
    config = TerrainConfig(80, 90, seed=123, roughness=0.5)
    a = generate_heightfield(config, sample_ridges())
    b = generate_heightfield(config, sample_ridges())
    np.testing.assert_array_equal(a, b)


def test_invalid_ridge_width_is_rejected():
    with pytest.raises(ValueError):
        Ridge(points=((0, 0), (1, 1)), crest=10, width=0)


def test_empty_ridge_network_is_rejected():
    with pytest.raises(ValueError):
        generate_heightfield(TerrainConfig(8, 8), [])
