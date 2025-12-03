from rest_framework import serializers
from .models import Noteee

class NoteSerializer(serializers.ModelSerializer):
    class Meta:
        model=Noteee
        fields='__all__'
