from rest_framework import permissions

class IsOrgMember(permissions.BasePermission):
    """Allow access only to authenticated users who belong to an organization."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.organization is not None)

    def has_object_permission(self, request, view, obj):
        return getattr(obj, 'organization', None) == request.user.organization

class IsAdminRole(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'admin')

class TaskPermission(permissions.BasePermission):
    """
    Rules:
    - Any org member can list/read tasks in their org.
    - Create: only admin or manager.
    - Update:
       - If user == assigned_to and request only changes 'status', allow.
       - Else only admin or manager allowed.
    - Delete: only admin.
    """
    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated and request.user.organization):
            return False
        if view.action == 'create':
            return request.user.role in ['admin', 'manager']
        return True

    def has_object_permission(self, request, view, obj):
        # Ensure same org
        if obj.organization != request.user.organization:
            return False

        if request.method in permissions.SAFE_METHODS:
            return True

        if request.method in ['PUT', 'PATCH']:
            # allow assigned user to change only status
            if request.user == obj.assigned_to:
                data_keys = set(request.data.keys())
                if data_keys.issubset({'status'}):
                    return True
            # admins and managers can edit
            return request.user.role in ['admin', 'manager']

        if request.method == 'DELETE':
            return request.user.role == 'admin'

        return False
