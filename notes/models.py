from django.db import models
from django.db.models import Q
from django.contrib.auth.models import User

# Create your models here.
class NoteQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_deleted=False)
    
    def for_user(self,user):
        return self.active().filter(Q(user=user) | Q(shared_users__user=user)).distinct()

class Note(models.Model):
    title=models.CharField(max_length=200,blank=True)
    content=models.TextField(blank=True)
    is_deleted=models.BooleanField(default=False)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name="notes")
    objects=NoteQuerySet.as_manager()

    def soft_delete(self):
        self.is_deleted=True
        self.save(update_fields=['is_deleted'])
    def __str__(self):
        return self.title if self.title else "Untitled"
    
class NoteVersion(models.Model):
    note=models.ForeignKey(Note,on_delete=models.CASCADE,related_name="versions")
    title=models.CharField(max_length=200,blank=True)
    content=models.TextField(blank=True)
    edited_by=models.ForeignKey(User,on_delete=models.SET_NULL,null=True)
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering=['-created_at']
    def __str__(self):
        return f"Version of {self.note} at {self.created_at}"
    
class NoteAccess(models.Model):
    PERMISSION_CHOICES=[
        ('read','Read'),
        ('write','Write'),
    ]
    note=models.ForeignKey(Note,on_delete=models.CASCADE,related_name="shared_users")
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name="shared_notes")
    permission=models.CharField(max_length=5,choices=PERMISSION_CHOICES,default='read')
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta:
        unique_together=('note','user')
    
    def __str__(self):
        return f"{self.user} - {self.note} ({self.permission})"