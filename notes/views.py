from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth.forms import UserCreationForm,PasswordChangeForm
from django.contrib.auth import login,update_session_auth_hash
from notes.permissions import IsownerOrSharedWithPermission
from .models import Note
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from rest_framework import viewsets,permissions
from .serializers import NoteSerializer
from .services.note_service import create_note,update_note,delete_note
# Create your views here.
def signup_view(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # <-- note order: (request, user)
            return redirect('home')
    else:
        form = UserCreationForm()
    # always render if GET or invalid POST
    return render(request, "signup.html", {'form': form})
@login_required
def home(request):
    query= request.GET.get('q')
    if query:
        notes=Note.objects.for_user(request.user).filter
        ( Q(title__icontains=query) | Q(content__icontains=query)
        )
    else:
        notes=Note.objects.for_user(request.user).order_by('-created_at')
    return render(request, 'home.html',{'notes':notes})
@login_required
def add_note(request):
    if request.method == "POST":
        create_note(
            user=request.user,
            title = request.POST.get("title", ""),
            content = request.POST.get("content", "")
        )
        return redirect("home")
    return render(request, "add_note.html")

@login_required
def note_detail(request, pk):
    note = get_object_or_404(Note.objects.for_user(request.user), pk=pk)
    if request.method == 'POST':
        update_note(note,
        title = request.POST.get('title', ''),
        content = request.POST.get('content', ''),
        edited_by=request.user
        )
        return redirect('note_detail', pk=note.pk)
    
    return render(request, 'note_detail.html', {'note': note})

@login_required
def delete_detail(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)
    if request.method == "POST":
        delete_note(note)
        messages.success(request, "Note deleted successfully!")
        return redirect('home')
    return redirect('note_detail', pk=pk)

@login_required
def profile_settings(request):
    if request.method == 'POST':
        new_username=request.POST.get('username')
        if new_username and new_username!=request.user.username:
            request.user.username=new_username
            request.user.save()
            messages.success(request,'Username updated successfully')

        password_form=PasswordChangeForm(request.user,request.POST)
        if password_form.is_valid():
            user=password_form.save()
            update_session_auth_hash(request,user)
            messages.success(request,'Password changed successfully. ')
            return redirect('profile_settings')
        else:
            messages.error(request,'Please correct the errors below')
    else:
        password_form=PasswordChangeForm(request.user)
    return render(request,'profile_settings.html',{'password_form':password_form})

class NoteViewSet(viewsets.ModelViewSet): #modelview set givs list,retreive,create,update,destroy
    serializer_class=NoteSerializer
    permission_classes=[permissions.IsAuthenticated,IsownerOrSharedWithPermission]
    def get_queryset(self):
        return Note.objects.for_user(self.request.user)   
    def perform_create(self,serializer):
        serializer.save(user=self.request.user)
