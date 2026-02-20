from rest_framework import permissions


class IsAdmin(permissions.BasePermission):
    """Only admin users."""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'admin'


class IsReceptionist(permissions.BasePermission):
    """Only receptionist users."""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'receptionist'


class IsStaff(permissions.BasePermission):
    """Admin, receptionist, or dentist."""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role in ('admin', 'receptionist', 'dentist')
        )


class IsAdminOrReceptionist(permissions.BasePermission):
    """Admin or receptionist."""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and request.user.role in ('admin', 'receptionist')
        )


class IsOwnerOrStaff(permissions.BasePermission):
    """Object owner or staff member."""
    def has_object_permission(self, request, view, obj):
        if request.user.role in ('admin', 'receptionist', 'dentist'):
            return True
        # For appointments: check if patient's user matches
        if hasattr(obj, 'patient') and obj.patient.user_id == request.user.id:
            return True
        # For patients: check if user matches
        if hasattr(obj, 'user') and obj.user_id == request.user.id:
            return True
        return False
