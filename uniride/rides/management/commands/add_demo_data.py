"""
python manage.py add_demo_data

Makes two verified demo students and one ride, so we can practice and record
our demo without waiting for verification emails. It only works on a laptop
(DJANGO_DEBUG=True), because everyone knows the demo password. Running it
again is fine: it resets the demo accounts instead of making copies.
"""

from datetime import time, timedelta

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from accounts.models import University, User
from places.models import Location
from rides.models import Ride, RideOption

DEMO_PASSWORD = "uniride-demo-1530"
DEMO_STUDENTS = [
    ("dev.demo@pitt.edu", "Dev Shah"),
    ("maya.demo@pitt.edu", "Maya Lee"),
]


class Command(BaseCommand):
    help = "Add two verified demo students and one ride for practicing the demo."

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Demo data is only for laptops. Set DJANGO_DEBUG=True in .env.")

        pitt = University.objects.get(email_domain="pitt.edu")
        students = []
        for email, name in DEMO_STUDENTS:
            student, created = User.objects.get_or_create(
                email=email, defaults={"name": name, "university": pitt}
            )
            student.name = name
            student.university = pitt
            student.is_verified = True
            student.set_password(DEMO_PASSWORD)
            student.save()
            students.append(student)
        dev = students[0]

        # A ride Dev planned for tomorrow, so search has something to show
        # even if posting a ride live goes wrong during the demo.
        Ride.objects.get_or_create(
            organizer=dev,
            meeting_point=Location.objects.get(name__startswith="Greyhound station"),
            destination=Location.objects.get(name__startswith="Cathedral of Learning"),
            date=timezone.localdate() + timedelta(days=1),
            defaults={
                "ride_option": RideOption.objects.get(name="UberX"),
                "window_start": time(14, 0),
                "window_end": time(14, 30),
                "seats_offered": 3,
                "luggage_space": 3,
            },
        )

        self.stdout.write(self.style.SUCCESS("Demo data is ready. Sign in with:"))
        for email, name in DEMO_STUDENTS:
            self.stdout.write(f"  {name}: {email}")
        self.stdout.write(f"  Password for both: {DEMO_PASSWORD}")
