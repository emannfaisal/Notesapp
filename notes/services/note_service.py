from ..models import Note,NoteVersion

def create_note(user,title,content):
    if not title and not content:
        return None
    
    return Note.objects.create(user=user,title=title.strip(),content=content.strip() )


def update_note(note,title,content,edited_by):
    NoteVersion.objects.create(note=note,title=note.title,content=note.content,edited_by=edited_by)
    note.title=title.strip()
    note.content=content.strip()
    note.save(update_fields=['title','content','updated_at'])
    return note

def delete_note(note):
    note.soft_delete()