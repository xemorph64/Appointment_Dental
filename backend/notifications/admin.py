from django.contrib import admin
from .models import NotificationLog, AuditLog


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    list_display = ('patient', 'notification_type', 'channel', 'status', 'sent_at')
    list_filter = ('notification_type', 'channel', 'status')
    readonly_fields = ('created_at',)
    search_fields = ('patient__first_name', 'patient__last_name')


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'entity_type', 'entity_id', 'timestamp')
    list_filter = ('action', 'entity_type')
    readonly_fields = ('timestamp',)
    date_hierarchy = 'timestamp'
