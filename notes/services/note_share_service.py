from ..models import NoteAccess

def shared_note(note,user,permission):
    return NoteAccess.objects.create(note=note,user=user,permission=permission)

def revoke_access(note,user):
    NoteAccess.objects.filter(note=note,user=user).delete()