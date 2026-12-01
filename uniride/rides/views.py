from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect, render
from django.utils import timezone

from accounts.decorators import verified_required

from . import services
from .forms import PostRideForm, SearchRidesForm


@verified_required
def post_ride(request):
    """US4: post a ride before booking it."""
    if request.method == "POST":
        form = PostRideForm(request.POST, university=request.user.university)
        if form.is_valid():
            ride = services.post_ride(organizer=request.user, **form.cleaned_data)
            messages.success(
                request, "Your ride is posted. Other verified Pitt students can now find it."
            )
            return redirect("rides:detail", ride_id=ride.pk)
    else:
        date, start, end = services.default_window()
        form = PostRideForm(
            university=request.user.university,
            initial={"date": date, "window_start": start, "window_end": end},
        )
    return render(request, "rides/post_ride.html", {"form": form})


@verified_required
def ride_detail(request, ride_id):
    """US8: see a ride's details and my estimated share."""
    ride = services.get_ride(ride_id)
    if ride is None:
        raise Http404("There is no ride with that number.")
    estimated_fare = services.estimated_fare(ride)
    context = {
        "ride": ride,
        "is_organizer": ride.organizer == request.user,
        "open_seats": services.open_seats(ride),
        "luggage_left": services.luggage_space_left(ride),
        "distance": services.trip_distance(ride),
        "estimated_fare": estimated_fare,
        "people": services.people_in_ride(ride, request.user),
        "estimated_share": services.estimated_share(ride, request.user),
    }
    return render(request, "rides/ride_detail.html", context)


@verified_required
def search_rides(request):
    """US7: search for rides by place, date, and time."""
    university = request.user.university
    results = None  # None means the student has not searched yet
    if request.GET:
        form = SearchRidesForm(request.GET, university=university)
        if form.is_valid():
            found = services.search_rides(
                form.cleaned_data["meeting_point"],
                form.cleaned_data["destination"],
                form.cleaned_data["date"],
                form.cleaned_data["earliest"],
                form.cleaned_data["latest"],
            )
            results = [
                {
                    "ride": ride,
                    "open_seats": services.open_seats(ride),
                    "estimated_share": services.estimated_share(ride, request.user),
                }
                for ride in found
            ]
    else:
        form = SearchRidesForm(university=university, initial={"date": timezone.localdate()})
    return render(request, "rides/search.html", {"form": form, "results": results})
