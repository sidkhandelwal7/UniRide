from datetime import date, datetime, time, timedelta
from decimal import Decimal
from io import StringIO
from unittest import mock

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import University, User
from places import services as place_service
from places.models import Location

from . import services
from .models import Ride, RideOption


def make_student(email, name, verified=True):
    """A Pitt student account. Verified unless we say otherwise."""
    pitt = University.objects.get(email_domain="pitt.edu")
    return User.objects.create_user(
        email=email, name=name, password="ride-share-42", university=pitt, is_verified=verified
    )


def place(start_of_name):
    """One of the Pitt places added by the places migration."""
    return Location.objects.get(name__startswith=start_of_name)


class PostRideTests(TestCase):
    """US4: post a ride."""

    def setUp(self):
        self.organizer = make_student("dev1@pitt.edu", "Dev Shah")
        self.client.force_login(self.organizer)
        self.tomorrow = timezone.localdate() + timedelta(days=1)

    def post(self, **changes):
        """Post the ride form. Seats and luggage are blank, so they use the defaults."""
        data = {
            "meeting_point": place("Pittsburgh International Airport").pk,
            "destination": place("Cathedral of Learning").pk,
            "ride_option": RideOption.objects.get(name="UberX").pk,
            "date": self.tomorrow.isoformat(),
            "window_start": "18:00",
            "window_end": "18:30",
            "seats_offered": "",
            "luggage_space": "",
        }
        data.update(changes)
        return self.client.post(reverse("rides:post"), data)

    def test_post_page_starts_with_now_to_30_minutes_from_now(self):
        response = self.client.get(reverse("rides:post"))
        form = response.context["form"]
        self.assertEqual(form.initial["date"], timezone.localdate())
        start = form.initial["window_start"]
        end = form.initial["window_end"]
        minutes = (end.hour * 60 + end.minute) - (start.hour * 60 + start.minute)
        # 30 minutes, unless the window was cut off at 11:59 PM.
        self.assertTrue(minutes == 30 or end == time(23, 59))

    def test_ride_is_saved_as_open_with_default_seats_and_luggage(self):
        response = self.post()
        ride = Ride.objects.get()
        # After posting, the organizer sees their ride's page (US8).
        self.assertRedirects(response, reverse("rides:detail", args=[ride.pk]))
        self.assertEqual(ride.status, Ride.OPEN)
        self.assertEqual(ride.organizer, self.organizer)
        self.assertEqual(ride.seats_offered, 3)
        self.assertEqual(ride.luggage_space, 3)

    def test_xl_starts_with_five_open_seats(self):
        self.post(ride_option=RideOption.objects.get(name="UberXL").pk)
        self.assertEqual(Ride.objects.get().seats_offered, 5)

    def test_same_meeting_point_and_destination_is_rejected(self):
        airport = place("Pittsburgh International Airport").pk
        response = self.post(meeting_point=airport, destination=airport)
        self.assertContains(response, "The meeting point and destination must be different.")
        self.assertFalse(Ride.objects.exists())

    def test_bad_time_window_is_rejected(self):
        response = self.post(window_start="18:30", window_end="18:00")
        self.assertContains(response, "The latest departure time must be after the earliest one.")
        self.assertFalse(Ride.objects.exists())

    def test_too_many_seats_or_negative_luggage_is_rejected(self):
        response = self.post(seats_offered="4", luggage_space="-1")
        self.assertContains(response, "A UberX has room for at most 3 riders besides you.")
        self.assertContains(response, "Luggage space cannot be negative.")
        self.assertFalse(Ride.objects.exists())

    def test_unverified_student_cannot_post(self):
        # US2: unverified students are asked to verify first.
        self.client.force_login(make_student("maya1@pitt.edu", "Maya", verified=False))
        response = self.post()
        self.assertRedirects(response, reverse("accounts:verify_first"))
        self.assertFalse(Ride.objects.exists())


class RideDetailsTests(TestCase):
    """US8: view ride details."""

    def setUp(self):
        self.organizer = make_student("dev1@pitt.edu", "Dev Shah")
        self.rider = make_student("maya1@pitt.edu", "Maya Lee")
        self.ride = Ride.objects.create(
            organizer=self.organizer,
            meeting_point=place("Pittsburgh International Airport"),
            destination=place("Cathedral of Learning"),
            ride_option=RideOption.objects.get(name="UberXL"),
            date=timezone.localdate() + timedelta(days=1),
            window_start=time(18, 0),
            window_end=time(18, 30),
            seats_offered=5,
            luggage_space=5,
        )

    def test_details_page_shows_the_ride(self):
        self.client.force_login(self.rider)
        response = self.client.get(reverse("rides:detail", args=[self.ride.pk]))
        for text in [
            "Pittsburgh International Airport (rideshare pickup)",
            "Cathedral of Learning (Forbes Ave)",
            "6:00 PM to 6:30 PM",
            "UberXL",
            "Open seats",
            "5 bags",
            "Dev Shah",
            "Verified Pitt student",
            "About 15.8 miles",
            "$84 (estimate)",
        ]:
            self.assertContains(response, text)

    def test_estimated_fare_uses_base_fare_rate_and_distance(self):
        # The airport to the Cathedral of Learning is about 15.8 miles in a straight line.
        self.assertEqual(place_service.distance(self.ride.meeting_point, self.ride.destination), 15.8)
        # UberXL: $5.00 + $5.00 x 15.8 miles = $84
        self.assertEqual(services.estimated_fare(self.ride), Decimal("84"))

    def test_estimated_share_counts_everyone_including_the_viewer(self):
        # The example in US8: $84 with the organizer, 2 accepted riders, and the viewer is $21.00.
        self.assertEqual(services.split_fare(Decimal("84"), 4), Decimal("21.00"))
        # Nobody is accepted yet (US13), so a rider who joins would split it with the organizer.
        self.assertEqual(services.estimated_share(self.ride, self.rider), Decimal("42.00"))
        self.assertEqual(services.estimated_share(self.ride, self.organizer), Decimal("84.00"))

    def test_unknown_ride_shows_not_found(self):
        self.client.force_login(self.rider)
        response = self.client.get(reverse("rides:detail", args=[9999]))
        self.assertEqual(response.status_code, 404)


class SearchRidesTests(TestCase):
    """US7: search for rides."""

    def setUp(self):
        self.organizer = make_student("dev1@pitt.edu", "Dev Shah")
        self.rider = make_student("maya1@pitt.edu", "Maya Lee")
        self.client.force_login(self.rider)
        self.tomorrow = timezone.localdate() + timedelta(days=1)
        self.airport = place("Pittsburgh International Airport")
        self.cathedral = place("Cathedral of Learning")

    def make_ride(self, **changes):
        data = {
            "organizer": self.organizer,
            "meeting_point": self.airport,
            "destination": self.cathedral,
            "ride_option": RideOption.objects.get(name="UberXL"),
            "date": self.tomorrow,
            "window_start": time(18, 0),
            "window_end": time(18, 30),
            "seats_offered": 5,
            "luggage_space": 5,
        }
        data.update(changes)
        return Ride.objects.create(**data)

    def search(self, **changes):
        params = {
            "meeting_point": self.airport.pk,
            "destination": self.cathedral.pk,
            "date": self.tomorrow.isoformat(),
            "earliest": "17:30",
            "latest": "19:00",
        }
        params.update(changes)
        return self.client.get(reverse("rides:search"), params)

    def test_search_finds_a_matching_open_ride(self):
        ride = self.make_ride()
        response = self.search()
        self.assertContains(response, reverse("rides:detail", args=[ride.pk]))
        self.assertContains(response, "6:00 PM to 6:30 PM")
        self.assertContains(response, "5 open seats")
        # $84 estimate split between the organizer and Maya
        self.assertContains(response, "estimated share $42.00 per person")

    def test_search_leaves_out_rides_that_do_not_match(self):
        other_destination = self.make_ride(destination=place("PPG Paints Arena"))
        other_date = self.make_ride(date=self.tomorrow + timedelta(days=1))
        too_late = self.make_ride(window_start=time(20, 0), window_end=time(20, 30))
        cancelled = self.make_ride(status=Ride.CANCELLED)
        full = self.make_ride(status=Ride.FULL)
        response = self.search()
        for ride in [other_destination, other_date, too_late, cancelled, full]:
            self.assertNotContains(response, reverse("rides:detail", args=[ride.pk]))

    def test_window_that_only_partly_overlaps_still_counts(self):
        ride = self.make_ride(window_start=time(18, 45), window_end=time(19, 30))
        response = self.search(earliest="18:00", latest="19:00")
        self.assertContains(response, reverse("rides:detail", args=[ride.pk]))

    def test_no_rides_found_message(self):
        response = self.search()
        self.assertContains(response, "No rides were found.")

    def test_search_for_a_day_that_already_passed_shows_a_message(self):
        yesterday = timezone.localdate() - timedelta(days=1)
        ride = self.make_ride(date=yesterday)
        response = self.search(date=yesterday.isoformat())
        self.assertContains(response, "That date already passed. Pick today or a later date.")
        self.assertNotContains(response, reverse("rides:detail", args=[ride.pk]))
        # The search itself doesn't return old rides either.
        found = list(services.search_rides(self.airport, self.cathedral, yesterday))
        self.assertEqual(found, [])

    def test_search_for_a_time_that_already_passed_today_finds_nothing(self):
        # From Chen's review: at 3 PM, a search for today from 1 to 2 PM is already
        # over, so it should not show a ride that leaves between 1:30 and 3:30 PM.
        day = date(2026, 12, 1)
        ride = self.make_ride(date=day, window_start=time(13, 30), window_end=time(15, 30))
        noon = timezone.make_aware(datetime(2026, 12, 1, 12, 0))
        three_pm = timezone.make_aware(datetime(2026, 12, 1, 15, 0))

        with mock.patch("django.utils.timezone.now", return_value=noon):
            found = list(services.search_rides(self.airport, self.cathedral, day, time(13, 0), time(14, 0)))
        self.assertIn(ride, found)

        with mock.patch("django.utils.timezone.now", return_value=three_pm):
            found = list(services.search_rides(self.airport, self.cathedral, day, time(13, 0), time(14, 0)))
        self.assertNotIn(ride, found)

    def test_a_posted_ride_shows_up_in_search(self):
        # US4: a posted ride appears in searches for its places and date.
        self.client.force_login(self.organizer)
        self.client.post(
            reverse("rides:post"),
            {
                "meeting_point": self.airport.pk,
                "destination": self.cathedral.pk,
                "ride_option": RideOption.objects.get(name="UberX").pk,
                "date": self.tomorrow.isoformat(),
                "window_start": "18:00",
                "window_end": "18:30",
                "seats_offered": "",
                "luggage_space": "",
            },
        )
        ride = Ride.objects.get()
        self.client.force_login(self.rider)
        response = self.search()
        self.assertContains(response, reverse("rides:detail", args=[ride.pk]))


@override_settings(DEBUG=True)
class DemoDataTests(TestCase):
    """The add_demo_data command we use to set up the live demo."""

    def test_command_makes_two_verified_students_and_a_ride(self):
        call_command("add_demo_data", stdout=StringIO())
        for email in ["dev.demo@pitt.edu", "maya.demo@pitt.edu"]:
            student = User.objects.get(email=email)
            self.assertTrue(student.is_verified)
            self.assertTrue(student.check_password("uniride-demo-1530"))
        ride = Ride.objects.get()
        self.assertEqual(ride.organizer.email, "dev.demo@pitt.edu")
        self.assertEqual(ride.date, timezone.localdate() + timedelta(days=1))

    def test_running_it_twice_does_not_make_copies(self):
        call_command("add_demo_data", stdout=StringIO())
        call_command("add_demo_data", stdout=StringIO())
        self.assertEqual(User.objects.filter(email__endswith=".demo@pitt.edu").count(), 2)
        self.assertEqual(Ride.objects.count(), 1)

    @override_settings(DEBUG=False)
    def test_command_does_not_run_on_a_real_server(self):
        with self.assertRaises(CommandError):
            call_command("add_demo_data", stdout=StringIO())
        self.assertFalse(User.objects.filter(email__endswith=".demo@pitt.edu").exists())
