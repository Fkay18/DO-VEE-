from rest_framework.permissions import IsAdminUser, SAFE_METHODS, BasePermission


class StaffWriteOrReadOnly(BasePermission):
    """Allow public reads while reserving all mutations for staff."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_staff
        )


class StaffOnly(IsAdminUser):
    """Restrict records containing private customer data to staff."""
