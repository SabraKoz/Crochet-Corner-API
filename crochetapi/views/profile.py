from django.contrib.auth.models import User
from rest_framework import serializers
from rest_framework.viewsets import ViewSet
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from django.http import HttpResponseServerError
from crochetapi.models import Project

class ProfileProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = (
            "id", 
            "name",
            "instructions",
            "skeins",
            "weight",
            "hook",
            "image_path",
            "type",
            "level"
        )
        depth = 1

class ProfileSerializer(serializers.ModelSerializer):
    projects = ProfileProjectSerializer(many=True, read_only=True)

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "projects"
        )

class Profile(ViewSet):
    permission_classes = (IsAuthenticatedOrReadOnly,)

    def list(self, request):
        try:
            current_user = request.user

            serializer = ProfileSerializer(current_user, context={"request": request})

            return Response(serializer.data)
        
        except Exception:
            return HttpResponseServerError()

    def retrieve(self, request, pk=None):
        try:
            user = User.objects.get(pk=pk)
            serializer = ProfileSerializer(user, context={"request": request})
            return Response(serializer.data)
        except User.DoesNotExist:
            return Response({"message": "User not found"}, status=404)
        except Exception:
            return HttpResponseServerError()
