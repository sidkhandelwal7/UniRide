"""
PlaceService: the interface of the Places & Maps subsystem (Sprint 3).

Built so far: list_places (US4, US7) and distance (US8). mapData and
rideHailingLink come with US9 and US6.
"""

from math import asin, cos, radians, sin, sqrt

from .models import Location

EARTH_RADIUS_MILES = 3958.8


def list_places(university):
    """The places students at this school can pick as a meeting point or destination."""
    return Location.objects.filter(university=university)


def distance(a, b):
    """
    Distance in miles between two places, rounded to 0.1 mile (US8).

    We do not have a map service yet (US9), so this is the straight-line
    distance from the coordinates (the haversine formula). The real driving
    distance is usually a little longer.
    """
    lat1, lon1, lat2, lon2 = map(
        radians, [float(a.latitude), float(a.longitude), float(b.latitude), float(b.longitude)]
    )
    h = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    miles = 2 * EARTH_RADIUS_MILES * asin(sqrt(h))
    return round(miles, 1)
