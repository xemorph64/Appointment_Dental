from django.contrib import admin
from .models import Dentist, DentistSchedule, ScheduleOverride


@admin.register(Dentist)
class DentistAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'license_number', 'is_active')
    list_filter = ('is_active',)


@admin.register(DentistSchedule)
class DentistScheduleAdmin(admin.ModelAdmin):
    list_display = ('dentist', 'day_of_week', 'start_time', 'end_time', 'is_active')
    list_filter = ('dentist', 'day_of_week', 'is_active')


@admin.register(ScheduleOverride)
class ScheduleOverrideAdmin(admin.ModelAdmin):
    list_display = ('dentist', 'date', 'is_available', 'reason')
    list_filter = ('dentist', 'is_available')
    date_hierarchy = 'date'
