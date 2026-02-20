from django.urls import path
from . import views

urlpatterns = [
    # Dentists
    path('dentists/', views.DentistListView.as_view(), name='dentist_list'),
    path('dentists/<int:pk>/', views.DentistDetailView.as_view(), name='dentist_detail'),

    # Dentist schedules
    path('dentists/<int:dentist_id>/schedule/',
         views.DentistScheduleListCreateView.as_view(), name='dentist_schedule_list'),
    path('schedules/<int:pk>/',
         views.DentistScheduleDetailView.as_view(), name='dentist_schedule_detail'),

    # Schedule overrides
    path('dentists/<int:dentist_id>/overrides/',
         views.ScheduleOverrideListCreateView.as_view(), name='schedule_override_list'),
    path('overrides/<int:pk>/',
         views.ScheduleOverrideDetailView.as_view(), name='schedule_override_detail'),

    # Availability (public)
    path('availability/', views.AvailabilityView.as_view(), name='availability'),
    path('available-dates/', views.AvailableDatesView.as_view(), name='available_dates'),
]
