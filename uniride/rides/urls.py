from django.urls import path

from . import views

app_name = "rides"

urlpatterns = [
    path("post/", views.post_ride, name="post"),
    path("search/", views.search_rides, name="search"),
    path("<int:ride_id>/", views.ride_detail, name="detail"),
]
