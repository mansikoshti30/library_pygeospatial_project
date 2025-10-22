# tests/test_geometry.py
import math
import pytest

from pygeospatial import (
    distance_2d,
    distance_3d,
    polygon_area,
    haversine_distance,
    deg_to_meters_equirectangular,
    polygon_area_on_earth,
)


def approx(a, b, tol=1e-6):
    return abs(a - b) <= tol

def test_distance_2d_basic():
    assert approx(distance_2d((0, 0), (3, 4)), 5.0)


def test_distance_2d_invalid():
    with pytest.raises(ValueError):
        distance_2d((0, 0, 0), (1, 2))  # wrong dimensions

def test_distance_3d_basic():
    assert approx(distance_3d((0, 0, 0), (1, 2, 2)), 3.0)


def test_distance_3d_invalid():
    with pytest.raises(ValueError):
        distance_3d((0, 0), (1, 2, 3))  # wrong dimensions

def test_polygon_area_square():
    pts = [(0, 0), (2, 0), (2, 2), (0, 2)]  # 2x2 square
    assert approx(polygon_area(pts), 4.0)

def test_polygon_area_triangle():
    # right triangle (0,0),(4,0),(4,3) -> area = 0.5*4*3 = 6
    pts = [(0, 0), (4, 0), (4, 3)]
    assert approx(polygon_area(pts), 6.0)

def test_polygon_area_invalid():
    with pytest.raises(ValueError):
        polygon_area([(0, 0), (1, 1)])  # fewer than 3 points

def test_haversine_distance_known_range():
    # Delhi (28.6139, 77.2090) -> Mumbai (19.0760, 72.8777)
    d = haversine_distance(28.6139, 77.2090, 19.0760, 72.8777)
    # expected ~ 1150000 m (1,150 km) — allow wide bounds
    assert 1_100_00 < d < 1_600_000  # loose bounds to avoid fragility

def test_haversine_zero():
    # same point -> zero distance
    assert approx(haversine_distance(0.0, 0.0, 0.0, 0.0), 0.0)

def test_deg_to_meters_values():
    lon_m, lat_m = deg_to_meters_equirectangular(0.0)
    # at equator, lon_m and lat_m should be roughly 111km per deg
    assert 110000 < lon_m < 112000
    assert 110000 < lat_m < 112000

    lon_m45, lat_m45 = deg_to_meters_equirectangular(45.0)
    # longitude meters-per-degree should shrink with latitude
    assert lon_m45 < lon_m

def test_deg_to_meters_return_types():
    lon_m, lat_m = deg_to_meters_equirectangular(10.0)
    assert isinstance(lon_m, float) and isinstance(lat_m, float)

def test_polygon_area_on_earth_small_square():
    # small square ~0.01 deg near lat 28 -> area should be positive and reasonable
    poly = [(77.0, 28.0), (77.01, 28.0), (77.01, 28.01), (77.0, 28.01)]
    area_m2 = polygon_area_on_earth(poly)
    assert area_m2 > 0
    # roughly (1.11km * 1.11km) ~ 1.23e6 m2 for 0.01 deg each side; accept wide bounds
    assert 20_000 < area_m2 < 2_000_000

def test_polygon_area_on_earth_invalid():
    with pytest.raises(ValueError):
        polygon_area_on_earth([(77.0, 28.0), (77.01, 28.01)])  # only 2 points
