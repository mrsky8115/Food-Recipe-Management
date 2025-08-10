from rest_framework import permissions

class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Only allow owners to edit or delete an object.
    """

    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request,
        # so GET, HEAD, OPTIONS allowed
        if request.method in permissions.SAFE_METHODS:
            return True
        # Write permissions only to owner
        return obj.created_by == request.user
