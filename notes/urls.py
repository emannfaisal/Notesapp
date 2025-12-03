from django.urls import path,include
from django.contrib.auth import views as auth_view
from rest_framework import routers
from .views import NoteViewSet
from . import  views

router = routers.DefaultRouter()
router.register(r'notes',NoteViewSet,basename='note')
urlpatterns=[
    path('login/',auth_view.LoginView.as_view(template_name='login.html'),name='login'),
    path('logout/',auth_view.LogoutView.as_view(template_name='login'), name='logout'),
    path('signup/',views.signup_view,name='signup'),
    path('',views.home,name='home'),
    path('add/',views.add_note,name='add_note'),
    path('note/<int:pk>/',views.note_detail,name='note_detail'),
    path('note/<int:pk>/delete/',views.delete_detail,name='delete_note'),
    path('settings/',views.profile_settings,name='profile_settings'),
]+ router.urls