from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from .models import Noteee
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from rest_framework import viewsets,permissions
from .serializers import NoteSerializer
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
        notes=Noteee.objects.filter(user=request.user).filter
        ( Q(title__icontains=query) | Q(content__icontains=query)
        )
    else:
        notes=Noteee.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'home.html',{'notes':notes})
@login_required
def add_note(request):
    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        content = request.POST.get("content", "").strip()

        if title == "" and content == "":
            # don't create empty notes; just go home
            return redirect("home")

        Noteee.objects.create(
            user=request.user,
            title=title,
            content=content
        )
        return redirect("home")

    # GET -> show empty form
    return render(request, "add_note.html")

@login_required
def note_detail(request, pk):
    note = get_object_or_404(Noteee, pk=pk,user=request.user)
    
    if request.method == 'POST':
        note.title = request.POST.get('title')
        note.content = request.POST.get('content')
        note.save()
        return redirect('note_detail', pk=note.pk)
    
    return render(request, 'note_detail.html', {'note': note})
@login_required
def delete_detail(request, pk):
    note = get_object_or_404(Noteee, pk=pk, user=request.user)
    if request.method == "POST":
        note.delete()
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
    permission_classes=[permissions.IsAuthenticated]

    def get_queryset(self):
        return Noteee.objects.filter(user=self.request.user)
    
    def perform_create(self,serializer):
        serializer.save(user=self.request.user)
