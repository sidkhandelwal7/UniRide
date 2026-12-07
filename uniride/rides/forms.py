from django import forms
from django.utils import timezone

from places import services as place_service

from . import services
from .models import Ride


class PostRideForm(forms.ModelForm):
    """
    US4: post a ride.

    The organizer only has to pick the places and the ride option. The time
    window, open seats, and luggage space have defaults they can change (NFR4).
    """

    # Not required: a blank box means "use the default".
    seats_offered = forms.IntegerField(
        required=False,
        label="Open seats",
        help_text="Leave blank for the most the car holds: 3 for UberX or Lyft Standard, "
        "5 for UberXL or Lyft XL.",
    )
    luggage_space = forms.IntegerField(
        required=False,
        label="Luggage space (bags)",
        help_text="Leave blank for one bag per open seat.",
    )

    class Meta:
        model = Ride
        fields = [
            "meeting_point",
            "destination",
            "ride_option",
            "date",
            "window_start",
            "window_end",
            "seats_offered",
            "luggage_space",
        ]
        labels = {
            "meeting_point": "Meeting point",
            "ride_option": "Ride option",
            "window_start": "Earliest departure time",
            "window_end": "Latest departure time",
        }
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "window_start": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
            "window_end": forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
        }

    def __init__(self, *args, university=None, **kwargs):
        super().__init__(*args, **kwargs)
        # NFR7: students pick from our list of public places, never type an address.
        places = place_service.list_places(university)
        self.fields["meeting_point"].queryset = places
        self.fields["destination"].queryset = places
        self.fields["meeting_point"].empty_label = "Choose a place"
        self.fields["destination"].empty_label = "Choose a place"
        self.fields["ride_option"].empty_label = "Choose UberX, UberXL, Lyft Standard, or Lyft XL"

    def clean(self):
        cleaned = super().clean()
        meeting_point = cleaned.get("meeting_point")
        destination = cleaned.get("destination")
        ride_option = cleaned.get("ride_option")
        date = cleaned.get("date")
        start = cleaned.get("window_start")
        end = cleaned.get("window_end")
        seats = cleaned.get("seats_offered")
        luggage = cleaned.get("luggage_space")

        if meeting_point and destination and meeting_point == destination:
            self.add_error("destination", "The meeting point and destination must be different.")

        if date and start and end:
            if end <= start:
                self.add_error(
                    "window_end", "The latest departure time must be after the earliest one."
                )
            elif services.window_has_passed(date, end):
                self.add_error("window_end", "This time window has already passed.")

        if ride_option:
            most = ride_option.max_open_seats()
            if seats is None:
                seats = most
                cleaned["seats_offered"] = seats
            elif seats < 1:
                self.add_error("seats_offered", "A ride needs at least 1 open seat.")
                seats = None
            elif seats > most:
                self.add_error(
                    "seats_offered",
                    f"A {ride_option.name} has room for at most {most} riders besides you.",
                )
                seats = None

        if luggage is None:
            if seats is not None:
                cleaned["luggage_space"] = seats
        elif luggage < 0:
            self.add_error("luggage_space", "Luggage space cannot be negative.")

        return cleaned


class SearchRidesForm(forms.Form):
    """US7: search for rides. It uses the same list of places as posting a ride."""

    meeting_point = forms.ModelChoiceField(queryset=None, label="From", empty_label="Choose a place")
    destination = forms.ModelChoiceField(queryset=None, label="To", empty_label="Choose a place")
    date = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"))
    earliest = forms.TimeField(
        required=False,
        label="Leaving after (optional)",
        widget=forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
    )
    latest = forms.TimeField(
        required=False,
        label="Leaving before (optional)",
        widget=forms.TimeInput(attrs={"type": "time"}, format="%H:%M"),
        help_text="Leave both times blank to see every ride that day.",
    )

    def __init__(self, *args, university=None, **kwargs):
        super().__init__(*args, **kwargs)
        places = place_service.list_places(university)
        self.fields["meeting_point"].queryset = places
        self.fields["destination"].queryset = places
        # The date picker starts at today, so days that already passed are grayed out.
        self.fields["date"].widget.attrs["min"] = timezone.localdate().isoformat()

    def clean_date(self):
        # Every ride on a day that already passed has left, so there is nothing to find.
        date = self.cleaned_data["date"]
        if date < timezone.localdate():
            raise forms.ValidationError("That date already passed. Pick today or a later date.")
        return date

    def clean(self):
        cleaned = super().clean()
        earliest = cleaned.get("earliest")
        latest = cleaned.get("latest")
        if earliest and latest and latest <= earliest:
            self.add_error("latest", "The second time must be after the first one.")
        return cleaned
