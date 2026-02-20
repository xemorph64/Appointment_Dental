from django.urls import path
from . import views

urlpatterns = [
    # Appointment list
    path('', views.AppointmentListView.as_view(), name='appointment_list'),
    path('today/', views.TodayAppointmentsView.as_view(), name='today_appointments'),

    # Booking
    path('book/guest/', views.GuestBookingView.as_view(), name='guest_booking'),
    path('book/receptionist/', views.ReceptionistBookingView.as_view(), name='receptionist_booking'),

    # Appointment detail & actions
    path('<int:pk>/', views.AppointmentDetailView.as_view(), name='appointment_detail'),
    path('<int:pk>/cancel/', views.AppointmentCancelView.as_view(), name='appointment_cancel'),
    path('<int:pk>/check-in/', views.AppointmentCheckInView.as_view(), name='appointment_checkin'),
    path('<int:pk>/complete/', views.AppointmentCompleteView.as_view(), name='appointment_complete'),
    path('<int:pk>/no-show/', views.AppointmentNoShowView.as_view(), name='appointment_noshow'),

    # Waitlist
    path('waitlist/', views.WaitlistEntryListCreateView.as_view(), name='waitlist_list'),
    path('waitlist/<int:pk>/cancel/', views.WaitlistEntryCancelView.as_view(), name='waitlist_cancel'),
]
