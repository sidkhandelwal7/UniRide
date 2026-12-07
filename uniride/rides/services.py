"""
RideService: the interface of the Ride Management subsystem (Sprint 3).

The operation names come from our Sprint 3 document.
Built so far: post_ride (US4), search_rides (US7), and get_ride, open_seats,
luggage_space_left, estimated_fare, and estimated_share (US8).
"""

from datetime import datetime, time, timedelta
from decimal import ROUND_HALF_UP, Decimal

from django.utils import timezone

from places import services as place_service

from .models import Ride


def default_window():
    """
    US4: the default departure window is from now until 30 minutes from now.

    Returns (date, start, end). If that would go past midnight, the window
    ends at 11:59 PM so it stays on one day.
    """
    now = timezone.localtime().replace(second=0, microsecond=0)
    end = now + timedelta(minutes=30)
    if end.date() != now.date():
        return now.date(), now.time(), time(23, 59)
    return now.date(), now.time(), end.time()


def window_has_passed(date, window_end):
    """True if the departure window already ended."""
    end = timezone.make_aware(datetime.combine(date, window_end))
    return end < timezone.now()


def post_ride(organizer, meeting_point, destination, ride_option, date,
              window_start, window_end, seats_offered, luggage_space):
    """Save a new open ride (US4). The form checks the values first."""
    return Ride.objects.create(
        organizer=organizer,
        meeting_point=meeting_point,
        destination=destination,
        ride_option=ride_option,
        date=date,
        window_start=window_start,
        window_end=window_end,
        seats_offered=seats_offered,
        luggage_space=luggage_space,
        status=Ride.OPEN,
    )


def search_rides(meeting_point, destination, date, earliest=None, latest=None):
    """
    US7: open rides between these two places on this date whose departure
    window overlaps the time the student is looking for.

    earliest and latest are optional. If they are blank, any time that day
    counts. For today, rides whose window already ended are left out, and a
    search for a time that is already over finds nothing. A search for a day
    that already passed finds nothing too.
    """
    if date < timezone.localdate():
        # That day is over, so every ride on it already left.
        return Ride.objects.none()
    if earliest is None:
        earliest = time(0, 0)
    if latest is None:
        latest = time(23, 59)
    if date == timezone.localdate():
        now = timezone.localtime().time().replace(second=0, microsecond=0)
        earliest = max(earliest, now)
    if earliest > latest:
        # The time the student asked for is already over today, so no ride can match.
        return Ride.objects.none()

    # Two windows overlap when each one starts before the other one ends.
    return (
        Ride.objects.filter(
            status=Ride.OPEN,
            meeting_point=meeting_point,
            destination=destination,
            date=date,
            window_start__lte=latest,
            window_end__gte=earliest,
        )
        .select_related("organizer", "meeting_point", "destination", "ride_option")
        .order_by("window_start")
    )


def get_ride(ride_id):
    """One ride with its places and ride option, or None if it does not exist (US8)."""
    return (
        Ride.objects.select_related("organizer", "meeting_point", "destination", "ride_option")
        .filter(pk=ride_id)
        .first()
    )


def accepted_riders(ride):
    """
    How many riders the organizer has accepted.

    This is always 0 for now, because asking to join (US10) and accepting
    riders (US13) are not built yet. When they are, this will count the
    accepted requests, and the open seats and shares below will update with it.
    """
    return 0


def open_seats(ride):
    return ride.seats_offered - accepted_riders(ride)


def luggage_space_left(ride):
    """Bags the ride still has room for. Accepted riders' bags come off this with US13."""
    return ride.luggage_space


def trip_distance(ride):
    """Miles from the meeting point to the destination (straight line)."""
    return place_service.distance(ride.meeting_point, ride.destination)


def estimated_fare(ride):
    """
    US8 / FR15: base fare + per-mile rate x distance, rounded to the nearest dollar.
    """
    miles = Decimal(str(trip_distance(ride)))
    fare = ride.ride_option.base_fare + ride.ride_option.per_mile_rate * miles
    return fare.quantize(Decimal("1"), rounding=ROUND_HALF_UP)


def split_fare(fare, people):
    """Split a fare equally, to the cent. Example: $84 split by 4 people is $21.00 each."""
    return (Decimal(fare) / people).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def people_in_ride(ride, viewer):
    """The organizer, the accepted riders, and the viewer if they are not the organizer."""
    people = 1 + accepted_riders(ride)
    if viewer != ride.organizer:
        people += 1
    return people


def estimated_share(ride, viewer):
    """US8: the estimated fare divided by everyone who would be in the ride, including the viewer."""
    return split_fare(estimated_fare(ride), people_in_ride(ride, viewer))
