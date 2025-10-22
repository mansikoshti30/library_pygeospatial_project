from math import sqrt, radians, sin, cos, atan2
from typing import Tuple


def distance_2d(p1: tuple, p2: tuple) -> float:
    """2D Euclidean distance between (x,y) tuples."""
    if len(p1) != 2 or len(p2) != 2:
        raise ValueError("distance_2d expects 2D points (x,y)")
    x1, y1 = p1
    x2, y2 = p2
    return sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)


def distance_3d(p1: tuple, p2: tuple) -> float:
    """3D Euclidean distance between (x,y,z) tuples."""
    if len(p1) != 3 or len(p2) != 3:
        raise ValueError("distance_3d expects 3D points (x,y,z)")
    x1, y1, z1 = p1
    x2, y2, z2 = p2
    return sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2 + (z2 - z1) ** 2)


def polygon_area(points: list) -> float:
    """
    Area of a polygon using shoelace formula.
    points: list of (x,y) tuples. Must have >= 3 points.
    Returns absolute area in same coordinate units^2.
    """
    if len(points) < 3:
        raise ValueError("polygon_area requires at least 3 points")
    area = 0.0
    n = len(points)
    for i in range(n):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % n]
        area += x1 * y2 - x2 * y1
    return abs(area) / 2.0


# Geodesic helpers (lat/lon)

def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Haversine great-circle distance between two points given in degrees.
    Returns distance in meters.
    Accurate for most use-cases (short → continental). For extreme precision use pyproj.Geod.
    """
    # Earth radius in meters (mean)
    EARTH_RADIUS_M = 6371008.8

    # convert to radians
    φ1, φ2 = radians(lat1), radians(lat2)
    Δφ = radians(lat2 - lat1)
    Δλ = radians(lon2 - lon1)

    a = sin(Δφ / 2.0) ** 2 + cos(φ1) * cos(φ2) * sin(Δλ / 2.0) ** 2
    c = 2 * atan2(a ** 0.5, (1 - a) ** 0.5)
    return EARTH_RADIUS_M * c


def deg_to_meters_equirectangular(lat_deg: float) -> Tuple[float, float]:
    """
    Returns approximate meters-per-degree at given latitude (lon_m_per_deg, lat_m_per_deg)
    using simple spherical model. Good for moderate areas.
    """
    # 1 degree latitude ≈ 111.32 km constant-ish
    lat_m = 111132.954 - 559.822 * cos(2 * radians(lat_deg)) + 1.175 * cos(4 * radians(lat_deg))
    # 1 degree longitude depends on latitude
    lon_m = 111412.84 * cos(radians(lat_deg)) - 93.5 * cos(3 * radians(lat_deg))
    return lon_m, lat_m


def polygon_area_on_earth(latlon_points: list) -> float:
    """
    Approximate area (in square meters) of a polygon defined by [(lon, lat), ...] in degrees.
    Approach:
      - compute a mean latitude for the polygon,
      - convert degrees -> meters using equirectangular approx (lon scaled by cos(mean_lat)),
      - compute planar shoelace area in meters.
    Accuracy: good for small-to-medium polygons (city / regional). For large polygons or polar regions,
    use pyproj / geographiclib for accurate geodesic area.
    """
    if len(latlon_points) < 3:
        raise ValueError("polygon_area_on_earth requires >= 3 (lon, lat) points")

    # unpack lons/lats (we expect (lon, lat) order)
    lons = [p[0] for p in latlon_points]
    lats = [p[1] for p in latlon_points]
    mean_lat = sum(lats) / len(lats)

    lon_m_per_deg, lat_m_per_deg = deg_to_meters_equirectangular(mean_lat)

    # convert to planar meter coordinates (x = lon_m, y = lat_m)
    pts_m = [((lon - lons[0]) * lon_m_per_deg, (lat - lats[0]) * lat_m_per_deg)
            for lon, lat in zip(lons, lats)]

    # compute planar area (shoelace) in square meters
    return polygon_area(pts_m)
