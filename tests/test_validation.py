import math

import pytest

from mse_land import Ridge, RidgeNetworkConfig, TerrainConfig


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf])
def test_network_config_rejects_non_finite_parameters(value):
    with pytest.raises(ValueError):
        RidgeNetworkConfig(trunk_crest=value)
    with pytest.raises(ValueError):
        RidgeNetworkConfig(sinuosity=value)


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf])
def test_terrain_config_rejects_non_finite_parameters(value):
    with pytest.raises(ValueError):
        TerrainConfig(background_relief=value)
    with pytest.raises(ValueError):
        TerrainConfig(roughness=value)


@pytest.mark.parametrize("kwargs", [
    {"width": 12.5},
    {"height": True},
    {"seed": -1},
    {"trunk_count": 1.5},
    {"branches_per_trunk": -1},
])
def test_network_config_rejects_invalid_integer_fields(kwargs):
    with pytest.raises(ValueError):
        RidgeNetworkConfig(**kwargs)


@pytest.mark.parametrize("kwargs", [
    {"width": 32.5},
    {"height": False},
    {"seed": -2},
])
def test_terrain_config_rejects_invalid_integer_fields(kwargs):
    with pytest.raises(ValueError):
        TerrainConfig(**kwargs)


@pytest.mark.parametrize("kwargs", [
    {"crest": math.nan},
    {"crest": math.inf},
    {"width": math.inf},
])
def test_ridge_rejects_non_finite_parameters(kwargs):
    params = {"points": ((0, 0), (1, 1)), "crest": 10.0, "width": 2.0}
    params.update(kwargs)
    with pytest.raises(ValueError):
        Ridge(**params)
