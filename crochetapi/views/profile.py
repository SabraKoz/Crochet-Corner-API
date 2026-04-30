from django.contrib.auth.models import User
from rest_framework import serializers
from rest_framework.viewsets import ViewSet
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from django.http import HttpResponseServerError

class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "first_name",
            "last_name"
        )

class Profile(ViewSet):
    permission_classes = (IsAuthenticatedOrReadOnly,)

    def list(self, request):
        try:
            current_user = request.user

            serializer = ProfileSerializer(current_user, many=False, context={"request": request})

            return Response(serializer.data)
        
        except Exception:
            return HttpResponseServerError()
