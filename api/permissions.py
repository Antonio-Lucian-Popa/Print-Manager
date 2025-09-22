from rest_framework.permissions import BasePermission

class IsAuthenticated(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated

class IsAdminOnly(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and (
            getattr(request.user, "is_admin", lambda: False)() or request.user.is_staff
        )

class IsAdminOrOwnerOrSameDepartment(BasePermission):
    def has_object_permission(self, request, view, obj):
        user = request.user
        if getattr(user, "is_admin", lambda: False)() or user.is_staff:
            return True
        # pentru Printer
        if obj.__class__.__name__ == "Printer":
            return obj.department_id == user.department_id
        # pentru Ticket
        if obj.__class__.__name__ == "Ticket":
            return obj.created_by_id == user.id
        return False
