from django.contrib import admin
from .models import ClinicSettings, AppointmentType, Holiday


@admin.register(ClinicSettings)
class ClinicSettingsAdmin(admin.ModelAdmin):
    list_display = ('clinic_name', 'phone', 'timezone', 'slot_granularity_minutes')

    def has_add_permission(self, request):
        # Singleton: prevent adding more than one
        return not ClinicSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(AppointmentType)
class AppointmentTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'duration_minutes', 'buffer_minutes', 'color', 'requires_specialist', 'is_active')
    list_filter = ('is_active', 'requires_specialist')
    list_editable = ('sort_order', 'is_active')
    list_display = ('name', 'duration_minutes', 'buffer_minutes', 'requires_specialist', 'is_active', 'sort_order')


@admin.register(Holiday)
class HolidayAdmin(admin.ModelAdmin):
    list_display = ('name', 'date', 'is_full_day', 'dentist')
    list_filter = ('is_full_day',)
    date_hierarchy = 'date'
