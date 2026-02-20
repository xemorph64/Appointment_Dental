from django.contrib import admin
from .models import Appointment, WaitlistEntry


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('patient', 'dentist', 'appointment_type', 'start_time', 'status', 'source')
    list_filter = ('status', 'source', 'dentist', 'appointment_type')
    search_fields = ('patient__first_name', 'patient__last_name', 'patient__phone')
    date_hierarchy = 'start_time'
    readonly_fields = ('created_at', 'updated_at')


@admin.register(WaitlistEntry)
class WaitlistEntryAdmin(admin.ModelAdmin):
    list_display = ('patient', 'appointment_type', 'date_range_start', 'date_range_end', 'status')
    list_filter = ('status', 'appointment_type')
