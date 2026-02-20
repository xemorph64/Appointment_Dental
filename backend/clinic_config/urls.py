from django.urls import path
from . import views

urlpatterns = [
    # Clinic settings
    path('settings/', views.ClinicSettingsView.as_view(), name='clinic_settings'),
    path('info/', views.PublicClinicInfoView.as_view(), name='public_clinic_info'),

    # Appointment types
    path('appointment-types/', views.AppointmentTypeListCreateView.as_view(), name='appointment_type_list'),
    path('appointment-types/<int:pk>/', views.AppointmentTypeDetailView.as_view(), name='appointment_type_detail'),

    # Holidays
    path('holidays/', views.HolidayListCreateView.as_view(), name='holiday_list'),
    path('holidays/<int:pk>/', views.HolidayDetailView.as_view(), name='holiday_detail'),
]
