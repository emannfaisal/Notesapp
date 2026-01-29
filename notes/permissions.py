from rest_framework.permissions import BasePermission, SAFE_METHODS
from .models import NoteAccess

class IsownerOrSharedWithPermission(BasePermission):
    def has_object_permission(self, request, view, obj):
        if obj.user==request.user:
            return True
        
        try:
            access=NoteAccess.objects.get(note=obj,user=request.user)
        except NoteAccess.DoesNotExist:
            return False
        
        if request.method in SAFE_METHODS:
            return True
        
        return access.permission == "write"
    
    